#!/usr/bin/env python3
"""Greedy Gladion on the locked Doll list.

The start is the live lock. Gladion is zero. Each step adds one Gladion and
tries every other card as that cut. One copy leaves, one Gladion comes in, and
the list stays 60. Every cut is checked for a 悖论提升. The step keeps the
first cut, in weighted-rate order, that is not one. When every finished cut is
one, the step keeps the largest 正向提升 minus 负向提升. The next count is
played only in that fallback. The script records the sample. It does not edit
the lock.

Gladion is Crimson Invasion 95. Look at your face-down Prize cards and put 1
of them into your hand. Then shuffle this Gladion into the remaining Prize
cards. If it was not played from the hand, it does nothing. Doll takes Life
Dew when that one copy is prized, then a Pokémon whose copies are all prized,
then Slumbering Forest when that stadium is not already reachable. A Darkness
Energy, a replayable doll, Battle Cage, Energy Search, Cursed Shovel, a Puzzle
of Time that completes a pair, Switch, or Handiwork is next, and only when no
copy is reachable. The card that comes to hand is played on that same turn.

Seed 20261217. 400 games a seat. Both seats. Each cell starts at
random.Random(20261217). Weights are this lock's loss rates, before any
Gladion. Later games use the foes whose weights reach 90%. Parked foes stay at
the stored start rate.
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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.engine.effects import parse_trainer_effects
from app.engine.game import GameResult, play_game
from app.engine.legality import copy_violations
from app.engine.models import deck_archived_for_presets, default_rule_presets_for, standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed import LIST_KEYS, load_seed_payload
from app.seed_data import (
    IRON_THORNS_NAMES,
    SET_A_NAMES,
    SET_B_NAMES,
    SET_C60_NAMES,
    SET_C_NAMES,
    SET_D60_NAMES,
    SET_D_NAMES,
    SET_E_NAMES,
    SET_F_NAMES,
    SET_G30_NAMES,
    SET_G_NAMES,
    SET_H_NAMES,
    SET_KECLEON_NAMES,
    SET_L60_NAMES,
    SET_M60_NAMES,
    SET_MILL_NAMES,
    SET_ROAST_NAMES,
    SET_ROAST_TWO_FOREST_NAMES,
    SET_S60_NAMES,
    SET_S_NAMES,
    SET_SPARE_NAMES,
    SET_STARMIE60_NAMES,
    SET_T60_NAMES,
    SET_T_META_NAMES,
    SET_T_NAMES,
    SET_T_UNL_NAMES,
    build_fallback_deck,
    build_g30_deck,
    build_kecleon_deck,
    build_mill_deck,
    build_roast_deck,
    build_roast_two_forest_deck,
    fallback_named,
)

SEED = 20261217
GAMES = 400
WORKERS = int(os.environ.get("DOLL_GLADION_WORKERS", str(os.cpu_count() or 2)))
INCOMING = "Gladion"
COPY_CAP = 4
SUBJECT = "doll"
ENGINE_TAG = "gladion-cri95-snorlax-all"
GLADION = (
    "Look at your face-down Prize cards and put 1 of them into your hand. "
    "Then, shuffle this Gladion into your remaining Prize cards and put them back face down. "
    "If you didn't play this Gladion from your hand, it does nothing."
)

HERE = Path(__file__).resolve().parent
PARTIAL = HERE / "set-doll-gladion-partial.jsonl"
DEST = HERE / "set-doll-gladion.json"
MD_DEST = HERE / "set-doll-gladion.md"
ELAPSED_STAMP = Path("/tmp/set-doll-gladion-elapsed")

# The locked list when this search started. Gladion is not in it.
# The lock moved to one Gladion and two Igglybuff after this sample.
SEARCH_START = (
    ["Igglybuff"] * 3
    + ["Mime Jr."] * 2
    + ["Slumbering Forest"] * 2
    + ["Battle Cage"] * 3
    + ["Manaphy"]
    + ["Switch"]
    + ["Sableye"] * 2
    + ["Darkness Energy"] * 4
    + ["Energy Search"]
    + ["Puzzle of Time"] * 4
    + ["VS Seeker"] * 4
    + ["Team Rocket's Handiwork"] * 4
    + ["Rescue Carrier"] * 2
    + ["Robo Substitute Team Flare Gear"] * 4
    + ["Lillie's Poké Doll"] * 4
    + ["Snorlax Doll"] * 2
    + ["Cursed Shovel"] * 3
    + ["Life Dew"]
    + ["Nincada"]
    + ["Shedinja"]
    + ["Field Blower"]
    + ["Level Ball"] * 2
    + ["Buddy-Buddy Poffin"] * 2
    + ["Arven"]
    + ["Team Rocket's Petrel"]
    + ["Lillie's Determination"] * 4
)

STRATS = {
    "g": "g",
    "h": "nuzzle",
    "c60": "party",
    "d60": "demolish",
    "s60": "slash",
    "t60": "phantom",
    "t-meta": "phantom",
    "t-unl": "phantom",
    "g30": "celebration",
    "m60": "mew_baby",
    "l60": "aura",
    "mill": "mill",
    "doll": "doll",
    "celebi": "roast",
    "two-forest": "roast",
    "kecleon": "kecleon",
    "starmie": "starmie",
    "thorns": "thorns",
}

_NAMES = {
    "a": ("fallback", SET_A_NAMES),
    "b": ("fallback", SET_B_NAMES),
    "c": ("fallback", SET_C_NAMES),
    "d": ("fallback", SET_D_NAMES),
    "e": ("fallback", SET_E_NAMES),
    "f": ("fallback", SET_F_NAMES),
    "g": ("fallback", SET_G_NAMES),
    "h": ("fallback", SET_H_NAMES),
    "s": ("fallback", SET_S_NAMES),
    "t": ("fallback", SET_T_NAMES),
    "c60": ("fallback", SET_C60_NAMES),
    "d60": ("fallback", SET_D60_NAMES),
    "m60": ("fallback", SET_M60_NAMES),
    "s60": ("fallback", SET_S60_NAMES),
    "t60": ("fallback", SET_T60_NAMES),
    "t-meta": ("fallback", SET_T_META_NAMES),
    "t-unl": ("fallback", SET_T_UNL_NAMES),
    "g30": ("g30", SET_G30_NAMES),
    "l60": ("fallback", SET_L60_NAMES),
    "mill": ("mill", SET_MILL_NAMES),
    "doll": ("doll", SEARCH_START),
    "celebi": ("celebi", SET_ROAST_NAMES),
    "two-forest": ("two-forest", SET_ROAST_TWO_FOREST_NAMES),
    "kecleon": ("kecleon", SET_KECLEON_NAMES),
    "spare": ("fallback", SET_SPARE_NAMES),
}

EVENT_KEYS = (
    "puzzle_retrieve",
    "puzzle_pair",
)

_KNOWN_KINDS = (
    "prizes",
    "empty",
    "foe_empty",
    "decked",
    "foe_decked",
    "no_basic",
    "foe_no_basic",
    "turn_prizes",
    "turn_hp",
    "tie",
)


def _kind(result: GameResult, seat: str) -> str:
    reason = result.reason or ""
    if result.winner == "tie" or reason == "turn limit":
        return "tie"
    if reason.endswith("had no Basic Pokémon") or reason.endswith("had no playable Pokémon"):
        who = reason.split()[0]
        return "no_basic" if who == seat else "foe_no_basic"
    if reason == "took all prize cards":
        return "prizes"
    if reason == "opponent has no Pokémon in play":
        return "empty" if result.winner != seat else "foe_empty"
    if reason.endswith("decked out"):
        who = reason.split()[0]
        return "decked" if who == seat else "foe_decked"
    if reason == "more prizes at turn limit":
        return "turn_prizes"
    if reason == "more remaining HP at turn limit":
        return "turn_hp"
    return reason or "other"


def _one_card(name: str):
    if name == "Cleffa":
        return fallback_named("cleffa hgss")
    if name == "Mime Jr.":
        return fallback_named("mime jr. col")
    if name == "Igglybuff":
        return fallback_named("igglybuff sleepy")
    return fallback_named(name)


def _subject_cards(names: list[str] | tuple[str, ...]):
    return [_one_card(name) for name in names]


def _cards_for(builder: str, names):
    if builder == "g30":
        return build_g30_deck()
    if builder == "mill":
        return build_mill_deck()
    if builder == "doll":
        return _subject_cards(names)
    if builder == "celebi":
        return build_roast_deck()
    if builder == "two-forest":
        return build_roast_two_forest_deck()
    if builder == "kecleon":
        return build_kecleon_deck()
    return build_fallback_deck(list(names))


def starting_list() -> list[str]:
    names = list(SEARCH_START)
    expected = {
        "Darkness Energy": 4,
        "Slumbering Forest": 2,
        "Battle Cage": 3,
        "Energy Search": 1,
        "Team Rocket's Petrel": 1,
        "Arven": 1,
        "Life Dew": 1,
        "Lillie's Determination": 4,
        INCOMING: 0,
        "Cleffa": 0,
        "Smoochum": 0,
        "Crushing Hammer": 0,
        "Swablu": 0,
    }
    bad = {name: names.count(name) for name, count in expected.items() if names.count(name) != count}
    if len(names) != 60 or bad:
        raise SystemExit(f"start is {len(names)} cards, off {bad}")
    return names


def _check_list(names: list[str]) -> None:
    pile = _subject_cards(names)
    if len(pile) != 60:
        raise SystemExit(f"list has {len(pile)} cards")
    bad = copy_violations(pile, standard_60_rules())
    if bad:
        raise SystemExit(f"list is illegal: {bad}")


def add_one(base: list[str], cut: str) -> list[str] | None:
    """One Gladion in place of one copy of cut."""
    if cut == INCOMING or base.count(cut) < 1 or base.count(INCOMING) >= COPY_CAP:
        return None
    names = list(base)
    names.remove(cut)
    names.append(INCOMING)
    if len(names) != 60:
        return None
    bad = copy_violations(_subject_cards(names), standard_60_rules())
    if bad:
        return None
    return names


def printed(name: str) -> str:
    card = _one_card(name)
    bits: list[str] = []
    text = " ".join((card.text or "").split())
    if text:
        bits.append(text)
    for abi in card.abilities:
        line = " ".join((abi.text or "").split())
        if line and line not in text:
            bits.append(f"{abi.name}: {line}")
    for atk in card.attacks:
        line = " ".join((atk.text or "").split())
        cost = "".join(atk.cost or [])
        damage = "" if not atk.damage else str(atk.damage)
        head = atk.name
        if cost:
            head += f" [{cost}]"
        if damage:
            head += f" {damage}"
        if line:
            bits.append(f"{head}: {line}".strip())
        elif atk.name:
            bits.append(head.strip())
    if not bits and card.is_energy:
        return f"Basic {card.energy_type or ''} Energy."
    return " ".join(bits) if bits else card.name


def discover() -> dict:
    payload = load_seed_payload()
    foes = []
    archived = []
    short = []
    not_list = []
    for key in LIST_KEYS:
        blob = payload.get(key) or {}
        if key not in _NAMES:
            raise SystemExit(f"live key {key} has no builder")
        builder, names = _NAMES[key]
        deck_id = blob.get("id") or f"seed-{key}"
        label = blob.get("name") or key
        kind = blob.get("kind")
        presets = default_rule_presets_for(deck_id)
        if blob.get("archived") is None:
            is_archived = deck_archived_for_presets(presets)
        else:
            is_archived = bool(blob.get("archived"))
        try:
            built = _cards_for(builder, names)
            count = len(built)
            err = None
        except Exception as exc:
            built = None
            count = len(blob.get("cards") or [])
            err = str(exc)
        row = {
            "key": key,
            "label": label,
            "id": deck_id,
            "kind": kind,
            "cards": count,
            "presets": list(presets),
            "archived": is_archived,
            "error": err,
        }
        if kind != "list":
            not_list.append(row)
            continue
        if is_archived:
            archived.append(row)
            continue
        if built is None:
            raise SystemExit(f"{key} did not build: {err}")
        if count != 60:
            short.append(row)
            continue
        strat = STRATS.get(key)
        if not strat:
            raise SystemExit(f"no strategy plays live 60 {key} ({label})")
        bad = copy_violations(built, standard_60_rules())
        if bad:
            raise SystemExit(f"{key} is illegal under standard 60: {bad}")
        foes.append(
            {
                "key": key,
                "label": label,
                "id": deck_id,
                "strategy": strat,
                "builder": builder,
                "names": tuple(names),
                "cards": count,
            }
        )
    have = {tuple(sorted(card.name for card in _cards_for(foe["builder"], foe["names"]))) for foe in foes}
    for key, label, names, strat in (
        ("starmie", "Mega Starmie", SET_STARMIE60_NAMES, "starmie"),
        ("thorns", "Iron Thorns", IRON_THORNS_NAMES, "thorns"),
    ):
        built = _cards_for("fallback", names)
        sig = tuple(sorted(card.name for card in built))
        if sig in have:
            continue
        if len(built) != 60:
            raise SystemExit(f"{key} has {len(built)} cards")
        bad = copy_violations(built, standard_60_rules())
        if bad:
            raise SystemExit(f"{key} is illegal under standard 60: {bad}")
        foes.append(
            {
                "key": key,
                "label": label,
                "id": key,
                "strategy": strat,
                "builder": "fallback",
                "names": tuple(names),
                "cards": 60,
            }
        )
        have.add(sig)
    spare = payload.get("spare") or {}
    if spare:
        presets = default_rule_presets_for(spare.get("id") or "seed-spare")
        not_list.append(
            {
                "key": "spare",
                "label": spare.get("name") or "Spare Cards",
                "id": spare.get("id") or "seed-spare",
                "kind": spare.get("kind") or "spare",
                "cards": len(spare.get("cards") or []),
                "presets": list(presets),
                "archived": deck_archived_for_presets(presets) if spare.get("archived") is None else bool(spare.get("archived")),
                "error": None,
            }
        )
    return {"foes": foes, "archived": archived, "short": short, "not_list": not_list}


def _cache_key(names: tuple[str, ...], foe_key: str, seat: str) -> str:
    return f"{SEED}|{GAMES}|{seat}|{foe_key}|{'/'.join(names)}"


def _load_cache() -> dict[str, dict]:
    found: dict[str, dict] = {}
    if not PARTIAL.exists():
        return found
    for line in PARTIAL.read_text().splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("engine") != ENGINE_TAG:
            continue
        found[row["key"]] = row["cell"]
    return found


def _append(key: str, cell: dict) -> None:
    with PARTIAL.open("a") as handle:
        handle.write(json.dumps({"key": key, "cell": cell, "engine": ENGINE_TAG}) + "\n")
        handle.flush()


def _run(names: tuple[str, ...], foe: dict, seat: str, games: int, seed: int) -> dict:
    subject = _subject_cards(names)
    other = _cards_for(foe["builder"], foe["names"])
    if seat == "a":
        cards_a, cards_b = subject, other
        strat_a, strat_b = SUBJECT, foe["strategy"]
    else:
        cards_a, cards_b = other, subject
        strat_a, strat_b = foe["strategy"], SUBJECT
    rules = standard_60_rules()
    spec_a = StrategySpec.from_dict(strat_a)
    spec_b = StrategySpec.from_dict(strat_b)
    rng = random.Random(seed)
    wins = 0
    events: Counter[str] = Counter()
    reasons: Counter[str] = Counter()
    for _ in range(games):
        result = play_game(cards_a, cards_b, rules, spec_a, spec_b, rng)
        if result.winner == seat:
            wins += 1
        ev = result.events or {}
        for key in EVENT_KEYS:
            events[key] += int(ev.get(f"{key}_{seat}", 0))
        events["gladion"] += int(ev.get(f"gladion_{seat}", 0))
        events["handiwork"] += int(ev.get("handiwork", 0))
        events["proxy_play"] += int(ev.get("proxy_play", 0))
        events["slumbering_forest"] += int(ev.get("slumbering_forest", 0))
        prefix = f"gladion_into_{seat}:"
        for key, value in ev.items():
            if key.startswith(prefix):
                events["into:" + key[len(prefix) :]] += int(value)
        reasons[_kind(result, seat)] += 1
    return {"wins": wins, "games": games, "events": dict(events), "reasons": dict(reasons)}


def _evaluate(names: list[str], foes: list[dict], cache: dict[str, dict], label: str) -> dict[str, dict]:
    frozen = tuple(names)
    out: dict[str, dict] = {}
    jobs = []
    for foe in foes:
        for seat in ("a", "b"):
            key = _cache_key(frozen, foe["key"], seat)
            cached = cache.get(key)
            if cached is not None:
                out.setdefault(foe["key"], {})[seat] = cached
                continue
            jobs.append((foe, seat, key))
    print(f"{label}: {len(jobs)} cells to play, {GAMES} games", flush=True)
    if not jobs:
        return out
    started = time.perf_counter()
    workers = max(1, min(WORKERS, len(jobs)))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(_run, frozen, foe, seat, GAMES, SEED): (foe["key"], seat, key) for foe, seat, key in jobs
        }
        done = 0
        total = len(futures)
        for fut in as_completed(futures):
            foe_key, seat, key = futures[fut]
            cell = fut.result()
            cache[key] = cell
            _append(key, cell)
            out.setdefault(foe_key, {})[seat] = cell
            done += 1
            if done == total or done % 4 == 0:
                elapsed = time.perf_counter() - started
                left = (total - done) * elapsed / done
                print(
                    f"  {done}/{total} {foe_key} seat {seat} {cell['wins']}/{GAMES} ~{left / 60:.1f} min",
                    flush=True,
                )
    return out


def _mean(pair: dict) -> float:
    return (pair["a"]["wins"] + pair["b"]["wins"]) / (pair["a"]["games"] + pair["b"]["games"])


def _seat_var(cell: dict) -> float:
    games = cell["games"]
    p = cell["wins"] / games
    return p * (1.0 - p) / games


def _weights(cells: dict[str, dict]) -> dict[str, float]:
    raw = {foe: max(1e-6, 1.0 - _mean(pair)) for foe, pair in cells.items()}
    total = sum(raw.values())
    return {foe: value / total for foe, value in raw.items()}


def _active_set(weights: dict[str, float]) -> tuple[list[str], list[str]]:
    ranked = sorted(weights, key=lambda foe: (-weights[foe], foe))
    active: list[str] = []
    cum = 0.0
    for foe in ranked:
        active.append(foe)
        cum += weights[foe]
        if cum + 1e-9 >= 0.90:
            break
    parked = [foe for foe in ranked if foe not in active]
    return active, parked


def _view(active_cells: dict[str, dict], parked_cells: dict[str, dict]) -> dict[str, dict]:
    merged = {foe: pair for foe, pair in parked_cells.items()}
    merged.update(active_cells)
    return merged


def _rate(view: dict[str, dict], weights: dict[str, float]) -> float:
    return sum(weights[foe] * _mean(view[foe]) for foe in weights)


def _se(view: dict[str, dict], weights: dict[str, float]) -> float:
    var = 0.0
    for foe, weight in weights.items():
        pair = view[foe]
        var += (weight**2) * (_seat_var(pair["a"]) + _seat_var(pair["b"])) / 4
    return math.sqrt(var)


def _gap_se(before: dict[str, dict], after: dict[str, dict], weights: dict[str, float], active: list[str]) -> float:
    var = 0.0
    for foe in active:
        weight = weights[foe]
        left = before[foe]
        right = after[foe]
        var += (weight**2) * (
            (_seat_var(left["a"]) + _seat_var(left["b"]) + _seat_var(right["a"]) + _seat_var(right["b"])) / 4
        )
    return math.sqrt(var)


def _unweighted(view: dict[str, dict], weights: dict[str, float]) -> float:
    foes = list(weights)
    return sum(_mean(view[foe]) for foe in foes) / len(foes)


def _worst(view: dict[str, dict], weights: dict[str, float]) -> tuple[float, str]:
    rows = [(_mean(view[foe]), foe) for foe in weights]
    rate, foe = min(rows, key=lambda row: (row[0], row[1]))
    return rate, foe


def _share(view: dict[str, dict], weights: dict[str, float], bucket: str, field: str) -> float:
    total = 0.0
    for foe, weight in weights.items():
        pair = view[foe]
        seats = []
        for seat in ("a", "b"):
            cell = pair[seat]
            seats.append(cell[field].get(bucket, 0) / cell["games"])
        total += weight * (sum(seats) / 2)
    return total


def _event(view: dict[str, dict], weights: dict[str, float], key: str) -> float:
    return _share(view, weights, key, "events")


def _pct(value: float) -> str:
    return f"{100 * value:.2f}%"


def _pp(value: float) -> str:
    sign = "+" if value > 0 else ""
    return f"{sign}{100 * value:.2f} pp"


def _ratio(gap: float, gap_se: float) -> str:
    if gap_se <= 0:
        return "n/a"
    return f"{gap / gap_se:.2f}"


def _num(value: float) -> str:
    return f"{value:.2f}"


def _dump(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def _public_cell(cell: dict) -> dict:
    return {
        "wins": cell["wins"],
        "games": cell["games"],
        "wr": cell["wins"] / cell["games"],
        "events": cell["events"],
        "reasons": cell["reasons"],
    }


def _row_metrics(view, weights, active, start_view, prev_view) -> dict:
    weighted = _rate(view, weights)
    return {
        "weighted": weighted,
        "se": _se(view, weights),
        "unweighted": _unweighted(view, weights),
        "worst": _worst(view, weights)[0],
        "worst_foe": _worst(view, weights)[1],
        "delta_start": weighted - _rate(start_view, weights),
        "delta_prev": weighted - _rate(prev_view, weights),
        "gap_se_start": _gap_se(start_view, view, weights, active),
        "gap_se_prev": _gap_se(prev_view, view, weights, active),
        "forest": _event(view, weights, "slumbering_forest"),
        "gladion": _event(view, weights, "gladion"),
        "handiwork": _event(view, weights, "handiwork"),
        "dolls": _event(view, weights, "proxy_play"),
        "puzzle": _event(view, weights, "puzzle_retrieve"),
        "puzzle_pair": _event(view, weights, "puzzle_pair"),
    }


def _step_key(row: dict) -> tuple:
    return (-row["weighted"], -row["worst"], -row["copies_before"], row["cut"])


def _choose_cut(rows: list[dict]) -> tuple[dict, str]:
    """First non-悖论提升 in rate order, else the largest 正向提升 minus 负向提升."""
    ordered = sorted(rows, key=_step_key)
    finished = [row for row in ordered if row.get("paradox_finished")]
    plain = [row for row in finished if not row["paradox"]]
    if plain:
        return plain[0], "first"
    if finished:
        return min(finished, key=lambda row: (-(row["forward"] - row["reverse"]),) + _step_key(row)), "net"
    return ordered[0], "unfinished"


def _contrib(before, after, weights, active, labels, limit: int = 3) -> tuple[list[str], list[str]]:
    rows = []
    for foe in active:
        delta = _mean(after[foe]) - _mean(before[foe])
        rows.append((weights[foe] * delta, foe, delta))
    up = sorted((row for row in rows if row[0] > 0), key=lambda row: row[0], reverse=True)[:limit]
    down = sorted((row for row in rows if row[0] < 0), key=lambda row: row[0])[:limit]
    return (
        [f"{labels[foe]} { _pp(delta) } (contribution {_pp(part)})" for part, foe, delta in up],
        [f"{labels[foe]} { _pp(delta) } (contribution {_pp(part)})" for part, foe, delta in down],
    )


def _into_line(view, weights) -> str:
    keys: set[str] = set()
    for foe in weights:
        for seat in ("a", "b"):
            keys.update(key for key in view[foe][seat]["events"] if key.startswith("into:"))
    rows = [(_event(view, weights, key), key[5:]) for key in keys]
    rows = [row for row in rows if row[0] >= 0.01]
    rows.sort(reverse=True)
    if not rows:
        return "none at 0.01 per game or more"
    return ", ".join(f"{name} {_num(rate)}" for rate, name in rows[:6])


def _reason_parts(cut: str, before, after, start, weights, active, labels, cuts, kept_name: str | None = None) -> str:
    gap_prev = _rate(after, weights) - _rate(before, weights)
    gap_start = _rate(after, weights) - _rate(start, weights)
    se_prev = _gap_se(before, after, weights, active)
    se_start = _gap_se(start, after, weights, active)
    up, down = _contrib(before, after, weights, active, labels)
    by_mean = min(cuts, key=lambda row: (-row["unweighted"], -row["worst"], -row["copies_before"], row["cut"]))
    if kept_name is None:
        kept_name = min(cuts, key=_step_key)["cut"]
    mean_note = (
        f"The unweighted mean would keep −{by_mean['cut']} at {_pct(by_mean['unweighted'])}."
        if by_mean["cut"] != kept_name
        else "The unweighted mean keeps the same cut."
    )
    reason_bits = []
    for bucket in _KNOWN_KINDS:
        before_share = _share(before, weights, bucket, "reasons")
        after_share = _share(after, weights, bucket, "reasons")
        if abs(after_share - before_share) >= 0.005:
            reason_bits.append(f"{bucket} {_pct(before_share)} → {_pct(after_share)}")
    glad_before = _event(before, weights, "gladion")
    glad_after = _event(after, weights, "gladion")
    moved = ", ".join(reason_bits) if reason_bits else "no end-reason bucket moved by 0.5 points"
    start_clear = se_start > 0 and abs(gap_start) >= se_start
    prev_clear = se_prev > 0 and abs(gap_prev) >= se_prev
    if glad_after <= glad_before + 1e-9:
        tie = "The sample does not show Gladion resolving, so that sentence does not explain the rate."
    elif not start_clear and not prev_clear:
        tie = (
            "Gladion resolved more often, and the weighted rate did not move by a combined "
            "standard error against the start or against the previous count."
        )
    else:
        start_dir = "up" if gap_start > 0 else "down"
        prev_dir = "up" if gap_prev > 0 else "down"
        if start_clear and prev_clear:
            rate_line = (
                f"The weighted rate moved {start_dir} against the start and {prev_dir} against the previous count"
            )
        elif start_clear:
            rate_line = (
                f"The weighted rate moved {start_dir} against the start, and it did not move by a "
                "combined standard error against the previous count"
            )
        else:
            rate_line = (
                f"The weighted rate moved {prev_dir} against the previous count, and it did not move by a "
                "combined standard error against the start"
            )
        tie = (
            "Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. "
            f"The prizes it took were {_into_line(after, weights)}. {rate_line}. "
            f"The end reasons that moved are: {moved}."
        )
    counters = (
        f"Gladion {_num(glad_before)} → {_num(glad_after)} per game. "
        f"Prizes taken: {_into_line(after, weights)}. "
        f"Handiwork {_num(_event(before, weights, 'handiwork'))} → {_num(_event(after, weights, 'handiwork'))} per game. "
        f"Doll plays {_num(_event(before, weights, 'proxy_play'))} → {_num(_event(after, weights, 'proxy_play'))} per game. "
        f"Slumbering Forest checks {_num(_event(before, weights, 'slumbering_forest'))} → "
        f"{_num(_event(after, weights, 'slumbering_forest'))} per game. "
        f"The sample has no separate counter for −{cut}."
    )
    return "\n".join(
        [
            f"Gladion: {GLADION}",
            f"Cut, −{cut}: {printed(cut)}",
            (
                f"Against the start the weighted rate moves {_pp(gap_start)} "
                f"({_ratio(gap_start, se_start)} combined standard errors, gap SE {_pct(se_start)}). "
                f"Against the previous count it moves {_pp(gap_prev)} "
                f"({_ratio(gap_prev, se_prev)} combined standard errors, gap SE {_pct(se_prev)})."
            ),
            "Largest gains: " + (", ".join(up) if up else "none") + ".",
            "Largest losses: " + (", ".join(down) if down else "none") + ".",
            mean_note,
            counters,
            "End reasons, weighted: " + (", ".join(reason_bits) if reason_bits else "no bucket moved by 0.5 points or more") + ".",
            tie,
        ]
    )


def _markdown(state: dict) -> str:
    labels = state["labels"]
    lines = [
        "# Doll Gladion, up to four",
        "",
        "The start is the locked Doll 60. Darkness Energy is four. Energy Search is one. "
        "Slumbering Forest is two. Battle Cage is three. Life Dew is one. "
        "Team Rocket's Petrel is one. Gladion is zero. Cleffa, Smoochum, and Crushing Hammer are already gone.",
        "",
        "Each step removes one copy and appends one Gladion, Crimson Invasion 95. "
        "Every other name still in the list is tried as that cut. "
        f"The printed sentence: {GLADION}",
        "The engine parses that sentence as putting the printed count of face-down Prize cards into the hand, "
        "then shuffling this Gladion into the prizes that remain. The last sentence does nothing when Gladion "
        "was not played from the hand. Doll scores the prizes it sees. Life Dew is first, because it is the one copy. "
        "A Pokémon whose every copy is in the prizes is next, then Slumbering Forest when that stadium is not already reachable. "
        "A Darkness Energy, a replayable doll, Battle Cage, Energy Search, Cursed Shovel, a Puzzle of Time that completes a pair, "
        "Switch, or Handiwork follows, and only when no copy is in the hand, the deck, the discard, or play. "
        "The card that comes to hand is played by the same turn: a tool attaches, a Basic is benched, a Stadium is played. "
        "The search records totals of one, two, three, and four Gladion.",
        "",
        "The script records the sample. It does not assign `SET_DOLL_NAMES`.",
        "",
        f"- **Seed**: `{state['seed']}`",
        f"- **Games per seat**: {state['games']}",
        "- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. "
        "Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.",
        "- **Weights**: frozen from this locked start, before any added Gladion. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.",
        f"- **0-copy field**: {', '.join(state['foe_keys'])}",
        f"- **Active set** ({_pct(state['active_weight'])} of the weight): {', '.join(state['active'])}",
        f"- **Parked**: {', '.join(state['parked_keys']) or 'none'}",
        f"- **Archived, no row**: {', '.join(state['archived_keys']) or 'none'}",
        f"- **Archived, not a list**: {', '.join(state.get('spare_keys') or []) or 'none'}",
        f"- **Not 60 cards, no row**: {', '.join(state['short_keys']) or 'none'}",
        f"- **Elapsed**: {state['elapsed_sec']:.1f}s",
        f"- **Complete**: {state['complete']}",
        "",
        "Parked foes keep the locked list's win rate below. They are not replayed.",
        "",
    ]
    if state["parked"]:
        lines.append("| Foe | Weight | Win rate | Seat A | Seat B |")
        lines.append("| :--- | ---: | ---: | ---: | ---: |")
        for row in state["parked"]:
            lines.append(
                f"| {labels[row['key']]} | {_pct(row['weight'])} | {_pct(row['wr'])} | "
                f"{row['a_wins']}/400 | {row['b_wins']}/400 |"
            )
        lines.append("")
    lines += [
        "## Start weights",
        "",
        "| Foe | Win rate | Weight |",
        "| :--- | ---: | ---: |",
    ]
    for key, weight in state["weight_rows"]:
        lines.append(f"| {labels[key]} | {_pct(state['zero_wr'][key])} | {_pct(weight)} |")
    lines += [
        "",
        f"Unweighted mean of the locked start: {_pct(state['zero_mean'])}. "
        f"Worst foe: {labels[state['zero_worst_foe']]} {_pct(state['zero_worst'])}.",
        "",
        "## Path",
        "",
        "Each step keeps the first cut in weighted-rate order that is not a 悖论提升. "
        "When every finished cut is one, the step keeps the largest 正向提升 minus 负向提升. "
        "The next count is played only in that case. The kept cut on this seed sits a little high.",
        "",
        "| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | 正向 | 负向 | 悖论 | Gladion | Handiwork | Dolls | Forest |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |",
        (
            f"| {state['start_copies']} | — | {_pct(state['zero_weighted'])} | {_pct(state['zero_se'])} | {_pct(state['zero_mean'])} | "
            f"{labels[state['zero_worst_foe']]} {_pct(state['zero_worst'])} | +0.00 pp | — | — | — | — | "
            f"{_num(state['zero_gladion'])} | {_num(state['zero_handiwork'])} | {_num(state['zero_dolls'])} | {_num(state['zero_forest'])} |"
        ),
    ]
    for step in state["path"]:
        flag = "yes" if step.get("paradox") else "no"
        if not step.get("paradox_finished", True):
            flag = "unfinished"
        lines.append(
            f"| {step['count']} | {step['cut']} | {_pct(step['weighted'])} | {_pct(step['se'])} | "
            f"{_pct(step['unweighted'])} | {labels[step['worst_foe']]} {_pct(step['worst'])} | {_pp(step['delta_start'])} | "
            f"{_pp(step['delta_prev'])} | {_pp(step.get('forward', 0.0))} | {_pp(step.get('reverse', 0.0))} | {flag} | "
            f"{_num(step['gladion'])} | {_num(step['handiwork'])} | {_num(step['dolls'])} | {_num(step['forest'])} |"
        )
    lines += ["", "## Decision", ""]
    if state["complete"]:
        lines.append(state["decision"])
        lines.append("")
        lines.append("Counts on the kept list:")
        lines.append("")
        for name, copies in state["kept_counts"]:
            lines.append(f"- {name} ×{copies}")
        lines.append("")
    else:
        lines.append(
            "No count yet kept a cut that is not a 悖论提升. "
            "The decision waits for a later count, or for the largest 正向提升 minus 负向提升 at the cap."
        )
        lines.append("")
    for rnd in state["rounds"]:
        lines += [
            f"## Step {rnd['count']}",
            "",
            f"List entering this step: weighted {_pct(rnd['entering'])} ± {_pct(rnd['entering_se'])}. "
            "Each row replaces one copy of that card with Gladion.",
            "",
            "| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | 正向 | 负向 | 悖论 | Gladion | Handiwork | Dolls | Forest |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |",
        ]
        for row in rnd["rows"]:
            flag = "yes" if row.get("paradox") else "no"
            if not row.get("paradox_finished", True):
                flag = "unfinished"
            lines.append(
                f"| {row['cut']} | {row['copies_before']} | {_pct(row['weighted'])} | {_pct(row['se'])} | "
                f"{_pct(row['unweighted'])} | {labels[row['worst_foe']]} {_pct(row['worst'])} | {_pp(row['delta_prev'])} | "
                f"{_pp(row.get('forward', 0.0))} | {_pp(row.get('reverse', 0.0))} | {flag} | "
                f"{_num(row['gladion'])} | {_num(row['handiwork'])} | {_num(row['dolls'])} | {_num(row['forest'])} |"
            )
        lines += ["", rnd["reason"], ""]
        for extra in rnd.get("other_reasons") or []:
            lines += [extra, ""]
    if state.get("kept_foes"):
        lines += [
            "## Foe table at the kept list",
            "",
            "| Foe | A | B | Mean | Δ start | Weight |",
            "| :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in state["kept_foes"]:
            lines.append(
                f"| {labels[row['key']]} | {row['a']}/400 | {row['b']}/400 | {_pct(row['wr'])} | {_pp(row['delta'])} | {_pct(row['weight'])} |"
            )
        lines.append("")
    return "\n".join(lines)


def _write(state: dict) -> None:
    _dump(DEST, json.dumps(state["json"], indent=2) + "\n")
    _dump(MD_DEST, _markdown(state))


def _require_gladion() -> None:
    card = fallback_named(INCOMING)
    if card.text != GLADION:
        raise SystemExit("Gladion is not the printed sentence")
    effects = parse_trainer_effects(card.text)
    if effects != [{"kind": "gladion", "count": 1, "from_hand_only": True}]:
        raise SystemExit(f"the Gladion sentence is not executed: {effects}")


def main() -> None:
    _require_gladion()
    carried = 0.0
    if ELAPSED_STAMP.exists():
        try:
            carried = float(ELAPSED_STAMP.read_text().strip())
        except ValueError:
            carried = 0.0
    started = time.perf_counter() - carried
    field = discover()
    foes = field["foes"]
    labels = {foe["key"]: foe["label"] for foe in foes}
    base = starting_list()
    _check_list(base)
    cache = _load_cache()
    print(f"0-copy foes: {', '.join(foe['key'] for foe in foes)}", flush=True)
    zero_cells = _evaluate(base, foes, cache, "0-copy")
    weights = _weights(zero_cells)
    active, parked = _active_set(weights)
    active_foes = [foe for foe in foes if foe["key"] in active]
    parked_cells = {key: zero_cells[key] for key in parked}
    zero_view = _view(zero_cells, {})
    active_weight = sum(weights[key] for key in active)
    print(
        f"active {active} weight {active_weight:.3f}; parked {parked}",
        flush=True,
    )
    path = []
    rounds = []
    current = list(base)
    current_view = zero_view
    start_copies = base.count(INCOMING)
    best = {
        "count": start_copies,
        "weighted": _rate(zero_view, weights),
        "names": list(base),
        "view": zero_view,
        "choice": "start",
        "net": float("-inf"),
        "forward": 0.0,
        "reverse": 0.0,
        "paradox_note": "The kept list is the start, so there is no reverse cut. That is not a 悖论提升.",
    }
    views_by_count = {start_copies: zero_view}
    _publish(
        started, field, labels, weights, active, parked, zero_cells, zero_view,
        path, rounds, best, zero_view, complete=False, active_weight=active_weight, cache=cache,
        start_copies=start_copies,
    )

    for count in range(start_copies + 1, COPY_CAP + 1):
        rows = []
        entering = _rate(current_view, weights)
        entering_se = _se(current_view, weights)
        options = []
        for cut in sorted(set(current)):
            names = add_one(current, cut)
            if names is None:
                continue
            options.append((cut, names))
        print(f"copy {count}: {len(options)} cuts", flush=True)
        measured = []
        for cut, names in options:
            cells = _evaluate(names, active_foes, cache, f"{count} −{cut}")
            view = _view(cells, parked_cells)
            metrics = _row_metrics(view, weights, active, zero_view, current_view)
            rev = _reverse_score(view, current_view, set(parked), labels)
            row = {
                "cut": cut,
                "copies_before": current.count(cut),
                "names": names,
                "forward": metrics["delta_prev"],
                "reverse": rev["reverse"],
                "net": metrics["delta_prev"] - rev["reverse"],
                "paradox": rev["paradox"],
                "paradox_finished": rev["finished"],
                "paradox_note": rev["note"],
                **metrics,
            }
            rows.append(row)
            measured.append((row, view))
        rows.sort(key=_step_key)
        winner, how = _choose_cut(rows)
        winner_view = next(view for row, view in measured if row is winner)
        other_reasons = []
        for row, view in measured:
            if row["cut"] == winner["cut"]:
                continue
            gap = row["weighted"] - entering
            gap_se = row["gap_se_prev"]
            if gap_se > 0 and abs(gap) / gap_se >= 1:
                other_reasons.append(
                    f"−{row['cut']} moves {_pp(gap)} "
                    f"against the list entering this step, {_ratio(gap, gap_se)} combined standard errors. "
                    + _reason_parts(
                        row["cut"], current_view, view, zero_view, weights, active, labels, rows, winner["cut"]
                    )
                )
        if how == "first":
            choice = (
                f"Kept −{winner['cut']} because it is the first cut in weighted-rate order "
                "that is not a 悖论提升."
            )
        elif how == "net":
            choice = (
                f"Every finished cut is a 悖论提升. Kept −{winner['cut']} "
                f"with the largest 正向提升 minus 负向提升, {_pp(winner['net'])}."
            )
        else:
            choice = (
                f"No reverse check finished. −{winner['cut']} leads the weighted-rate order, "
                "and this count does not choose the list. The next count is not played."
            )
        reason = (
            f"{choice} Gladion at {_pct(winner['weighted'])} "
            f"(正向提升 {_pp(winner['forward'])}, 负向提升 {_pp(winner['reverse'])}, "
            f"{_pp(winner['delta_prev'])} against the previous count, "
            f"{_ratio(winner['delta_prev'], winner['gap_se_prev'])} combined standard errors).\n\n"
            + winner["paradox_note"]
            + "\n\n"
            + _reason_parts(
                winner["cut"], current_view, winner_view, zero_view, weights, active, labels, rows, winner["cut"]
            )
        )
        step = {
            "count": count,
            "cut": winner["cut"],
            "names": winner["names"],
            "choice": how,
            **{key: winner[key] for key in winner if key not in {"cut", "names", "copies_before", "paradox_note"}},
        }
        path.append(step)
        rounds.append(
            {
                "count": count,
                "entering": entering,
                "entering_se": entering_se,
                "rows": [
                    {key: value for key, value in row.items() if key not in {"names", "paradox_note"}}
                    for row in rows
                ],
                "reason": reason,
                "other_reasons": other_reasons,
            }
        )
        if how in {"first", "net"}:
            current = list(winner["names"])
            current_view = winner_view
            views_by_count[count] = winner_view
        if how == "first" or (
            how == "net" and winner["net"] > best.get("net", float("-inf")) and best.get("choice") != "first"
        ):
            best = {
                "count": count,
                "weighted": winner["weighted"],
                "names": list(winner["names"]),
                "view": winner_view,
                "choice": how,
                "net": winner["net"],
                "forward": winner["forward"],
                "reverse": winner["reverse"],
                "paradox_note": winner["paradox_note"],
            }
        done = how in {"first", "unfinished"} or count == COPY_CAP
        _publish(
            started, field, labels, weights, active, parked, zero_cells, zero_view,
            path, rounds, best, best["view"],
            complete=done, active_weight=active_weight, cache=cache, start_copies=start_copies,
        )
        print(
            f"copy {count} kept −{winner['cut']} at {winner['weighted']:.4f} ({how})",
            flush=True,
        )
        if done:
            print(f"kept count {best['count']} at {best['weighted']:.4f}", flush=True)
            return

    _publish(
        started, field, labels, weights, active, parked, zero_cells, zero_view,
        path, rounds, best, best["view"], complete=True, active_weight=active_weight, cache=cache,
        start_copies=start_copies, views_by_count=views_by_count,
    )
    print(f"kept count {best['count']} at {best['weighted']:.4f}", flush=True)


def _reverse_score(candidate_view, previous_view, parked, labels) -> dict:
    """负向提升 of putting the cut card back, on the candidate's own loss weights.

    Parked foes are in the weight vector at the stored start rate. If one of
    them lands in the 90% prefix, the check is not finished: that foe has no
    cell on this list. A prefix made only of foes played on both lists is
    finished, and it says the parked foes are left out.
    """
    both = [foe for foe in candidate_view if foe in previous_view]
    played = [foe for foe in both if foe not in parked]
    if not played:
        return {
            "finished": False,
            "paradox": False,
            "reverse": 0.0,
            "note": "No foe was played on both lists, so the reverse check is not finished.",
        }
    raw = {foe: max(1e-6, 1.0 - _mean(candidate_view[foe])) for foe in both}
    total = sum(raw.values())
    weights = {foe: value / total for foe, value in raw.items()}
    ranked = sorted(weights, key=lambda foe: (-weights[foe], foe))
    chosen: list[str] = []
    covered = 0.0
    for foe in ranked:
        if covered >= 0.90 and chosen:
            break
        chosen.append(foe)
        covered += weights[foe]
    promoted = [foe for foe in chosen if foe in parked]
    if promoted:
        names = ", ".join(labels.get(foe, foe) for foe in promoted)
        return {
            "finished": False,
            "paradox": False,
            "reverse": 0.0,
            "note": (
                f"This vector pulls {names} into its 90% prefix without a cell on this list, "
                "so the reverse check is not finished."
            ),
        }
    hybrid = {foe: previous_view[foe] if foe in chosen else candidate_view[foe] for foe in both}
    kept_rate = _rate(candidate_view, weights)
    reverse_rate = _rate(hybrid, weights)
    gap = reverse_rate - kept_rate
    gap_se = _gap_se(candidate_view, hybrid, weights, chosen)
    up, down = _contrib(candidate_view, hybrid, weights, chosen, labels)
    left_out = [foe for foe in ranked if foe not in chosen]
    parked_left = [foe for foe in parked if foe in both]
    parked_note = ", ".join(labels.get(foe, foe) for foe in parked_left) if parked_left else "none"
    note = (
        f"悖论提升 check. 负向提升 is {_pp(gap)}. "
        f"Weights are the loss rates of this list. The 90% prefix is the {len(played)} foes "
        f"played on both lists and leaves out the parked foes: {parked_note}. "
        f"This list scores {_pct(kept_rate)} and the reverse list scores {_pct(reverse_rate)} "
        f"({_pp(gap)}, gap SE {_pct(gap_se)}, {_ratio(gap, gap_se)} combined standard errors). "
        f"The 90% prefix covers {_pct(covered)}: {', '.join(labels.get(foe, foe) for foe in chosen)}. "
        f"Largest reverse gains: {', '.join(up) if up else 'none'}. "
        f"Largest reverse losses: {', '.join(down) if down else 'none'}."
    )
    if left_out:
        note += " Foes outside that prefix stay at this list's rate: " + ", ".join(labels.get(foe, foe) for foe in left_out) + "."
    if gap > 0:
        note += " The reverse rate is higher, so this cut is a 悖论提升."
    else:
        note += " The reverse rate is not higher, so this cut is not a 悖论提升."
    return {"finished": True, "paradox": gap > 0, "reverse": gap, "note": note}


def _publish(
    started, field, labels, weights, active, parked, zero_cells, zero_view, path, rounds, best, kept_view,
    complete, active_weight, cache, start_copies=1, views_by_count=None,
):
    elapsed = time.perf_counter() - started
    ELAPSED_STAMP.write_text(f"{elapsed}\n")
    ranked = sorted(weights, key=lambda foe: (-weights[foe], foe))
    zero_worst, zero_worst_foe = _worst(zero_view, weights)
    parked_rows = []
    for key in parked:
        pair = zero_cells[key]
        parked_rows.append(
            {
                "key": key,
                "weight": weights[key],
                "wr": _mean(pair),
                "a_wins": pair["a"]["wins"],
                "b_wins": pair["b"]["wins"],
            }
        )
    kept_counts = sorted(Counter(best["names"]).items(), key=lambda item: (-item[1], item[0]))
    kept_foes = []
    for key in ranked:
        pair = kept_view[key]
        kept_foes.append(
            {
                "key": key,
                "a": pair["a"]["wins"],
                "b": pair["b"]["wins"],
                "wr": _mean(pair),
                "delta": _mean(pair) - _mean(zero_view[key]),
                "weight": weights[key],
            }
        )
    gains = [(step["count"], step["delta_start"]) for step in path]
    higher = ""
    if len(gains) >= 2:
        ordered = sorted(gains, key=lambda item: item[1], reverse=True)
        early = min(gains, key=lambda item: item[0])
        if ordered[0][0] != early[0]:
            higher = (
                f" Count {ordered[0][0]} gained {_pp(ordered[0][1])} over the start, "
                f"more than count {early[0]}'s {_pp(early[1])}."
            )
    steps = [(step["count"], step["delta_prev"]) for step in path]
    if len(steps) >= 2:
        widest = max(steps, key=lambda item: item[1])
        if widest[0] != steps[0][0] and widest[1] > steps[0][1]:
            higher += (
                f" Count {widest[0]}'s step gain {_pp(widest[1])} is larger than "
                f"count {steps[0][0]}'s {_pp(steps[0][1])}."
            )
    probe = None
    if path:
        probe = next((step for step in path if step["count"] == best["count"]), None)
        if probe is None:
            probe = min(path, key=lambda step: (-step["weighted"], step["count"]))
    played = ""
    if probe is not None:
        played = (
            f" Count {probe['count']} played Gladion {_num(probe['gladion'])} times per game. "
            f"The locked start played it {_num(_event(zero_view, weights, 'gladion'))} times per game."
        )
    paradox = " " + best.get("paradox_note", "")
    choice = best.get("choice", "start")
    if choice == "start":
        decision = (
            f"Kept the starting list, {start_copies} Gladion. Weighted {_pct(best['weighted'])}. "
            "No added count had a finished reverse check. "
            "The qualifying cut on this seed sits a little high."
            + played
            + paradox
        )
    elif choice == "first":
        start_rate = _rate(zero_view, weights)
        decision = (
            f"Kept {best['count']} Gladion. "
            f"Weighted {_pct(best['weighted'])} against the locked start at {_pct(start_rate)} "
            f"({_pp(best['weighted'] - start_rate)}). "
            "This is the first cut, in weighted-rate order, that is not a 悖论提升. "
            f"正向提升 {_pp(best.get('forward', 0.0))}, 负向提升 {_pp(best.get('reverse', 0.0))}. "
            "The qualifying cut on this seed sits a little high."
            + played
            + paradox
        )
    else:
        start_rate = _rate(zero_view, weights)
        decision = (
            f"Kept {best['count']} Gladion. "
            f"Weighted {_pct(best['weighted'])} against the locked start at {_pct(start_rate)} "
            f"({_pp(best['weighted'] - start_rate)}). "
            "Every finished cut was a 悖论提升. "
            f"This count has the largest 正向提升 minus 负向提升, {_pp(best.get('net', 0.0))} "
            f"(正向提升 {_pp(best.get('forward', 0.0))}, 负向提升 {_pp(best.get('reverse', 0.0))}). "
            "The qualifying cut on this seed sits a little high."
            + higher
            + played
            + paradox
        )
    state = {
        "seed": SEED,
        "games": GAMES,
        "foe_keys": [foe["key"] for foe in field["foes"]],
        "labels": labels,
        "active": active,
        "active_weight": active_weight,
        "parked_keys": parked,
        "parked": parked_rows,
        "archived_keys": [row["key"] for row in field["archived"]],
        "spare_keys": [
            f"{row['key']} ({row['label']}, {row['cards']} cards)"
            for row in field["not_list"]
            if row.get("archived")
        ],
        "short_keys": [f"{row['key']} ({row['cards']})" for row in field["short"]],
        "elapsed_sec": elapsed,
        "complete": complete,
        "weight_rows": [(key, weights[key]) for key in ranked],
        "zero_wr": {key: _mean(zero_view[key]) for key in weights},
        "zero_weighted": _rate(zero_view, weights),
        "zero_se": _se(zero_view, weights),
        "zero_mean": _unweighted(zero_view, weights),
        "zero_worst": zero_worst,
        "zero_worst_foe": zero_worst_foe,
        "start_copies": start_copies,
        "printed": printed(INCOMING),
        "zero_forest": _event(zero_view, weights, "slumbering_forest"),
        "zero_gladion": _event(zero_view, weights, "gladion"),
        "zero_handiwork": _event(zero_view, weights, "handiwork"),
        "zero_dolls": _event(zero_view, weights, "proxy_play"),
        "path": path,
        "rounds": rounds,
        "decision": decision,
        "kept_counts": kept_counts,
        "kept_foes": kept_foes,
        "json": {},
    }
    state["json"] = {
        "seed": SEED,
        "games": GAMES,
        "incoming": INCOMING,
        "copy_cap": COPY_CAP,
        "subject": SUBJECT,
        "strategy": SUBJECT,
        "complete": complete,
        "elapsed_sec": elapsed,
        "does_not_edit_lock": True,
        "start": "locked Doll 60: four Darkness Energy, one Energy Search, one Life Dew, two Slumbering Forest, one Team Rocket's Petrel, no Gladion",
        "reused": "none",
        "printed": printed(INCOMING),
        "foes": [
            {"key": foe["key"], "label": foe["label"], "cards": foe["cards"], "strategy": foe["strategy"]}
            for foe in field["foes"]
        ],
        "archived": field["archived"],
        "not_list": field["not_list"],
        "short": field["short"],
        "weights": weights,
        "zero_wr": state["zero_wr"],
        "active": active,
        "active_weight": active_weight,
        "parked": parked_rows,
        "path": [{key: value for key, value in step.items() if key != "names"} | {"names": step["names"]} for step in path],
        "rounds": rounds,
        "best_count": best["count"],
        "best_list": best["names"],
        "best_weighted": best["weighted"],
        "decision": decision,
        "cells": {key: _public_cell(cell) for key, cell in sorted(cache.items())},
    }
    _write(state)


if __name__ == "__main__":
    main()
