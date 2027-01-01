#!/usr/bin/env python3
"""Kecleon: replace all Counter Energy with Twin, then try every fourth-copy cut.

The locked 60 is the zero-copy baseline and stays the mirror foe. Each
mandatory swap is measured on its own; its reverse check does not veto it.
Only the fourth copy is subject to the greedy keep rule. No lock is changed.
"""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from app.engine.deck_play import SEED_DECK_STRATEGIES
from app.engine.game import play_game
from app.engine.legality import copy_limit_for, copy_violations
from app.engine.models import Card, deck_archived_for_presets, default_rule_presets_for, standard_60_rules
from app.engine.strategies import STRATEGY_LIBRARY, StrategySpec
from app.seed import LIST_KEYS, load_seed_payload
from app.seed_data import (
    IRON_THORNS_NAMES,
    SET_KECLEON_NAMES,
    SET_STARMIE60_NAMES,
    build_doll_deck,
    build_fallback_deck,
    build_g30_deck,
    build_kecleon_deck,
    build_mill_deck,
    build_roast_deck,
    build_roast_two_forest_deck,
    fallback_named,
)
from data.lab.kecleon_colress import _dump, _gap_se, _mean, _pct, _pp, _rate, _ratio, _se, _share, _weights, printed
from data.lab.set_doll_losses import _kind

SEED = 20261231
GAMES = 400
INCOMING = "Twin Energy"
FORCED_CUT = "Counter Energy"
SUBJECT = "kecleon"
WORKERS = int(os.environ.get("KECLEON_TWIN_WORKERS", str(os.cpu_count() or 2)))
PARTIAL = HERE / "kecleon-twin-energy-partial.jsonl"
DEST = HERE / "kecleon-twin-energy.json"
NOTE = HERE / "kecleon-twin-energy.md"
SOURCE = "https://www.pokemon.com/us/pokemon-tcg/pokemon-cards/series/swsh2/174/"

BUILDERS = {
    "g30": build_g30_deck,
    "mill": build_mill_deck,
    "doll": build_doll_deck,
    "celebi": build_roast_deck,
    "two-forest": build_roast_two_forest_deck,
    SUBJECT: build_kecleon_deck,
}
EXTRAS = {
    "starmie": ("Mega Starmie", SET_STARMIE60_NAMES),
    "thorns": ("Iron Thorns", IRON_THORNS_NAMES),
}
# The cut's printed effect or the part of its line the engine counts. Energy
# provision is continuous; neither Twin nor Counter has a provision event.
CUT_EVENTS = {
    "Kecleon": "colorful_whip",
    "Hoopa-EX": "scoundrel_ring",
    "Fezandipiti ex": "flip_the_script",
    "Jirachi-EX": "stellar_guidance",
    "Latias ex": "skyliner_retreat",
    "Arven": "arven",
    "Teammates": "teammates",
    "Penny": "bounce_penny",
    "Boss's Orders": "boss_orders",
    "Poké Radar": "poke_radar",
    "Rescue Scarf": "rescue_scarf",
    "Nest Ball": "nest_ball",
    "Colress's Tenacity": "colress",
    "Scoop Up Net": "scoop_net",
    "Night Stretcher": "night_stretcher",
    "Special Charge": "special_charge",
    "Dual Ball": "dual_ball_basic",
    "Neutralization Zone": "stadium:Neutralization Zone",
}
SEATED_EVENTS = {
    "scoundrel_ring", "stellar_guidance", "boss_orders", "colress",
    "night_stretcher", "dual_ball_basic",
}
TUTOR_EVENTS = {
    "twin_colress": f"{INCOMING}:colress",
    "twin_teammates": f"{INCOMING}:teammates",
    "counter_colress": f"{FORCED_CUT}:colress",
    "counter_teammates": f"{FORCED_CUT}:teammates",
}
PATH_EVENTS = ("colorful_whip", *TUTOR_EVENTS)


@dataclass(frozen=True)
class Foe:
    key: str
    label: str
    strategy: str
    cards: list[Card]


def _validate(cards: list[Card], label: str) -> None:
    bad = copy_violations(cards, standard_60_rules())
    if len(cards) != 60 or bad:
        raise ValueError(f"{label}: {len(cards)} cards, copy violations {bad}")


def _registered_cards(key: str, records: list[dict]) -> list[Card]:
    if key in BUILDERS:
        return BUILDERS[key]()
    fallback = build_fallback_deck([record["name"] for record in records])
    # A name alone would lose the queued seed's explicit print (e.g. H's
    # Nuzzle Pikachu or G's Claw Starly). Preserve the frozen registry print.
    return [
        card if card.catalog_id == record["catalog_id"] else Card.from_dict(record)
        for card, record in zip(fallback, records, strict=True)
    ]


def discover() -> tuple[dict[str, Foe], list[dict], list[dict]]:
    registry = load_seed_payload(repair=False)
    foes: dict[str, Foe] = {}
    archived, excluded = [], []
    extras = {
        key: (label, build_fallback_deck(list(names))) for key, (label, names) in EXTRAS.items()
    }
    registered_extras = set()
    for key in (*LIST_KEYS, "spare"):
        row = registry[key]
        deck_id, records = row["id"], row["cards"]
        counts = Counter(card["name"] for card in records)
        extra_key = next(
            (name for name, (_, cards) in extras.items()
             if row["kind"] == "list" and (
                 key == name or deck_id == f"seed-{name}" or counts == Counter(card.name for card in cards)
             )),
            None,
        )
        if extra_key:
            registered_extras.add(extra_key)
        meta = {"key": key, "id": deck_id, "label": row["name"], "cards": len(records), "kind": row["kind"]}
        archived_flag = row.get("archived")
        if archived_flag is None:
            archived_flag = deck_archived_for_presets(default_rule_presets_for(deck_id))
        if archived_flag:
            archived.append(meta)
        elif row["kind"] != "list" or len(records) != 60:
            excluded.append(meta)
        else:
            pilots = SEED_DECK_STRATEGIES.get(deck_id, ()) or ((extra_key,) if extra_key else ())
            if not pilots or pilots[0] not in STRATEGY_LIBRARY:
                raise ValueError(f"No registered pilot for live 60 {key} ({row['name']})")
            cards = _registered_cards(key, records)
            _validate(cards, key)
            if [(card.name, card.catalog_id) for card in cards] != [
                (record["name"], record["catalog_id"]) for record in records
            ]:
                raise ValueError(f"{key}: builder does not match the stored locked list; no seed data was changed")
            foes[key] = Foe(key, row["name"], pilots[0], cards)
    for key, (label, cards) in extras.items():
        if key not in registered_extras:
            _validate(cards, key)
            foes[key] = Foe(key, label, key, cards)
    if SUBJECT not in foes or foes[SUBJECT].strategy != SUBJECT:
        raise ValueError("The live Kecleon 60 and its locked pilot are required.")
    return foes, archived, excluded


def _run(names: tuple[str, ...], foe: Foe, seat: str) -> dict:
    subject = build_fallback_deck(list(names))
    rules = standard_60_rules()
    mine, other = StrategySpec.from_dict(SUBJECT), StrategySpec.from_dict(foe.strategy)
    args = (subject, foe.cards, rules, mine, other) if seat == "a" else (foe.cards, subject, rules, other, mine)
    rng = random.Random(SEED)
    direct = {
        key: f"{key}_{seat}" if key in SEATED_EVENTS else key
        for key in set(CUT_EVENTS.values()) - {"nest_ball", "bounce_penny"}
    }
    direct["bounce_penny"] = f"bounce_{seat}:Penny"
    direct.update({key: f"tutor_{seat}:{suffix}" for key, suffix in TUTOR_EVENTS.items()})
    events: Counter[str] = Counter()
    reasons: Counter[str] = Counter()
    wins = 0
    for _ in range(GAMES):
        result = play_game(*args, rng)
        wins += result.winner == seat
        outcome, kind = _kind(result, seat)
        reasons[f"{outcome}:{kind}"] += 1
        ev = result.events
        for key, event in direct.items():
            events[key] += ev.get(event, 0)
        events["nest_ball"] += sum(
            value for key, value in ev.items() if key.startswith("tutor:") and key.endswith(":nest ball")
        )
    return {"wins": wins, "wr": wins / GAMES, "games": GAMES, "events": dict(events), "reasons": dict(reasons)}


def _identity(foes: dict[str, Foe]) -> str:
    digest = sha256()
    for file in sorted((ROOT / "app" / "engine").rglob("*.py")) + [
        ROOT / "app" / "seed_data.py", ROOT / "app" / "catalog.py", Path(__file__),
    ]:
        digest.update(file.read_bytes())
    digest.update(json.dumps(
        [(key, foe.strategy, [c.to_dict() for c in foe.cards]) for key, foe in foes.items()],
        sort_keys=True,
    ).encode())
    return digest.hexdigest()


def _load_cache(identity: str) -> dict[str, dict]:
    cache = {}
    if not PARTIAL.exists():
        return cache
    text = PARTIAL.read_text(encoding="utf-8")
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue  # interrupted final append
        if row["identity"] == identity:
            cache[row["key"]] = row["cell"]
    if text and not text.endswith("\n"):
        with PARTIAL.open("a", encoding="utf-8") as handle:
            handle.write("\n")
    return cache


def _measure(lists: dict[str, list[str]], foes: dict[str, Foe], keys: list[str], cache, identity, pool) -> dict:
    out = {label: {key: {} for key in keys} for label in lists}
    pending = {}
    for label, names in lists.items():
        for key in keys:
            for seat in ("a", "b"):
                cache_key = f"{SEED}|{GAMES}|{seat}|{key}|{json.dumps(names, ensure_ascii=False)}"
                if cache_key in cache:
                    out[label][key][seat] = cache[cache_key]
                else:
                    pending[pool.submit(_run, tuple(names), foes[key], seat)] = label, key, seat, cache_key
    total = len(pending)
    print(f"{len(lists)} list(s), {len(keys)} foes, {total} new seat cells at {GAMES} games", flush=True)
    started = time.monotonic()
    with PARTIAL.open("a", encoding="utf-8", buffering=1) as handle:
        for done, fut in enumerate(as_completed(pending), 1):
            label, key, seat, cache_key = pending[fut]
            cell = fut.result()
            handle.write(json.dumps({"identity": identity, "key": cache_key, "cell": cell}, ensure_ascii=False) + "\n")
            cache[cache_key] = cell
            out[label][key][seat] = cell
            if done in {1, total} or done % 16 == 0:
                eta = (time.monotonic() - started) * (total - done) / done / 60
                print(f"  {done}/{total}: {label} vs {key}/{seat}, {cell['wins']}/{GAMES}, ~{eta:.1f} min left", flush=True)
    return out


def _prefix(weights):
    ranked = sorted(weights, key=lambda key: (-weights[key], key))
    for n in range(1, len(ranked) + 1):
        if math.fsum(weights[key] for key in ranked[:n]) >= 0.90:
            return ranked[:n], ranked[n:]
    raise ValueError("No 90% weight prefix")


def _gap(before, after, weights, active) -> dict:
    moves = {
        key: {"delta": _mean(after[key]) - _mean(before[key])}
        for key in active
    }
    for key, move in moves.items():
        move["part"] = weights[key] * move["delta"]
    gap = math.fsum(move["part"] for move in moves.values())
    se = _gap_se(before, after, weights, active)
    return {"delta": gap, "se": se, "ratio": gap / se if se else None, "moves": moves}


def _reverse(candidate, previous, weights, actual, forward) -> dict:
    # The vector uses observed candidate rates when available and the original
    # stored rates for parked foes. Do not compare a synthetic promoted cell.
    active, parked = _prefix(weights)
    missing = [key for key in active if key not in actual]
    info = {"active": active, "parked": parked, "weights": weights, "missing": missing}
    if missing:
        return {**info, "finished": False, "paradox": None}
    undo = {key: previous[key] if key in active else candidate[key] for key in weights}
    gap = _gap(candidate, undo, weights, active)
    return {
        **info, "finished": True, "paradox": forward > 0 and gap["delta"] > 0,
        "candidate_rate": _rate(candidate, weights), "candidate_se": _se(candidate, weights),
        "undo_rate": _rate(undo, weights), "undo_se": _se(undo, weights),
        "gap": gap, "net": forward - gap["delta"],
    }


def _metrics(label, names, cut, cells, zero, previous, weights, active, parked) -> dict:
    view = {key: zero[key] for key in parked} | cells
    wr = {key: _mean(pair) for key, pair in view.items()}
    worst = min(wr, key=lambda key: (wr[key], key))
    reason_keys = {reason for pair in view.values() for cell in pair.values() for reason in cell["reasons"]}
    row = {
        "key": label, "cut": cut, "count": names.count(INCOMING), "names": names,
        "copies_before": names.count(cut) + 1 if cut else None,
        "weighted": _rate(view, weights), "se": _se(view, weights), "mean": sum(wr.values()) / len(wr),
        "worst": worst, "worst_wr": wr[worst],
        "events": {key: _share(view, weights, key, "events") for key in sorted(set(CUT_EVENTS.values()) | set(PATH_EVENTS))},
        "reasons": {key: _share(view, weights, key, "reasons") for key in sorted(reason_keys)},
    }
    if cut is not None:
        row["from_start"] = _gap(zero, view, weights, active)
        row["from_previous"] = _gap(previous, view, weights, active)
        row["reverse"] = _reverse(view, previous, _weights(view), cells, row["from_previous"]["delta"])
    return row


def _order(row) -> tuple:
    return -row["weighted"], -row["worst_wr"], -row["copies_before"], row["cut"]


def _pick(rows) -> tuple[dict | None, str]:
    finished = [row for row in sorted(rows, key=_order) if row["reverse"]["finished"]]
    for row in finished:
        if not row["reverse"]["paradox"]:
            return row, "first non-paradox cut in the weighted order"
    if finished:
        return min(finished, key=lambda row: (-row["reverse"]["net"], *_order(row))), "largest 正向提升 minus 负向提升"
    return None, "no finished reverse check"


def _moves(gap, labels) -> str:
    moves = gap["moves"]

    def show(keys):
        return ", ".join(
            f"{labels[key]} {_pp(moves[key]['delta'])} (weighted {_pp(moves[key]['part'])})" for key in keys[:3]
        ) or "none"

    ordered = sorted(moves, key=lambda key: (-moves[key]["part"], key))
    return (
        f"largest gains: {show([key for key in ordered if moves[key]['part'] > 0])}; "
        f"largest losses: {show([key for key in reversed(ordered) if moves[key]['part'] < 0])}"
    )


def _gap_text(gap) -> str:
    return f"{_pp(gap['delta'])}, gap SE {_pct(gap['se'])}, {_ratio(gap['delta'], gap['se'])} combined SE"


def _score(row) -> str:
    return f"{_pct(row['weighted'])} ± {_pct(row['se'])}"


def _reverse_text(row, labels) -> str:
    reverse = row["reverse"]
    forward = row["from_previous"]
    lead = f"正向提升 {_gap_text(forward)}. "
    if not reverse["finished"]:
        return lead + (
            "Reverse unfinished: the weight prefix promotes "
            + ", ".join(labels[key] for key in reverse["missing"])
            + ", without a candidate cell. No 负向提升 or paradox classification."
        )
    coverage = math.fsum(reverse["weights"][key] for key in reverse["active"])
    return lead + (
        f"On this candidate's own loss weights: candidate {_pct(reverse['candidate_rate'])} ± "
        f"{_pct(reverse['candidate_se'])}, undo {_pct(reverse['undo_rate'])} ± {_pct(reverse['undo_se'])}. "
        f"负向提升 {_gap_text(reverse['gap'])}; 正向提升 minus 负向提升 {_pp(reverse['net'])}. "
        f"悖论提升: {'yes' if reverse['paradox'] else 'no'}. "
        f"The played prefix covers {_pct(coverage)}; held at candidate rates: {', '.join(reverse['parked']) or 'none'}. "
        f"Reverse {_moves(reverse['gap'], labels)}."
    )


def _reason(row, base, prev, labels) -> str:
    events, old_events = row["events"], prev["events"]
    cut_key = CUT_EVENTS.get(row["cut"])
    counters = ", ".join(f"{key}: {old_events[key]:.2f} → {events[key]:.2f}" for key in PATH_EVENTS)
    if cut_key and cut_key not in PATH_EVENTS:
        counters += f"; {cut_key}: {old_events[cut_key]:.2f} → {events[cut_key]:.2f}"
    no_counter = "" if cut_key else f" No separate printed-effect counter for {row['cut']}."
    if row["cut"] == "Neutralization Zone":
        no_counter = " Stadium entries are counted; the existing damage-block counter also sees forecasts, so it is not used as a count of actual blocks."
    keys = sorted(set(row["reasons"]) | set(prev["reasons"]))
    old, new = prev["reasons"], row["reasons"]
    reason_delta = {key: new.get(key, 0) - old.get(key, 0) for key in keys}
    changes = "; ".join(
        f"{key} {_pct(old.get(key, 0))} → {_pct(new.get(key, 0))} ({_pp(reason_delta[key])})"
        for key in keys
    )
    main_end = max(keys, key=lambda key: abs(reason_delta[key]))
    lead = max(row["from_previous"]["moves"], key=lambda key: abs(row["from_previous"]["moves"][key]["part"]))
    whip = events["colorful_whip"] - old_events["colorful_whip"]
    same = math.isclose(whip, 0, abs_tol=1e-12)
    whip_summary = "recorded Whip count was unchanged" if same else f"recorded Whip count {'rose' if whip > 0 else 'fell'}"
    if not same and math.isclose(row["from_previous"]["delta"], 0, abs_tol=1e-12):
        whip_summary += " while the weighted win rate was unchanged"
    return (
        f"**−{row['cut']}**. In: “{printed(INCOMING)}” Out: “{printed(row['cut'])}”\n\n"
        f"On frozen 0-copy loss weights, this list is {_score(row)}: "
        f"against start {_score(base)}, {_gap_text(row['from_start'])}; "
        f"against previous {_score(prev)}, {_gap_text(row['from_previous'])}. "
        f"From the start, {_moves(row['from_start'], labels)}. "
        f"From the previous count, {_moves(row['from_previous'], labels)}. "
        f"Unweighted mean {_pct(prev['mean'])} → {_pct(row['mean'])}.\n\n"
        f"Weighted events per game: {counters}. No direct Twin provision counter.{no_counter} "
        f"Weighted endings: {changes}.\n\n"
        f"Twin can pay both Colorless units of Whip on Kecleon. The {whip_summary}; "
        f"the largest absolute foe contribution came from {labels[lead]}, and the largest end-reason "
        f"shift was {main_end} ({_pp(reason_delta[main_end])}). The engine records Twin searches and "
        "Whip attempts, but does not identify which attached card paid an attack.\n"
    )


def _markdown(report) -> str:
    labels = {foe["key"]: foe["label"] for foe in report["foes"]}
    weights, active, parked = report["weights"], report["active"], report["parked"]
    base, best = report["path"][0], report["best"]
    zero = report["cells"]["0"]
    lines = [
        "# Kecleon Twin Energy",
        "",
        "One step removes one copy and appends one Twin Energy. First replace every Counter Energy, "
        "one measured swap at a time; then try every other name as the cut for the fourth Twin. "
        "The script records the sample, never edits the lock, and the mirror is the locked 60.",
        "",
        f"[Printed Rebel Clash 174]({SOURCE}): “{report['printed']}”",
        f"Counter Energy: “{printed(FORCED_CUT)}”",
        "The same engine and pilot apply to every count. Double Colorless precedes Twin for "
        "Colorful Whip; both may pay two retreat units on Kecleon and are discarded as one card.",
        "",
        f"- Seed `{SEED}`; {GAMES} games per seat, both seats, Standard 60. Each seat cell starts "
        "with its own `random.Random(SEED)`; the streams can diverge after choices use different numbers of draws.",
        f"- 0-copy field: {', '.join(labels)}",
        f"- Active ({_pct(report['active_weight'])} of 0-copy weight): {', '.join(active)}",
        f"- Parked: {', '.join(parked) or 'none'}. Both rates stay at 0-copy: no later games.",
        "- Archived, no row: " + ", ".join(f"{row['key']} ({row['label']})" for row in report["archived"]),
        "- Other exclusions: " + ", ".join(f"{row['key']} ({row['cards']} cards)" for row in report["excluded"]),
        f"- Elapsed this invocation: {report['elapsed_seconds']:.1f}s; complete: {report['complete']}.",
        "- Counters without seat keys (including Colorful Whip) count both players when both use that event. "
        "Tutor events for the Energy cards are from the subject's seat. Parked statistics also hold constant.",
        "",
        "## Baseline and weights",
        "",
        "Unrounded weights are normalized `max(1e-6, 1 - win rate at 0 copies)` and frozen after this pass. "
        f"Unweighted mean {_pct(base['mean'])}; worst {labels[base['worst']]} {_pct(base['worst_wr'])}.",
        "",
        "| Foe | Cards | A | B | Mean | Weight | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    if report["implementation_pr"]:
        lines.insert(8, f"- Reviewed implementation: [Twin Energy rules and pilot]({report['implementation_pr']}).")
    for key in [*active, *parked]:
        pair = zero[key]
        lines.append(
            f"| {key}: {labels[key]} | 60 | {_pct(pair['a']['wr'])} | {_pct(pair['b']['wr'])} "
            f"| {_pct(_mean(pair))} | {_pct(weights[key])} | {'parked' if key in parked else 'active'} |"
        )
    header = [
        "| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |",
        "| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |",
    ]

    def line(row):
        rev = row.get("reverse")
        backward = _pp(rev["gap"]["delta"]) if rev and rev["finished"] else "—"
        paradox = "—" if rev is None else {True: "yes", False: "no", None: "unfinished"}[rev["paradox"]]
        start = _pp(row["from_start"]["delta"]) if rev else "—"
        prev = _pp(row["from_previous"]["delta"]) if rev else "—"
        searches = row["events"]["twin_colress"] + row["events"]["twin_teammates"]
        return (
            f"| {row['count']} | {row['cut'] or '—'} | {_score(row)} | {_pct(row['mean'])} "
            f"| {row['worst']} {_pct(row['worst_wr'])} | {start} | {prev} | {backward} | {paradox} "
            f"| {row['events']['colorful_whip']:.2f} | {searches:.2f} |"
        )

    lines.extend(["", "## Path", "", *header, *map(line, report["path"]), "", "## Decision", ""])
    lines.append(
        f"{best['count']} Twin Energy, {best['names'].count(FORCED_CUT)} Counter Energy, {_score(best)} "
        f"versus locked {_score(base)}. {report['decision']} "
        "The greedy cut was selected on this seed, so its score can sit high. "
        "The three forced replacements are setup, not eligible greedy alternatives."
    )
    if best["cut"]:
        lines.extend(["", f"Against the start: {_gap_text(best['from_start'])}. {_reverse_text(best, labels)}"])
    lines.extend(["", "Counts:"])
    lines.extend(f"- {name} ×{count}" for name, count in sorted(Counter(best["names"]).items()))
    for rnd in report["rounds"]:
        before = next(row for row in report["path"] if row["count"] == rnd["count"] - 1)
        rows = rnd["rows"]
        lines.extend(["", f"## Count {rnd['count']}", "", rnd["decision"], "", *header, *map(line, rows)])
        chosen = next((row for row in rows if row["key"] == rnd["kept"]), None)
        if chosen:
            mean_winner = min(rows, key=lambda row: (-row["mean"], *_order(row)))
            if mean_winner is not chosen:
                chosen_view = zero | report["cells"][chosen["key"]]
                mean_view = zero | report["cells"][mean_winner["key"]]
                move = _gap(chosen_view, mean_view, {key: 1 / len(weights) for key in weights}, active)
                lines.extend(["", (
                    f"The unweighted mean would rank −{mean_winner['cut']} first "
                    f"({_pct(mean_winner['mean'])} vs {_pct(chosen['mean'])}); "
                    f"equal-weight {_moves(move, labels).replace('(weighted ', '(equal-weight ')}."
                )])
            if chosen["count"] > 1 and chosen["from_start"]["delta"] > before["from_start"]["delta"]:
                old_moves = before["from_start"]["moves"]
                new_moves = chosen["from_start"]["moves"]
                old_lead = max(old_moves, key=lambda key: old_moves[key]["part"])
                new_lead = max(new_moves, key=lambda key: new_moves[key]["part"])
                lines.extend(["", (
                    f"Count {chosen['count']} gained {_pp(chosen['from_start']['delta'])} over the start, "
                    f"versus {_pp(before['from_start']['delta'])} at count {before['count']}. "
                    f"The highest signed contribution relative to the start was "
                    f"{labels[old_lead]} {_pp(old_moves[old_lead]['part'])} before and "
                    f"{labels[new_lead]} {_pp(new_moves[new_lead]['part'])} now. "
                    f"The additional move had {_moves(chosen['from_previous'], labels)}."
                )])
        for row in rows:
            gap = row["from_previous"]
            if row is (chosen or rows[0]) or (abs(gap["delta"]) >= gap["se"] and gap["delta"]):
                lines.extend(["", _reason(row, base, before, labels), _reverse_text(row, labels)])
    lines.extend(["", "## Kept list by foe", "", "| Foe | A | B | Mean | Δ start |", "| --- | ---: | ---: | ---: | ---: |"])
    view = zero | report["cells"][best["key"]]
    for key in [*active, *parked]:
        pair = view[key]
        lines.append(
            f"| {labels[key]}{' (parked)' if key in parked else ''} | {_pct(pair['a']['wr'])} | "
            f"{_pct(pair['b']['wr'])} | {_pct(_mean(pair))} | {_pp(_mean(pair) - _mean(zero[key]))} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    started = time.monotonic()
    foes, archived, excluded = discover()
    start = list(SET_KECLEON_NAMES)
    incoming = fallback_named(INCOMING)
    cap = copy_limit_for(incoming, standard_60_rules())
    forced = start.count(FORCED_CUT)
    if not cap or not 0 < forced < cap or INCOMING in start:
        raise ValueError(f"Expected a zero-Twin start and 1–{cap - 1 if cap else 0} mandatory Counter swaps")
    identity = _identity(foes)
    cache = _load_cache(identity)
    cells: dict[str, dict] = {}

    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        print(f"Baseline: {SEED}, {GAMES} games/seat, {len(foes)} foes, {WORKERS} workers", flush=True)
        cells.update(_measure({"0": start}, foes, list(foes), cache, identity, pool))
        zero = cells["0"]
        weights = _weights(zero)
        active, parked = _prefix(weights)
        print(f"Active prefix ({_pct(sum(weights[key] for key in active))}): {', '.join(active)}", flush=True)
        base = _metrics("0", start, None, zero, zero, zero, weights, active, parked)
        report = {
            "seed": SEED, "games": GAMES, "identity": identity, "subject": SUBJECT, "strategy": SUBJECT,
            "implementation_pr": os.environ.get("KECLEON_TWIN_IMPLEMENTATION_PR"),
            "incoming": INCOMING, "printed": incoming.text, "source": SOURCE, "cap": cap,
            "forced_swaps": forced, "foe_keys": list(foes), "archived": archived, "excluded": excluded,
            "foes": [{"key": f.key, "label": f.label, "strategy": f.strategy, "cards": len(f.cards)} for f in foes.values()],
            "weights": weights, "zero_wr": {key: _mean(pair) for key, pair in zero.items()},
            "active": active, "active_weight": sum(weights[key] for key in active), "parked": parked,
            "parked_rates": {key: {seat: cell["wr"] for seat, cell in zero[key].items()} | {"wr": _mean(zero[key]), "weight": weights[key]} for key in parked},
            "path": [base], "rounds": [], "cells": cells, "best": base, "best_list": start,
            "decision": "Baseline complete; swaps pending.", "complete": False,
        }

        def publish():
            report["elapsed_seconds"] = time.monotonic() - started
            _dump(DEST, json.dumps(report, indent=2, ensure_ascii=False) + "\n")
            _dump(NOTE, _markdown(report))

        publish()
        previous = base
        for count in range(1, cap + 1):
            current = previous["names"]
            cuts = [FORCED_CUT] if count <= forced else sorted(set(current) - {INCOMING})
            options = {}
            for cut in cuts:
                names = current.copy()
                names.remove(cut)
                names.append(INCOMING)
                _validate(build_fallback_deck(names), f"count {count}, cut {cut}")
                options[f"{count}:{cut}"] = names
            print(f"Count {count}: {'forced replacement' if count <= forced else 'greedy candidates'}", flush=True)
            measured = _measure(options, foes, active, cache, identity, pool)
            cells.update(measured)
            previous_view = zero | cells[previous["key"]]
            rows = sorted(
                (_metrics(label, names, label.split(":", 1)[1], measured[label], zero,
                          previous_view, weights, active, parked) for label, names in options.items()),
                key=_order,
            )
            if count <= forced:
                kept, decision = rows[0], "Mandatory one-for-one Counter Energy replacement."
            else:
                kept, rule = _pick(rows)
                decision = (
                    f"Kept −{kept['cut']}: {rule}." if kept else
                    "All fourth-copy reverse checks were unfinished. Keep the three mandatory replacements."
                )
            report["rounds"].append({"count": count, "rows": rows, "kept": kept["key"] if kept else None, "decision": decision})
            if kept:
                report["path"].append(kept)
                report["best"], report["best_list"] = kept, kept["names"]
                previous = kept
            report["decision"] = decision
            publish()
            print(f"  {decision} Current weighted: {_score(previous)}", flush=True)
            if count > forced and (kept is None or rule.startswith("first")):
                break
        report["complete"] = True
        publish()


if __name__ == "__main__":
    main()
