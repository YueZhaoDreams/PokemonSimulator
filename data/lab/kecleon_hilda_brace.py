#!/usr/bin/env python3
"""Measure Survival Brace for Neutralization Zone against the saved Hilda/Penny row."""

from __future__ import annotations

import argparse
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
from app.seed_data import SET_KECLEON_NAMES, build_fallback_deck
from data.lab.kecleon_colress import _dump, _mean, _pct, _pp, _rate, _se, _weights
from data.lab.kecleon_twin_energy import _gap, _identity, _reverse, _validate, discover
from data.lab.set_doll_losses import _kind

SOURCE = HERE / "kecleon-hilda.json"
STEM = "kecleon-hilda-brace"
PARTIAL = HERE / f"{STEM}-partial.jsonl"
SUBJECT = "kecleon"
CONTROL = "1:Penny"
CUT = "Neutralization Zone"
INCOMING = "Survival Brace"
EVENTS = (
    "colorful_whip",
    "colorful_whip_with_hilda",
    "kecleon_brace_attach",
    "kecleon_brace_blocker_attach",
    "kecleon_brace_save",
    "kecleon_brace_whip",
    "kecleon_brace_whip_ko",
    "kecleon_brace_blocker_save",
    "kecleon_brace_blocker_whip",
    "kecleon_brace_blocker_whip_ko",
)
SEATS = ("a", "b")
SET_M_RECHECK_HEADING = "## 400-game Set M recheck"
FIELD_RECHECK_HEADING = "## 400 games per active matchup"


def _play_cell(names, foe, seat, seed, games):
    subject = build_fallback_deck(names)
    mine, other = StrategySpec.from_dict(SUBJECT), StrategySpec.from_dict(foe.strategy)
    order = (subject, foe.cards, mine, other) if seat == "a" else (foe.cards, subject, other, mine)
    rules, rng = standard_60_rules(), random.Random(seed)
    wins, events, reasons = 0, Counter(), Counter()
    for _ in range(games):
        result = play_game(order[0], order[1], rules, order[2], order[3], rng)
        wins += result.winner == seat
        outcome, kind = _kind(result, seat)
        reasons[f"{outcome}:{kind}"] += 1
        for event in EVENTS:
            events[event] += result.events.get(f"{event}_{seat}", 0)
        for supporter in ("arven", "teammates"):
            events[f"brace_from_{supporter}"] += result.events.get(f"tutor_{seat}:{INCOMING}:{supporter}", 0)
    return {"wins": wins, "games": games, "wr": wins / games, "events": dict(events), "reasons": dict(reasons)}


def _measure(foes, active, control, candidate, seed, games, identity, workers):
    pending = {(key, seat): candidate for key in active for seat in SEATS}
    # A replay of the historical Set M control detects drift in the pilot or setup.
    if control is not None:
        pending.update({("m60-control", seat): control for seat in SEATS})
    cells = {}
    if PARTIAL.exists():
        for line in PARTIAL.read_text().splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row["identity"] == identity:
                cells[row["foe"], row["seat"]] = row["cell"]
    with ProcessPoolExecutor(max_workers=workers) as pool, PARTIAL.open("a", buffering=1) as cache:
        cache.write("\n")
        jobs = {
            pool.submit(_play_cell, names, foes[key.removesuffix("-control")], seat, seed, games): (key, seat)
            for (key, seat), names in pending.items() if (key, seat) not in cells
        }
        print(f"{len(jobs)} new seat cells at {games} games", flush=True)
        for done, job in enumerate(as_completed(jobs), 1):
            key, seat = jobs[job]
            cell = job.result()
            cells[key, seat] = cell
            cache.write(json.dumps({"identity": identity, "foe": key, "seat": seat, "cell": cell}) + "\n")
            print(f"{done}/{len(jobs)} {key}/{seat} {cell['wins']}/{games}", flush=True)
    return {key: {seat: cells[key, seat] for seat in SEATS} for key, _ in pending}


def _total(pair, event):
    return sum(cell["events"].get(event, 0) for cell in pair.values())


def _markdown(report):
    active, parked, weights = report["active"], report["parked"], report["weights"]
    control, brace = report["control"], report["candidate"]
    lines = [
        "# Kecleon with Hilda and Survival Brace", "",
        "The candidate exchanges the one Neutralization Zone for one Survival Brace. "
        "The control is the [Hilda for Penny trial](kecleon-hilda.md). Both have 60 cards, one Hilda and one Penny.", "",
        f"Seed `{report['seed']}` with {report['games_per_seat']} games per seat. "
        "The candidate uses the Hilda trial's card order with the replacement in the Zone slot. "
        "Each seat starts its own generator. The streams can diverge as play changes. "
        "The Kecleon mirror uses the Hilda lab's original pre-Hilda opponent.", "",
        f"The 11 active matchups had {_pct(math.fsum(weights[key] for key in active))} of the Hilda lab's "
        "starting weight. The parked rates are the historical 0-Hilda estimates used by the Penny row. "
        f"Parked matchups were held at those rates ({', '.join(parked)}). The Set M control replay "
        "matched the historical wins, endings and Whip counts in both seats.", "",
        "| Matchup | Weight | Zone A | Zone B | Zone avg. | Brace A | Brace B | Brace avg. | Change |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key in active:
        a, b = control[key], brace[key]
        lines.append(
            f"| {report['foes'][key]} | {_pct(weights[key])} | {_pct(a['a']['wr'])} | {_pct(a['b']['wr'])} | "
            f"{_pct(_mean(a))} | {_pct(b['a']['wr'])} | {_pct(b['b']['wr'])} | {_pct(_mean(b))} | "
            f"{_pp(_mean(b) - _mean(a))} |"
        )
    gap = report["gap"]
    lines.extend([
        "",
        f"Weighted Zone {_pct(report['weighted']['zone'])} ± {_pct(report['se']['zone'])}. "
        f"Weighted Brace {_pct(report['weighted']['brace'])} ± {_pct(report['se']['brace'])}. "
        f"Change {_pp(gap['delta'])} with an estimated SE of {_pct(gap['se'])} "
        "over replayed matchups.", "",
        "## Sequence counts", "",
        "Whip and KO columns count the turn immediately after the save. A KO means "
        "Colorful Whip itself knocked out the opposing Active. The blocker line requires "
        "the protected Pokémon to survive until Kecleon's next turn.", "",
        "| Scope | Games | Brace attached (blocker) | Arven finds | Teammates finds | Kecleon save | Next Whip | Whip KO | Blocker save | Next Whip | Whip KO |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for label, pairs in (("Set M", [brace["m60"]]), ("Active field", [brace[key] for key in active])):
        totals = {event: sum(_total(pair, event) for pair in pairs) for event in (
            *EVENTS, "brace_from_arven", "brace_from_teammates",
        )}
        games = sum(cell["games"] for pair in pairs for cell in pair.values())
        lines.append(
            f"| {label} | {games:,} | {totals['kecleon_brace_attach']} ({totals['kecleon_brace_blocker_attach']}) | "
            f"{totals['brace_from_arven']} | {totals['brace_from_teammates']} | "
            + " | ".join(str(totals[event]) for event in EVENTS[4:]) + " |"
        )
    return "\n".join(lines) + "\n"


def main():
    started = time.monotonic()
    source_bytes = SOURCE.read_bytes()
    hilda = json.loads(source_bytes)
    control_row = next(row for row in hilda["rounds"][0]["rows"] if row["key"] == CONTROL)
    control_names = control_row["names"]
    if Counter(control_names) != Counter(SET_KECLEON_NAMES) or control_names.count(CUT) != 1:
        raise ValueError("The experiment requires the Hilda/Penny lock with one Neutralization Zone.")
    candidate = control_names.copy()
    candidate[candidate.index(CUT)] = INCOMING
    _validate(build_fallback_deck(candidate), f"{INCOMING} for {CUT}")
    foes, _, _ = discover()
    if list(foes) != hilda["foe_keys"]:
        raise ValueError("The live field has changed since the saved Hilda sample.")
    foes[SUBJECT] = replace(foes[SUBJECT], cards=build_fallback_deck(hilda["path"][0]["names"]))
    identity = sha256(_identity(foes).encode() + source_bytes + Path(__file__).read_bytes()).hexdigest()
    seed, games = hilda["seed"], hilda["games"]
    active, parked, weights = hilda["active"], hilda["parked"], hilda["weights"]
    workers = int(os.environ.get("KECLEON_BRACE_WORKERS", min(12, os.cpu_count() or 2)))
    cells = _measure(foes, active, control_names, candidate, seed, games, identity, workers)
    controls = hilda["cells"][CONTROL]
    replay = cells.pop("m60-control")
    for seat in SEATS:
        expected, actual = controls["m60"][seat], replay[seat]
        if any(expected[key] != actual[key] for key in ("wins", "games", "reasons")) or any(
            expected["events"][key] != actual["events"][key] for key in EVENTS[:2]
        ):
            raise ValueError(f"The Set M control changed in seat {seat}. Inspect the replay before reusing it.")
    parked_cells = {key: hilda["cells"]["0"][key] for key in parked}
    before, after = parked_cells | controls, parked_cells | cells
    report = {
        "source": SOURCE.name, "source_row": CONTROL, "source_identity": hilda["identity"],
        "identity": identity, "complete": True, "seed": seed, "games_per_seat": games,
        "foes": {key: foe.label for key, foe in foes.items()}, "active": active, "parked": parked,
        "weights": weights, "control_names": control_names, "candidate_names": candidate,
        "control": before, "candidate": after, "set_m_control_replay": replay,
        "weighted": {"zone": _rate(before, weights), "brace": _rate(after, weights)},
        "se": {"zone": _se(before, weights), "brace": _se(after, weights)},
        "gap": _gap(before, after, weights, active),
        "elapsed_seconds": time.monotonic() - started,
    }
    _dump(HERE / f"{STEM}.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    _dump(HERE / f"{STEM}.md", _markdown(report))
    print(f"Weighted change {_pp(report['gap']['delta'])}", flush=True)


def _record_set_m_recheck(report, cells):
    if set(cells) != set(SEATS) or any(cell["games"] != 200 for cell in cells.values()):
        raise ValueError("The Set M recheck takes 200 games in each seat.")
    control = report["control"]
    updated = report["candidate"] | {"m60": cells}
    weights, active = report["weights"], report["active"]
    forward = _gap(control, updated, weights, active)
    reverse = _reverse(updated, control, _weights(updated), set(active), forward["delta"])
    match = _gap(control, updated, {"m60": 1.0}, ["m60"])
    weighted = _rate(updated, weights)
    report["set_m_recoil_recheck"] = {
        "seed": report["seed"], "games": 400, "games_per_seat": 200, "cells": cells,
        "weighted": weighted, "weighted_se": _se(updated, weights), "forward": forward,
        "reverse": reverse, "matchup_gap": match,
    }
    _dump(HERE / f"{STEM}.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")

    if reverse["finished"]:
        undo = reverse["gap"]
        reverse_line = (
            f"Restoring Neutralization Zone with the candidate's loss weights changes "
            f"{_pct(reverse['candidate_rate'])} to {_pct(reverse['undo_rate'])}, "
            f"a difference of {_pp(undo['delta'])} with SE {_pct(undo['se'])}. "
            f"Paradox check: {'two-way gain' if reverse['paradox'] else 'one direction gains'}."
        )
    else:
        reverse_line = f"The reverse prefix needs measured cells for {', '.join(reverse['missing'])}."
    historical = control["m60"]
    note_path = HERE / f"{STEM}.md"
    note = note_path.read_text(encoding="utf-8").split(SET_M_RECHECK_HEADING)[0].rstrip()
    new_attacks = _total(cells, "kecleon_brace_whip") + _total(cells, "kecleon_brace_blocker_whip")
    new_kos = _total(cells, "kecleon_brace_whip_ko") + _total(cells, "kecleon_brace_blocker_whip_ko")
    section = f"""

{SET_M_RECHECK_HEADING}

The revised pilot checks for counters from the opposing Active before searching for and attaching Brace. If this turn's hit would make the wearer lose full HP, Brace can go to a full-HP backup or stay in hand. A blocker can still wear it when it can stay at full HP. An attached Brace becomes active again once its wearer returns to full HP.

The named swap still exchanges Neutralization Zone for Survival Brace. The recheck uses seed `{report['seed']}` and 200 games in each seat, for 400 games total. The control and field weights come from the saved Hilda/Penny trial. Other candidate cells are reused because Set M is the only active opponent with these recoil effects.

| Set M | A wins | B wins | Rate |
| --- | ---: | ---: | ---: |
| Zone, saved | {historical['a']['wins']}/{historical['a']['games']} | {historical['b']['wins']}/{historical['b']['games']} | {_pct(_mean(historical))} |
| Brace, revised | {cells['a']['wins']}/200 | {cells['b']['wins']}/200 | {_pct(_mean(cells))} |

Set M changes {_pp(match['delta'])} with SE {_pct(match['se'])}. The revised Brace pilot recorded {new_attacks} damaging Whips on the turn after a save and {new_kos} direct Knock Outs on those Whips.

The fixed-weight estimate changes from {_pct(report['weighted']['zone'])} to {_pct(weighted)} ({_pp(forward['delta'])}, SE {_pct(forward['se'])}). {reverse_line}
"""
    _dump(note_path, note + section)
    print(f"Set M {_pct(_mean(cells))}, fixed-weight change {_pp(forward['delta'])}", flush=True)


def recheck_set_m():
    report = json.loads((HERE / f"{STEM}.json").read_text(encoding="utf-8"))
    foes, _, _ = discover()
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {
            seat: pool.submit(_play_cell, report["candidate_names"], foes["m60"], seat, report["seed"], 200)
            for seat in SEATS
        }
        cells = {seat: job.result() for seat, job in jobs.items()}
    _record_set_m_recheck(report, cells)


def _record_field_recheck(report, cells, identity):
    active, weights = report["active"], report["weights"]
    if set(cells) != set(active) or any(
        set(pair) != set(SEATS) or any(cell["games"] != 200 for cell in pair.values())
        for pair in cells.values()
    ):
        raise ValueError("Each active matchup needs 200 candidate games in each seat.")
    control = report["control"]
    updated = {key: control[key] for key in report["parked"]} | cells
    forward = _gap(control, updated, weights, active)
    reverse = _reverse(updated, control, _weights(updated), cells, forward["delta"])
    weighted = _rate(updated, weights)
    report["field_400_recheck"] = {
        "identity": identity, "seed": report["seed"], "games_per_matchup": 400, "games_per_seat": 200,
        "cells": cells, "weighted": weighted, "weighted_se": _se(updated, weights),
        "forward": forward, "reverse": reverse,
    }

    lines = [
        FIELD_RECHECK_HEADING, "",
        f"Each active matchup has 200 games per seat at seed `{report['seed']}`. "
        "Set M uses the 400-game recheck above. The other active matchups were replayed with the same pilot and card order. "
        "The Zone control, pre-Hilda mirror opponent, and frozen weights come from the original Hilda comparison. "
        "The seven parked matchups keep their stored rates.", "",
        "| Matchup | Weight | Zone | Brace wins A + B | Brace | Change | SE | Brace saves | Next-turn Whip KOs |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key in active:
        pair = cells[key]
        gap = _gap(control, updated, {key: 1.0}, [key])
        saves = _total(pair, "kecleon_brace_save") + _total(pair, "kecleon_brace_blocker_save")
        kos = _total(pair, "kecleon_brace_whip_ko") + _total(pair, "kecleon_brace_blocker_whip_ko")
        lines.append(
            f"| {report['foes'][key]} | {_pct(weights[key])} | {_pct(_mean(control[key]))} | "
            f"{pair['a']['wins']} + {pair['b']['wins']} | {_pct(_mean(pair))} | "
            f"{_pp(gap['delta'])} | {_pct(gap['se'])} | {saves} | {kos} |"
        )
    lines.extend([
        "",
        f"Weighted Zone {_pct(_rate(control, weights))}. Weighted Brace {_pct(weighted)}. "
        f"正向提升 {_pp(forward['delta'])} with SE {_pct(forward['se'])}.",
    ])
    if reverse["finished"]:
        lines.append(
            f"With the candidate's loss weights, restoring Zone moves {_pct(reverse['candidate_rate'])} "
            f"to {_pct(reverse['undo_rate'])}. 负向提升 {_pp(reverse['gap']['delta'])} "
            f"with SE {_pct(reverse['gap']['se'])}. 悖论提升 {'yes' if reverse['paradox'] else 'no'}."
        )
    else:
        lines.append(f"The reverse prefix needs games for {', '.join(reverse['missing'])}.")
    note_path = HERE / f"{STEM}.md"
    note = note_path.read_text(encoding="utf-8").split(FIELD_RECHECK_HEADING)[0].rstrip()
    _dump(HERE / f"{STEM}.json", json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    _dump(note_path, note + "\n\n" + "\n".join(lines) + "\n")
    print(f"Field {_pct(weighted)}, fixed-weight change {_pp(forward['delta'])}", flush=True)


def recheck_field():
    report = json.loads((HERE / f"{STEM}.json").read_text(encoding="utf-8"))
    hilda = json.loads(SOURCE.read_text(encoding="utf-8"))
    foes, _, _ = discover()
    if report["source_identity"] != hilda["identity"] or list(foes) != hilda["foe_keys"]:
        raise ValueError("The field needs the original Hilda comparison and its opponents.")
    foes[SUBJECT] = replace(foes[SUBJECT], cards=build_fallback_deck(hilda["path"][0]["names"]))
    candidate, seed = report["candidate_names"], report["seed"]
    _validate(build_fallback_deck(candidate), f"{INCOMING} for {CUT}")
    set_m = report["set_m_recoil_recheck"]
    if set_m["seed"] != seed or set_m["games_per_seat"] != 200:
        raise ValueError("The saved Set M recheck must use this seed and 200 games per seat.")
    identity = sha256(
        _identity(foes).encode() + Path(__file__).read_bytes()
        + json.dumps([candidate, seed, 200], ensure_ascii=False).encode()
    ).hexdigest()
    remaining = [key for key in report["active"] if key != "m60"]
    workers = int(os.environ.get("KECLEON_BRACE_WORKERS", min(12, os.cpu_count() or 2)))
    cells = _measure(foes, remaining, None, candidate, seed, 200, identity, workers)
    _record_field_recheck(report, cells | {"m60": set_m["cells"]}, identity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    replay = parser.add_mutually_exclusive_group()
    replay.add_argument("--recheck-set-m", action="store_true", help="Replay Set M only, 200 games in each seat")
    replay.add_argument("--recheck-field", action="store_true", help="Replay the rest of the active field, 200 games per seat")
    args = parser.parse_args()
    if args.recheck_set_m:
        recheck_set_m()
    elif args.recheck_field:
        recheck_field()
    else:
        main()
