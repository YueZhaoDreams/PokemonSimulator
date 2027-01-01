from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import comb
from typing import TYPE_CHECKING

from app.engine.effects import is_basic_energy, parse_trainer_effects

if TYPE_CHECKING:
    from app.engine.game import Game, Player, Pokemon
    from app.engine.models import Card


@dataclass(frozen=True)
class JunkArmPlan:
    take: int
    discard: tuple[int, ...]
    score: float


def junk_arm_effect(card: Card) -> dict | None:
    return next((e for e in parse_trainer_effects(card.text or "") if e["kind"] == "junk_arm"), None)


def _discard_costs(
    game: Game, me: Player, hand: list[int], left: int, *, allow_pokemon: bool = True,
) -> list[tuple[int, int]]:
    """Spend redundant cards while keeping an attacker, Energy and Whip types."""
    chosen: list[tuple[int, int]] = []
    live = [me.card(mon.card_i).name for mon in me.in_play()]
    attach_target = game._kecleon_energy_target(me) if me.active is not None else None
    attach = None
    if attach_target is not None and not me.energy_attached:
        if game._kecleon_whip_attack(me, attach_target) is not None:
            attach = game._kecleon_energy_card(me, attach_target)
        elif attach_target is me.active and game._kecleon_needs_free_retreat(me):
            attach = game._kecleon_retreat_energy_card(me, attach_target)
    deck_names = Counter(me.card(i).name for i in me.deck)
    while left > 0:
        titles = Counter(me.card(i).name for i in hand)
        types = Counter(t for i in hand if me.card(i).is_pokemon for t in me.card(i).types or [])
        energy = sum(me.card(i).is_energy for i in hand)
        options = []
        for i in hand:
            card = me.card(i)
            name = card.name
            duplicate = titles[name] > 1
            if i == attach:
                continue
            if name == "Junk Arm":
                cost = 3
            elif card.is_pokemon:
                if not allow_pokemon or any(types[t] == 1 for t in card.types or []):
                    continue
                if card.is_basic and not duplicate and name not in live:
                    continue
                if name == "Kecleon" and titles[name] + live.count(name) <= 2:
                    continue
                cost = 8 if duplicate else 12
            elif card.is_energy:
                if energy <= 2:
                    continue
                cost = 8 if is_basic_energy(card) else 12
            elif card.trainer_kind == "stadium" and game.stadium_name == name:
                cost = 1 if duplicate else 6
            elif duplicate:
                cost = 3 if card.trainer_kind == "stadium" else 5
            elif name == "Teammates" and not me.ko_since_opp_turn and deck_names[name] >= 2:
                cost = 7
            elif name == "Arven" and me.supporter_used and deck_names[name] >= 2:
                cost = 9
            elif name == "Nest Ball" and len(me.bench) >= game._bench_limit(me):
                cost = 7
            else:
                continue
            options.append((cost, i))
        if not options:
            break
        cost, pick = min(options)
        hand.remove(pick)
        chosen.append((cost, pick))
        left -= 1
    return chosen


def _brace_stops_return_hit(game: Game, me: Player, foe: Player, host: Pokemon) -> bool:
    """Forecast the surviving attackers if this turn's Whip KOs the Active."""
    attacker = game._kecleon_whip_attacker(me)
    if (
        host is not attacker or not game._kecleon_whip_ready(me, host)
        or (game.turn == 1 and me.name.lower() == game.first and game.rules.first_player_no_attack)
        or not game._kecleon_ko_prizes(me, foe, [host], not me.energy_attached, game._kecleon_energy_target(me))
    ):
        return game._kecleon_brace_threatened(me, foe, host)
    active, bench = foe.active, foe.bench
    try:
        for promoted in bench:
            foe.active = promoted
            foe.bench = [mon for mon in bench if mon is not promoted]
            if game._kecleon_brace_threatened(me, foe, host):
                return True
        return False
    finally:
        foe.active, foe.bench = active, bench


def _target_value(game: Game, me: Player, foe: Player, card: Card) -> float:
    """Value the recovered line on the board after paying for Junk Arm."""
    name = card.name
    who = me.name.lower()
    if game._trainer_blocked_by_discard(me, card):
        return 0.0
    if name == "Survival Brace":
        host = game._kecleon_brace_host(me, foe)
        if host is None or not _brace_stops_return_hit(game, me, foe, host):
            return 0.0
        attacker = game._kecleon_whip_attacker(me)
        if host is attacker and game._kecleon_whip_ready(me, host):
            return 46.0 if game._kecleon_types_left_in_hand(me) else 0.0
        return 43.0 if host is me.active else 0.0
    if game._is_scoop_net(card):
        target = game._kecleon_net_target(me)
        if target is None:
            return 0.0
        target_name = me.card(target.card_i).name
        if target_name in {"Hoopa-EX", "Jirachi-EX"}:
            return 40.0
        return 37.0 if target is me.active else 29.0
    if name == "Night Stretcher":
        if game._kecleon_stretcher_urgent(me):
            return 44.0
        choice = game._kecleon_stretcher_choice(me)
        if choice is not None and me.card(choice).is_pokemon:
            held_types = game._kecleon_types_after_basics(me)
            if set(me.card(choice).types or []) - held_types:
                return 27.0
        return 0.0
    if card.is_supporter:
        if me.supporter_used or not game._can_play_supporter(who):
            return 0.0
        if name == "Hilda":
            return game._kecleon_trainer_score(me, foe, card) + 8.0
        if game._kecleon_hold_supporter_for_colress(me, foe, card):
            return 0.0
        if name == "Boss's Orders":
            gust = game._kecleon_gust_plan(me, foe)
            return (90.0 if gust[3] else 45.0) if gust is not None else 0.0
        if name == "Arven":
            held = {me.card(i).name for i in me.hand}
            deck = {me.card(i).name: me.card(i) for i in me.deck}
            # These are the live Tool and Item lines prioritized by Arven's pilot.
            for target, score in (("Survival Brace", 39.0), ("Night Stretcher", 36.0), ("Scoop Up Net", 34.0)):
                if target in deck and target not in held and _target_value(game, me, foe, deck[target]) >= 26:
                    return score
            # The fallback tutor ranks several Items ahead of Luxury Ball.
            # Count that fallback only if each possible selection helps.
            items = [
                item for item in deck.values()
                if item.is_item and not game._is_tool_card(item) and item.name != "Junk Arm"
            ]
            if items and all(item.name not in held and _target_value(game, me, foe, item) >= 26 for item in items):
                return 32.0
            return 0.0
        if name == "Teammates":
            if not me.ko_since_opp_turn:
                return 0.0
            if any(me.card(i).name not in {"Survival Brace", "Junk Arm"} for i in me.deck):
                return 40.0
            if any(
                me.card(i).name == "Survival Brace" and _target_value(game, me, foe, me.card(i)) > 0
                for i in me.deck
            ):
                return 40.0
            outgoing = next((i for i in me.hand if me.card(i) is card), None)
            return 40.0 if junk_arm_to_search(game, me, foe, outgoing=outgoing) is not None else 0.0
        return game._kecleon_trainer_score(me, foe, card)
    if any(e["kind"] == "search_pokemon_except_lvx" for e in parse_trainer_effects(card.text or "")):
        score = game._search_pokemon_except_lvx_score(me, who)
        return 37.0 if score >= 8 else 22.0 if score > 0 else 0.0
    if name == "Poké Radar" and me.deck:
        look = next((e["look"] for e in parse_trainer_effects(card.text or "") if e["kind"] == "look_top_pokemon"), 0)
        seen = min(look, len(me.deck))
        missing_attacker = not game._kecleon_named_in_hand_or_play(me, "Kecleon")
        held_types = game._kecleon_types_after_basics(me)
        useful = sum(
            me.card(i).is_pokemon and (
                me.card(i).name == "Kecleon" if missing_attacker else bool(set(me.card(i).types or []) - held_types)
            ) for i in me.deck
        )
        # Use the remaining composition without looking at the deck order.
        hit = 1 - comb(len(me.deck) - useful, seen) / comb(len(me.deck), seen)
        return (32.0 if missing_attacker else 26.0) * hit
    if name in {"Dual Ball", "Nest Ball"}:
        if not any(me.card(i).is_pokemon for i in me.deck):
            return 0.0
        if name == "Nest Ball" and len(me.bench) >= game._bench_limit(me):
            return 0.0
        if not game._kecleon_named_in_hand_or_play(me, "Kecleon") and any(
            me.card(i).name == "Kecleon" for i in me.deck
        ):
            return 34.0
        return game._kecleon_trainer_score(me, foe, card)
    if name == "Parallel City":
        return game._kecleon_stadium_value(me, foe, card)
    if name == "Rescue Scarf" and game._kecleon_scarf_host(me) is not None:
        return 18.0
    return 0.0


def junk_arm_plan(
    game: Game, me: Player, foe: Player, arm: int | None, effect: dict, *,
    spending_supporter: bool = False, outgoing: int | None = None,
) -> JunkArmPlan | None:
    if me.item_lock:
        return None
    count = int(effect["discard"])
    hand = [i for i in me.hand if i != arm and i != outgoing]
    if count <= 0 or len(hand) < count:
        return None
    held = {me.card(i).name for i in hand}
    targets = [
        i for i in me.discard if i != arm and me.card(i).is_trainer
        and me.card(i).name not in held and not game._cannot_leave_discard(me.card(i))
        and not (effect["exclude_self"] and me.card(i).name == "Junk Arm")
        and (not me.card(i).is_supporter or not (spending_supporter or me.supporter_used))
    ]
    if not targets:
        return None

    prev_hand, prev_discard, prev_supporter = me.hand, me.discard, me.supporter_used
    try:
        me.hand = hand
        me.supporter_used = prev_supporter or spending_supporter
        remaining = hand.copy()
        costs = _discard_costs(game, me, remaining, count)
        types_before = game._kecleon_types_after_basics(me) if any(me.card(i).is_pokemon for _, i in costs) else set()
        me.hand = remaining
        if types_before and types_before - game._kecleon_types_after_basics(me):
            me.hand = hand
            remaining = hand.copy()
            costs = _discard_costs(game, me, remaining, count, allow_pokemon=False)
            me.hand = remaining
        if len(costs) != count:
            return None
        payment = tuple(i for _, i in costs)
        discard = [*prev_discard, *payment]
        me.discard = discard
        held_supporter = max(
            (_target_value(game, me, foe, me.card(i)) for i in remaining if me.card(i).is_supporter),
            default=0.0,
        ) if any(me.card(i).is_supporter for i in targets) else 0.0
        best = None
        for i in targets:
            card = me.card(i)
            me.hand = [*remaining, i]
            me.discard = [idx for idx in discard if idx != i]
            value = _target_value(game, me, foe, card)
            if card.is_supporter and value <= held_supporter:
                continue
            # Holding the Arm has value. A small upgrade does not pay for two cards.
            score = value - 6.0 - sum(cost for cost, _ in costs)
            if score >= 4.0 and (best is None or score > best.score):
                best = JunkArmPlan(i, payment, score)
        return best
    finally:
        me.hand, me.discard, me.supporter_used = prev_hand, prev_discard, prev_supporter


def junk_arm_to_search(game: Game, me: Player, foe: Player, *, outgoing: int | None = None) -> int | None:
    if me.item_lock or game._first_named(me, "Junk Arm") is not None or not me.discard:
        return None
    for i in me.deck:
        card = me.card(i)
        if card.name != "Junk Arm":
            continue
        effect = junk_arm_effect(card)
        if effect is not None and junk_arm_plan(
            game, me, foe, i, effect, spending_supporter=True, outgoing=outgoing,
        ) is not None:
            return i
    return None


def play_junk_arm(game: Game, me: Player, foe: Player, arm: int | None, effect: dict) -> None:
    plan = junk_arm_plan(game, me, foe, arm, effect)
    if plan is None:
        if arm is not None and arm in me.discard:
            me.discard.remove(arm)
            me.hand.append(arm)
        game._bump("junk_arm_fail")
        return
    for i in plan.discard:
        me.hand.remove(i)
        game._place_discarded(me, i)
    me.discard.remove(plan.take)
    me.hand.append(plan.take)
    name = me.card(plan.take).name
    game._bump("junk_arm")
    game._bump(f"junk_arm_into:{name}")
    game._bump(f"kecleon_junk_arm_{me.name.lower()}:{name}")
    game._log(f"{me.name} Junk Arm takes {name}")
