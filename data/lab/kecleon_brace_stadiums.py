#!/usr/bin/env python3
"""Compare one copy of each Stadium on the saved Survival Brace deck."""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from app.engine.game import play_game
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named
from data.lab.kecleon_colress import _dump, _mean, _pct, _pp, _rate, _se, _share, _weights
from data.lab.kecleon_twin_energy import _gap, _identity, _order, _pick, _prefix, _reverse, _validate, discover
from data.lab.set_doll_losses import _kind

SOURCE = HERE / "kecleon-hilda-brace.json"
STEM = "kecleon-brace-stadiums"
PARTIAL = HERE / f"{STEM}-partial.jsonl"
STADIUMS = ("Lively Stadium", "Parallel City", "Town Store")
SEATS = ("a", "b")
SEED = 20261231
GAMES = 200  # Per seat.
SUBJECT = "kecleon"
BASE = "0"


def _cell(names, foe, seat, stadium):
    subject = build_fallback_deck(names)
    ours, theirs = StrategySpec.from_dict(SUBJECT), StrategySpec.from_dict(foe.strategy)
    rules, rng = standard_60_rules(), random.Random(SEED)
    args = (subject, foe.cards, rules, ours, theirs) if seat == "a" else (foe.cards, subject, rules, theirs, ours)
    other = "b" if seat == "a" else "a"
    keys = {
        "whip": f"colorful_whip_{seat}",
        "hilda_whip": f"colorful_whip_with_hilda_{seat}",
        "brace": f"kecleon_brace_save_{seat}",
        "blocker_brace": f"kecleon_brace_blocker_save_{seat}",
        "brace_whip_ko": f"kecleon_brace_whip_ko_{seat}",
        "blocker_whip_ko": f"kecleon_brace_blocker_whip_ko_{seat}",
        "stadium": f"stadium_{seat}:{stadium}",
        "colress_stadium": f"tutor_{seat}:{stadium}:colress",
        "parallel_discards": f"parallel_city_discards_{seat}",
        "town_tools": f"town_store_{seat}",
        "foe_town_tools": f"town_store_{other}",
    }
    events, reasons = Counter(), Counter()
    wins = 0
    for _ in range(GAMES):
        result = play_game(*args, rng)
        wins += result.winner == seat
        reasons[":".join(_kind(result, seat))] += 1
        for label, key in keys.items():
            events[label] += result.events.get(key, 0)
    return {"wins": wins, "games": GAMES, "wr": wins / GAMES, "events": dict(events), "reasons": dict(reasons)}


def _cache(identity):
    found = {}
    if PARTIAL.exists():
        for line in PARTIAL.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row["identity"] == identity:
                found[tuple(row["key"])] = row["cell"]
    return found


def _measure(pool, lists, foes, keys, identity, cache):
    jobs = {}
    for label, (stadium, names) in lists.items():
        for key in keys:
            for seat in SEATS:
                cell_key = label, key, seat
                if cell_key not in cache:
                    jobs[pool.submit(_cell, names, foes[key], seat, stadium)] = cell_key
    total = len(jobs)
    print(f"{len(lists)} lists, {len(keys)} foes, {total} new seat cells at {GAMES} games", flush=True)
    started = time.monotonic()
    with PARTIAL.open("a", encoding="utf-8", buffering=1) as handle:
        handle.write("\n")
        for done, job in enumerate(as_completed(jobs), 1):
            key = jobs[job]
            cell = job.result()
            cache[key] = cell
            handle.write(json.dumps({"identity": identity, "key": key, "cell": cell}) + "\n")
            if done in {1, total} or done % 24 == 0:
                eta = (time.monotonic() - started) * (total - done) / done / 60
                print(f"{done}/{total} {key[0]} vs {key[1]}/{key[2]} {cell['wins']}/{GAMES}, ~{eta:.1f} min left", flush=True)
    return {label: {key: {seat: cache[label, key, seat] for seat in SEATS} for key in keys} for label in lists}


def _row(label, stadium, names, cut, copies, cells, zero, weights, active):
    view = zero | cells
    rates = {key: _mean(pair) for key, pair in view.items()}
    worst = min(rates, key=lambda k: (rates[k], k))
    forward = _gap(zero, view, weights, active)
    return {
        "key": label, "stadium": stadium, "names": names, "cut": cut, "copies_before": copies,
        "weighted": _rate(view, weights), "se": _se(view, weights), "mean": math.fsum(rates.values()) / len(rates),
        "worst": worst, "worst_wr": rates[worst], "forward": forward,
        "reverse": _reverse(view, zero, _weights(view), cells, forward["delta"]),
        "events": {name: _share(view, weights, name, "events") for name in next(iter(cells.values()))["a"]["events"]},
    }


HEADER = [
    "| Stadium | Cut one | Weighted | 正向提升 | Gap SE | 负向提升 | 悖论提升 | Stadium plays/game |",
    "| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |",
]


def _line(row):
    reverse = row["reverse"]
    paradox = ("yes" if reverse["paradox"] else "no") if reverse["finished"] else "unfinished"
    back = _pp(reverse["gap"]["delta"]) if reverse["finished"] else "—"
    return (
        f"| {row['stadium']} | {row['cut']} | {_pct(row['weighted'])} | {_pp(row['forward']['delta'])} | "
        f"{_pct(row['forward']['se'])} | {back} | {paradox} | {row['events']['stadium']:.3f} |"
    )


def _markdown(report):
    active, parked, weights = report["active"], report["parked"], report["weights"]
    zero, labels = report["cells"][BASE], report["foes"]
    lines = [
        "# Kecleon and Survival Brace with one Stadium", "",
        "The [Survival Brace trial](kecleon-hilda-brace.md) supplies the starting 60 and the mirror opponent. "
        "Each Stadium replaces one copy of every other name while Survival Brace stays.", "",
        f"Seed {SEED}. Each matchup has {GAMES} games per seat and {GAMES * 2} total. "
        "Each seat starts at the same seed. Different plays can consume different draws. The baseline plays "
        "every live 60. Later lists play the 90% loss-weight prefix. Parked foes keep their baseline rates.", "",
        f"Active weight {_pct(math.fsum(weights[key] for key in active))}. Parked {', '.join(parked)}. "
        f"Archived {', '.join(x['key'] for x in report['archived'])}. "
        f"Other exclusions {', '.join(x['key'] for x in report['excluded'])}.", "",
        "| Foe | A | B | Mean | Weight | Status |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for key in active + parked:
        pair = zero[key]
        lines.append(f"| {labels[key]} | {_pct(pair['a']['wr'])} | {_pct(pair['b']['wr'])} | "
                     f"{_pct(_mean(pair))} | {_pct(weights[key])} | {'active' if key in active else 'parked'} |")
    lines.extend(["", f"Weighted Brace baseline {_pct(report['baseline']['weighted'])} "
                  f"± {_pct(report['baseline']['se'])}.", ""])
    if not report["complete"]:
        return "\n".join(lines + ["The Stadium comparisons are running."]) + "\n"
    lines.extend(["## Selected cut for each Stadium", "", *HEADER])
    for stadium, group in report["groups"].items():
        pick = group["pick"]
        lines.append(_line(pick) if pick else f"| {stadium} | No finished reverse check | — | — | — | — | — | — |")
    winner = report["winner"]
    if winner:
        lines.extend(["", f"The greedy comparison selects {winner['stadium']} for one {winner['cut']} at "
                      f"{_pct(winner['weighted'])}, {_pp(winner['forward']['delta'])} from the Brace baseline. "
                      f"Selection used the {report['rule']}."])
    for stadium, group in report["groups"].items():
        lines.extend(["", f"## {stadium}", "", *HEADER, *(_line(row) for row in group["rows"])])
        row = group["pick"]
        if row is None:
            continue
        view = zero | report["cells"][row["key"]]
        events = row["events"]
        lines.extend([
            "",
            f"Per weighted game, the selected list played its Stadium {events['stadium']:.3f} times "
            f"and Colress found it {events['colress_stadium']:.3f} times. Parallel City led to "
            f"{events['parallel_discards']:.3f} Bench discards. Town Store yielded "
            f"{events['town_tools']:.3f} searches for Kecleon and {events['foe_town_tools']:.3f} for its opponent.",
            "",
            "| Foe | Brace baseline | With Stadium | Change | Weighted contribution |",
            "| --- | ---: | ---: | ---: | ---: |",
        ])
        for key in active:
            move = row["forward"]["moves"][key]
            lines.append(f"| {labels[key]} | {_pct(_mean(zero[key]))} | {_pct(_mean(view[key]))} | "
                         f"{_pp(move['delta'])} | {_pp(move['part'])} |")
    return "\n".join(lines) + "\n"


def main():
    started = time.monotonic()
    start = json.loads(SOURCE.read_text(encoding="utf-8"))["candidate_names"]
    cards = build_fallback_deck(start)
    _validate(cards, "Survival Brace baseline")
    if start.count("Survival Brace") != 1 or any(c.trainer_kind == "stadium" for c in cards):
        raise ValueError("Expected the saved one-Brace deck with zero Stadiums.")
    foes, archived, excluded = discover()
    foes[SUBJECT] = replace(foes[SUBJECT], cards=cards)
    options, cuts = {}, {}
    for stadium in STADIUMS:
        if fallback_named(stadium).trainer_kind != "stadium":
            raise ValueError(f"{stadium} needs a playable print.")
    for cut in sorted(set(start) - {"Survival Brace"}):
        for stadium in STADIUMS:
            names = start.copy()
            names.remove(cut)
            names.append(stadium)
            key = f"{stadium} / {cut}"
            _validate(build_fallback_deck(names), key)
            options[key], cuts[key] = (stadium, names), cut
    identity = sha256(
        _identity(foes).encode() + Path(__file__).read_bytes() + json.dumps(start, ensure_ascii=False).encode()
    ).hexdigest()
    cache = _cache(identity)
    workers = int(os.environ.get("KECLEON_STADIUM_WORKERS", min(16, os.cpu_count() or 2)))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        cells = _measure(pool, {BASE: (None, start)}, foes, list(foes), identity, cache)
        zero = cells[BASE]
        weights = _weights(zero)
        active, parked = _prefix(weights)
        report = {
            "identity": identity, "seed": SEED, "games_per_seat": GAMES, "source": SOURCE.name,
            "baseline_names": start, "foes": {key: foe.label for key, foe in foes.items()},
            "archived": archived, "excluded": excluded, "weights": weights, "active": active, "parked": parked,
            "baseline": {"weighted": _rate(zero, weights), "se": _se(zero, weights)},
            "groups": {}, "cells": cells, "complete": False,
        }

        def write():
            report["elapsed_seconds"] = time.monotonic() - started
            _dump(HERE / f"{STEM}.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")
            _dump(HERE / f"{STEM}.md", _markdown(report))

        write()
        print(f"Brace baseline {_pct(report['baseline']['weighted'])}, active: {', '.join(active)}", flush=True)
        measured = _measure(pool, options, foes, active, identity, cache)
        cells.update(measured)
        rows = [
            _row(key, stadium, names, cuts[key], start.count(cuts[key]), measured[key], zero, weights, active)
            for key, (stadium, names) in options.items()
        ]
        for stadium in STADIUMS:
            group = sorted((row for row in rows if row["stadium"] == stadium), key=_order)
            kept, rule = _pick(group)
            report["groups"][stadium] = {"pick": kept, "rule": rule, "rows": group}
        winner, rule = _pick(rows)
        report.update(winner=winner, rule=rule, complete=True)
        write()
        print("Selected " + (f"{winner['key']} at {_pct(winner['weighted'])}" if winner else rule), flush=True)


if __name__ == "__main__":
    main()
