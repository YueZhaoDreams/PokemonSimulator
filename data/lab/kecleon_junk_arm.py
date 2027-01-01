#!/usr/bin/env python3
"""Try one Junk Arm for each distinct cut from the current Kecleon 60."""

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
sys.path.insert(0, str(HERE.parents[1]))

from app.engine.game import play_game
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named
from data.lab.kecleon_colress import _dump, _mean, _pct, _pp, _rate, _se, _share, _weights, _worst
from data.lab.kecleon_twin_energy import _gap, _gap_text, _identity, _moves, _order, _pick, _prefix, _reverse, _validate, discover
from data.lab.set_doll_losses import _kind

INCOMING, SUBJECT, BASE = "Junk Arm", "kecleon", "0"
SEED, GAMES = 20261231, 200  # Two seats, 400 games per matchup.
DEST = HERE / "kecleon-junk-arm.json"
NOTE = DEST.with_suffix(".md")
PARTIAL = HERE / "kecleon-junk-arm-partial.jsonl"


def _seat_cell(names, foe, seat):
    subject = build_fallback_deck(names)
    ours, theirs = StrategySpec.from_dict(SUBJECT), StrategySpec.from_dict(foe.strategy)
    rng, rules = random.Random(SEED), standard_60_rules()
    args = (subject, foe.cards, rules, ours, theirs) if seat == "a" else (foe.cards, subject, rules, theirs, ours)
    direct = {
        "Colorful Whip": f"colorful_whip_{seat}",
        "Whip after Hilda": f"colorful_whip_with_hilda_{seat}",
        "Survival Brace saves": f"kecleon_brace_save_{seat}",
        "Blocker saves": f"kecleon_brace_blocker_save_{seat}",
        "KO after Brace": f"kecleon_brace_whip_ko_{seat}",
        "Luxury Ball": f"luxury_ball_{seat}",
        "Night Stretcher": f"night_stretcher_{seat}",
        "Scoop Up Net": f"scoop_net_{seat}",
        "Parallel City": f"stadium_{seat}:Parallel City",
        "Dual Ball": f"dual_ball_basic_{seat}",
        "Arven finds Junk Arm": f"tutor_{seat}:Junk Arm:arven",
        "Teammates finds Junk Arm": f"tutor_{seat}:Junk Arm:teammates",
    }
    prefix = f"kecleon_junk_arm_{seat}:"
    events, reasons = Counter(), Counter()
    wins = 0
    for _ in range(GAMES):
        result = play_game(*args, rng)
        wins += result.winner == seat
        reasons[":".join(_kind(result, seat))] += 1
        for label, key in direct.items():
            events[label] += result.events.get(key, 0)
        for event, n in result.events.items():
            if event.startswith(prefix):
                events[INCOMING] += n
                events[f"Recovered {event[len(prefix):]}"] += n
    return {"wins": wins, "games": GAMES, "wr": wins / GAMES, "events": dict(events), "reasons": dict(reasons)}


def _load_cache(identity):
    cache = {}
    if PARTIAL.exists():
        for line in PARTIAL.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row["identity"] == identity:
                cache[tuple(row["key"])] = row["cell"]
    return cache


def _measure(pool, lists, matchups, foes, cache, identity):
    keys = [(cut, foe, seat) for cut, field in matchups.items() for foe in field for seat in ("a", "b")]
    jobs = {
        pool.submit(_seat_cell, lists[cut], foes[foe], seat): (cut, foe, seat)
        for cut, foe, seat in keys if (cut, foe, seat) not in cache
    }
    total = len(jobs)
    print(f"{len(matchups)} lists, {total} new seat cells at {GAMES} games", flush=True)
    if jobs:
        started = time.monotonic()
        with PARTIAL.open("a", encoding="utf-8", buffering=1) as handle:
            handle.write("\n")
            for done, job in enumerate(as_completed(jobs), 1):
                key = jobs[job]
                cell = job.result()
                cache[key] = cell
                handle.write(json.dumps({"identity": identity, "key": key, "cell": cell}) + "\n")
                if done in {1, total} or done % 16 == 0:
                    eta = (time.monotonic() - started) * (total - done) / done / 60
                    print(f"{done}/{total} {'/'.join(key)} {cell['wins']}/{GAMES}, ~{eta:.1f} min left", flush=True)
    out = {cut: {foe: {} for foe in field} for cut, field in matchups.items()}
    for cut, foe, seat in keys:
        out[cut][foe][seat] = cache[cut, foe, seat]
    return out


def _row(cut, names, zero, view, weights, active):
    worst_rate, worst = _worst(view, weights)
    forward = _gap(zero, view, weights, active)
    return {
        "key": cut, "cut": cut, "count": int(cut != BASE), "names": names,
        "copies_before": names.count(cut) + 1 if cut != BASE else 0,
        "weighted": _rate(view, weights), "se": _se(view, weights),
        "mean": math.fsum(_mean(pair) for pair in view.values()) / len(view),
        "worst": worst, "worst_wr": worst_rate, "forward": forward,
        **{
            field: {key: _share(view, weights, key, field) for key in sorted({
                key for pair in view.values() for cell in pair.values() for key in cell[field]
            })}
            for field in ("events", "reasons")
        },
    }


def _finish_reverse(pool, rows, zero, cells, reverse_cells, lists, foes, cache, identity):
    while True:
        missing = {}
        for row in rows:
            cut = row["cut"]
            actual = cells[cut] | reverse_cells[cut]
            view = zero | actual
            reverse = _reverse(view, zero, _weights(view), actual, row["forward"]["delta"])
            row["reverse"] = reverse
            if reverse["missing"]:
                missing[cut] = reverse["missing"]
        if not missing:
            return
        print(f"Finishing reverse prefixes for {len(missing)} cuts", flush=True)
        played = _measure(pool, lists, missing, foes, cache, identity)
        for cut, cells_by_foe in played.items():
            reverse_cells[cut].update(cells_by_foe)


def _detail(row, baseline, labels):
    reverse = row["reverse"]
    net = _pp(reverse["net"])
    out = fallback_named(row["cut"])
    text = out.text or " ".join(
        clause for clause in (
            *(ability.text for ability in out.abilities),
            *(f"{attack.name} {attack.damage}. {attack.text}" for attack in out.attacks),
        ) if clause
    ) or f"Provides one {out.energy_type} Energy."
    events_before, events = baseline["events"], row["events"]
    recovered = sorted(
        ((value, key.removeprefix("Recovered ")) for key, value in events.items() if key.startswith("Recovered ")),
        reverse=True,
    )
    recovery = ", ".join(f"{name} {value:.3f}" for value, name in recovered) or "0 recoveries"
    key_changes = sorted(
        set(row["reasons"]) | set(baseline["reasons"]),
        key=lambda k: abs(row["reasons"].get(k, 0) - baseline["reasons"].get(k, 0)), reverse=True,
    )[:3]
    endings = ", ".join(
        f"{key} {_pct(baseline['reasons'].get(key, 0))} → {_pct(row['reasons'].get(key, 0))}"
        for key in key_changes
    )
    observed = (
        "Colorful Whip", "KO after Brace", "Luxury Ball", "Scoop Up Net", "Night Stretcher", "Whip after Hilda",
    )
    counters = ", ".join(f"{key} {events_before.get(key, 0):.3f} → {events.get(key, 0):.3f}" for key in observed)
    return [
        f"### Cut {row['cut']}", "", f"Printed text of the cut card. “{text}”", "",
        f"Forward {_pct(baseline['weighted'])} → {_pct(row['weighted'])}. {_gap_text(row['forward'])}. "
        f"Unweighted {_pct(baseline['mean'])} → {_pct(row['mean'])}. {_moves(row['forward'], labels)}.", "",
        f"On the reverse weights, the candidate records {_pct(reverse['candidate_rate'])} and restoring the cut "
        f"records {_pct(reverse['undo_rate'])}. {_gap_text(reverse['gap'])}. Net {net}. "
        f"{_moves(reverse['gap'], labels)}.", "",
        f"Junk Arm recoveries per weighted game. {recovery}. Follow-up and setup counters per weighted game. "
        f"{counters}. Largest changes in endings. {endings}.", "",
    ]


def _markdown(report):
    zero, weights, labels = report["zero"], report["weights"], report["foes"]
    active, parked = report["active"], report["parked"]
    baseline, winner = report["baseline"], report["winner"]
    lines = [
        "# One Junk Arm on Kecleon", "",
        "Start with four Parallel City, four Prism Energy, two Psychic Energy and one Survival Brace. "
        "Every candidate swaps one card for one Junk Arm. The Kecleon opponent uses the starting 60.", "",
        f"“{fallback_named(INCOMING).text}” In the simulator's mixed-era rules, Trainer includes Pokémon Tools "
        "and Supporters. The pilot pays with spare cards and values lines that remain playable after payment.", "",
        f"Seed {SEED}. {GAMES} games in each seat. The starting list plays the full field, then each cut plays "
        "the 90% prefix of the frozen loss weights. Parked rows keep their starting rates in the forward comparison. "
        "Reverse comparisons replay any additional foe that reaches their own prefix.", "",
        f"Active weight {_pct(math.fsum(weights[key] for key in active))}. Parked {', '.join(parked)}. "
        f"Archived {', '.join(row['key'] for row in report['archived'])}. "
        f"Other exclusions {', '.join(row['key'] for row in report['excluded'])}. "
        f"Elapsed {report['elapsed_seconds']:.1f}s.", "",
        "| Foe | Start A | Start B | Start mean | Weight | Selected A | Selected B | Δ |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    view = zero | report["cells"][winner["key"]] if winner else None
    for key in active + parked:
        a = zero[key]
        selected = "— | — | —"
        if view is not None:
            b = view[key]
            selected = f"{_pct(b['a']['wr'])} | {_pct(b['b']['wr'])} | {_pp(_mean(b) - _mean(a))}"
        lines.append(
            f"| {labels[key]}{' (parked)' if key in parked else ''} | {_pct(a['a']['wr'])} | {_pct(a['b']['wr'])} | "
            f"{_pct(_mean(a))} | {_pct(weights[key])} | {selected} |"
        )
    lines.extend(["", f"Baseline {_pct(baseline['weighted'])} ± {_pct(baseline['se'])}. "
                  f"Unweighted {_pct(baseline['mean'])}. Worst {labels[baseline['worst']]} {_pct(baseline['worst_wr'])}.", ""])
    if not report["complete"]:
        return "\n".join(lines + [report["status"], ""])
    if winner:
        lines.extend([
            f"{winner['cut']} is the greedy cut at {_pct(winner['weighted'])} ± {_pct(winner['se'])}, "
            f"{_gap_text(winner['forward'])}. Selection used the {report['rule']}. "
            "Selecting a cut on the measurement seed can make the leading result look higher.", "",
        ])
        key = max(active, key=lambda foe: abs(winner["forward"]["moves"][foe]["part"]))
        pair = view[key]
        recovered = {
            name.removeprefix("Recovered "): _share({key: pair}, {key: 1.0}, name, "events")
            for name in {name for cell in pair.values() for name in cell["events"] if name.startswith("Recovered ")}
        }
        total = sum(recovered.values())
        top = max(recovered, key=lambda name: (recovered[name], name)) if recovered else None
        payoff = f" It most often recovered {top} in that matchup." if top else ""
        lines.extend([
            f"{labels[key]} contributed the largest change by weight "
            f"({_pp(winner['forward']['moves'][key]['part'])}). "
            f"Junk Arm made {total:.3f} recoveries per game there.{payoff}", "",
        ])
    lines.extend([
        "| Cut | Weighted | SE | Unweighted | Worst | Forward | Gap SE | Reverse | Net | 悖论提升 | Uses/game |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |",
    ])
    for row in report["rows"]:
        reverse = row["reverse"]
        lines.append(
            f"| {row['cut']} | {_pct(row['weighted'])} | {_pct(row['se'])} | {_pct(row['mean'])} | "
            f"{row['worst']} {_pct(row['worst_wr'])} | {_pp(row['forward']['delta'])} | {_pct(row['forward']['se'])} | "
            f"{_pp(reverse['gap']['delta'])} | {_pp(reverse['net'])} | {'yes' if reverse['paradox'] else 'no'} | "
            f"{row['events'].get(INCOMING, 0):.3f} |"
        )
    lines.extend(["", "## Changes by matchup and event", ""])
    for row in report["rows"]:
        gap = row["forward"]
        if row == winner or abs(gap["delta"]) >= gap["se"]:
            lines.extend(_detail(row, baseline, labels))
    return "\n".join(lines).rstrip() + "\n"


def main():
    started = time.monotonic()
    foes, archived, excluded = discover()
    names = [card.name for card in foes[SUBJECT].cards]
    if names.count(INCOMING):
        raise ValueError("The starting Kecleon deck needs zero Junk Arm.")
    lists = {BASE: names}
    for cut in sorted(set(names)):
        candidate = names.copy()
        candidate.remove(cut)
        candidate.append(INCOMING)
        _validate(build_fallback_deck(candidate), cut)
        lists[cut] = candidate
    identity = sha256(_identity(foes).encode() + Path(__file__).read_bytes()).hexdigest()
    cache = _load_cache(identity)
    workers = int(os.environ.get("KECLEON_JUNK_WORKERS", min(16, os.cpu_count() or 2)))

    def publish(report):
        report["elapsed_seconds"] = time.monotonic() - started
        _dump(DEST, json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        _dump(NOTE, _markdown(report))

    with ProcessPoolExecutor(max_workers=workers) as pool:
        zero = _measure(pool, lists, {BASE: list(foes)}, foes, cache, identity)[BASE]
        weights = _weights(zero)
        active, parked = _prefix(weights)
        report = {
            "identity": identity, "seed": SEED, "games_per_seat": GAMES, "cap": 1,
            "foes": {key: foe.label for key, foe in foes.items()},
            "foe_sizes": {key: len(foe.cards) for key, foe in foes.items()},
            "archived": archived, "excluded": excluded, "zero": zero,
            "weights": weights, "active": active, "parked": parked,
            "baseline": _row(BASE, names, zero, zero, weights, active),
            "complete": False, "status": "The one-copy comparisons are running.",
            "winner": None, "cells": {}, "reverse_cells": {}, "rows": [],
        }
        publish(report)
        print(f"Baseline {_pct(report['baseline']['weighted'])}, active: {', '.join(active)}", flush=True)
        candidates = {cut: active for cut in lists if cut != BASE}
        cells = _measure(pool, lists, candidates, foes, cache, identity)
        rows = [_row(cut, lists[cut], zero, zero | cells[cut], weights, active) for cut in candidates]
        rows.sort(key=_order)
        reverse_cells = {cut: {} for cut in candidates}
        _finish_reverse(pool, rows, zero, cells, reverse_cells, lists, foes, cache, identity)
        winner, rule = _pick(rows)
        report.update(
            complete=True, status="Complete", cells=cells, reverse_cells=reverse_cells,
            rows=rows, winner=winner, rule=rule, path=[report["baseline"], winner],
        )
        publish(report)
        if winner:
            print(f"Best cut {winner['cut']} at {_pct(winner['weighted'])}, {_pp(winner['forward']['delta'])}", flush=True)


if __name__ == "__main__":
    main()
