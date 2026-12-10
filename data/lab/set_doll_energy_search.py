#!/usr/bin/env python3
"""Greedy Energy Search on the locked five-Darkness Doll list.

The start is the five-Darkness list frozen below: five Darkness Energy, no Energy
Search, two Slumbering Forest, no Cleffa, no Smoochum, no Crushing Hammer. The
live lock has since kept one Energy Search in place of one Slumbering Forest.
Each step adds one Energy Search and tries
every other card as that cut. One copy leaves, one Energy Search comes in, and
the list stays 60. The search stops at two. The script records the sample. It
does not edit the lock.

Printed Energy Search: search the deck for a Basic Energy card, reveal it, put
it into the hand, and shuffle. When Sableye cannot pay Junk Hunt, Arven and
Petrel take Energy Search, and VS Seeker takes Arven or Petrel from the discard.

Nincada is Dragons Exalted 10. Dig [Colorless] 10: flip a coin; heads prevents
all effects of attacks, including damage, during the opponent's next turn.
While that Nincada is Active and Dig is unpaid, Darkness Energy attaches to it
before a Benched Sableye.

Seed 20261209. 400 games a seat. Both seats. Each cell starts at
random.Random(20261209). Weights are this start's loss rates, before any
Energy Search. Later games use the foes whose weights reach 90%. Parked foes
stay at the stored start rate. The 20261208 sample used Lost Thunder Fury
Swipes and is not reused. Cells from the Swablu search and from seeds
20261206 and 20261207 are not reused.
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

SEED = 20261209
GAMES = 400
WORKERS = int(os.environ.get("DOLL_ENERGY_SEARCH_WORKERS", str(os.cpu_count() or 2)))
INCOMING = "Energy Search"
COPY_CAP = 2
SUBJECT = "doll"

HERE = Path(__file__).resolve().parent
PARTIAL = HERE / "set-doll-energy-search-dig-partial.jsonl"
DEST = HERE / "set-doll-energy-search.json"
MD_DEST = HERE / "set-doll-energy-search.md"
ELAPSED_STAMP = Path("/tmp/set-doll-energy-search-dig-elapsed")

# The list this sample measured. The live SET_DOLL_NAMES lock now has one
# Energy Search where the second Slumbering Forest was.
SEARCH_START = (
    ["Igglybuff"] * 3
    + ["Mime Jr."] * 2
    + ["Slumbering Forest"] * 2
    + ["Battle Cage"] * 3
    + ["Manaphy"]
    + ["Switch"]
    + ["Sableye"] * 2
    + ["Darkness Energy"] * 5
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
    "energy_search_hit",
    "arven_energy_search",
    "petrel_energy_search",
    "vs_seeker",
    "vs_seeker_arven",
    "vs_seeker_petrel",
    "junk_hunt",
    "darkness_on_sableye",
    "darkness_on_nincada",
    "dig",
    "dig_heads",
    "found_dark",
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
    if (
        len(names) != 60
        or names.count("Darkness Energy") != 5
        or names.count(INCOMING) != 0
        or names.count("Cleffa")
        or names.count("Smoochum")
        or names.count("Crushing Hammer")
        or names.count("Swablu")
    ):
        raise SystemExit(
            f"start is {len(names)} cards, darkness {names.count('Darkness Energy')}, "
            f"energy search {names.count(INCOMING)}"
        )
    return names


def _check_list(names: list[str]) -> None:
    pile = _subject_cards(names)
    if len(pile) != 60:
        raise SystemExit(f"list has {len(pile)} cards")
    bad = copy_violations(pile, standard_60_rules())
    if bad:
        raise SystemExit(f"list is illegal: {bad}")


def add_one(base: list[str], cut: str) -> list[str] | None:
    """One Energy Search in place of one copy of cut."""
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
        found[row["key"]] = row["cell"]
    return found


def _append(key: str, cell: dict) -> None:
    with PARTIAL.open("a") as handle:
        handle.write(json.dumps({"key": key, "cell": cell}) + "\n")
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
    prized = 0
    for _ in range(games):
        result = play_game(cards_a, cards_b, rules, spec_a, spec_b, rng)
        if result.winner == seat:
            wins += 1
        ev = result.events or {}
        for key in EVENT_KEYS:
            if key == "found_dark":
                events[key] += int(ev.get(f"tutor_{seat}:Darkness Energy:energy search", 0))
            else:
                events[key] += int(ev.get(f"{key}_{seat}", 0))
        prize_names = result.prized_a if seat == "a" else result.prized_b
        if any(name == "Darkness Energy" for name in prize_names):
            prized += 1
        reasons[_kind(result, seat)] += 1
    events["darkness_prized_games"] = prized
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
        "search": _event(view, weights, "energy_search_hit"),
        "arven_search": _event(view, weights, "arven_energy_search"),
        "petrel_search": _event(view, weights, "petrel_energy_search"),
        "seeker": _event(view, weights, "vs_seeker"),
        "seeker_arven": _event(view, weights, "vs_seeker_arven"),
        "seeker_petrel": _event(view, weights, "vs_seeker_petrel"),
        "hunt": _event(view, weights, "junk_hunt"),
        "on_sableye": _event(view, weights, "darkness_on_sableye"),
        "on_nincada": _event(view, weights, "darkness_on_nincada"),
        "dig": _event(view, weights, "dig"),
        "dig_heads": _event(view, weights, "dig_heads"),
        "found_dark": _event(view, weights, "found_dark"),
        "prized": _event(view, weights, "darkness_prized_games"),
    }


def _step_key(row: dict) -> tuple:
    return (-row["weighted"], -row["worst"], -row["copies_before"], row["cut"])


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


def _reason_parts(cut: str, before, after, start, weights, active, labels, cuts) -> str:
    gap_prev = _rate(after, weights) - _rate(before, weights)
    gap_start = _rate(after, weights) - _rate(start, weights)
    se_prev = _gap_se(before, after, weights, active)
    se_start = _gap_se(start, after, weights, active)
    up, down = _contrib(before, after, weights, active, labels)
    by_mean = min(cuts, key=lambda row: (-row["unweighted"], -row["worst"], -row["copies_before"], row["cut"]))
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
    search_before = _event(before, weights, "energy_search_hit")
    search_after = _event(after, weights, "energy_search_hit")
    hunt_before = _event(before, weights, "junk_hunt")
    hunt_after = _event(after, weights, "junk_hunt")
    moved = ", ".join(reason_bits) if reason_bits else "no end-reason bucket moved by 0.5 points"
    start_clear = se_start > 0 and abs(gap_start) >= se_start
    prev_clear = se_prev > 0 and abs(gap_prev) >= se_prev
    if search_after <= search_before + 1e-9 and hunt_after <= hunt_before + 1e-9:
        tie = (
            "The sample does not show Energy Search or Junk Hunt resolving more often, "
            "so those sentences do not explain the rate."
        )
    elif not start_clear and not prev_clear:
        tie = (
            "Energy Search or Junk Hunt moved, and the weighted rate did not move by a combined "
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
            "Energy Search puts a Basic Energy from the deck into the hand. "
            "On this list that card is Darkness Energy, which pays Junk Hunt. "
            f"{rate_line}. The end reasons that moved are: {moved}."
        )
    return "\n".join(
        [
            f"Energy Search: {printed('Energy Search')}",
            f"Junk Hunt: {printed('Sableye')}",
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
            (
                f"Energy Search {_num(search_before)} → {_num(search_after)} per game. "
                f"It found Darkness Energy {_num(_event(before, weights, 'found_dark'))} → "
                f"{_num(_event(after, weights, 'found_dark'))}. "
                f"Arven took Energy Search {_num(_event(before, weights, 'arven_energy_search'))} → "
                f"{_num(_event(after, weights, 'arven_energy_search'))}. "
                f"Petrel took Energy Search {_num(_event(before, weights, 'petrel_energy_search'))} → "
                f"{_num(_event(after, weights, 'petrel_energy_search'))}. "
                f"VS Seeker {_num(_event(before, weights, 'vs_seeker'))} → "
                f"{_num(_event(after, weights, 'vs_seeker'))}, "
                f"of which Arven {_num(_event(before, weights, 'vs_seeker_arven'))} → "
                f"{_num(_event(after, weights, 'vs_seeker_arven'))} "
                f"and Petrel {_num(_event(before, weights, 'vs_seeker_petrel'))} → "
                f"{_num(_event(after, weights, 'vs_seeker_petrel'))}. "
                f"Junk Hunt {_num(hunt_before)} → {_num(hunt_after)}. "
                f"Darkness attached to Sableye {_num(_event(before, weights, 'darkness_on_sableye'))} → "
                f"{_num(_event(after, weights, 'darkness_on_sableye'))}. "
                f"Dig {_num(_event(before, weights, 'dig'))} → {_num(_event(after, weights, 'dig'))}. "
                f"Dig heads {_num(_event(before, weights, 'dig_heads'))} → "
                f"{_num(_event(after, weights, 'dig_heads'))}. "
                f"Darkness attached to Nincada {_num(_event(before, weights, 'darkness_on_nincada'))} → "
                f"{_num(_event(after, weights, 'darkness_on_nincada'))}. "
                f"Games with a Darkness Energy prized {_pct(_event(before, weights, 'darkness_prized_games'))} → "
                f"{_pct(_event(after, weights, 'darkness_prized_games'))}."
            ),
            "End reasons, weighted: " + (", ".join(reason_bits) if reason_bits else "no bucket moved by 0.5 points or more") + ".",
            tie,
        ]
    )


def _markdown(state: dict) -> str:
    labels = state["labels"]
    lines = [
        "# Doll Energy Search, up to two",
        "",
        "The start is the five-Darkness list frozen in this file. Cleffa, Smoochum, and Crushing Hammer are already gone. "
        "Darkness Energy is five. Energy Search is zero. Slumbering Forest is two. Nincada is Dragons Exalted 10. "
        "The live lock keeps one Energy Search and one Slumbering Forest.",
        "",
        "Each step removes one copy and appends one Energy Search. Every other name still in the list is tried as that cut. "
        "The printed sentence searches the deck for a Basic Energy card, reveals it, puts it into the hand, and shuffles. "
        "On this list the only Basic Energy is Darkness Energy, which pays Sableye's Junk Hunt. "
        "When that attack is unpaid and the Darkness Energy is still in the deck, Arven's Item and Petrel take Energy Search, "
        "and VS Seeker takes Arven or Petrel from the discard ahead of Handiwork. "
        "Dig is one Colorless for 10. Heads prevents all effects of attacks, including damage, done to Nincada during the opponent's next turn. "
        "While Nincada is Active and Dig is unpaid, that Darkness Energy attaches to Nincada before a Benched Sableye. "
        "The 20261208 sample used Lost Thunder Fury Swipes and is not reused. The search records counts 1 and 2.",
        "",
        "The script records the sample. It does not assign `SET_DOLL_NAMES`.",
        "",
        f"- **Seed**: `{state['seed']}`",
        f"- **Games per seat**: {state['games']}",
        "- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. "
        "Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.",
        "- **Weights**: frozen from this five-Darkness start, before any Energy Search. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.",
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
        "The step keeps the best cut on this seed, so the path sits a little high. "
        "A later count is built on the list that just added a copy, including when that count is below the one before it.",
        "",
        "| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye | Dig | Heads |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        (
            f"| 0 | — | {_pct(state['zero_weighted'])} | {_pct(state['zero_se'])} | {_pct(state['zero_mean'])} | "
            f"{labels[state['zero_worst_foe']]} {_pct(state['zero_worst'])} | +0.00 pp | — | "
            f"{_num(state['zero_search'])} | {_num(state['zero_arven'])} | {_num(state['zero_petrel'])} | "
            f"{_num(state['zero_hunt'])} | {_num(state['zero_on_sableye'])} | "
            f"{_num(state['zero_dig'])} | {_num(state['zero_dig_heads'])} |"
        ),
    ]
    for step in state["path"]:
        lines.append(
            f"| {step['count']} | {step['cut']} | {_pct(step['weighted'])} | {_pct(step['se'])} | "
            f"{_pct(step['unweighted'])} | {labels[step['worst_foe']]} {_pct(step['worst'])} | {_pp(step['delta_start'])} | "
            f"{_pp(step['delta_prev'])} | {_num(step['search'])} | {_num(step['arven_search'])} | "
            f"{_num(step['petrel_search'])} | {_num(step['hunt'])} | {_num(step['on_sableye'])} | "
            f"{_num(step['dig'])} | {_num(step['dig_heads'])} |"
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
        lines.append("The cap is not finished. The decision waits until every count has a row.")
        lines.append("")
    for rnd in state["rounds"]:
        lines += [
            f"## Step {rnd['count']}",
            "",
            f"List entering this step: weighted {_pct(rnd['entering'])} ± {_pct(rnd['entering_se'])}. "
            "Each row replaces one copy of that card with Energy Search.",
            "",
            "| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye | Dig | Heads |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in rnd["rows"]:
            lines.append(
                f"| {row['cut']} | {row['copies_before']} | {_pct(row['weighted'])} | {_pct(row['se'])} | "
                f"{_pct(row['unweighted'])} | {labels[row['worst_foe']]} {_pct(row['worst'])} | {_pp(row['delta_prev'])} | "
                f"{_num(row['search'])} | {_num(row['arven_search'])} | {_num(row['petrel_search'])} | "
                f"{_num(row['hunt'])} | {_num(row['on_sableye'])} | {_num(row['dig'])} | {_num(row['dig_heads'])} |"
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


def smoke() -> None:
    """20 games. Not a keep rule and not written into the sample."""
    names = starting_list()
    _check_list(names)
    one = add_one(names, "Puzzle of Time")
    two = add_one(one, "Puzzle of Time") if one else None
    assert one is not None and two is not None
    _check_list(one)
    _check_list(two)
    field = discover()
    want = {"mill", "d60"}
    foes = [foe for foe in field["foes"] if foe["key"] in want]
    keys = (
        "energy_search_hit",
        "arven_energy_search",
        "petrel_energy_search",
        "vs_seeker_arven",
        "vs_seeker_petrel",
        "junk_hunt",
        "darkness_on_sableye",
        "darkness_on_nincada",
        "dig",
        "dig_heads",
        "found_dark",
    )
    print("smoke 0, 1, and 2 Energy Search on the locked list, cutting Puzzle of Time", flush=True)
    for label, trial in (("0", names), ("1", one), ("2", two)):
        for foe in foes:
            for seat in ("a", "b"):
                cell = _run(tuple(trial), foe, seat, 20, SEED)
                print(
                    f"search={label}",
                    foe["key"],
                    seat,
                    f"{cell['wins']}/20",
                    {key: cell["events"].get(key, 0) for key in keys},
                    flush=True,
                )


def main() -> None:
    if os.environ.get("DOLL_ENERGY_SEARCH_SMOKE"):
        smoke()
        return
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
    best = {"count": 0, "weighted": _rate(zero_view, weights), "names": list(base), "view": zero_view}
    views_by_count = {0: zero_view}
    _publish(
        started, field, labels, weights, active, parked, zero_cells, zero_view,
        path, rounds, best, zero_view, complete=False, active_weight=active_weight, cache=cache,
    )

    for count in range(1, COPY_CAP + 1):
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
            row = {
                "cut": cut,
                "copies_before": current.count(cut),
                "names": names,
                **metrics,
            }
            rows.append(row)
            measured.append((row, view))
        rows.sort(key=_step_key)
        winner = rows[0]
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
                    + _reason_parts(row["cut"], current_view, view, zero_view, weights, active, labels, rows)
                )
        reason = (
            f"Kept −{winner['cut']} for Energy Search at {_pct(winner['weighted'])} "
            f"({_pp(winner['delta_prev'])} against the previous count, "
            f"{_ratio(winner['delta_prev'], winner['gap_se_prev'])} combined standard errors).\n\n"
            + _reason_parts(winner["cut"], current_view, winner_view, zero_view, weights, active, labels, rows)
        )
        step = {
            "count": count,
            "cut": winner["cut"],
            "names": winner["names"],
            **{key: winner[key] for key in winner if key not in {"cut", "names", "copies_before"}},
        }
        path.append(step)
        rounds.append(
            {
                "count": count,
                "entering": entering,
                "entering_se": entering_se,
                "rows": [{key: value for key, value in row.items() if key != "names"} for row in rows],
                "reason": reason,
                "other_reasons": other_reasons,
            }
        )
        current = list(winner["names"])
        current_view = winner_view
        views_by_count[count] = winner_view
        if winner["weighted"] > best["weighted"]:
            best = {"count": count, "weighted": winner["weighted"], "names": list(current), "view": winner_view}
        _publish(
            started, field, labels, weights, active, parked, zero_cells, zero_view,
            path, rounds, best, current_view if best["count"] == count else best["view"],
            complete=False, active_weight=active_weight, cache=cache,
        )
        print(f"copy {count} kept −{winner['cut']} at {winner['weighted']:.4f}", flush=True)

    _publish(
        started, field, labels, weights, active, parked, zero_cells, zero_view,
        path, rounds, best, best["view"], complete=True, active_weight=active_weight, cache=cache,
    )
    print(f"kept count {best['count']} at {best['weighted']:.4f}", flush=True)


def _publish(started, field, labels, weights, active, parked, zero_cells, zero_view, path, rounds, best, kept_view, complete, active_weight, cache):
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
        if ordered[0][0] != 1:
            higher = (
                f" Count {ordered[0][0]} gained {_pp(ordered[0][1])} over the start, "
                f"more than count 1's {_pp(dict(gains).get(1, 0.0))}."
            )
    probe = None
    if path:
        probe = next((step for step in path if step["count"] == best["count"]), None)
        if probe is None:
            probe = min(path, key=lambda step: (-step["weighted"], step["count"]))
    energy = ""
    if probe is not None:
        energy = (
            f" Count {probe['count']} resolved Energy Search {_num(probe['search'])} times per game, "
            f"Arven took it {_num(probe['arven_search'])} times, Petrel took it {_num(probe['petrel_search'])} times, "
            f"and it found Darkness Energy {_num(probe['found_dark'])} times. "
            f"Junk Hunt resolved {_num(probe['hunt'])} times per game and Darkness attached to Sableye "
            f"{_num(probe['on_sableye'])} times. "
            f"Dig resolved {_num(probe['dig'])} times per game and the coin was heads {_num(probe['dig_heads'])} times. "
            f"The locked start resolved Junk Hunt {_num(_event(zero_view, weights, 'junk_hunt'))} times per game, "
            f"attached Darkness to Sableye {_num(_event(zero_view, weights, 'darkness_on_sableye'))} times, "
            f"resolved Dig {_num(_event(zero_view, weights, 'dig'))} times, "
            f"and the coin was heads {_num(_event(zero_view, weights, 'dig_heads'))} times."
        )
    if best["count"] == 0:
        decision = (
            f"Kept the starting list. Weighted {_pct(best['weighted'])}. "
            "Every Energy Search count was lower under the locked list's weights. "
            "The path took the best cut at each count on this seed, so those counts sit a little high."
            + higher
            + energy
        )
    else:
        start_rate = _rate(zero_view, weights)
        decision = (
            f"Kept {best['count']} Energy Search. "
            f"Weighted {_pct(best['weighted'])} against the locked start at {_pct(start_rate)} "
            f"({_pp(best['weighted'] - start_rate)}). "
            "The path took the best cut at each count on this seed, so that gain sits a little high."
            + higher
            + energy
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
        "zero_prized": _event(zero_view, weights, "darkness_prized_games"),
        "zero_search": _event(zero_view, weights, "energy_search_hit"),
        "zero_arven": _event(zero_view, weights, "arven_energy_search"),
        "zero_petrel": _event(zero_view, weights, "petrel_energy_search"),
        "zero_hunt": _event(zero_view, weights, "junk_hunt"),
        "zero_on_sableye": _event(zero_view, weights, "darkness_on_sableye"),
        "zero_dig": _event(zero_view, weights, "dig"),
        "zero_dig_heads": _event(zero_view, weights, "dig_heads"),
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
        "start": "five Darkness Energy, two Slumbering Forest, zero Energy Search",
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
