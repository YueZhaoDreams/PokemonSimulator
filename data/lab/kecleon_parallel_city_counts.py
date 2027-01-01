#!/usr/bin/env python3
"""Continue the saved one-copy Parallel City search through four copies."""

from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from app.engine.legality import copy_limit_for
from app.engine.models import standard_60_rules
from app.seed_data import build_fallback_deck, fallback_named
from data.lab import kecleon_brace_stadiums as lab
from data.lab.kecleon_colress import _dump, _mean, _pct, _pp, _weights
from data.lab.kecleon_twin_energy import _gap, _identity, _order, _pick, _reverse, _validate, discover

SOURCE = HERE / "kecleon-brace-stadiums.json"
DEST = HERE / "kecleon-parallel-city-counts.json"
NOTE = HERE / "kecleon-parallel-city-counts.md"
INCOMING = "Parallel City"
PROTECTED = {INCOMING, "Survival Brace"}


def _line(row):
    reverse = row["reverse"]
    back = _pp(reverse["gap"]["delta"]) if reverse["finished"] else "—"
    paradox = {False: "no", True: "yes", None: "unfinished"}[reverse["paradox"]]
    return (
        f"| {row['count']} | {row['cut']} | {_pct(row['weighted'])} | {_pp(row['against_one']['delta'])} | "
        f"{_pp(row['forward']['delta'])} | {_pct(row['forward']['se'])} | {back} | {paradox} | "
        f"{row['events']['stadium']:.3f} |"
    )


TABLE = [
    "| Copies | Cut one | Weighted | Δ one copy | Δ previous | Gap SE | Reverse Δ | Paradox | Plays/game |",
    "| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |",
]


def _markdown(report):
    lines = [
        "# Kecleon with one to four Parallel City", "",
        "This continues the [one-copy Stadium comparison](kecleon-brace-stadiums.md) from its "
        "Parallel City for Arven result. Survival Brace is present at every count.", "",
        f"Seed {report['seed']}. Two seats of {report['games_per_seat']} games for each matchup. "
        "The original zero-Stadium loss weights, fixed opponents, and parked rates carry through. "
        "The Kecleon opponent is the original zero-Stadium Brace list. Each new count adds one "
        "Parallel City and tries one cut from every other name in the previous count's chosen 60.", "",
        "At each count, the greedy rule chooses the first completed non-paradox swap by score. "
        "If all completed swaps show a two-way gain, it uses forward minus reverse gain. "
        "All four counts are compared along this one path. Selecting cuts on the same seed can "
        "make the selected results look higher.", "",
        "## Chosen path", "", *TABLE, *(_line(row) for row in report["path"]),
    ]
    if report["complete"]:
        best = report["winner"]
        lines.extend(["", f"The highest weighted result on this path has {best['count']} Parallel City "
                      f"at {_pct(best['weighted'])}."])
    else:
        lines.extend(["", report["status"]])
    for step in report["rounds"]:
        lines.extend([
            "", f"## {step['count']} copies", "",
            f"Selection rule. {step['rule']}.", "", *TABLE, *(_line(row) for row in step["rows"]),
        ])
    zero = report["zero_cells"]
    lines.extend(["", "## Active matchups along the chosen path", "",
                  "| Opponent | " + " | ".join(str(row["count"]) + " copies" for row in report["path"]) + " |",
                  "| --- |" + " ---: |" * len(report["path"])])
    for key in report["active"]:
        rates = [_pct(_mean(report["cells"][row["key"]].get(key, zero[key]))) for row in report["path"]]
        lines.append(f"| {report['foes'][key]} | " + " | ".join(rates) + " |")
    recheck = report.get("reverse_recheck")
    if recheck:
        extra_foes = sorted({foe for cells in recheck["cells"].values() for foe in cells})
        lines.extend([
            "", "## Fourth-copy reverse check", "",
            "The leading fourth-copy cuts pulled " + ", ".join(report["foes"][key] for key in extra_foes)
            + " into the reverse weight prefix. Both lists used 200 games in each seat for these extra pairings. "
            "The forward scores keep the original parked rates.", "",
        ])
        for row in report["rounds"][-1]["rows"]:
            if row["key"] in recheck["checked"]:
                back = row["reverse"]
                lines.append(f"- {row['cut']} at {_pct(row['weighted'])} forward. Restoring the cut with the "
                             f"revised reverse weights gives {_pp(back['gap']['delta'])}.")
    return "\n".join(lines) + "\n"


def _complete_fourth_reverse(report, foes, pool):
    """Measure reverse-only matchups if an unfinished cut can lead the final round."""
    final_round = report["rounds"][-1]
    front = []
    for row in sorted(final_round["rows"], key=_order):
        if row["reverse"]["finished"] and not row["reverse"]["paradox"]:
            break
        if not row["reverse"]["finished"]:
            front.append(row)
    if not front:
        return

    started = time.monotonic()
    previous = report["path"][-2]
    zero, cells = report["zero_cells"], report["cells"]
    identity = sha256((report["identity"] + ":reverse-prefix").encode()).hexdigest()
    cache = lab._cache(identity)
    extras = defaultdict(dict, report.get("reverse_recheck", {}).get("cells", {}))
    while True:
        needs = defaultdict(dict)
        prior_observed = cells[previous["key"]] | extras[previous["key"]]
        for row in front:
            key = row["key"]
            observed = cells[key] | extras[key]
            view = zero | observed
            row["reverse"] = _reverse(
                view, zero | prior_observed, _weights(view),
                set(observed).intersection(prior_observed), row["forward"]["delta"],
            )
            for foe in row["reverse"]["missing"]:
                if foe not in observed:
                    needs[foe][key] = (INCOMING, row["names"])
                if foe not in prior_observed:
                    needs[foe][previous["key"]] = (INCOMING, previous["names"])
        if not needs:
            break
        for foe, lists in needs.items():
            measured = lab._measure(pool, lists, foes, [foe], identity, cache)
            for key, extra in measured.items():
                extras[key].update(extra)
    choice, rule = _pick(final_round["rows"])
    final_round.update(choice=choice, rule=rule)
    report["path"][-1] = choice
    report["reverse_recheck"] = {
        "identity": identity, "cells": dict(extras), "checked": [row["key"] for row in front],
        "elapsed_seconds": time.monotonic() - started,
    }


def main():
    started = time.monotonic()
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    if not source["complete"] or (source["seed"], source["games_per_seat"]) != (lab.SEED, lab.GAMES):
        raise ValueError("The completed one-copy comparison must use this seed and sample size.")
    first = source["groups"][INCOMING]["pick"]
    if first is None or first["names"].count(INCOMING) != 1:
        raise ValueError("The saved comparison needs a selected one-copy Parallel City deck.")
    foes, _, _ = discover()
    baseline = source["baseline_names"]
    foes[lab.SUBJECT] = replace(foes[lab.SUBJECT], cards=build_fallback_deck(baseline))
    old_identity = sha256(
        _identity(foes).encode() + Path(lab.__file__).read_bytes() + json.dumps(baseline, ensure_ascii=False).encode()
    ).hexdigest()
    if old_identity != source["identity"]:
        raise ValueError("The simulator or matchup field changed since the one-copy measurement.")
    workers = int(os.environ.get("KECLEON_STADIUM_WORKERS", min(16, os.cpu_count() or 2)))
    if DEST.exists():
        saved = json.loads(DEST.read_text(encoding="utf-8"))
        if saved["complete"] and saved["source_identity"] == old_identity:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                _complete_fourth_reverse(saved, foes, pool)
            winner = max(saved["path"], key=lambda row: (row["weighted"], -row["count"]))
            saved["winner"] = winner
            _dump(DEST, json.dumps(saved, indent=2, ensure_ascii=False) + "\n")
            _dump(NOTE, _markdown(saved))
            print(f"Best count: {winner['count']} at {_pct(winner['weighted'])}", flush=True)
            return
    identity = sha256(old_identity.encode() + Path(__file__).read_bytes() + first["key"].encode()).hexdigest()
    cap = copy_limit_for(fallback_named(INCOMING), standard_60_rules())
    zero = source["cells"][lab.BASE]
    one_cells = source["cells"][first["key"]]
    one = zero | one_cells
    weights, active = source["weights"], source["active"]
    report = {
        "identity": identity, "source_identity": old_identity, "source": SOURCE.name,
        "seed": lab.SEED, "games_per_seat": lab.GAMES, "foes": source["foes"], "weights": weights,
        "active": active, "parked": source["parked"], "zero_cells": zero, "cap": cap,
        "cells": {first["key"]: one_cells}, "rounds": [],
        "path": [dict(first, count=1, against_one=_gap(one, one, weights, active))],
        "complete": False, "status": "Measuring two copies.",
    }

    def publish():
        report["elapsed_seconds"] = time.monotonic() - started
        _dump(DEST, json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        _dump(NOTE, _markdown(report))

    publish()
    cache = lab._cache(identity)
    previous = one
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for count in range(2, cap + 1):
            before = report["path"][-1]["names"]
            options, cuts = {}, {}
            for cut in sorted(set(before) - PROTECTED):
                names = before.copy()
                names.remove(cut)
                names.append(INCOMING)
                label = f"{count} Parallel City / {cut}"
                _validate(build_fallback_deck(names), label)
                options[label], cuts[label] = (INCOMING, names), cut
            print(f"{count} copies, {len(options)} cuts", flush=True)
            measured = lab._measure(pool, options, foes, active, identity, cache)
            report["cells"].update(measured)
            rows = []
            for key, pair in measured.items():
                cut, names = cuts[key], options[key][1]
                view = zero | pair
                row = lab._row(key, INCOMING, names, cut, before.count(cut), pair, zero, weights, active)
                forward = _gap(previous, view, weights, active)
                row.update(
                    count=count, against_zero=row["forward"], against_one=_gap(one, view, weights, active),
                    forward=forward, reverse=_reverse(view, previous, _weights(view), pair, forward["delta"]),
                )
                rows.append(row)
            rows.sort(key=_order)
            choice, rule = _pick(rows)
            report["rounds"].append({"count": count, "rows": rows, "rule": rule, "choice": choice})
            if choice is None:
                report["status"] = f"Count {count} has no completed reverse check."
                publish()
                print(report["status"], flush=True)
                return
            report["path"].append(choice)
            previous = zero | measured[choice["key"]]
            print(f"{count} copies: cut {choice['cut']}, weighted {_pct(choice['weighted'])}, "
                  f"change {_pp(choice['forward']['delta'])}", flush=True)
            report["status"] = f"Measuring {count + 1} copies."
            publish()
        _complete_fourth_reverse(report, foes, pool)
    report.update(
        winner=max(report["path"], key=lambda row: (row["weighted"], -row["count"])),
        complete=True, status="Complete",
    )
    publish()
    winner = report["winner"]
    print(f"Best count: {winner['count']} at {_pct(winner['weighted'])}", flush=True)


if __name__ == "__main__":
    main()
