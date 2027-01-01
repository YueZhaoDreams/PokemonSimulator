#!/usr/bin/env python3
"""One Hilda in, one card out on the locked Kecleon 60; never writes the lock."""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from app.engine.game import play_game
from app.engine.legality import copy_limit_for
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import SET_KECLEON_NAMES, build_fallback_deck, fallback_named
from data.lab.kecleon_colress import _dump, _mean, _pct, _pp, _rate, _se, _share, _weights, printed
from data.lab.kecleon_twin_energy import (
    CUT_EVENTS as TWIN_CUT_EVENTS,
    SEATED_EVENTS, _gap, _gap_text, _identity, _moves, _order, _pick, _prefix,
    _reverse, _reverse_text, _score, _validate, discover,
)
from data.lab.set_doll_losses import _kind

SEED = 20261231
GAMES = 400
INCOMING = "Hilda"
SUBJECT = "kecleon"
WORKERS = int(os.environ.get("KECLEON_HILDA_WORKERS", str(os.cpu_count() or 2)))
PARTIAL = HERE / "kecleon-hilda-partial.jsonl"
DEST = HERE / "kecleon-hilda.json"
NOTE = HERE / "kecleon-hilda.md"
WHIP = "colorful_whip"
PAIRED_WHIP = "colorful_whip_with_hilda"
PAIRED_DAMAGE = "colorful_whip_with_hilda_damage"
PATH_EVENTS = ("hilda", "evo_from_hilda", "energy_from_hilda", WHIP, PAIRED_WHIP, PAIRED_DAMAGE)
CUT_EVENTS = TWIN_CUT_EVENTS | {"Luxury Ball": "luxury_ball"}
for name in set(SET_KECLEON_NAMES) - CUT_EVENTS.keys():
    card = fallback_named(name)
    if len(card.attacks) == 1:
        CUT_EVENTS[name] = f"attack:{name}:{card.attacks[0].name}"
EVENTS = sorted(set(PATH_EVENTS) | set(CUT_EVENTS.values()))


def _play_cell(names, foe, seat):
    subject = build_fallback_deck(list(names))
    rules = standard_60_rules()
    mine, other = StrategySpec.from_dict(SUBJECT), StrategySpec.from_dict(foe.strategy)
    args = (subject, foe.cards, rules, mine, other) if seat == "a" else (foe.cards, subject, rules, other, mine)
    rng = random.Random(SEED)
    seated = SEATED_EVENTS | set(PATH_EVENTS) | {"luxury_ball"}
    direct = {key: f"{key}_{seat}" if key in seated else key for key in EVENTS}
    direct["bounce_penny"] = f"bounce_{seat}:Penny"
    events, reasons = Counter(), Counter()
    wins = 0
    for _ in range(GAMES):
        result = play_game(*args, rng)
        wins += result.winner == seat
        outcome, kind = _kind(result, seat)
        reasons[f"{outcome}:{kind}"] += 1
        ev = result.events
        for key, event in direct.items():
            events[key] += ev.get(event, 0)
        # This older bench-to-play tutor has no seat-specific event.
        events["nest_ball"] += sum(
            value for key, value in ev.items() if key.startswith("tutor:") and key.endswith(":nest ball")
        )
    return {"wins": wins, "wr": wins / GAMES, "games": GAMES, "events": dict(events), "reasons": dict(reasons)}


def _cache(identity):
    cache = {}
    if PARTIAL.exists():
        with PARTIAL.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue  # An interrupted append may leave one partial line.
                if row["identity"] == identity:
                    cache[row["key"]] = row["cell"]
    return cache


def _measure(lists, foes, keys, cache, identity, pool):
    out = {label: {key: {} for key in keys} for label in lists}
    pending = {}
    for label, names in lists.items():
        frozen = json.dumps(names, ensure_ascii=False)
        for key in keys:
            for seat in ("a", "b"):
                cache_key = f"{SEED}|{GAMES}|{seat}|{key}|{frozen}"
                if cache_key in cache:
                    out[label][key][seat] = cache[cache_key]
                else:
                    job = pool.submit(_play_cell, tuple(names), foes[key], seat)
                    pending[job] = label, key, seat, cache_key
    total = len(pending)
    print(f"{len(lists)} list(s), {len(keys)} foes, {total} new seat cells at {GAMES} games", flush=True)
    started = time.monotonic()
    if not total:
        return out
    with PARTIAL.open("a", encoding="utf-8", buffering=1) as handle:
        handle.write("\n")  # Separate the new append from a possibly interrupted one.
        for done, job in enumerate(as_completed(pending), 1):
            label, key, seat, cache_key = pending[job]
            cell = job.result()
            handle.write(json.dumps({"identity": identity, "key": cache_key, "cell": cell}, ensure_ascii=False) + "\n")
            cache[cache_key] = cell
            out[label][key][seat] = cell
            if done in {1, total} or done % 16 == 0:
                eta = (time.monotonic() - started) * (total - done) / done / 60
                print(f"  {done}/{total}: {label} vs {key}/{seat}, {cell['wins']}/{GAMES}, ~{eta:.1f} min left", flush=True)
    return out


def _row(label, names, cut, cells, zero, previous, weights, active):
    view = zero | cells
    wr = {key: _mean(pair) for key, pair in view.items()}
    worst = min(wr, key=lambda key: (wr[key], key))
    reasons = {reason for pair in view.values() for cell in pair.values() for reason in cell["reasons"]}
    row = {
        "key": label, "cut": cut, "count": names.count(INCOMING), "names": names,
        "copies_before": names.count(cut) + 1 if cut else None,
        "weighted": _rate(view, weights), "se": _se(view, weights),
        "mean": math.fsum(wr.values()) / len(wr), "worst": worst, "worst_wr": wr[worst],
        "events": {key: _share(view, weights, key, "events") for key in EVENTS},
        "reasons": {key: _share(view, weights, key, "reasons") for key in sorted(reasons)},
    }
    if cut is not None:
        row["from_start"] = _gap(zero, view, weights, active)
        row["from_previous"] = _gap(previous, view, weights, active)
        row["reverse"] = _reverse(view, previous, _weights(view), cells, row["from_previous"]["delta"])
    return row


HEADER = [
    "| Count | Cut | Before | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Hilda | Evo | Energy | Whip | Paired Whip |",
    "| ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
]


def _line(row):
    rev = row.get("reverse")
    back = _pp(rev["gap"]["delta"]) if rev and rev["finished"] else "—"
    paradox = {True: "yes", False: "no", None: "unfinished"}[rev["paradox"]] if rev else "—"
    start = _pp(row["from_start"]["delta"]) if rev else "—"
    previous = _pp(row["from_previous"]["delta"]) if rev else "—"
    counters = " | ".join(f"{row['events'][key]:.3f}" for key in PATH_EVENTS if key != PAIRED_DAMAGE)
    return (
        f"| {row['count']} | {row['cut'] or '—'} | {row['copies_before'] or '—'} | {_score(row)} | "
        f"{_pct(row['mean'])} | {row['worst']} {_pct(row['worst_wr'])} | {start} | {previous} | "
        f"{back} | {paradox} | {counters} |"
    )


def _mean_comparison(chosen, alternative, report, labels):
    zero = report["cells"]["0"]
    chosen_view = zero | report["cells"][chosen["key"]]
    alternative_view = zero | report["cells"][alternative["key"]]
    equal = dict.fromkeys(zero, 1 / len(zero))
    moves = _gap(chosen_view, alternative_view, equal, report["active"])
    alt_name = f"count {alternative['count']}, −{alternative['cut']}" if alternative["cut"] else "the locked list"
    return (
        f"Mean would rank {alt_name} at {_pct(alternative['mean'])} "
        f"above count {chosen['count']}, −{chosen['cut']} at {_pct(chosen['mean'])}; "
        f"equal-weight {_moves(moves, labels).replace('(weighted ', '(equal-weight ')}."
    )


def _reason(row, base, prev, labels, mean_note=""):
    events, old_events = row["events"], prev["events"]
    cut_key = CUT_EVENTS.get(row["cut"])
    event_keys = (*PATH_EVENTS, cut_key) if cut_key and cut_key not in PATH_EVENTS else PATH_EVENTS
    counters = ", ".join(f"{key} {old_events[key]:.3f} → {events[key]:.3f}" for key in event_keys)
    no_counter = "" if cut_key else f" No separate printed-effect counter for {row['cut']}."
    if row["cut"] == "Neutralization Zone":
        no_counter = " Stadium entries are counted, not damage prevention (the latter event also counts forecasts)."
    old, new = prev["reasons"], row["reasons"]
    delta = {key: new.get(key, 0) - old.get(key, 0) for key in sorted(old.keys() | new.keys())}
    endings = "; ".join(
        f"{key} {_pct(old.get(key, 0))} → {_pct(new.get(key, 0))} ({_pp(change)})" for key, change in delta.items()
    )
    biggest = max(delta, key=lambda key: abs(delta[key]))
    move = row["from_previous"]
    lead = max(move["moves"], key=lambda key: abs(move["moves"][key]["part"]))
    paired = events[PAIRED_WHIP]
    if paired:
        usage = f"both fetched cards were used by {paired:.3f} same-turn Whips per game ({events[PAIRED_DAMAGE] / paired:.1f} base damage per such Whip)"
    elif events["hilda"]:
        usage = "Hilda found cards but no Whip used both fetched cards that turn"
    else:
        usage = "the sample shows no successful Hilda search"
    if math.isclose(move["delta"], 0, abs_tol=1e-12):
        result = "the weighted win rate did not move"
    else:
        result = (
            f"{labels[lead]} moved the weighted result most ({_pp(move['moves'][lead]['part'])}); "
            f"the largest ending shift was {biggest} ({_pp(delta[biggest])})"
        )
    return (
        f"**−{row['cut']}**. In: “{printed(INCOMING)}” Out: “{printed(row['cut'])}”\n\n"
        f"On frozen 0-copy loss weights this list is {_score(row)}: against start {_score(base)}, "
        f"{_gap_text(row['from_start'])}; against previous {_score(prev)}, {_gap_text(move)}. "
        f"From start, {_moves(row['from_start'], labels)}. From previous, {_moves(move, labels)}. "
        f"Unweighted mean {_pct(base['mean'])} at the start; {_pct(prev['mean'])} → {_pct(row['mean'])} this count."
        f"{' ' + mean_note if mean_note else ''}\n\n"
        f"Weighted events per game: {counters}.{no_counter} Weighted endings: {endings}.\n\n"
        f"Hilda can find Energy and an Evolution in one play: {usage}; {result}."
    )


def _markdown(report):
    labels = {foe["key"]: foe["label"] for foe in report["foes"]}
    weights, active, parked = report["weights"], report["active"], report["parked"]
    zero, base, best = report["cells"]["0"], report["path"][0], report["best"]
    lines = [
        "# Kecleon Hilda greedy", "",
        "Each step tries every other name as the one copy to replace with Hilda. The starting 60 and "
        "its mirror come from the live Kecleon lock. The runner records the sample and never edits a lock.", "",
        f"White Flare 84 (`{report['print_id']}`): “{report['printed']}”",
        "Colorful Whip needs two Colorless and does 30 damage per distinct Pokémon type revealed from hand. "
        "Hilda can find Double Colorless or Twin Energy and keep a dual-type Evolution in hand for 60 base "
        "damage when a Kecleon can attack and attach this turn. Basic Volcanion-EX is not a Hilda target.",
        "",
        f"- Reviewed engine and pilot: [implementation PR]({report['implementation_pr']}); revision `{report['implementation_sha']}`."
        if report["implementation_pr"] else "- Local replay; no implementation PR supplied to the runner.",
        f"- Seed `{SEED}`, {GAMES} games per seat, both seats, Standard 60. Each seat starts a fresh "
        "`random.Random(SEED)`; the streams can diverge once choices consume different numbers of draws.",
        f"- 0-copy field: {', '.join(labels)}",
        f"- Active ({_pct(report['active_weight'])} of 0-copy weight): {', '.join(active)}",
        f"- Parked: {', '.join(parked) or 'none'}; both 0-copy seat rates below are held constant and never replayed.",
        "- Archived, no row: " + (", ".join(f"{r['key']} ({r['label']})" for r in report["archived"]) or "none"),
        "- Other exclusions: " + (", ".join(f"{r['key']} ({r['cards']} cards)" for r in report["excluded"]) or "none"),
        f"- Elapsed this invocation: {report['elapsed_seconds']:.1f}s; complete: {report['complete']}.",
        "",
        "Hilda searches and Whips are subject-seat events. “Paired Whip” means an attack got to damage "
        "calculation with the Evolution Hilda found still in hand and the Energy Hilda found attached to "
        "the attacker that turn. Whips where the Energy paid retreat are in the overall Whip count only. "
        "Paired Whip damage is base damage, before prevention. Other events with "
        "no seat key include both sides if both fired them. Parked event and ending contributions stay fixed.",
        "",
        "## Baseline and weights", "",
        "Frozen weights are normalized `max(1e-6, 1 − 0-copy win rate)`. "
        f"Baseline mean {_pct(base['mean'])}; worst {labels[base['worst']]} {_pct(base['worst_wr'])}.",
        "",
        "| Foe | Cards | A | B | Mean | Weight | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    sizes = {foe["key"]: foe["cards"] for foe in report["foes"]}
    for key in [*active, *parked]:
        a, b = zero[key]["a"]["wr"], zero[key]["b"]["wr"]
        lines.append(
            f"| {key}: {labels[key]} | {sizes[key]} | {_pct(a)} | {_pct(b)} | {_pct(_mean(zero[key]))} | "
            f"{_pct(weights[key])} | {'parked' if key in parked else 'active'} |"
        )
    lines.extend(["", "## Path", "", *HEADER, *map(_line, report["path"]), "", "## Decision", "", report["decision"]])
    lines.extend(["", f"Kept {best['count']} Hilda: {_score(best)} versus the locked list at {_score(base)}. "
                  "The cut was selected on this search seed, so its score can sit high."])
    if best["cut"]:
        previous = report["path"][best["count"] - 1]
        mean_best = max(report["path"], key=lambda row: row["mean"])
        mean_note = _mean_comparison(best, mean_best, report, labels) if mean_best["mean"] > best["mean"] else ""
        lines.extend(["", _reason(best, base, previous, labels, mean_note), "", _reverse_text(best, labels)])
    lines.extend(["", "Reverse loss weights use candidate rates on played foes and hold original parked rates "
                  "as proxies. A check is unfinished if that prefix promotes a foe lacking either actual cell. "
                  "Finished comparisons omit the rest of the field from the reverse gap and gap SE.", "",
                  "Counts on the kept list:"])
    lines.extend(f"- {name} ×{count}" for name, count in sorted(Counter(best["names"]).items()))
    lines.extend(["", "Count status: " + "; ".join(f"{n}: {status}" for n, status in report["counts"].items()) + "."])
    for rnd in report["rounds"]:
        before = report["path"][rnd["count"] - 1]
        rows = rnd["rows"]
        lines.extend(["", f"## Count {rnd['count']}", "", rnd["decision"], "", *HEADER, *map(_line, rows)])
        chosen = next((row for row in rows if row["key"] == rnd["kept"]), None)
        mean_winner = min(rows, key=lambda row: (-row["mean"], *_order(row)))
        if chosen and before["cut"] and chosen["from_start"]["delta"] > before["from_start"]["delta"]:
            old_gain, new_gain = before["from_start"], chosen["from_start"]
            old_foe = max(old_gain["moves"], key=lambda foe: old_gain["moves"][foe]["part"])
            new_foe = max(new_gain["moves"], key=lambda foe: new_gain["moves"][foe]["part"])
            lines.extend(["", (
                f"The gain over the start moved from {_pp(old_gain['delta'])} to {_pp(new_gain['delta'])}. "
                f"The leading contribution was {labels[old_foe]} {_pp(old_gain['moves'][old_foe]['part'])}; "
                f"it is now {labels[new_foe]} {_pp(new_gain['moves'][new_foe]['part'])}."
            )])
        for row in rows:
            significant = any(
                gap["delta"] and abs(gap["delta"]) >= gap["se"]
                for gap in (row["from_previous"], row["from_start"])
            )
            if row is (chosen or rows[0]) or significant:
                mean_note = (
                    _mean_comparison(row, mean_winner, report, labels)
                    if row is chosen and mean_winner["mean"] > row["mean"] else ""
                )
                lines.extend(["", _reason(row, base, before, labels, mean_note), "", _reverse_text(row, labels)])
    lines.extend(["", "## Kept list by foe", "", "| Foe | A | B | Mean | Δ start |", "| --- | ---: | ---: | ---: | ---: |"])
    view = zero | report["cells"][best["key"]]
    for key in [*active, *parked]:
        pair = view[key]
        lines.append(
            f"| {labels[key]}{' (parked)' if key in parked else ''} | {_pct(pair['a']['wr'])} | "
            f"{_pct(pair['b']['wr'])} | {_pct(_mean(pair))} | {_pp(_mean(pair) - _mean(zero[key]))} |"
        )
    return "\n".join(lines) + "\n"


def main():
    started = time.monotonic()
    foes, archived, excluded = discover()
    start = list(SET_KECLEON_NAMES)
    _validate(build_fallback_deck(start), "locked zero-copy Kecleon")
    if start != [card.name for card in foes[SUBJECT].cards] or INCOMING in start:
        raise ValueError("This search requires the live, locked Kecleon 60 with zero Hilda.")
    incoming = fallback_named(INCOMING)
    cap = copy_limit_for(incoming, standard_60_rules())
    if not cap:
        raise ValueError("Hilda must have a finite legal copy limit.")
    identity = sha256(
        _identity(foes).encode() + Path(__file__).read_bytes()
        + (HERE / "kecleon_colress.py").read_bytes() + (HERE / "set_doll_losses.py").read_bytes()
    ).hexdigest()
    cache = _cache(identity)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        print(f"Baseline: {SEED}, {GAMES} games/seat, {len(foes)} foes, {WORKERS} workers", flush=True)
        cells = _measure({"0": start}, foes, list(foes), cache, identity, pool)
        zero = cells["0"]
        weights = _weights(zero)
        active, parked = _prefix(weights)
        active_weight = math.fsum(weights[key] for key in active)
        print(f"Active prefix ({_pct(active_weight)}): {', '.join(active)}", flush=True)
        base = _row("0", start, None, zero, zero, zero, weights, active)
        report = {
            "seed": SEED, "games": GAMES, "identity": identity, "subject": SUBJECT, "strategy": SUBJECT,
            "implementation_pr": os.environ.get("KECLEON_HILDA_IMPLEMENTATION_PR"),
            "implementation_sha": os.environ.get("KECLEON_HILDA_IMPLEMENTATION_SHA"),
            "incoming": INCOMING, "printed": incoming.text, "print_id": incoming.catalog_id, "cap": cap,
            "foe_keys": list(foes), "archived": archived, "excluded": excluded,
            "foes": [{"key": f.key, "label": f.label, "strategy": f.strategy, "cards": len(f.cards)} for f in foes.values()],
            "weights": weights, "zero_wr": {key: _mean(pair) for key, pair in zero.items()},
            "active": active, "active_weight": active_weight, "parked": parked,
            "parked_rates": {key: {seat: cell["wr"] for seat, cell in zero[key].items()}
                             | {"wr": _mean(zero[key]), "weight": weights[key]} for key in parked},
            "path": [base], "rounds": [], "cells": cells, "best": base, "best_list": start,
            "counts": {n: "pending" if n else "baseline" for n in range(cap + 1)},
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
            options = {}
            for cut in sorted(set(current) - {INCOMING}):
                names = current.copy()
                names.remove(cut)
                names.append(INCOMING)
                _validate(build_fallback_deck(names), f"count {count}, cut {cut}")
                options[f"{count}:{cut}"] = names
            print(f"Count {count}: {len(options)} one-copy cuts", flush=True)
            measured = _measure(options, foes, active, cache, identity, pool)
            cells.update(measured)
            before = zero | cells[previous["key"]]
            rows = sorted(
                (_row(label, names, label.split(":", 1)[1], measured[label], zero, before, weights, active)
                 for label, names in options.items()),
                key=_order,
            )
            kept, rule = _pick(rows)
            decision = (
                f"Count {count} kept −{kept['cut']}: {rule}."
                if kept else f"Count {count}: all reverse checks were unfinished; stop the path."
            )
            report["rounds"].append({"count": count, "rows": rows, "kept": kept["key"] if kept else None, "decision": decision})
            report["counts"][count] = "measured and kept on path" if kept else "measured; no finished check"
            if kept:
                report["path"].append(kept)
                previous = kept
            if kept and not kept["reverse"]["paradox"]:
                best = kept
                stop = True
            else:
                best = min(
                    report["path"][1:],
                    key=lambda row: (-row["reverse"]["net"], *_order(row)),
                    default=base,
                )
                stop = not kept
                if (stop or count == cap) and best["cut"]:
                    decision += f" Kept count {best['count']} (−{best['cut']}) by the largest 正向提升 minus 负向提升 on the path."
                elif stop:
                    decision += " Keep the starting list; no added count had a finished check."
            report.update(best=best, best_list=best["names"], decision=decision)
            publish()
            print(f"  {decision} Weighted: {_score(best)}", flush=True)
            if stop:
                break
        for count, status in report["counts"].items():
            if status == "pending":
                report["counts"][count] = "not played: path stopped"
        report["complete"] = True
        publish()


if __name__ == "__main__":
    main()
