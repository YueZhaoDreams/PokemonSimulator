from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from typing import Any

from app.engine import doll as doll_ai
from app.engine.decisions import LOOK_THEN_ATTACH, DecisionContext, decide
from app.engine.effects import (
    can_pay_energy,
    energy_provided,
    host_has_rule_box,
    host_is_dragon,
    host_is_evolution,
    host_is_gx_or_hyphen_ex,
    is_basic_energy,
    is_boomerang_energy,
    is_double_colorless,
    is_double_turbo,
    is_draw_energy,
    is_enriching_energy,
    is_special_energy,
    is_speed_lightning_energy,
    is_telepathic_energy,
    parse_ability_effects,
    parse_discard_hand_draw,
    parse_draw_until_hand,
    parse_effects,
    parse_energy_effects,
    parse_trainer_effects,
    resistance_reduce,
    weakness_multiplier,
)
from app.engine.models import Attack, Card, FamilyRules
from app.engine.strategies import StrategySpec

ST_PARALYZED = 1
ST_ASLEEP = 2
ST_CONFUSED = 4
ST_POISONED = 8
ST_BURNED = 16
VOLATILE = ST_PARALYZED | ST_ASLEEP | ST_CONFUSED
# Attack damage that can land on a Benched Pokémon. Counter placement is a
# different sentence and stays on Battle Cage.
_OPP_BENCH_DAMAGE_KINDS = frozenset({
    "damage_one_pokemon",
    "damage_each_with_counters",
    "damage_n_opponent_pokemon",
    "discard_typed_energy_damage_per_card",
})
# Effects of an attack done to the Defending Pokémon. Twisting Strike stops
# these on that body. A status whose target is the attacker still lands.
# Milling the deck, drawing, and a hit on a different Pokémon still resolve.
_EFFECTS_ON_DEFENDER = frozenset({
    "status",
    "paralyze_if_extra_energy",
    "no_retreat_next_turn",
    "set_defender_weakness",
    "disable_attack",
    "move_opp_active_energy_to_bench",
    "discard_defender_tools",
})


@dataclass
class Pokemon:
    card_i: int
    damage: int = 0
    energy: list[int] = field(default_factory=list)
    underneath: list[int] = field(default_factory=list)
    status: int = 0
    played_turn: int = 0
    tool: int | None = None
    ability_used: bool = False
    prevent_basic_damage: bool = False
    prevent_attack_damage: bool = False
    reduce_damage_next_turn: int = 0
    weakness_override: dict[str, str] | None = None
    weakness_override_expires: tuple[int, str] | None = None
    disabled_attack: str | None = None
    retreat_locked: bool = False
    cannot_evolve_turn: int = -1

    @property
    def remaining(self) -> int:
        return self.damage


@dataclass(frozen=True)
class _MoonsFuel:
    """Shooting Moons after Seeker puts one Bench Pokémon's Energy into hand."""

    mon: Pokemon
    damage: int
    kos: bool
    reaches_cap: bool


@dataclass
class Player:
    name: str
    cards: list[Card]
    deck: list[int]
    hand: list[int]
    prizes: list[int]
    discard: list[int] = field(default_factory=list)
    active: Pokemon | None = None
    bench: list[Pokemon] = field(default_factory=list)
    supporter_used: bool = False
    energy_attached: bool = False
    retreated: bool = False
    mulligans: int = 0
    prizes_taken: int = 0
    own_turns: int = 0
    fate_first_attack: dict[str, int] = field(default_factory=dict)
    energy_in_play_by_turn: dict[int, int] = field(default_factory=dict)
    ever_in_play: set[str] = field(default_factory=set)
    first_attacks_turn: dict[str, int] = field(default_factory=dict)
    item_lock: bool = False
    pending_item_lock: bool = False
    fighting_boost: int = 0
    ko_since_opp_turn: bool = False
    lost_zone: list[int] = field(default_factory=list)
    quick_search_used: bool = False
    vstar_used: bool = False
    victory_star_used: bool = False
    glimwood_used: bool = False

    def in_play(self) -> list[Pokemon]:
        mons = []
        if self.active:
            mons.append(self.active)
        mons.extend(self.bench)
        return mons

    def card(self, idx: int) -> Card:
        return self.cards[idx]


@dataclass
class GameResult:
    winner: str  # "a", "b", "tie"
    reason: str
    turns: int
    first_player: str
    events: dict[str, int]
    opening_a: list[str]
    opening_b: list[str]
    prized_a: list[str]
    prized_b: list[str]
    trace: list[str]
    mulligans_a: int
    mulligans_b: int
    prizes_taken_a: int
    prizes_taken_b: int
    fate: dict[str, Any] = field(default_factory=dict)
    frames: list[dict[str, Any]] = field(default_factory=list)


class Game:
    def __init__(
        self,
        cards_a: list[Card],
        cards_b: list[Card],
        rules: FamilyRules,
        strat_a: StrategySpec,
        strat_b: StrategySpec,
        rng: random.Random,
        trace: bool = False,
        first: str | None = None,
    ) -> None:
        self.rules = rules
        self.rng = rng
        self.trace_on = trace
        self.trace: list[str] = []
        self.frames: list[dict[str, Any]] = []
        self.events: dict[str, int] = {}
        self.turn = 0
        self.stadium_name: str | None = None
        self.stadium_effects: list[dict[str, Any]] = []
        self.stadium_owner: Player | None = None
        self.strats = {"a": strat_a, "b": strat_b}
        # Opening runs inside _deal, before self.players exists. The lists let
        # that setup see whether the opponent has bench-damage attacks.
        self._list_a = cards_a
        self._list_b = cards_b
        self.players = {
            "a": self._deal("A", cards_a, strat_a),
            "b": self._deal("B", cards_b, strat_b),
        }
        self._apply_mulligan_bonus_draws()
        self.first = first if first in {"a", "b"} else ("a" if rng.random() < 0.5 else "b")
        # Doll goes first. Opening already ran inside _deal, so this does not redo setup.
        # When both seats are Doll, A goes first.
        if self.strats["a"].name == "doll" or self.strats["b"].name == "doll":
            self.first = "a" if self.strats["a"].name == "doll" else "b"
            self._bump("doll_go_first")
        self.current = self.first
        self._attack_damaged_ids: set[int] = set()
        # Frigid Fangs: player key → max attached Energy that still cannot attack.
        self.energy_attack_lock: dict[str, int] = {}
        self.flip_script_used = False
        self.last_ditch_used = False
        # Clefairy promoted by a Moonlight Stadium Party pivot; this turn's attach goes there.
        self.moonlight_pivot_mon: dict[str, Pokemon] = {}
        self.turn_ended_by_ability = False
        self._forced_bounce_target: Pokemon | None = None
        # Canceling Cologne: opponent's Active has no Abilities until this player's turn ends.
        self.blank_active_until: str | None = None
        self.blank_active_owner: str | None = None
        # Surfing Beach: one Water switch per player per turn.
        self._water_switch_used: set[str] = set()
        # Grand Tree: once per player per turn, not once per game.
        self._grand_tree_used: set[str] = set()
        self._roast_ran: dict[str, int] = {}
        self._roast_mill_this_turn: dict[str, int] = {}
        self._doll_hold_mark: tuple[int, str] | None = None
        self._promote_paint_from: int | None = None
        self._snipe_watch_from: int | None = None

    def _log(self, message: str) -> None:
        if self.trace_on:
            self.trace.append(message)
            self._record_frame(message, log_index=len(self.trace) - 1)

    def _status_labels(self, status: int) -> list[str]:
        labels = []
        if status & ST_PARALYZED:
            labels.append("Paralyzed")
        if status & ST_ASLEEP:
            labels.append("Asleep")
        if status & ST_CONFUSED:
            labels.append("Confused")
        if status & ST_POISONED:
            labels.append("Poisoned")
        if status & ST_BURNED:
            labels.append("Burned")
        return labels

    def _card_view(self, player: Player, card_i: int) -> dict[str, Any]:
        card = player.card(card_i)
        return {
            "name": card.name,
            "image": card.image,
            "category": card.category,
            "stage": card.stage,
        }

    def _mon_view(self, player: Player, mon: Pokemon | None) -> dict[str, Any] | None:
        if mon is None:
            return None
        card = player.card(mon.card_i)
        hp = self._max_hp(player, mon)
        return {
            "name": card.name,
            "image": card.image,
            "stage": card.stage,
            "hp": hp,
            "damage": mon.damage,
            "remaining": max(0, hp - mon.damage),
            "energy": [player.card(i).name for i in mon.energy],
            "tool": player.card(mon.tool).name if mon.tool is not None else None,
            "status": self._status_labels(mon.status),
            "underneath": [player.card(i).name for i in mon.underneath],
            "card_i": mon.card_i,
        }

    def _side_view(self, player: Player) -> dict[str, Any]:
        discard_top = self._card_view(player, player.discard[-1]) if player.discard else None
        return {
            "active": self._mon_view(player, player.active),
            "bench": [self._mon_view(player, mon) for mon in player.bench],
            "hand": [self._card_view(player, i) for i in player.hand],
            "hand_count": len(player.hand),
            "deck_count": len(player.deck),
            "discard_count": len(player.discard),
            "discard_top": discard_top,
            "lost_zone": [self._card_view(player, i) for i in player.lost_zone],
            "lost_zone_count": len(player.lost_zone),
            "prizes_left": len(player.prizes),
            "prizes_taken": player.prizes_taken,
        }

    def _board_sides(self) -> tuple[dict[str, Any], dict[str, Any]]:
        return self._side_view(self.players["a"]), self._side_view(self.players["b"])

    def _record_if_board_changed(self, message: str, before: tuple[dict[str, Any], dict[str, Any]] | None) -> None:
        if not self.trace_on or before is None:
            return
        if before != self._board_sides():
            self._record_frame(message, log_index=-1)

    def _frame_snapshot(self, message: str, log_index: int) -> dict[str, Any]:
        return {
            "turn": self.turn,
            "current": getattr(self, "current", None),
            "stadium": self.stadium_name,
            "log": message,
            "log_index": log_index,
            "a": self._side_view(self.players["a"]),
            "b": self._side_view(self.players["b"]),
        }

    def _refresh_last_frame(self) -> None:
        if not self.trace_on or not self.frames or not getattr(self, "players", None):
            return
        self._refresh_frame(len(self.frames) - 1)

    def _refresh_frame(self, index: int) -> None:
        if not self.trace_on or not getattr(self, "players", None):
            return
        if index < 0 or index >= len(self.frames):
            return
        frame = self.frames[index]
        frame.update(self._frame_snapshot(str(frame.get("log") or ""), int(frame.get("log_index", -1))))

    def _paint_promoted_active(self, player: Player) -> None:
        start = self._promote_paint_from
        self._promote_paint_from = None
        if not self.trace_on or start is None or player.active is None:
            return
        who = "a" if player.name == "A" else "b"
        promoted = self._mon_view(player, player.active)
        promoted_i = player.active.card_i
        for frame in self.frames[start:]:
            side = frame.get(who)
            if not isinstance(side, dict) or side.get("active"):
                continue
            side["active"] = dict(promoted) if promoted else None
            kept = []
            removed = False
            for mon in side.get("bench") or []:
                if not removed and mon and mon.get("card_i") == promoted_i:
                    removed = True
                    continue
                kept.append(mon)
            side["bench"] = kept

    def _drop_bench_from_frames(self, start: int, end: int, who: str, card_ids: list[int]) -> None:
        if not self.trace_on or not card_ids:
            return
        gone = set(card_ids)
        player = self.players[who]
        for frame in self.frames[start:end]:
            side = frame.get(who)
            if not isinstance(side, dict):
                continue
            kept = []
            moved = 0
            top_i = None
            for mon in side.get("bench") or []:
                if mon and mon.get("card_i") in gone:
                    moved += 1 + len(mon.get("energy") or []) + (1 if mon.get("tool") else 0) + len(mon.get("underneath") or [])
                    top_i = mon.get("card_i")
                    continue
                kept.append(mon)
            side["bench"] = kept
            if moved:
                side["discard_count"] = int(side.get("discard_count") or 0) + moved
                if top_i is not None:
                    side["discard_top"] = self._card_view(player, top_i)

    def _record_frame(self, message: str, log_index: int = -1) -> None:
        if not self.trace_on or not getattr(self, "players", None):
            return
        self.frames.append(self._frame_snapshot(message, log_index))

    def _bump(self, key: str, n: int = 1) -> None:
        self.events[key] = self.events.get(key, 0) + n

    def _deal(self, name: str, cards: list[Card], strat: StrategySpec) -> Player:
        order = list(range(len(cards)))
        self.rng.shuffle(order)
        player = Player(name=name, cards=cards, deck=order, hand=[], prizes=[])
        self._opening(player, strat)
        return player

    def _draw(self, player: Player, n: int = 1) -> list[int]:
        drawn = []
        for _ in range(n):
            if not player.deck:
                return drawn
            card_i = player.deck.pop()
            player.hand.append(card_i)
            drawn.append(card_i)
        return drawn

    def _is_playable_pokemon(self, card: Card) -> bool:
        """True if this card may enter play from hand (Active/Bench)."""
        if not card.is_pokemon:
            return False
        if card.is_basic:
            return True
        return bool(self.rules.any_stage_playable)

    def _has_basic(self, player: Player, zone: list[int]) -> bool:
        return any(self._is_playable_pokemon(player.card(i)) for i in zone)

    def _hand_playables(self, player: Player) -> list[int]:
        return [i for i in player.hand if self._is_playable_pokemon(player.card(i))]

    def _opening(self, player: Player, strat: StrategySpec) -> None:
        # Standard TCG: draw 7; mulligan until a playable Pokémon (Basic, or any stage under Open Stage).
        hand_n = self.rules.opening_hand
        while True:
            self._draw(player, hand_n)
            if self._has_basic(player, player.hand) or player.mulligans >= 8:
                break
            player.mulligans += 1
            player.deck.extend(player.hand)
            player.hand.clear()
            self.rng.shuffle(player.deck)
        prize_n = min(self.rules.prize_count, len(player.deck))
        for _ in range(prize_n):
            player.prizes.append(player.deck.pop())
        player._opening_prizes = list(player.prizes)  # type: ignore[attr-defined]
        basics = self._hand_playables(player)
        if not basics:
            _capture_opening(player)
            return
        active_i = self._pick_starter(player, basics, strat)
        player.hand.remove(active_i)
        player.active = Pokemon(card_i=active_i, played_turn=0)
        self._bump(f"saw_play:{player.card(active_i).name}")
        remaining = self._hand_playables(player)
        if strat.name == "mill":
            def bench_rank(card_i: int) -> tuple[int, int]:
                card = player.card(card_i)
                name = card.name.lower()
                if name == "manaphy":
                    return (0, 0)
                if self._prints_playground(card):
                    return (1, 0)
                if self._prints_eeeeeeek(card):
                    return (1, 1)
                if self._sweet_face(card):
                    return (1, 0)
                if name == "victini":
                    return (2, 0)
                if name == "wiglett":
                    return (3, 0)
                return (4, 0)

            # Each Snorlax Doll in hand may enter only during setup, so hold a spot per copy.
            limit = self._bench_limit(player) - self._setup_bench_hold(player)
            for card_i in sorted(remaining, key=bench_rank):
                if len(player.bench) >= limit:
                    break
                if not self._wants_in_play(player, player.card(card_i), strat):
                    continue
                player.hand.remove(card_i)
                player.bench.append(Pokemon(card_i=card_i, played_turn=0))
                self._bump(f"saw_play:{player.card(card_i).name}")
            self._place_setup_proxy(player)
            _capture_opening(player)
            return
        if strat.name == "doll":
            limit = self._bench_limit(player) - self._setup_bench_hold(player)
            for card_i in sorted(remaining, key=lambda i: doll_ai.bench_prio(self, player, player.card(i))):
                if len(player.bench) >= limit:
                    break
                if not self._wants_in_play(player, player.card(card_i), strat):
                    continue
                player.hand.remove(card_i)
                player.bench.append(Pokemon(card_i=card_i, played_turn=0))
                self._bump(f"saw_play:{player.card(card_i).name}")
            self._place_setup_proxy(player)
            _capture_opening(player)
            return
        if strat.name == "roast":
            def roast_rank(card_i: int) -> tuple[int, int]:
                card = player.card(card_i)
                name = card.name.lower()
                if name == "litwick":
                    return (0, 0)
                if "celebi" in name:
                    return (1, 0)
                if self._prints_playground(card):
                    return (2, 0)
                if self._prints_eeeeeeek(card):
                    return (2, 1)
                return (9, 0)

            # One Bench spot stays open when Celebi ◇ is still in the deck.
            celebi_here = any("celebi" in player.card(i).name.lower() for i in remaining) or "celebi" in player.card(active_i).name.lower()
            limit = self._bench_limit(player) if celebi_here else self._bench_limit(player) - 1
            wall = self._prints_eeeeeeek(player.card(active_i)) or self._prints_playground(player.card(active_i))
            for card_i in sorted(remaining, key=roast_rank):
                if len(player.bench) >= limit:
                    break
                card = player.card(card_i)
                if self._prints_eeeeeeek(card) or self._prints_playground(card):
                    if wall:
                        continue
                    wall = True
                player.hand.remove(card_i)
                player.bench.append(Pokemon(card_i=card_i, played_turn=0))
                self._bump(f"saw_play:{player.card(card_i).name}")
            _capture_opening(player)
            return
        if strat.hold_as_energy:
            # Family Cup: Pokémon on the field cannot be attached as energy.
            # Opening puts down only the Active — extras stay in hand as fuel.
            _capture_opening(player)
            return
        aces = {n.lower() for n in strat.search_aces}
        ace_cards = [i for i in remaining if player.card(i).name.lower() in aces]
        fillers = [i for i in remaining if i not in ace_cards]
        if strat.name == "celebration":
            ace_cards.sort(key=lambda i: self._celebration_bench_rank(player.card(i).name.lower()))
        for card_i in ace_cards:
            if len(player.bench) >= self._bench_limit(player):
                break
            # Opening runs inside _deal, before the opponent exists. Count Mew ex
            # directly. Bouncy Circle does not count a 160 HP bench Pokémon.
            if (
                strat.one_mew
                and player.card(card_i).name.lower() == "mew ex"
                and any(player.card(m.card_i).name.lower() == "mew ex" for m in player.in_play())
            ):
                continue
            player.hand.remove(card_i)
            player.bench.append(Pokemon(card_i=card_i, played_turn=0))
            self._bump(f"saw_play:{player.card(card_i).name}")
        ace_out = player.card(active_i).name.lower() in aces or bool(ace_cards)
        reserve = 1 if aces and not ace_out else 0
        if aces:
            self.rng.shuffle(fillers)
            cap = self._bench_limit(player) - reserve
            for card_i in fillers:
                if len(player.bench) >= cap:
                    break
                if not self._bench_room_for(player, player.card(card_i)):
                    continue
                if strat.name in {"mew_baby", "baby", "mill"} and not self._wants_in_play(
                    player, player.card(card_i), strat
                ):
                    continue
                player.hand.remove(card_i)
                player.bench.append(Pokemon(card_i=card_i, played_turn=0))
                self._bump(f"saw_play:{player.card(card_i).name}")
        else:
            self.rng.shuffle(remaining)
            for card_i in remaining[: self._bench_limit(player)]:
                player.hand.remove(card_i)
                player.bench.append(Pokemon(card_i=card_i, played_turn=0))
                self._bump(f"saw_play:{player.card(card_i).name}")
        _capture_opening(player)

    def _apply_mulligan_bonus_draws(self) -> None:
        """After prizes and setup, draw one card per opponent mulligan when the flag is on."""
        if not self.rules.mulligan_bonus_draws:
            return
        a, b = self.players["a"], self.players["b"]
        extra_a = b.mulligans
        extra_b = a.mulligans
        if extra_a:
            got = self._draw(a, extra_a)
            self._bump("mulligan_bonus_draw:a", len(got))
            self._log(f"{a.name} draws {len(got)} for opponent mulligans")
        if extra_b:
            got = self._draw(b, extra_b)
            self._bump("mulligan_bonus_draw:b", len(got))
            self._log(f"{b.name} draws {len(got)} for opponent mulligans")

    def _in_play_names(self, player: Player) -> list[str]:
        return [player.card(m.card_i).name.lower() for m in player.in_play()]

    def _deck_has(self, player: Player, name: str) -> bool:
        """The 60 holds a card of this name, wherever it is now."""
        return any(card.name.lower() == name for card in player.cards)

    def _count_named_in_play(self, player: Player, name: str) -> int:
        key = name.lower()
        return sum(1 for n in self._in_play_names(player) if n == key)

    def _copies_hand_and_play(self, me: Player, name: str) -> int:
        key = name.lower()
        return sum(1 for i in me.hand if me.card(i).name.lower() == key) + sum(
            1 for m in me.in_play() if me.card(m.card_i).name.lower() == key
        )

    def _name_in_zones(self, player: Player, names: set[str], zones: str) -> bool:
        idxs: list[int] = []
        if "hand" in zones:
            idxs.extend(player.hand)
        if "deck" in zones:
            idxs.extend(player.deck)
        if "play" in zones:
            if player.active:
                idxs.append(player.active.card_i)
            idxs.extend(p.card_i for p in player.bench)
        return any(player.card(i).name.lower() in names for i in idxs)

    def _ace_energy_types(self, player: Player, strat: StrategySpec) -> set[str]:
        aces = {n.lower() for n in strat.search_aces}
        types: set[str] = set()
        for card in player.cards:
            if card.name.lower() in aces and card.types:
                types.add(card.types[0])
        return types

    def _ace_in_play(self, player: Player, strat: StrategySpec) -> bool:
        aces = {n.lower() for n in strat.search_aces}
        return (not aces) or any(n in aces for n in self._in_play_names(player))

    def _print_value(self, card, strat: StrategySpec | None = None) -> float:
        """Prefer the stronger printing, or the chip+para printing when prefer_chip."""
        dmg = max((atk.damage for atk in card.attacks), default=0)
        para = any("paralyze" in (atk.text or "").lower() for atk in card.attacks)
        if strat and strat.prefer_chip:
            chip = 0.0
            for atk in card.attacks:
                if "paralyze" in (atk.text or "").lower() and atk.damage > 0:
                    chip = max(chip, float(atk.damage) + 40.0)
            if chip:
                return chip
            return 25.0 if para else float(dmg)
        return float(dmg) + (25.0 if para else 0.0)

    def _is_family_caller(self, card) -> bool:
        return any(e.get("kind") == "call_family" for atk in card.attacks for e in atk.effects)

    def _prints_playground(self, card) -> bool:
        return any(e.get("kind") == "playground" for atk in card.attacks for e in atk.effects)

    def _sweet_face(self, card) -> bool:
        """Sweet Sleeping Face, from the printed ability sentence."""
        for abi in card.abilities or []:
            if any(
                eff.get("kind") == "prevent_attack_damage_while_asleep"
                for eff in parse_ability_effects(abi.text or "")
            ):
                return True
        return False

    def _sleepy_voice_card(self, card) -> bool:
        """Sleepy Voice. The sentence does not say the Active Spot."""
        for abi in card.abilities or []:
            if any(eff.get("kind") == "sleepy_voice" for eff in parse_ability_effects(abi.text or "")):
                return True
        return False

    def _prints_eeeeeeek(self, card) -> bool:
        """HeartGold & SoulSilver Cleffa: shuffle the hand in, draw 6, then Asleep."""
        return any(
            effect.get("kind") == "shuffle_hand_then_draw"
            for attack in card.attacks
            for effect in attack.effects
        )

    def _is_protected_from_energy(self, me: Player, card, strat: StrategySpec) -> bool:
        """Keep the last copy of a protected attacker off the energy pile.

        Extra copies (second Pikachu) may still pay Lightning once one ace is in play.
        Closers like Plusle stay in hand until they occupy the field.
        """
        name = card.name.lower()
        closers = {n.lower() for n in strat.closers}
        aces = {n.lower() for n in strat.search_aces}
        if name in closers:
            if strat.name == "party":
                return True
            return self._count_named_in_play(me, name) == 0
        if strat.name == "party":
            if "mega clefable" in name:
                return self._copies_hand_and_play(me, "Mega Clefable ex") <= 1
            if name == "clefable ex":
                return self._copies_hand_and_play(me, "Clefable ex") <= 1
            if name == "clefable":
                return self._copies_hand_and_play(me, "Clefable") <= 1
        if strat.name == "slash":
            if name == "floragato":
                return self._copies_hand_and_play(me, "Floragato") <= 1
            if name == "sprigatito":
                return self._count_named_in_play(me, "sprigatito") == 0 and not any(
                    self._is_floragato(me.card(m.card_i)) for m in me.in_play()
                )
        if strat.name == "party" and name == "latias ex":
            # Skyliner is the retreat line. Do not attach the ex as Energy.
            return True
        if strat.name == "party" and self._invitation_attack(card):
            # 151 print is a one-attack dump, not Psychic Energy.
            return True
        if name in aces:
            return not any(n in aces for n in self._in_play_names(me))
        if name not in {n.lower() for n in strat.protect}:
            return False
        return self._count_named_in_play(me, name) == 0

    def _wants_in_play(self, player: Player, card, strat: StrategySpec, ace_out: bool | None = None) -> bool:
        """True if this Pokémon should occupy the field instead of staying in hand as energy."""
        if not self._is_playable_pokemon(card):
            return False
        if strat.name == "doll":
            return doll_ai.wants_pokemon(self, player, card)
        name = card.name.lower()
        if strat.name == "kecleon":
            copies = self._count_named_in_play(player, name)
            if name == "kecleon":
                return copies < 2
            if name == "druddigon":
                return copies < 1
            if name == "fezandipiti ex":
                return copies < 1
            if name == "hoopa-ex":
                # Scoundrel Ring only searches when Hoopa-EX is played from the hand
                # onto the bench. It is not the opening Active when a Whip body is there.
                if player.active is None and any(
                    player.card(i).name.lower() in {"kecleon", "druddigon", "fezandipiti ex"}
                    for i in player.hand
                ):
                    return False
                return copies < 2
            if name == "latias ex":
                # Skyliner: "Your Basic Pokémon in play have no Retreat Cost."
                # One copy on the bench. It is not the opening Active when a Whip body is there.
                if copies >= 1:
                    return False
                if player.active is None and any(
                    player.card(i).name.lower() in {"kecleon", "druddigon", "fezandipiti ex"}
                    for i in player.hand
                ):
                    return False
                return True
            if name == "jirachi-ex":
                # Stellar Guidance searches a Supporter only from a hand-to-bench play.
                # One copy. It is not the opening Active when a Whip body is there.
                if copies >= 1:
                    return False
                if player.active is None and any(
                    player.card(i).name.lower() in {"kecleon", "druddigon", "fezandipiti ex"}
                    for i in player.hand
                ):
                    return False
                return True
            return False
        aces = {n.lower() for n in strat.search_aces}
        backups = {n.lower() for n in strat.backups}
        insurance = {n.lower() for n in (strat.insurance or strat.backups)}
        copies = self._count_named_in_play(player, name)

        # Memory Helix is off while Initialization is on, and this list has no Energy.
        # Extra Mew ex would only be a two-prize gust target.
        if (
            strat.name in {"mew_baby", "baby"}
            and name == "mew ex"
            and player.in_play()
            and self._rulebox_lock_on_opponent(player)
        ):
            return False
        # Bouncy Circle counts benched Pokémon with printed maximum HP 30.
        # A second Mew ex adds none of that damage and retreats for 0, so it stays in hand.
        if strat.one_mew and strat.name in {"mew_baby", "baby"} and name == "mew ex" and copies >= 1:
            return False
        if strat.name in {"mew_baby", "baby"} and self._is_tera_card(card):
            # One Tera anchor, and only once the burst can use Area Zero.
            if copies >= 1:
                return False
            return self._mew_burst_ready(player) and len(player.bench) < self._bench_limit(player)
        if strat.name in {"mew_baby", "baby"} and name == "manaphy":
            # Wave Veil is the damage layer next to Battle Cage. One copy, and
            # only once an opposing attack can do damage to the Bench.
            return self._mew_wants_manaphy(player)

        if strat.name == "mill":
            # One Sweet Sleeping Face besides Eeeeeeek. A second of those is a
            # prize when the opponent places damage counters. Manaphy is benched
            # only when an opposing attack does damage a Benched Pokémon can take.
            # Cleffa is a long-term body in wall matches, and also once Wave Veil
            # is in play against that damage. Phantom Dive's counters ignore Wave
            # Veil, so Cleffa stays in the deck there. Eeeeeeek itself still waits
            # for a hand that cannot continue Undersea.
            if name == "manaphy":
                return self._mew_wants_manaphy(player)
            if self._prints_eeeeeeek(card):
                if copies >= 1:
                    return False
                return self._mill_cleffa_safe(player)
            if self._sweet_face(card):
                # Phantom Dive, Starmie, and spread KO a 30 HP bench baby.
                # Leave the wall in the deck in those matches and mill.
                if not self._mill_wall_match(player):
                    return False
                faces = sum(1 for m in player.in_play() if self._sweet_face(player.card(m.card_i)))
                return faces < 1
            if name == "victini":
                return copies < 1
            if name == "wiglett":
                return True
            if self._sleepy_voice_card(card):
                # One sleeper. The ability is once a turn, from the Bench or the Active.
                return copies < 1

        if strat.name == "celebration":
            caps = {
                "buneary": 1,
                "hoppip": 1,
                "abra": 1,
                "porygon": 1,
                "aipom": 1,
                "raikou v": 1,
            }
            if name not in caps:
                return False
            if copies < caps[name]:
                return True
            # Opening Basics are played_turn 0 and cannot BTS-evolve. Nest a
            # same-turn copy so Porygon-Z / Ambipom / Lopunny can come down.
            # Rare Candy cannot skip a Basic put into play this turn.
            if name not in {"porygon", "aipom", "buneary", "hoppip"} or copies != 1:
                return False
            evo = {
                "porygon": "porygon-z",
                "aipom": "ambipom",
                "buneary": "lopunny",
                "hoppip": "jumpluff",
            }[name]
            if any(player.card(m.card_i).name.lower() == evo for m in player.in_play()):
                return False
            existing = next(m for m in player.in_play() if player.card(m.card_i).name.lower() == name)
            return existing.played_turn != self.turn

        if name in aces:
            if strat.hold_as_energy:
                if strat.name == "slash":
                    # One Wo-Chien tank. Sprigatito is a backup Basic, not an ace.
                    return copies < 1
                ace_count = sum(1 for n in self._in_play_names(player) if n in aces)
                cap = self._clefairy_play_cap(player) if strat.name == "party" else max(1, strat.max_ace_copies)
                return ace_count < cap
            return True
        if not strat.hold_as_energy:
            return True

        ace_out = self._ace_in_play(player, strat) if ace_out is None else ace_out
        ace_reachable = (not aces) or self._name_in_zones(player, aces, "play+hand+deck")
        fallback_out = sum(1 for n in self._in_play_names(player) if n in backups)
        closers = {n.lower() for n in strat.closers}

        if name in closers:
            closer_out = any(n in closers for n in self._in_play_names(player))
            if strat.name == "party":
                # Vs D: Charge combo (3+2 or going-first 2+2+Prankish) plays both;
                # 4+1 and the Mega-wall fallback keep one.
                return self._count_named_in_play(player, name) < self._mewtwo_play_cap(player)
            return (ace_out or not ace_reachable) and not closer_out

        if strat.name == "slash" and name == "sprigatito":
            # One attacker to evolve; extras are Grass energy.
            return copies < 1

        if strat.name == "party" and "lillie's clefairy" in name:
            # One Fairy Zone (Dragon Weakness → Psychic ×2). 190 HP, 2 prizes.
            return copies < 1

        if strat.name == "party" and name == "latias ex":
            # One Skyliner body. A second copy stays in hand until the first leaves.
            return copies < 1

        if strat.name == "party" and name in {"rellor", "shaymin"}:
            # Bench-shield Basics vs Dragapult only. One copy; Rellor evolves into
            # Rabsca (Spherical Shield blocks Dive counters), Shaymin sits as Flower
            # Curtain (damage only, no-Rule-Box). Dead cards vs Ogerpon/slash.
            if not self._facing_phantom(player):
                return False
            return copies < 1

        if strat.name == "phantom" and name == "dreepy":
            return copies < 2
        if strat.name == "phantom" and name == "budew":
            return copies < 2
        if strat.name == "phantom" and name == "munkidori":
            return copies < 2
        if strat.name == "phantom" and name == "dunsparce":
            return copies < 1
        if strat.name == "phantom" and name == "meowth ex":
            return copies < 1
        if strat.name == "phantom" and name == "pidgey":
            return copies < 2
        if strat.name == "phantom" and name in {"rotom v", "lumineon v", "manaphy"}:
            return copies < 1
        if strat.name == "phantom" and "fezandipiti" in name:
            return copies < 1

        if strat.name == "shock" and name == "roselia":
            # One sleeper; extra Grass Energy pays Soothing Scent.
            return copies < 1
        if strat.name == "shock" and name == "spheal":
            # One Walrein engine; Water Energy / Water Basics pay Megaton Fall.
            return copies < 1
        if strat.name == "thrifty" and name == "starly":
            # One Staraptor engine; Boomerang Energy returns after Power Blast.
            return copies < 1
        if strat.name == "carnival" and name in {"starly", "gastly"}:
            # Prefer open-stage Quaquaval / Staraptor / Gengar; one line Basic only.
            return copies < 1 and not any(
                n in {"quaquaval", "staraptor", "gengar"} for n in self._in_play_names(player)
            )
        if strat.name == "g":
            caps = {
                "starly": 1,
                "ledyba": 1,
                "misdreavus": 1,
                "munkidori": 1,
                "flutter mane": 1,
                "mewtwo": 1,
                "dedenne": 1,
                "drifloon": 1,
                "scatterbug": 1,
                "iron boulder": 1,
                "plusle": 1,
                "indeedee": 1,
                "relicanth": 1,
                "emolga": 1,
                "trapinch": 1,
                "hop's cramorant": 1,
                "kecleon": 1,
                "tornadus": 1,
                "oranguru": 1,
                "gimmighoul": 1,
            }
            if name in caps:
                return copies < caps[name]
        if strat.name == "shock" and name == "spinarak":
            # One Poison Sting; Darkness Energy pays it.
            return copies < 1

        # Ace is prized or otherwise gone — this backup is now the attacker.
        if name in backups and not ace_reachable:
            return copies < 1 and fallback_out < 1

        # One extra Pokémon so a single KO does not lose on the spot.
        sponge_count = sum(
            1
            for m in player.bench
            if player.card(m.card_i).name.lower() not in aces
            and player.card(m.card_i).name.lower() not in closers
        )
        if ace_out and strat.insurance_bench > 0 and sponge_count < strat.insurance_bench:
            if name in insurance:
                return True
            if strat.insurance_non_fuel and name not in aces and name not in closers:
                fuel = self._ace_energy_types(player, strat)
                if (card.as_energy_type or "") not in fuel:
                    return True

        # Carbink / Emolga: only while the ace is still in the deck.
        ace_in_hand = self._name_in_zones(player, aces, "hand")
        if not ace_out and not ace_in_hand and ace_reachable:
            if self._is_ace_searcher(card) or self._is_family_caller(card):
                searcher_out = any(
                    self._is_ace_searcher(player.card(m.card_i)) or self._is_family_caller(player.card(m.card_i))
                    for m in player.in_play()
                )
                return not searcher_out
        return False

    def _is_ace_searcher(self, card) -> bool:
        return any(
            any(e.get("kind") == "search_item" for e in atk.effects) for atk in card.attacks
        )

    def _pick_starter(self, player: Player, basics: list[int], strat: StrategySpec) -> int:
        aces = {n.lower() for n in strat.search_aces}
        backups = {n.lower() for n in strat.backups}
        closers = {n.lower() for n in strat.closers}
        ace_in_hand = any(player.card(i).name.lower() in aces for i in basics)
        ace_in_deck = self._name_in_zones(player, aces, "deck") if aces else True
        who = "a" if player.name == "A" else "b"
        glass = strat.name == "party" and self._vs_lightning_glass(who)
        vs_claw = strat.name == "party" and self._facing_slash(player)
        slash = strat.name == "slash"

        def score(i: int) -> float:
            card = player.card(i)
            name = card.name.lower()
            if strat.name == "doll":
                return doll_ai.starter_score(self, card)
            if strat.name == "kecleon":
                return {
                    "kecleon": 5000,
                    "druddigon": 3000,
                    "fezandipiti ex": 2000,
                    "hoopa-ex": 100,
                    "latias ex": 40,
                    "volcanion-ex": 0,
                }.get(name, 50)
            if strat.name == "roast":
                if self._prints_playground(card):
                    return 7000
                if self._prints_eeeeeeek(card):
                    return 4000
                if name == "litwick":
                    return 3000
                if "celebi" in name:
                    return 800
                return 50
            if strat.name == "mill" and self._prints_playground(card):
                return 4000 if self._mill_wall_match(player) else 100
            if strat.name == "mill" and self._prints_eeeeeeek(card):
                return 150
            if strat.name == "mill" and self._sweet_face(card):
                return 3600 if self._mill_wall_match(player) else 100
            if strat.name == "mill" and name == "wiglett":
                return 2500
            if strat.name == "mill" and name == "victini":
                return 900
            if strat.name == "mill" and self._sleepy_voice_card(card):
                return 500
            if strat.name == "mill" and name == "manaphy":
                return 200
            if strat.name in {"mew_baby", "baby"}:
                rank = {
                    "mew ex": 5000,
                    "budew": 3500,
                    "cleffa": 3000,
                    "elekid": 2500,
                    "igglybuff": 2000,
                    "mime jr.": 1500,
                    "mime jr": 1500,
                    "manaphy": 0,
                }
                return rank.get(name, 500)
            if strat.name == "starmie":
                rank = {
                    "staryu": 4000,
                    "snorunt": 2500,
                    "dunsparce": 2000,
                    "budew": 1500,
                    "munkidori": 1200,
                    "yveltal": 800,
                    "meowth ex": 600,
                }
                return rank.get(name, 100)
            if strat.name == "celebration":
                rank = {
                    "porygon": 3000,
                    "buneary": 2900,
                    "hoppip": 2850,
                    "aipom": 2800,
                    "raikou v": 2100,
                    "abra": 2000,
                }
                return rank.get(name, 0)
            if slash and name in closers:
                return 500 + self._print_value(card, strat)
            if slash and self._is_slash_tank(card):
                return 2000 + self._print_value(card, strat)
            if slash and name == "sprigatito":
                return 1500
            if strat.name == "shock" and name == "spinarak":
                # 50 HP dies to Hydro Splash — do not open on it. Poison from the bench / after a KO.
                dark = any(
                    player.card(j).name.lower() == "darkness energy"
                    or "darkness" in [t.lower() for t in (player.card(j).types or [])]
                    for j in player.hand
                )
                return 200 if dark else 90
            if strat.name == "shock" and name == "roselia":
                grass = any(
                    player.card(j).name.lower() == "grass energy"
                    or "grass" in [t.lower() for t in (player.card(j).types or [])]
                    for j in player.hand
                )
                return 800 if grass else 100
            if strat.name == "shock" and name == "spheal":
                water = any(
                    player.card(j).name.lower() == "water energy"
                    or "water" in [t.lower() for t in (player.card(j).types or [])]
                    for j in player.hand
                )
                return 850 if water else 160
            if strat.name == "thrifty" and name == "starly":
                return 850
            if strat.name == "carnival" and name == "quaquaval":
                return 2000
            if strat.name == "carnival" and name == "staraptor":
                return 1900
            if strat.name == "carnival" and name == "gengar":
                return 1800
            if strat.name == "carnival" and name == "fezandipiti ex":
                return 1200
            if strat.name == "carnival" and name == "orthworm":
                return 1100
            if strat.name == "g" and name == "clefairy":
                return 2200
            if strat.name == "g" and name == "starly":
                return 1900
            if strat.name == "g" and name == "ledyba":
                return 1700
            if strat.name == "g" and name == "flutter mane":
                return 1400
            if strat.name == "g" and name == "indeedee":
                return 1850
            if strat.name == "g" and name == "emolga":
                return 1650
            if strat.name == "g" and name == "hop's cramorant":
                return 1550
            if strat.name == "g" and name == "relicanth":
                return 1250
            if strat.name == "g" and name == "iron boulder":
                return 1600
            if strat.name == "g" and name == "plusle":
                # 70 HP closer. Do not open; Emolga / Trapinch / Clefairy should.
                return -200
            if strat.name == "phantom" and name == "budew":
                return 900
            if strat.name == "phantom" and name == "dreepy":
                return 950
            if strat.name == "phantom" and name == "meowth ex":
                return 880
            if strat.name == "phantom" and name == "dunsparce":
                return 700
            if vs_claw and name in closers:
                return 2000 + self._print_value(card, strat)
            if glass and name in closers:
                return 2000 + self._print_value(card, strat)
            if strat.name == "party" and "lillie's clefairy" in name:
                # Fairy Zone is a bench card. Score below the hold_as_energy
                # placeholder (50 − HP) so any other Basic opens instead.
                return -1000
            if strat.name == "party" and name == "latias ex":
                # Bench Skyliner. 210 HP and 2 prizes; Clefairy or Mewtwo opens.
                return -1000
            if strat.name == "party" and name in {"rellor", "shaymin"}:
                # Bench shields never open: 50/80 HP gifts vs Dive/Boss.
                return -1000
            if name in aces:
                bonus = 10 if glass else 1000
                if vs_claw:
                    bonus = 150
                if strat.name == "party" and not glass and self._invitation_attack(card):
                    # Open on 151 Invitation so it can dump Party engines without Switch.
                    bonus += 250
                return bonus + self._print_value(card, strat)
            if strat.hold_as_energy:
                if not ace_in_hand and ace_in_deck and (
                    self._is_ace_searcher(card) or self._is_family_caller(card)
                ):
                    return 500 + float(card.hp or 0)
                if not ace_in_hand and name in backups:
                    return (400 if not ace_in_deck else 200) + float(card.hp or 0)
                # Cheap placeholder — keep stronger Pokémon in hand as energy.
                return 50 - float(card.hp or 0)
            value = float(card.hp or 50)
            if any("paralyze" in (atk.text or "").lower() for atk in card.attacks):
                value += 90 * strat.prefer_status
            if card.name in strat.protect:
                value += 40
            return value

        return max(basics, key=score)

    def names(self, player: Player, idxs: list[int]) -> list[str]:
        return [player.card(i).name for i in idxs]

    def _note_energy(self, who: str) -> None:
        """Energy in play at the end of this player's own turn. The fate report picks which turn."""
        me = self.players[who]
        me.ever_in_play.update(me.card(mon.card_i).name for mon in me.in_play())
        if me.own_turns <= 0:
            return
        me.energy_in_play_by_turn[me.own_turns] = sum(len(mon.energy) for mon in me.in_play())

    def _fate_sides(self) -> dict[str, Any]:
        return {"a": self._fate_side("a"), "b": self._fate_side("b")}

    def _fate_side(self, who: str) -> dict[str, Any]:
        me = self.players[who]
        in_play = [me.card(mon.card_i).name for mon in me.in_play()]
        return {
            "mulligans": me.mulligans,
            "prizes_taken": me.prizes_taken,
            "own_turns": me.own_turns,
            "first_attack_turn": dict(me.fate_first_attack),
            "energy_in_play_by_turn": {str(turn): count for turn, count in me.energy_in_play_by_turn.items()},
            "hand": [me.card(i).name for i in me.hand],
            "in_play": in_play,
            "ever_in_play": sorted(set(me.ever_in_play) | set(in_play)),
        }

    def play(self) -> GameResult:
        a = self.players["a"]
        b = self.players["b"]
        opening_a = self.names(a, list(a.hand) + ([a.active.card_i] if a.active else []) + [p.card_i for p in a.bench])
        # True opening hand is the 7 cards before placing — reconstruct from remaining + in play + not prizes/deck.
        # We stored after setup. Capture prize + in-play + hand is not the opening 7.
        # Track opening before placing: we didn't. Approximate: cards not left in deck after prizes
        # Better: record during _opening. Patch by storing on player.
        result_opening_a = getattr(a, "_opening_names", self.names(a, a.hand))
        result_opening_b = getattr(b, "_opening_names", self.names(b, b.hand))

        no_starter = "a had no playable Pokémon" if self.rules.any_stage_playable else "a had no Basic Pokémon"
        no_starter_b = "b had no playable Pokémon" if self.rules.any_stage_playable else "b had no Basic Pokémon"
        if not a.active:
            return self._finish("b", no_starter)
        if not b.active:
            return self._finish("a", no_starter_b)

        if self.trace_on:
            self._refresh_last_frame()
            self._record_frame("Setup complete", log_index=-1)
        self._log(f"First player: {self.first.upper()}")
        for _ in range(self.rules.max_turns):
            self.turn += 1
            who = self.current
            ended = self._take_turn(who)
            self._note_energy(who)
            self._note_bench30_end()
            if ended:
                break
            self.current = "b" if who == "a" else "a"
        else:
            self._finish_by_damage()

        if self.trace_on:
            self._refresh_last_frame()
        return GameResult(
            winner=self.winner,
            reason=self.reason,
            turns=self.turn,
            first_player=self.first,
            events=self.events,
            opening_a=result_opening_a,
            opening_b=result_opening_b,
            prized_a=self.names(a, getattr(a, "_opening_prizes", a.prizes)),
            prized_b=self.names(b, getattr(b, "_opening_prizes", b.prizes)),
            trace=self.trace,
            mulligans_a=a.mulligans,
            mulligans_b=b.mulligans,
            prizes_taken_a=a.prizes_taken,
            prizes_taken_b=b.prizes_taken,
            fate=self._fate_sides(),
            frames=self.frames,
        )

    def _finish(self, winner: str, reason: str) -> GameResult:
        self.winner = winner
        self.reason = reason
        if self.trace_on:
            self._refresh_last_frame()
            self._record_frame(reason, log_index=-1)
        a = self.players["a"]
        b = self.players["b"]
        return GameResult(
            winner=winner,
            reason=reason,
            turns=self.turn,
            first_player=self.first,
            events=self.events,
            opening_a=getattr(a, "_opening_names", []),
            opening_b=getattr(b, "_opening_names", []),
            prized_a=self.names(a, getattr(a, "_opening_prizes", a.prizes)),
            prized_b=self.names(b, getattr(b, "_opening_prizes", b.prizes)),
            trace=self.trace,
            mulligans_a=a.mulligans,
            mulligans_b=b.mulligans,
            prizes_taken_a=a.prizes_taken,
            prizes_taken_b=b.prizes_taken,
            fate=self._fate_sides(),
            frames=self.frames,
        )

    def _finish_by_damage(self) -> None:
        a = self.players["a"]
        b = self.players["b"]
        a_hp = sum(max(0, self._max_hp(a, p) - p.damage) for p in a.in_play())
        b_hp = sum(max(0, self._max_hp(b, p) - p.damage) for p in b.in_play())
        if a.prizes_taken != b.prizes_taken:
            winner = "a" if a.prizes_taken > b.prizes_taken else "b"
            self.winner, self.reason = winner, "more prizes at turn limit"
        elif a_hp != b_hp:
            winner = "a" if a_hp > b_hp else "b"
            self.winner, self.reason = winner, "more remaining HP at turn limit"
        else:
            self.winner, self.reason = "tie", "turn limit"

    def _take_turn(self, who: str) -> bool:
        me = self.players[who]
        foe = self.players["b" if who == "a" else "a"]
        me.own_turns += 1
        self._water_switch_used.discard(who)
        self._grand_tree_used.discard(who)
        self._roast_mill_this_turn[who] = 0
        self.moonlight_pivot_mon.pop(who, None)
        self._patch_storm_lock = None
        me.supporter_used = False
        me.energy_attached = False
        me.retreated = False
        # Premium Power Pro: "During this turn, attacks used by your Fighting Pokémon do 30 more damage".
        # The bonus ends when that player's turn ends, including for the opponent's retreat math.
        me.fighting_boost = 0
        foe.fighting_boost = 0
        self.lunar_cycle_used = False
        for mon in me.in_play():
            mon.ability_used = False
        # Ignition leaves at the end of the turn it was attached. A KO can
        # return before that cleanup, so drop any copy still attached.
        other = "b" if who == "a" else "a"
        before_cleanup = self._board_sides() if self.trace_on else None
        self._discard_attached_end_of_turn(who)
        self._discard_attached_end_of_turn(other)
        self._record_if_board_changed("End of turn", before_cleanup)
        self._between_turns(me)
        if self._check_ko(me, foe, who):
            return True

        first_turn = self.turn == 1
        skip_draw = first_turn and who == self.first and self.rules.first_player_no_draw
        if not skip_draw:
            drawn = self._draw(me, 1)
            if not drawn:
                self.winner, self.reason = ("b" if who == "a" else "a"), f"{who} decked out"
                return True
            if self.trace_on:
                self._record_frame(f"{me.name} draws", log_index=-1)

        self.flip_script_used = False
        self.last_ditch_used = False
        self.turn_ended_by_ability = False
        me.quick_search_used = False
        me.victory_star_used = False
        me.glimwood_used = False
        if me.pending_item_lock:
            me.item_lock = True
            me.pending_item_lock = False

        self._play_basics(me)
        self._play_trainers(me, foe, who)
        self._play_basics(me)
        if self.strats[who].name in {"party", "demolish", "slash", "shock", "thrifty", "phantom", "carnival", "g", "celebration", "aura", "thorns", "electro_rain", "regidrago", "mill", "doll", "kecleon"}:
            self._play_trainers(me, foe, who)
            self._play_basics(me)
        if self.strats[who].name in {"party", "g"}:
            # Telepathic Psychic Energy benches Basics on attach-from-hand. Party is once
            # per Clefairy, so attach first or the new engines miss this turn's search.
            # g still fires Moon-Watching Party while G is rebuilt toward C60.
            self._maybe_attach_telepathic_before_party(me, who)
        if self._use_abilities(me, foe, who):
            return True
        if self.strats[who].name == "party":
            self._party_bounce_combo(me, foe, who)
        self._evolve(me, foe, who)
        self._play_basics(me)
        if self.strats[who].name in {"party", "demolish", "slash", "shock", "thrifty", "phantom", "carnival", "g", "celebration", "aura", "thorns", "electro_rain", "regidrago", "mill", "doll", "kecleon"}:
            self._play_trainers(me, foe, who)
        if self.strats[who].name == "kecleon":
            # Flip the Script can draw Night Stretcher after the earlier Basic
            # passes. Alternate Bench and Trainer plays so a recovered Hoopa-EX
            # or Jirachi-EX can search, then bench whatever that search finds.
            for _ in range(4):
                self._play_basics(me)
                self._play_trainers(me, foe, who)
            self._play_basics(me)
        if self.strats[who].name == "celebration":
            self._evolve(me, foe, who)
        if self._use_abilities(me, foe, who):
            return True
        if self.strats[who].name == "party" and self._try_patch_storm(me, foe, who):
            pass
        elif self.strats[who].name == "party" and self._should_transfer_combo(me, foe):
            self._retreat_for_transfer(me, who)
            self._attach_energy(me, who)
            if not me.active or not self._is_mewtwo(me.card(me.active.card_i)):
                self._maybe_retreat(me, foe, who)
        elif self.strats[who].name == "party" and self._want_storm_line(me, foe, who):
            # Setup on Clefairy → Party → attach. Swing with Wonder Storm, else end on Mewtwo
            # so Thunder Shock cannot para-lock a 60 HP body into a slow deck-out.
            self._retreat_party_storm(me, foe, who, phase="setup")
            if self._use_abilities(me, foe, who):
                return True
            self._attach_energy(me, who)
            if me.active and self._can_pay_wonder_storm(me, me.active):
                pass
            else:
                self._retreat_party_storm(me, foe, who, phase="finish")
        else:
            self._attach_energy(me, who)
            if self.strats[who].name == "celebration":
                if self._use_abilities(me, foe, who):
                    return True
                self._celebration_engine(me, who)
                if getattr(self, "winner", None):
                    return True
                self._celebration_align_attacker(me, who)
            elif self.strats[who].name in {"electro_rain", "regidrago"}:
                self._align_spread_attacker(me, foe, who)
            else:
                self._maybe_retreat(me, foe, who)
            if self.strats[who].name == "mill":
                self._mill_proxy_turn(me, foe)

        if self.strats[who].name == "party":
            # After attach, Mewtwo/Mega can pay retreat and Party again, then return to the tank.
            if not (self._want_storm_line(me, foe, who)):
                if self._use_abilities(me, foe, who):
                    return True
            self._note_party_progress(me, who)
        elif self.strats[who].name == "g":
            if self._use_abilities(me, foe, who):
                return True
            self._g_match_horn_hands(me, foe, who)
        if getattr(self, "winner", None):
            return True
        if not self._try_draw_end_turn(me, who) and not self._try_sleepy_voice(me, who):
            can_attack = not (first_turn and who == self.first and self.rules.first_player_no_attack)
            if self._seeker_then_attack(me, foe, who, can_attack):
                # A KO returns before the usual end-of-turn cleanup. The balloon
                # still leaves at the end of the opponent's turn.
                before_cleanup = self._board_sides() if self.trace_on else None
                self._discard_opponent_turn_tools(who)
                self._record_if_board_changed("End of turn", before_cleanup)
                return True

        before_cleanup = self._board_sides() if self.trace_on else None
        if me.active:
            me.active.status &= ~ST_PARALYZED
        self._expire_disabled_attacks(me)
        self.energy_attack_lock.pop(who, None)
        self._expire_turn_markers(who)
        me.item_lock = False
        me.ko_since_opp_turn = False
        self._record_if_board_changed("End of turn", before_cleanup)
        return False

    def _expire_turn_markers(self, who: str) -> None:
        other = "b" if who == "a" else "a"
        for mon in self.players[who].in_play():
            mon.retreat_locked = False
            if getattr(mon, "disabled_self", None):
                mon.disabled_self = None
            if getattr(mon, "disabled_self_pending", None):
                mon.disabled_self = mon.disabled_self_pending
                mon.disabled_self_pending = None
        for mon in self.players[other].in_play():
            mon.prevent_basic_damage = False
            mon.prevent_attack_damage = False
            mon.reduce_damage_next_turn = 0
        self.players[who].victory_star_used = False
        self.players[who].glimwood_used = False
        for side in self.players.values():
            for mon in side.in_play():
                if mon.weakness_override_expires == (self.turn, who):
                    mon.weakness_override = None
                    mon.weakness_override_expires = None
        if self.blank_active_until == who:
            self.blank_active_until = None
            self.blank_active_owner = None
        self._discard_end_of_turn_tools(who)
        self._discard_attached_end_of_turn(who)
        self._discard_opponent_turn_tools(who)

    def _sleep_check_flips(self) -> int:
        """One coin, or two while Slumbering Forest is in play."""
        if any(eff.get("kind") == "sleep_check_two_coins" for eff in (self.stadium_effects or [])):
            return 2
        return 1

    def _wake_asleep(self, mon: Pokemon) -> None:
        """Between turns the owner flips. Asleep ends only when every coin is heads.

        Slumbering Forest flips 2 coins. Either tails and the Pokémon is still Asleep.
        """
        if not (mon.status & ST_ASLEEP):
            return
        flips = self._sleep_check_flips()
        if flips > 1:
            self._bump("slumbering_forest")
        if all(self.rng.random() < 0.5 for _ in range(flips)):
            mon.status &= ~ST_ASLEEP

    def _between_turns(self, me: Player) -> None:
        # Attack damage from the previous turn has already been checked for a KO.
        before = None
        if self.trace_on:
            before = (self._side_view(self.players["a"]), self._side_view(self.players["b"]))
        self._attack_damaged_ids.clear()
        self._freezing_shroud()
        if me.active:
            mon = me.active
            if mon.status & ST_POISONED:
                mon.damage += 10
                self._bump("poison_ticks")
            if mon.status & ST_BURNED:
                mon.damage += 20
                self._bump("burn_ticks")
                if self.rng.random() < 0.5:
                    mon.status &= ~ST_BURNED
        # The check after each turn covers both Active Pokémon. A baby that just
        # fell Asleep flips before the opponent attacks.
        other = self.players["b" if me.name == "A" else "a"]
        for player in (me, other):
            if player.active:
                self._wake_asleep(player.active)
        if self.trace_on and before != (self._side_view(self.players["a"]), self._side_view(self.players["b"])):
            self._record_frame("Pokémon Checkup", log_index=-1)

    def _play_basics(self, me: Player) -> None:
        if self._kecleon_doll_hold_plays(me):
            return
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "roast":
            if self._roast_ran.get(who) == self.turn:
                return
            self._roast_ran[who] = self.turn
            foe = self.players["b" if who == "a" else "a"]
            self._roast_main(me, foe, who)
            return
        strat = self.strats[who]
        aces = {n.lower() for n in strat.search_aces}
        backups = {n.lower() for n in strat.backups}
        insurance = {n.lower() for n in strat.insurance}
        closers = {n.lower() for n in strat.closers}
        ace_out = (not aces) or any(me.card(m.card_i).name.lower() in aces for m in me.in_play())

        def prio(card_i: int) -> tuple:
            card = me.card(card_i)
            name = card.name.lower()
            if strat.name == "celebration":
                return (self._celebration_bench_rank(name), -(card.hp or 0))
            if strat.name == "doll":
                return doll_ai.bench_prio(self, me, card)
            if strat.name == "mill":
                if name == "manaphy":
                    return (0, 0)
                if self._prints_playground(card):
                    return (1, 0)
                if self._prints_eeeeeeek(card):
                    return (1, 1)
                if self._sweet_face(card):
                    return (1, 2)
                if name == "victini":
                    return (2, 0)
                if name == "wiglett":
                    return (3, 0)
                if self._sleepy_voice_card(card):
                    return (3, 1)
                return (4, 0)
            if strat.name == "g":
                rank = {
                    "clefairy": 0,
                    "indeedee": 1,
                    "emolga": 2,
                    "trapinch": 2,
                    "starly": 3,
                    "ledyba": 4,
                    "flutter mane": 5,
                    "munkidori": 6,
                    "hop's cramorant": 7,
                    "oranguru": 7,
                    "plusle": 8,
                    "iron boulder": 9,
                    "relicanth": 10,
                    "kecleon": 11,
                    "mewtwo": 12,
                    "tornadus": 12,
                    "misdreavus": 12,
                    "gimmighoul": 13,
                    "dedenne": 14,
                    "drifloon": 15,
                    "scatterbug": 15,
                }
                foe = self.players["b" if who == "a" else "a"]
                if self._facing_demolish(me) or self._foe_has_stance(me):
                    rank["plusle"] = 1
                    rank["iron boulder"] = 2
                return (rank.get(name, 20), -(card.hp or 0))
            if strat.name == "kecleon" and name == "latias ex":
                # After Kecleon and the backup bodies, before Hoopa takes the last slot.
                return (2, 0)
            if strat.name == "kecleon" and name == "jirachi-ex":
                # Hoopa plays first when it is still in hand, so Stellar Guidance
                # sees the Supporter search after Scoundrel Ring. Once Hoopa is
                # out, Jirachi takes the next open slot ahead of a second Hoopa.
                hoopa_out = any(me.card(m.card_i).name.lower() == "hoopa-ex" for m in me.in_play())
                hoopa_hand = any(me.card(i).name.lower() == "hoopa-ex" for i in me.hand)
                if not hoopa_out and hoopa_hand:
                    return (6, 0)
                return (4, 0)
            if name in aces:
                bonus = 80 if self._invitation_attack(card) else 0
                return (0, -(bonus + self._print_value(card, strat)))
            if name in closers:
                return (1, 0)
            if name in backups:
                return (2, -(card.hp or 0))
            if name in insurance:
                return (3, -(card.hp or 0))
            fuel = self._ace_energy_types(me, strat)
            if strat.insurance_non_fuel and name not in aces and name not in closers and (
                card.as_energy_type or ""
            ) not in fuel:
                return (4, -(card.hp or 0))
            if self._is_ace_searcher(card) or self._is_family_caller(card):
                return (5, 0)
            if strat.name in {"mew_baby", "baby"} and name == "manaphy":
                # After the 30 HP babies, into the slot those babies left open.
                return (9, 1)
            return (9, 0)

        # Aces, then fallback attackers, then KO insurance — never random fuel.
        # Kecleon walks the hand twice. Hoopa-EX's search can put Jirachi-EX
        # into the hand, and Stellar Guidance only searches when that Basic is
        # played from the hand before the Supporter.
        passes = 2 if strat.name == "kecleon" else 1
        for _ in range(passes):
            ordered = sorted((i for i in list(me.hand) if self._is_playable_pokemon(me.card(i))), key=prio)
            for card_i in ordered:
                card = me.card(card_i)
                if card_i not in me.hand:
                    continue
                if not self._wants_in_play(me, card, strat, ace_out=ace_out):
                    continue
                if me.active is None:
                    me.hand.remove(card_i)
                    me.active = Pokemon(card_i=card_i, played_turn=self.turn)
                    self._bump(f"saw_play:{card.name}")
                    self._log(f"{me.name} promotes {card.name}")
                elif self._bench_room_for(me, card):
                    me.hand.remove(card_i)
                    me.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
                    self._bump(f"saw_play:{card.name}")
                    self._log(f"{me.name} benches {card.name}")
                    self._on_benched(me, me.bench[-1], from_hand=True)
                if card.name.lower() in aces:
                    ace_out = True
        if strat.hold_as_energy:
            return
        reserve = 0 if ace_out else 1
        if self.rng.random() > strat.bench_fill and len(me.bench) >= 1:
            return
        hold_tera = 1 if strat.name in {"mew_baby", "baby"} and self._mew_hold_tera_slot(me) else 0
        basics = [i for i in list(me.hand) if self._is_playable_pokemon(me.card(i))]
        while basics and len(me.bench) < self._bench_limit(me) - reserve - hold_tera:
            card_i = basics.pop(0)
            if card_i not in me.hand:
                continue
            if strat.one_mew and not self._wants_in_play(me, me.card(card_i), strat):
                continue
            if strat.name == "mill" and not self._wants_in_play(me, me.card(card_i), strat):
                continue
            if strat.name == "doll" and not self._wants_in_play(me, me.card(card_i), strat):
                continue
            if strat.name == "kecleon" and not self._wants_in_play(me, me.card(card_i), strat):
                continue
            if not self._bench_room_for(me, me.card(card_i)):
                continue
            me.hand.remove(card_i)
            me.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
            self._bump(f"saw_play:{me.card(card_i).name}")
            self._log(f"{me.name} benches {me.card(card_i).name}")
            self._on_benched(me, me.bench[-1], from_hand=True)

    def _evolve(self, me: Player, foe: Player | None = None, who: str | None = None) -> None:
        who = who or ("a" if me.name == "A" else "b")
        foe = foe or self.players["b" if who == "a" else "a"]
        strat = self.strats[who]
        if strat.name != "roast":
            self._use_grand_tree(me, who)
        if strat.name == "roast":
            return
        if strat.name == "party":
            self._evolve_party(me, foe, who)
            return
        if strat.name == "slash":
            self._evolve_slash(me, who)
            return
        if strat.name == "g":
            self._evolve_g(me, foe, who)
            return
        if strat.name == "aura":
            self._evolve_named(me, who, ["Mega Lucario ex", "Hariyama"])
            return
        if strat.name == "starmie":
            self._evolve_named(
                me,
                who,
                ["Mega Starmie ex", "Mega Froslass ex", "Froslass", "Dudunsparce ex", "Dudunsparce"],
            )
            return
        if self.rng.random() > strat.evolve_asap:
            return
        changed = True
        while changed:
            changed = False
            for evo_i in list(me.hand):
                evo = me.card(evo_i)
                if not evo.is_pokemon or not evo.evolves_from:
                    continue
                target = self._legal_evolve_target(me, who, evo)
                if target is None:
                    continue
                self._do_evolve(me, target, evo_i)
                changed = True
                break

    def _evolve_named(self, me: Player, who: str, order: list[str]) -> None:
        changed = True
        while changed:
            changed = False
            for want in order:
                for evo_i in list(me.hand):
                    evo = me.card(evo_i)
                    if evo.name.lower() != want.lower() or not evo.evolves_from:
                        continue
                    target = self._find_evolve_target(me, evo)
                    if target is None or not self._can_evolve_now(me, who, target, evo):
                        continue
                    self._do_evolve(me, target, evo_i)
                    changed = True
                    break
                if changed:
                    break

    def _legal_evolve_target(self, me: Player, who: str, evo: Card) -> Pokemon | None:
        """A Pokémon this card may evolve now. Active wins when several may.

        A Wiglett played this turn is not a legal target yet. An older Wiglett
        on the bench still is. Broken Time-Space makes the fresh one legal too.
        Rare Candy is only the backup when no direct parent can evolve.
        """
        want = (evo.evolves_from or "").lower()
        direct: list[Pokemon] = []
        candy: list[Pokemon] = []
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == want:
                if self._can_evolve_now(me, who, mon, evo):
                    direct.append(mon)
            elif self._candy_skip(me, mon, evo) and self._can_evolve_now(me, who, mon, evo):
                candy.append(mon)
        legal = direct or candy
        if not legal:
            return None
        if me.active in legal:
            return me.active
        return legal[0]

    def _find_evolve_target(self, me: Player, evo: Card) -> Pokemon | None:
        want = (evo.evolves_from or "").lower()
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == want:
                return mon
        if self._has_named(me, "Rare Candy") and (evo.stage or "").lower() in {"stage2", "stage 2"}:
            # Find a basic in the same family by name prefix is unreliable; try dex later.
            for mon in me.in_play():
                base = me.card(mon.card_i)
                if base.is_basic and self._same_line(base, evo):
                    return mon
        return None

    def _lineage_parent(self, name: str) -> Card | None:
        key = (name or "").lower()
        if not key:
            return None
        for player in self.players.values():
            for card in player.cards:
                if card.name.lower() == key:
                    return card
        try:
            from app.seed_data import fallback_named

            return fallback_named(name)
        except Exception:
            return None

    def _same_line(self, basic: Card, evo: Card) -> bool:
        if evo.evolves_from and evo.evolves_from.lower() == basic.name.lower():
            return True
        seen: set[str] = set()
        name = (evo.evolves_from or "").lower()
        basic_name = basic.name.lower()
        while name and name not in seen:
            seen.add(name)
            if name == basic_name:
                return True
            parent = self._lineage_parent(name)
            if parent is None:
                break
            name = (parent.evolves_from or "").lower()
        return False

    def _candy_skip(self, me: Player, target: Pokemon, evo: Card | None) -> bool:
        """Printed Rare Candy: Basic in play → Stage 2 in hand, skipping Stage 1."""
        if evo is None or not self._has_named(me, "Rare Candy"):
            return False
        if not me.card(target.card_i).is_basic:
            return False
        return (evo.stage or "").lower() in {"stage2", "stage 2"} and self._same_line(
            me.card(target.card_i), evo
        )

    def _do_evolve(self, me: Player, target: Pokemon, evo_i: int, *, from_hand: bool = True) -> None:
        evo = me.card(evo_i)
        skip = self._candy_skip(me, target, evo) if from_hand else False
        if from_hand:
            me.hand.remove(evo_i)
        else:
            me.deck.remove(evo_i)
        target.underneath.append(target.card_i)
        if skip:
            candy = self._first_named(me, "Rare Candy")
            if candy is not None:
                me.hand.remove(candy)
                me.discard.append(candy)
                self._bump("rare_candy")
        target.card_i = evo_i
        target.played_turn = self.turn
        target.ability_used = False
        self._enforce_tera_bench(me)
        evo_name = me.card(evo_i).name.lower()
        self._bump(f"saw_play:{me.card(evo_i).name}")
        if "mega clefable" in evo_name:
            self._bump("mega_in_play")
        if evo_name == "clefable ex":
            self._bump("lunar_zone_play")
        self._log(f"{me.name} evolves into {me.card(evo_i).name}")
        self._on_evolve(
            me,
            foe=self.players["b" if me.name == "A" else "a"],
            evolved=target,
            from_hand=from_hand,
        )

    def _has_named(self, me: Player, name: str) -> bool:
        return any(me.card(i).name.lower() == name.lower() for i in me.hand)

    def _first_named(self, me: Player, name: str) -> int | None:
        for i in me.hand:
            if me.card(i).name.lower() == name.lower():
                return i
        return None

    def _is_players_first_turn(self, who: str) -> bool:
        if who == self.first:
            return self.turn == 1
        return self.turn == 2

    def _lillie_hand_target(self, who: str, spec: dict[str, Any]) -> int:
        """Printed Lillie: until 6, or first_turn (8) only on that player's first turn."""
        if spec.get("first_turn") and self._is_players_first_turn(who):
            return int(spec["first_turn"])
        return int(spec.get("count") or 6)

    def _lillie_draw_n(self, me: Player, who: str, still_in_hand: bool = False) -> int:
        card = next((me.card(i) for i in me.hand if me.card(i).name.lower() == "lillie"), None)
        spec = parse_draw_until_hand(card.text or "") if card else None
        if spec:
            target = self._lillie_hand_target(who, spec)
        else:
            target = 8 if self._is_players_first_turn(who) else 6
        after = len(me.hand) - (1 if still_in_hand else 0)
        return max(0, min(target - after, len(me.deck)))

    def _can_play_supporter(self, who: str) -> bool:
        if not self.rules.first_player_no_supporter:
            return True
        return not (who == self.first and self.turn == 1)

    def _can_evolve_now(self, me: Player, who: str, target: Pokemon, evo: Card | None = None) -> bool:
        # Devolution Spray: "That Pokémon can't evolve this turn."
        # Broken Time-Space does not override that sentence.
        if target.cannot_evolve_turn == self.turn:
            return False
        # Mega Evolution ex rule on Mega Lucario ex: evolve the turn the Basic
        # was played, including the first turn. Other Megas keep the old timing.
        if evo is not None and (evo.name or "").lower() == "mega lucario ex":
            return True
        # Printed Rare Candy: not first turn, not a Basic put into play this turn.
        # Broken Time-Space does not override that sentence.
        if self._candy_skip(me, target, evo):
            if self.rules.first_turn_no_evolve and self._is_players_first_turn(who):
                return False
            if target.played_turn == self.turn:
                return False
            return True
        if self._stadium_allows_immediate_evolve() and target.played_turn == self.turn:
            return True
        if self.rules.first_turn_no_evolve and self._is_players_first_turn(who):
            return False
        if target.played_turn == self.turn:
            return False
        return True

    def _stadium_allows_immediate_evolve(self) -> bool:
        return any(e.get("kind") == "evolve_just_played_or_evolved" for e in (self.stadium_effects or []))

    def _evolve_g(self, me: Player, foe: Player, who: str) -> None:
        if self.rules.first_turn_no_evolve and self._is_players_first_turn(who):
            return
        if self.rng.random() > self.strats[who].evolve_asap:
            return
        changed = True
        while changed:
            changed = False
            for evo_i in list(me.hand):
                evo = me.card(evo_i)
                if not evo.is_pokemon or not evo.evolves_from:
                    continue
                if "mega clefable" in evo.name.lower() or evo.name.lower() in {"clefable ex", "clefable"}:
                    continue
                target = self._find_evolve_target(me, evo)
                if target is None or not self._can_evolve_now(me, who, target, evo):
                    continue
                self._do_evolve(me, target, evo_i)
                changed = True
                break
        mega_i = next((i for i in me.hand if "mega clefable" in me.card(i).name.lower()), None)
        if mega_i is not None and self._g_mega_evolve_ok(me, foe, who):
            target = self._g_mega_evolve_target(me)
            if target is not None and self._can_evolve_now(me, who, target, me.card(mega_i)):
                self._do_evolve(me, target, mega_i)
        self._g_evolve_lunar_zone(me, who)
        self._g_evolve_prankish(me, foe, who)

    def _g_evolve_prankish(self, me: Player, foe: Player, who: str) -> None:
        """One Rebel Clash Prankish on a bench Clefairy.

        Printed: when you evolve, you may put an Energy attached to the
        opponent's Active on top of their deck. The Active Clefairy stays
        Party. Do not spend the only engine, and do not evolve when there is
        no Energy to bounce.
        """
        if any(self._is_prankish_clefable(me.card(m.card_i)) for m in me.in_play()):
            return
        evo_i = self._prankish_hand_index(me)
        if evo_i is None:
            return
        if not foe.active or not foe.active.energy:
            return
        evo = me.card(evo_i)
        clefs = [m for m in me.in_play() if self._is_clefairy(me.card(m.card_i))]
        if len(clefs) < 2:
            return
        bench = [
            m
            for m in clefs
            if m is not me.active and self._can_evolve_now(me, who, m, evo)
        ]
        if not bench:
            return
        target = max(bench, key=lambda m: (1 if m.ability_used else 0, len(m.energy)))
        self._do_evolve(me, target, evo_i)

    def _g_evolve_lunar_zone(self, me: Player, who: str) -> None:
        """One Clefable ex on a bench Clefairy once a second Clefairy is out.

        The Active Clefairy stays the Party engine. A second ex is not evolved.
        """
        if self._has_lunar_zone(me):
            return
        ex_i = next((i for i in me.hand if me.card(i).name.lower() == "clefable ex"), None)
        if ex_i is None:
            return
        clefs = [m for m in me.in_play() if self._is_clefairy(me.card(m.card_i))]
        if len(clefs) < 2:
            return
        bench = [m for m in clefs if m is not me.active]
        pool = bench or clefs
        target = max(pool, key=lambda m: (1 if m.ability_used else 0, len(m.energy)))
        if not self._can_evolve_now(me, who, target, me.card(ex_i)):
            return
        self._do_evolve(me, target, ex_i)

    def _play_trainers(self, me: Player, foe: Player, who: str) -> None:
        if self._kecleon_doll_hold_plays(me):
            self._kecleon_doll_hold_boss(me, foe, who)
            return
        if self.strats[who].name == "roast":
            return
        strat = self.strats[who]
        # Greedy AI dumps every Item. Thrifty family play holds them unless needed.
        max_plays = 10 if strat.item_spend >= 0.75 else 1
        for _ in range(max_plays):
            found = self._pick_trainer(me)
            if found is None:
                return
            card = me.card(found)
            if card.is_supporter:
                me.supporter_used = True
            me.hand.remove(found)
            name = card.name.lower()
            proxy = self._proxy_effect(card)
            if proxy and not proxy.get("setup_only"):
                if not self._put_proxy_in_play(me, found):
                    me.hand.append(found)
                    if card.is_supporter:
                        me.supporter_used = False
                    return
                self._log(f"{me.name} plays {card.name}")
                self._bump("proxy_play")
                self._bump(f"saw_play:{card.name}")
                benched = next((mon for mon in me.bench if mon.card_i == found), None)
                if benched is not None:
                    self._on_benched(me, benched, from_hand=True)
                self._mew_refresh_bench(me, strat)
                continue
            if self._is_tool_card(card):
                if not self._attach_tool(me, who, found):
                    me.hand.append(found)
                    if card.is_supporter:
                        me.supporter_used = False
                    return
                self._log(f"{me.name} plays {card.name}")
                self._mew_refresh_bench(me, strat)
                continue
            if name not in {"ultra ball"}:
                self._place_discarded(me, found)
            forced_bounce = False
            if strat.name in {"mew_baby", "baby"} and self._is_bounce_supporter(card):
                # Active Manaphy comes off first: Penny returns that Basic, then it
                # is replayed to the Bench when Wave Veil is needed. Otherwise Penny
                # picks up the charged Mew ex that would be Knocked Out, or a Baby
                # when Terapagos ex needs the bench spot.
                self._forced_bounce_target = self._mew_penny_target(me, foe) or self._mew_tera_slot_bounce(me)
                forced_bounce = True
            elif strat.name == "kecleon" and (
                self._is_bounce_supporter(card) or self._is_scoop_net(card)
            ):
                # Penny: "Put 1 of your Basic Pokémon and all attached cards into your hand."
                # Scoop Up Cyclone: "Put 1 of your Pokémon and all attached cards into your hand."
                # Scoop Up Net: "Put 1 of your Pokémon that isn't a Pokémon V or a Pokémon-GX
                # into your hand. (Discard all attached cards.)"
                # Hoopa-EX comes back so Scoundrel Ring can search again. Jirachi-EX comes
                # back so Stellar Guidance can search a Supporter. Penny then takes a
                # damaged Basic. Cyclone takes a damaged Pokémon that is not Basic.
                # Net uses that same replay order and discards the attached cards.
                effects = parse_trainer_effects(card.text or "")
                if any(eff.get("kind") == "scoop_non_v_gx_to_hand" for eff in effects):
                    self._forced_bounce_target = self._kecleon_net_target(me)
                else:
                    any_pokemon = any(
                        eff.get("kind") == "return_pokemon_to_hand" and not eff.get("basic_only")
                        for eff in effects
                    )
                    self._forced_bounce_target = (
                        self._kecleon_cyclone_target(me) if any_pokemon else self._kecleon_penny_target(me)
                    )
                forced_bounce = True
            try:
                self._resolve_trainer(me, foe, card, who=who, card_i=found)
            finally:
                if forced_bounce:
                    self._forced_bounce_target = None
            self._log(f"{me.name} plays {card.name}")
            if strat.name == "doll" and name == "lillie's determination":
                self._bump("doll_determination")
            self._mew_refresh_bench(me, strat)

    def _pick_trainer(self, me: Player) -> int | None:
        """Prefer search items (balls) when key Pokémon are not yet available."""
        who = "a" if me.name == "A" else "b"
        foe = self.players["b" if who == "a" else "a"]
        strat = self.strats[who]
        self._next_turn_damage_cache = None
        in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        in_hand = {me.card(i).name.lower() for i in me.hand}
        hunt = [n.lower() for n in (strat.search_aces or strat.protect)]
        if strat.name == "celebration":
            missing_ace = self._celebration_missing_hunt(me, in_play, in_hand)
        elif strat.hold_as_energy and hunt:
            missing_ace = [] if any(n in in_play or n in in_hand for n in hunt) else hunt
        else:
            missing_ace = [n for n in hunt if n not in in_play and n not in in_hand]
        missing_protect = missing_ace

        candidates: list[tuple[float, int]] = []
        # Several Petrel copies share one collapse. The next pick rebuilds it.
        self._petrel_pick = None
        self._petrel_pick_ready = False
        self._junk_pick = None
        self._junk_pick_ready = False
        hold_for_bounce = strat.name == "party" and self._save_supporter_for_bounce(me, foe)
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_trainer or card.name.lower() == "rare candy":
                continue
            if card.is_supporter and me.supporter_used:
                continue
            if card.is_supporter and not self._can_play_supporter(who):
                continue
            if (card.is_item or self._is_tool_card(card)) and me.item_lock:
                continue
            if self._trainer_blocked_by_discard(me, card):
                continue
            name = card.name.lower()
            if name == "ultra ball" and len(me.hand) < 3:
                # Printed cost is discard 2 other cards. Without them the card cannot be played.
                continue
            if name == "ultra ball" and strat.name == "party" and not self._ultra_ball_discards_are_safe(me):
                # Keep the retreat Energy and Wondrous Patch. Ultra Ball needs two other cards.
                continue
            score = 0.0
            if name in {"ultra ball", "poké ball", "poke ball"} and missing_protect:
                score += 8
            elif name in {"ultra ball", "poké ball", "poke ball"}:
                score += 3
            elif name in {"nest ball", "nesting ball"}:
                slots = self._bench_limit(me) - len(me.bench)
                aces = {n.lower() for n in strat.search_aces}
                copies = sum(1 for n in self._in_play_names(me) if n in aces)
                if copies >= max(1, strat.max_ace_copies) and strat.name == "demolish":
                    score -= 8
                elif strat.name == "party" and slots > 0:
                    storm = self._want_storm_line(me, foe, who)
                    have_mewtwo = self._mewtwo_mon(me) is not None or any(
                        self._is_mewtwo(me.card(i)) for i in me.hand
                    )
                    clefairy_count = self._count_named_in_play(me, "Clefairy")
                    if self._facing_aura(me):
                        # Nest finds a Basic. Vs Lucario that Basic is Clefairy, not Mewtwo.
                        if clefairy_count < self._clefairy_play_cap(me):
                            score += 12
                        else:
                            score -= 6
                    elif self._invitation_held_for_dump(me, who) and have_mewtwo:
                        # Leave deck Clefairy for Moon-Viewing Invitation instead of Nesting them.
                        score -= 10
                    elif storm:
                        # Bench Party engines first; Wonder Storm does not need Mewtwo.
                        if clefairy_count < self._clefairy_play_cap(me):
                            score += 12
                        else:
                            score += 2
                    elif not have_mewtwo:
                        score += 13
                    elif clefairy_count < self._clefairy_play_cap(me):
                        score += 6
                    else:
                        score += 2
                elif strat.name == "slash" and slots > 0:
                    deck_names = {me.card(i).name.lower() for i in me.deck}
                    have_tank = self._slash_tank_mon(me) is not None
                    have_cat = any(
                        me.card(m.card_i).name.lower() in {"sprigatito", "floragato"} for m in me.in_play()
                    )
                    if not have_tank and any("wo-chien" in n for n in deck_names):
                        score += 14
                    elif not have_cat and "sprigatito" in deck_names:
                        score += 10
                    else:
                        score -= 20
                elif strat.name == "invisible" and slots > 0:
                    have_mime = any(self._is_mr_mime(me.card(m.card_i)) for m in me.in_play())
                    have_worm = any(self._is_orthworm(me.card(m.card_i)) for m in me.in_play())
                    if not have_mime:
                        score += 14
                    elif not have_worm:
                        score += 10
                    elif copies < max(1, strat.max_ace_copies):
                        score += 5
                    else:
                        score += 1
                elif strat.name == "crunch" and slots > 0:
                    have_worm = any(self._is_orthworm(me.card(m.card_i)) for m in me.in_play())
                    if not have_worm:
                        score += 14
                    else:
                        score -= 6
                elif missing_protect and slots > 0:
                    score += 10
                elif slots > 0:
                    score += 3
                else:
                    score -= 5
            elif name in {"buddy-buddy poffin", "buddy buddy poffin"}:
                slots = self._bench_limit(me) - len(me.bench)
                if strat.name in {"mew_baby", "baby"}:
                    score += 25 if slots > 0 else -10
                elif strat.name == "phantom":
                    have_dreepy = any(me.card(m.card_i).name.lower() == "dreepy" for m in me.in_play()) or any(
                        me.card(i).name.lower() == "dreepy" for i in me.hand
                    )
                    have_budew = any(me.card(m.card_i).name.lower() == "budew" for m in me.in_play())
                    if slots > 0 and (not have_dreepy or not have_budew):
                        score += 14
                    else:
                        score -= 8
                else:
                    clef = self._count_named_in_play(me, "Clefairy")
                    cap = self._clefairy_play_cap(me) if strat.name == "party" else max(1, strat.max_ace_copies)
                    have_mewtwo = self._mewtwo_mon(me) is not None or any(
                        self._is_mewtwo(me.card(i)) for i in me.hand
                    )
                    if slots > 0 and clef < cap:
                        # Hunt Mewtwo first; extra Poffin copies are 60 HP prize fodder.
                        score += 6 if not have_mewtwo else 11
                        if have_mewtwo and clef <= 1:
                            score += 3
                    else:
                        score -= 5
            elif name == "energy search":
                if strat.name == "party":
                    have_mewtwo = any(self._is_mewtwo(me.card(m.card_i)) for m in me.in_play()) or any(
                        self._is_mewtwo(me.card(i)) for i in me.hand
                    )
                    clef = self._count_named_in_play(me, "Clefairy") + sum(
                        1 for i in me.hand if self._is_clefairy(me.card(i))
                    )
                    if not have_mewtwo:
                        score += 12
                    elif clef < self._clefairy_play_cap(me):
                        score += 8
                    else:
                        score += 5
                elif strat.name == "slash":
                    have_tank = self._slash_tank_mon(me) is not None or any(
                        self._is_slash_tank(me.card(i)) for i in me.hand
                    )
                    have_cat = any(
                        me.card(m.card_i).name.lower() in {"sprigatito", "floragato"} for m in me.in_play()
                    ) or any(me.card(i).name.lower() == "sprigatito" for i in me.hand)
                    if not have_tank:
                        score += 12
                    elif not have_cat:
                        score += 10
                    elif me.active and not self._hand_has_attachable_energy(me, who):
                        score += 8
                    else:
                        score += 6
                elif strat.name == "g":
                    if me.active and not self._hand_has_attachable_energy(me, who):
                        score += 8
                    else:
                        score += 5
                elif missing_protect and self.rules.pokemon_as_energy:
                    score += 8
                elif missing_protect:
                    score += 4
                elif me.active and not self._hand_has_attachable_energy(me, who):
                    score += 5
                else:
                    score += 0.5
            elif name == "switch":
                if strat.name == "slash":
                    if me.active and self._slash_ko(me, foe):
                        score -= 20
                    elif me.active and any(self._slash_ko(me, foe, mon) for mon in me.bench):
                        score += 14
                    elif me.active and not self._is_slash_tank(me.card(me.active.card_i)) and any(
                        self._is_slash_tank(me.card(m.card_i)) for m in me.bench
                    ):
                        score += 12
                    else:
                        score -= 20
                elif strat.name == "party":
                    score -= 20
                elif strat.name == "demolish" and me.active and not self._is_ogerpon(me.card(me.active.card_i)) and me.bench:
                    score += 9
                elif strat.name == "crunch" and me.active and not self._is_orthworm(me.card(me.active.card_i)) and me.bench:
                    score += 10
                elif strat.name == "g":
                    # Same gate as Surfer: do not discard Switch when nothing should come in.
                    score += 16 if self._g_incoming_idx(me, who) is not None else -8
                elif me.bench:
                    score += 1
                else:
                    score -= 5
            elif name == "arven":
                belt_ready = any(
                    m.tool is not None and "maximum belt" in me.card(m.tool).name.lower()
                    for m in me.in_play()
                ) or any("maximum belt" in me.card(i).name.lower() for i in me.hand)
                charm_ready = any(
                    m.tool is not None and "bravery charm" in me.card(m.tool).name.lower()
                    for m in me.in_play()
                ) or any("bravery charm" in me.card(i).name.lower() for i in me.hand)
                if strat.name == "party" and not belt_ready:
                    # Belt is the Ogerpon Photon plan; Storm line must not waste turns on it.
                    # Arven is Tool + Item (Search/Nest), so it outranks Tool Box.
                    score += -40 if self._want_storm_line(me, foe, who) else 22
                elif strat.name == "slash" and not belt_ready:
                    score += 12
                elif strat.name == "crunch" and (not belt_ready or not charm_ready):
                    score += 11
                else:
                    score += 6
                if strat.name in {"mew_baby", "baby"} and self._mew_wants_max_potion_tutor(me):
                    # Arven is Item + Tool. Fetch the full heal before another Poffin.
                    score += 20
                if strat.name in {"mew_baby", "baby"} and self._mew_wants_balloon_tutor(me):
                    score += 12
                if strat.name in {"mew_baby", "baby"} and self._mew_arven_prevents_ko(me, foe):
                    # An HP Tool that keeps the Energy on Mew ex beats bouncing it.
                    score += 40
            elif name == "hop":
                if strat.name == "crunch":
                    # Thin toward ≤3 for Crunch-Time Rush; avoid deck-out.
                    if len(me.deck) <= 3:
                        score -= 20
                    elif len(me.deck) <= 6:
                        score += 12
                    else:
                        score += 9
                elif strat.name == "party" and self._want_storm_line(me, foe, who):
                    # 30-card Storm line still decks out if it Hop-mills — never Hop-mill.
                    score -= 20
                elif strat.name == "slash":
                    if len(me.deck) <= 10:
                        score -= 12
                    else:
                        score += 3
                elif len(me.deck) <= 8:
                    score -= 10
                elif strat.name == "party":
                    # Draw 3 before tutoring so Hop can still hit Search, Nest, or the ace.
                    score += 17
                else:
                    score += 3
            elif name == "lillie":
                n = self._lillie_draw_n(me, who, still_in_hand=True)
                if n <= 0:
                    score -= 8
                elif strat.name == "party" and self._want_storm_line(me, foe, who):
                    score -= 20
                elif len(me.deck) <= 8:
                    score -= 10
                elif strat.name in {"party", "g"}:
                    # Draw before tutoring. On G this is above Iris (15, must
                    # discard) and Drayton (13, top 7) whenever Lillie draws.
                    score += 17 + (n - 3)
                else:
                    score += 3 + max(0, n - 3)
            elif name == "jacq":
                if strat.name == "slash":
                    have_flora = any(self._is_floragato(me.card(m.card_i)) for m in me.in_play()) or any(
                        me.card(i).name.lower() == "floragato" for i in me.hand
                    )
                    score += 12 if not have_flora else 2
                elif strat.name == "party" and self._mega_mon(me) is None:
                    score += 8
                else:
                    score += 3
            elif name == "counter catcher":
                if len(me.prizes) > len(foe.prizes) and foe.bench:
                    if strat.name == "party":
                        if self._boss_closes_this_turn(me, foe, who):
                            score += 24
                        elif self._metronome_boss_target(me, foe) is not None:
                            score += 22
                        else:
                            score += -12
                    elif strat.name in {"mew_baby", "baby"}:
                        # An Item, so it goes ahead of the Supporter that would pull the same target.
                        score += self._mew_gust_score(me, foe) + 2
                    else:
                        score += 10
                else:
                    score -= 20
            elif name == "collapsed stadium":
                if self.stadium_name == "Collapsed Stadium":
                    score -= 6
                elif strat.name == "phantom":
                    # Bump an enemy Battle Cage before Diving: bench counters are the plan.
                    score += 14 if self.stadium_name == "Battle Cage" else 8
                else:
                    score += 2
            elif "professor" in name and "turo" not in name:
                mewtwo_only_in_hand = self._mewtwo_mon(me) is None and any(
                    self._is_mewtwo(me.card(i)) for i in me.hand
                )
                score += -12 if mewtwo_only_in_hand else (8 if len(me.hand) <= 4 else 4)
            elif name == "acerola":
                score += 9 if self._acerola_helps(me, foe, who) else -8
            elif name == "beach court":
                score += 8 if strat.name == "party" and self.stadium_name != "Beach Court" else (3 if self.stadium_name != "Beach Court" else -4)
            elif name == "surfing beach":
                if self.stadium_name == "Surfing Beach":
                    score -= 6
                elif strat.name == "starmie":
                    score += 12
                else:
                    score += 2
            elif name == "risky ruins":
                if self.stadium_name == "Risky Ruins":
                    score -= 6
                elif strat.name == "phantom":
                    score += 14 if self.stadium_name == "Battle Cage" else 10
                else:
                    score += 3
            elif name == "moonlight stadium":
                if self.stadium_name == "Moonlight Stadium":
                    score -= 6
                elif self.stadium_name == "Battle Cage":
                    # Cage already shields the bench. Do not give that up for retreat.
                    score -= 12
                elif strat.name == "party" and self._moonlight_early(me):
                    # Above Battle Cage vs Dive (19) so the pivot lands before the shield.
                    score += 21
                elif strat.name == "party" and not self._has_lunar_zone(me):
                    score += 8
                else:
                    score += 1
            elif (
                strat.name in {"mew_baby", "baby"}
                and (card.trainer_kind or "").lower() == "stadium"
                and self._bench_raise_effect(parse_ability_effects(card.text or "")) is not None
            ):
                # Above Poffin (25) so the new slots exist before the search benches into them.
                # Held until waiting Babies outnumber the open slots.
                score += 30 if self._mew_bench_raise_gain(me, card) >= 1 else -20
            elif name == "area zero underdepths" and strat.name in {"mew_baby", "baby"}:
                if (self.stadium_name or "").lower() == "area zero underdepths":
                    score -= 20
                elif self._player_has_tera(me) and self._mew_burst_ready(me):
                    # Above Battle Cage and Poffin, so the burst stadium lands first.
                    score += 32
                else:
                    score -= 20
            elif name == "battle cage":
                if self.stadium_name == "Battle Cage":
                    score -= 6
                elif strat.name == "party" and self._keep_moonlight_stadium(me):
                    # Early Party pivot stays up. Cage replaces it once that window closes.
                    score -= 8
                elif strat.name in {"mew_baby", "baby"} and (
                    self._mew_keep_area_zero(me) or self._mew_keep_bench_raise(me)
                ):
                    score -= 30
                elif strat.name in {"mew_baby", "baby"}:
                    score += 22 if self._facing_phantom(me) else 15
                elif strat.name == "party" and self._metronome_line_this_turn(me, foe):
                    # Cage blanks both benches' opp counters, including our copied Dive.
                    score -= 20
                elif strat.name == "party" and self._facing_phantom(me):
                    # Bench-counter shield vs Dive: above Hop/Lillie 17, below Belt 21.
                    score += 19
                elif strat.name == "party":
                    score += 1
                else:
                    score += 3
            elif name == "rosa's encouragement":
                score += 14 if self._rosa_can_play(me, foe) else -8
            elif name == "special red card":
                score += 12 if self._special_red_card_can_play(foe) else -8
            elif self._is_tool_card(card):
                if self._tool_target(me, who, card) is None:
                    score -= 6
                elif strat.name in {"mew_baby", "baby"} and "bursting balloon" in name:
                    # Attach before Research discards the hand. Babies take the balloon.
                    score += 18
                elif strat.name in {"mew_baby", "baby"} and name == "bravery charm":
                    # Mew ex is the HP tool. A Baby does not want the +50.
                    score += 16
                elif strat.name == "party" and "maximum belt" in name:
                    # Attach a found Belt before Hop / Search mill the deck around it.
                    score += 21
                elif name == "hero's cape" and strat.name in {"mew_baby", "baby"}:
                    # +100 HP on Mew. Above Poffin so the cape lands before another baby.
                    score += 26
                elif name == "survival brace" and strat.name in {"mew_baby", "baby"}:
                    # One lethal attack from full HP. Charm (+8) takes the Active Mew first.
                    score += 7
                else:
                    score += 8
            elif name == "tulip":
                score += 2
                psychic_discard = sum(
                    1
                    for i in me.discard
                    if (me.card(i).is_pokemon and me.card(i).types and me.card(i).types[0] == "Psychic")
                    or (me.card(i).is_energy and (me.card(i).energy_type or "") == "Psychic")
                )
                if strat.name in {"party", "g"} and psychic_discard >= 3:
                    # Beat Hop 17: recovering 3–4 engines/energy is the turn.
                    score += 20
                elif strat.name in {"party", "g"} and psychic_discard >= 2:
                    score += 8
                elif psychic_discard >= 2 and (not me.active or not me.active.energy):
                    score += 5
            elif name == "energy switch":
                score += 8 if self._energy_switch_helps(me) else 1
            elif name == "super rod":
                recyclable = sum(
                    1
                    for i in me.discard
                    if me.card(i).is_pokemon or me.card(i).is_energy
                )
                if recyclable >= 2 and len(me.deck) <= 12:
                    score += 11
                elif recyclable >= 3:
                    score += 6
                else:
                    score -= 4
            elif name == "earthen vessel":
                if len(me.hand) <= 1:
                    score -= 8
                elif strat.name == "party":
                    have_mewtwo = self._mewtwo_mon(me) is not None or any(
                        self._is_mewtwo(me.card(i)) for i in me.hand
                    )
                    score += 11 if not have_mewtwo else 7
                else:
                    score += 4
            elif name == "energy retrieval":
                basic_nrg = sum(1 for i in me.discard if me.card(i).is_energy)
                if basic_nrg >= 2:
                    score += 9
                elif basic_nrg >= 1:
                    score += 6
                else:
                    score -= 4
            elif name in {"trekking shoes"}:
                score += 6 if strat.name == "g" else 1
            elif name == "potion":
                hurt = [m for m in me.in_play() if m.damage >= 20]
                score += 11 if hurt else -6
            elif name == "max potion":
                mews = self._damaged_mews(me)
                if strat.name in {"mew_baby", "baby"}:
                    # No Energy: heal. Energy stays unless the Mew ex is lost next turn
                    # and Penny cannot pick it up.
                    if self._mew_should_max_potion(me, foe):
                        score += 30 if me.active in mews else 24
                    else:
                        score -= 12
                else:
                    free = [m for m in me.in_play() if m.damage > 0 and not m.energy]
                    score += 11 if free else -8
            elif "venture bomb" in name:
                score += 3
            elif "redeemable ticket" in name:
                score -= 12
            elif name == "tool box":
                belt_ready = any(
                    m.tool is not None and "maximum belt" in me.card(m.tool).name.lower()
                    for m in me.in_play()
                ) or any("maximum belt" in me.card(i).name.lower() for i in me.hand)
                belt_in_deck = any("maximum belt" in me.card(i).name.lower() for i in me.deck)
                if strat.name == "party" and not belt_ready and belt_in_deck:
                    score += -40 if self._want_storm_line(me, foe, who) else 20
                elif strat.name == "slash" and not belt_ready and belt_in_deck:
                    score += 12
                elif not belt_ready and belt_in_deck:
                    score += 6
                else:
                    score += 1
                if strat.name == "party" and self._want_storm_line(me, foe, who):
                    score -= 30
            elif name in {"lillie's determination"}:
                score += 9 if len(me.hand) <= 5 else 5
            elif name in {"boss's orders", "boss's orders (giovanni)", "boss's orders (lysandre)"}:
                if strat.name == "party":
                    # Close the game, or gust Dragapult so Metronome can copy Dive.
                    # Do not yank a 1-prize chump while Charm / Dondozo is still the prize race.
                    if self._boss_closes_this_turn(me, foe, who):
                        score += 24
                    elif self._metronome_boss_target(me, foe) is not None:
                        score += 22
                    else:
                        score += -12
                elif strat.name in {"mew_baby", "baby"}:
                    score += self._mew_gust_score(me, foe)
                else:
                    score += 8 if foe.bench else -6
            elif name == "crispin":
                score += 11 if me.in_play() else -4
            elif name in {"poké pad", "poke pad"}:
                score += self._poke_pad_trainer_score(me, strat, missing_protect)
            elif name == "crushing hammer":
                has_nrg = foe.active is not None and bool(foe.active.energy)
                score += 6 if has_nrg else -3
            elif any(e.get("kind") == "rescue_carrier" for e in parse_trainer_effects(card.text or "")):
                spec = next(
                    e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "rescue_carrier"
                )
                eligible = self._rescue_carrier_targets(me, int(spec.get("max_hp") or 0))
                if len(eligible) >= int(spec.get("count") or 0) >= 2:
                    score += 22 if strat.name in {"mew_baby", "baby"} else 16
                elif eligible:
                    score += 12
                else:
                    score -= 8
            elif any(e.get("kind") == "shuffle_tools_to_deck" for e in parse_trainer_effects(card.text or "")):
                spec = next(
                    e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "shuffle_tools_to_deck"
                )
                picked = self._tools_to_shuffle(me, int(spec.get("count") or 0))
                names = {me.card(i).name.lower() for i in picked}
                if not picked:
                    score -= 12
                elif strat.name in {"mew_baby", "baby"} and "hero's cape" in names:
                    # Cape goes back into the deck before Arven searches for it.
                    score += 44
                elif strat.name in {"mew_baby", "baby"} and (
                    "bursting balloon" in names or "bravery charm" in names
                ):
                    # Below an HP Tool already in hand, above Arven, so the search sees them.
                    score += 22
                elif strat.name in {"mew_baby", "baby"}:
                    score -= 6
                else:
                    score += 8
            elif name == "night stretcher":
                rec_pkm = any(me.card(i).is_pokemon for i in me.discard)
                rec_nrg = any(is_basic_energy(me.card(i)) for i in me.discard)
                if rec_pkm:
                    if strat.name in {"mew_baby", "baby"}:
                        score += 18
                    elif strat.name == "party":
                        score += 10
                    else:
                        score += 8
                elif rec_nrg:
                    score += 6
                else:
                    score -= 4
            elif name == "unfair stamp":
                score += 12 if me.ko_since_opp_turn else -20
            elif name == "judge":
                score += 6 if len(me.hand) <= 3 else 1
            elif name == "irida":
                score += 14 if any(c.is_pokemon and "Water" in (c.types or []) for c in (me.card(i) for i in me.deck)) else 4
            elif name == "surfer":
                if strat.name == "g":
                    boulder_out = any(me.card(m.card_i).name.lower() == "iron boulder" for m in me.in_play())
                    boulder_active = bool(me.active) and me.card(me.active.card_i).name.lower() == "iron boulder"
                    if boulder_active:
                        score -= 20
                    elif boulder_out and self._g_wants_horn_swing(me, foe, who):
                        score += 22 if len(foe.hand) in {4, 5} else 14
                    else:
                        score += 18 if self._g_incoming_idx(me, who) is not None else -8
                else:
                    score += 12 if me.bench else -4
            elif name == "switch cart":
                score += 11 if me.bench else -4
            elif "iris" in name and "fighting spirit" in name:
                score += 15 if len(me.hand) >= 2 and len(me.hand) < 6 else 4
            elif name == "seeker":
                # Each player returns one Bench Pokémon. Party plays this from
                # _try_seeker_board_wipe when that return plus a KO clears the
                # board. The generic picker would send the wrong Bench Pokémon.
                score -= 40
            elif name == "iono":
                if self._iono_refills_deck(me, hand_after=len(me.hand) - 1, deck=len(me.deck)):
                    # Below a gust that takes the last Prize (48), above Penny (34) and Boss (30).
                    score += 40
                else:
                    score += 10 if len(me.hand) <= 3 else 2
            elif name == "hilda":
                if strat.name == "mill":
                    # Mill scores this against Wally and Level Ball.
                    pass
                else:
                    have_mega = any(
                        me.card(m.card_i).name.lower() == "mega starmie ex" for m in me.in_play()
                    ) or any(me.card(i).name.lower() == "mega starmie ex" for i in me.hand)
                    score += 24 if strat.name == "starmie" and not have_mega else 8
            elif name == "lucian":
                score += 8 if len(me.hand) <= 2 else -12
            elif name == "penny" and strat.name in {"mew_baby", "baby"}:
                # Above Research and Iono. Boss and the saving Arven are scored higher.
                # A full bench needs one Baby bounced before Terapagos ex can be played.
                if self._mew_penny_target(me, foe) is not None:
                    score += 34
                elif self._mew_needs_penny_for_tera(me):
                    score += 28
                else:
                    score -= 20
            elif name == "drayton":
                score += 13 if me.deck else -2
            elif name == "lacey":
                # Family Cup starts with 3 prizes remaining → Lacey draws 8.
                score += 16 if len(me.deck) > 8 else -8
            elif name == "wondrous patch":
                if self._patch_storm_plan(me, foe, who) is not None:
                    # The turn-2 line plays this after Party, not as a random Item.
                    score -= 30
                elif self._wondrous_patch_target(me, who) is not None:
                    score += 12
                else:
                    score -= 20
            elif name == "junk arm" and strat.name in {"mew_baby", "baby"}:
                if not self._junk_pick_ready:
                    self._junk_pick = self._mew_junk_plan(me, foe)
                    self._junk_pick_ready = True
                plan = self._junk_pick
                # The Trainer already in hand plays first when the two scores match.
                score += (plan[0] - 0.5) if plan else -20
            elif name == "team rocket's petrel" and strat.name in {"mew_baby", "baby"}:
                if not self._petrel_pick_ready:
                    self._petrel_pick = self._mew_petrel_collapse(me, foe)
                    self._petrel_pick_ready = True
                collapse = self._petrel_pick
                # The card already in hand plays first when the two scores match.
                score += (collapse[0] - 0.25) if collapse else -20
            elif any(
                e.get("kind") == "shuffle_hand_draw_per_bench" for e in parse_trainer_effects(card.text or "")
            ):
                score += self._shuffle_draw_per_bench_score(me, foe, strat, card, missing_protect)
            else:
                spec = next(
                    (
                        e
                        for e in parse_trainer_effects(card.text or "")
                        if e.get("kind") == "search_pokemon_except_lvx"
                    ),
                    None,
                )
                if spec is not None:
                    score += self._search_pokemon_except_lvx_score(me, who)
                else:
                    score += 0.5
            # Greedy Family Cup: Energy Search is also a Pokémon tutor.
            if name == "energy search" and self.rules.pokemon_as_energy and strat.item_spend >= 0.75:
                score += 3
            if strat.name == "g" and self._g_wants_horn_swing(me, foe, who):
                score += self._g_horn_trainer_score(me, foe, who, card_i)
            if strat.name == "celebration":
                score += self._celebration_trainer_score(me, who, name)
            if strat.name == "electro_rain":
                score += self._electro_trainer_score(me, foe, card)
            if strat.name == "regidrago":
                score += self._regidrago_trainer_score(me, foe, card)
            if strat.name == "aura":
                score += self._aura_trainer_score(me, foe, name)
            if strat.name == "thorns":
                score += self._thorns_trainer_score(me, foe, card)
            if strat.name == "mill":
                score += self._mill_trainer_score(me, foe, card)
            if strat.name == "doll":
                score += doll_ai.trainer_score(self, me, foe, card)
            if strat.name == "kecleon":
                score += self._kecleon_trainer_score(me, foe, card)
            if card.is_supporter and hold_for_bounce:
                # The scripted Penny, Prankish, and Seeker lines play the
                # supporter themselves. A generic play spends it on the
                # wrong Pokémon and skips the follow-up.
                score -= 30
            candidates.append((score, card_i))
        if not candidates:
            return None
        candidates.sort(reverse=True)
        score, card_i = candidates[0]
        # item_spend 1.0 plays anything; 0.2 only plays high-need tutors / Energy Switch.
        min_score = (1.0 - strat.item_spend) * 4.0
        if score < min_score:
            return None
        return card_i

    def _hand_has_attachable_energy(self, me: Player, who: str) -> bool:
        protect = {n.lower() for n in self.strats[who].protect}
        for i in me.hand:
            card = me.card(i)
            if card.is_energy:
                return True
            if (
                self.rules.pokemon_as_energy
                and card.is_pokemon
                and card.as_energy_type
                and card.name.lower() not in protect
            ):
                return True
        return False

    def _energy_switch_helps(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "party":
            mewtwo = self._mewtwo_mon(me)
            if mewtwo is not None and not self._mewtwo_can_pay_photon(me, mewtwo):
                for mon in me.in_play():
                    if mon is mewtwo:
                        continue
                    if any(self._is_psychic_energy_card(me.card(i)) for i in mon.energy):
                        return True
        if not me.active or not me.bench:
            return False
        card = me.card(me.active.card_i)
        attached = self._energy_pool(me, me.active)
        if self.strats[who].name == "g" and self._is_clefairy(card):
            if self._can_pay_wonder_storm(me, me.active):
                return False
            return any(bool(mon.energy) for mon in me.bench)
        if any(atk.damage >= 80 and can_pay_energy(attached, atk.cost) for atk in card.attacks):
            return False
        for mon in me.bench:
            for energy_i in mon.energy:
                extra = attached + energy_provided(me.card(energy_i))
                if any(atk.damage >= 80 and can_pay_energy(extra, atk.cost) for atk in card.attacks):
                    return True
        return False

    def _active_can_pay_damage(self, me: Player, min_damage: int = 100) -> bool:
        if not me.active:
            return False
        card = me.card(me.active.card_i)
        attached = self._energy_pool(me, me.active)
        return any(atk.damage >= min_damage and can_pay_energy(attached, atk.cost) for atk in card.attacks)

    def _resolve_trainer(
        self,
        me: Player,
        foe: Player,
        card: Card,
        who: str = "a",
        card_i: int | None = None,
        played_from_hand: bool = True,
    ) -> None:
        name = card.name.lower()
        if name == "hop":
            amount = 0
            for eff in parse_trainer_effects(card.text or ""):
                if eff.get("kind") == "draw":
                    amount = int(eff.get("amount") or 0)
                    break
            drawn = self._draw(me, amount)
            if drawn:
                self._bump("hop")
                self._bump("hop_cards", len(drawn))
        elif name == "lillie":
            spec = parse_draw_until_hand(card.text or "")
            if spec:
                target = self._lillie_hand_target(who, spec)
            else:
                target = 8 if self._is_players_first_turn(who) else 6
            drawn = max(0, target - len(me.hand))
            self._draw(me, drawn)
            if drawn:
                self._bump("lillie")
                self._bump(f"lillie_{me.name.lower()}")
        elif name == "jacq":
            if self.strats[who].name == "roast":
                self._roast_jacq(me, who)
                return
            prefer = ["Mega Clefable ex", "Clefable ex", "Clefable"]
            if self.strats[who].name == "party" and self._facing_aura(me):
                prefer = ["Clefable ex", "Mega Clefable ex", "Clefable"]
            elif self.strats[who].name == "party" and self._facing_phantom(me):
                prefer = ["Rabsca", "Clefable ex", "Mega Clefable ex", "Clefable"]
            if self.strats[who].name == "slash":
                prefer = ["Floragato"]
            self._search(
                me,
                lambda c: c.is_pokemon and bool(c.evolves_from),
                prefer=prefer,
                n=2,
                source="jacq",
            )
        elif "professor" in name and "turo" not in name:
            me.discard.extend(list(me.hand))
            me.hand.clear()
            self._draw(me, 7)
        elif name in {"youngster", "shauna"}:
            me.deck.extend(me.hand)
            me.hand.clear()
            self.rng.shuffle(me.deck)
            self._draw(me, 5)
        elif name == "lacey":
            me.deck.extend(me.hand)
            me.hand.clear()
            self.rng.shuffle(me.deck)
            # Printed: draw 4, or 8 if opponent has 3 or fewer Prize cards remaining.
            prizes_left = len(foe.prizes)
            self._draw(me, 8 if prizes_left <= 3 else 4)
        elif name == "surfer":
            if self._play_switch(me, who):
                self._draw(me, max(0, 5 - len(me.hand)))
        elif name == "switch cart":
            self._play_switch(me, who)
        elif "iris" in name and "fighting spirit" in name:
            if not me.hand:
                return
            junk = self._iris_discard_choice(me, who)
            if junk is None:
                return
            me.hand.remove(junk)
            me.discard.append(junk)
            spec = parse_draw_until_hand(card.text or "")
            target = int((spec or {}).get("count") or 6)
            self._draw(me, max(0, target - len(me.hand)))
        elif name == "iono":
            self._iono(me, foe)
        elif name == "hilda":
            self._hilda(me, who)
        elif name == "lucian":
            self._lucian(me, foe)
        elif name == "irida":
            prefer_pkm = [p.lower() for p in self._pokemon_search_prefer(me, who)]
            water_in_deck = [
                me.card(i).name.lower()
                for i in me.deck
                if me.card(i).is_pokemon and "Water" in (me.card(i).types or [])
            ]
            prefer_water = [n for n in prefer_pkm if n in set(water_in_deck)] or water_in_deck
            self._search(
                me,
                lambda c: c.is_pokemon and "Water" in (c.types or []),
                prefer=prefer_water,
                n=1,
                source="irida",
            )
            self._search_items(
                me,
                count=1,
                prefer_names=[
                    "energy search",
                    "energy retrieval",
                    "nest ball",
                    "ultra ball",
                    "trekking shoes",
                ],
            )
        elif name == "drayton":
            self._drayton(me, who)
        elif name in {"quick ball", "great ball", "poké ball", "poke ball"}:
            if name in {"poké ball", "poke ball"} and self.rng.random() < 0.5:
                self._bump("poke_ball_miss")
                self._log(f"{me.name} Poké Ball missed (tails)")
                return
            prefer = self._pokemon_search_prefer(me, who)
            found = self._search(me, lambda c: c.is_pokemon, prefer=prefer, source="poke ball")
            if found:
                self._bump("ball_search_hit")
                self._log(f"{me.name} ball finds {me.card(found).name}")
        elif name in {"nest ball", "nesting ball"}:
            self._bench_basic_from_deck(me, who, count=1, source="nest ball")
        elif name in {"buddy-buddy poffin", "buddy buddy poffin"}:
            self._bench_basic_from_deck(me, who, count=2, max_hp=70, source="poffin")
        elif name == "switch":
            self._play_switch(me, who)
        elif name == "arven":
            self._arven(me, who)
        elif name == "acerola":
            self._acerola(me, who)
        elif name == "counter catcher":
            if len(me.prizes) > len(foe.prizes):
                self._boss_orders(me, foe)
                self._bump("counter_catcher")
                self._bump(f"counter_catcher_{me.name.lower()}")
            else:
                self._bump("counter_catcher_fail")
        elif name in {"beach court", "risky ruins"} or (card.trainer_kind or "").lower() == "stadium":
            self._play_stadium(me, foe, card)
        elif name == "rosa's encouragement":
            self._rosa_encouragement(me, foe)
        elif name == "special red card":
            self._special_red_card(foe)
        elif name == "ultra ball":
            # Cost: discard Ultra Ball + 2 other cards from hand.
            if len(me.hand) < 2:
                if card_i is not None:
                    me.hand.append(card_i)
                self._bump("ultra_ball_fail")
                return
            if card_i is not None:
                me.discard.append(card_i)
            discarded = self._discard_for_ultra_ball(me, n=2)
            if discarded < 2:
                self._bump("ultra_ball_fail")
                return
            prefer = self._any_pokemon_prefer(me, who)
            found = self._search(me, lambda c: c.is_pokemon, prefer=prefer, source="ultra ball")
            if found:
                self._bump("ball_search_hit")
                self._bump("ultra_ball_hit")
                self._bump(f"ultra_ball_hit_{me.name.lower()}")
                self._log(f"{me.name} Ultra Ball finds {me.card(found).name}")
        elif name == "energy search":
            # Family Cup: Pokémon count as Basic Energy of their type, so Energy Search
            # may fetch a Pokémon to attach later as energy (or to play).
            prefer = self._energy_search_prefer(me, who)
            found = self._search(
                me,
                lambda c: is_basic_energy(c, pokemon_as_energy=self.rules.pokemon_as_energy),
                prefer=prefer,
                source="energy search",
            )
            if found:
                card_found = me.card(found)
                self._bump("energy_search_hit")
                self._bump(f"energy_search_hit_{me.name.lower()}")
                if card_found.is_pokemon:
                    self._bump("energy_search_pokemon")
                self._log(
                    f"{me.name} Energy Search finds {card_found.name}"
                    + (" (as energy)" if card_found.is_pokemon else "")
                )
        elif name == "energy retrieval":
            # Printed sentence: Basic Energy only. Special Charge returns the specials.
            basic_only = "basic energy" in (card.text or "").lower()

            def _retrieval_ok(idx: int) -> bool:
                found_card = me.card(idx)
                if basic_only:
                    return is_basic_energy(found_card)
                return found_card.is_energy

            found = [i for i in me.discard if _retrieval_ok(i)][:2]
            for i in found:
                me.discard.remove(i)
                me.hand.append(i)
        elif name == "potion":
            hurt = [m for m in me.in_play() if m.damage > 0]
            if hurt:
                mon = max(hurt, key=lambda m: m.damage)
                mon.damage = max(0, mon.damage - 20)
                self._bump("potion")
        elif name == "max potion":
            for eff in parse_trainer_effects(card.text or ""):
                if eff.get("kind") == "heal_all":
                    self._heal_all(me, discard_energy=bool(eff.get("discard_energy")))
                    break
        elif "venture bomb" in name:
            if self.rng.random() < 0.5:
                targets = list(foe.in_play())
                if targets:
                    dest = min(targets, key=lambda m: self._max_hp(foe, m) - m.damage)
                    dest.damage += 20
                    self._bump("venture_bomb_heads")
            elif me.active:
                me.active.damage += 20
                self._bump("venture_bomb_tails")
        elif "redeemable ticket" in name:
            n = len(me.prizes)
            me.deck.extend(me.prizes)
            me.prizes = []
            self.rng.shuffle(me.deck)
            me.prizes = [me.deck.pop(0) for _ in range(min(n, len(me.deck)))]
            self._bump("redeemable_ticket")
        elif name == "energy switch":
            self._energy_switch(me)
        elif name == "super rod":
            self._super_rod(me)
        elif name == "earthen vessel":
            self._earthen_vessel(me, who)
        elif name == "tulip":
            self._tulip(me)
        elif name == "trekking shoes":
            if me.deck:
                top = me.deck.pop(0)
                # Prefer keeping protect/search cards.
                card_top = me.card(top)
                protect = {n.lower() for n in self.strats["a" if me.name == "A" else "b"].protect}
                keep = (
                    card_top.name.lower() in protect
                    or card_top.is_energy
                    or card_top.name.lower() in {"ultra ball", "poké ball", "poke ball", "energy search"}
                    or self.rng.random() < 0.55
                )
                if keep:
                    me.hand.append(top)
                else:
                    me.discard.append(top)
                    self._draw(me, 1)
        elif name == "tool box":
            self._tool_box(me)
        elif name == "picnic basket":
            for mon in me.in_play():
                mon.damage = max(0, mon.damage - 30)
        elif name == "lillie's determination":
            remaining = len(me.prizes)
            me.deck.extend(list(me.hand))
            me.hand.clear()
            self.rng.shuffle(me.deck)
            self._draw(me, 8 if remaining == 6 else 6)
        elif name in {"boss's orders", "boss's orders (giovanni)", "boss's orders (lysandre)"}:
            self._boss_orders(me, foe)
        elif name == "crispin":
            self._crispin(me, who)
        elif name in {"poké pad", "poke pad"}:
            found = self._search(
                me,
                lambda c: c.is_pokemon and not self._has_rule_box(c),
                prefer=self._poke_pad_prefer(me, who),
                source="poke pad",
            )
            if found is not None:
                side = me.name.lower()
                found_card = me.card(found)
                found_name = found_card.name
                self._bump("poke_pad_hit")
                self._bump(f"poke_pad_hit_{side}")
                if self._is_metronome_clefable(found_card):
                    self._bump(f"pad_metro_{side}")
                elif self._is_prankish_clefable(found_card):
                    self._bump(f"pad_prankish_{side}")
                self._log(f"{me.name} Poké Pad finds {found_name}")
        elif name == "crushing hammer":
            if self.rng.random() < 0.5:
                self._discard_one_energy_from_foe(foe)
                self._bump("crushing_hammer_heads")
            else:
                self._bump("crushing_hammer_tails")
        elif name == "night stretcher" or any(
            eff.get("kind") == "night_stretcher" for eff in parse_trainer_effects(card.text or "")
        ):
            self._night_stretcher(me, who)
        elif name == "unfair stamp":
            if not me.ko_since_opp_turn:
                self._bump("unfair_stamp_fail")
                return
            self._shuffle_hand_into_deck(me)
            self._shuffle_hand_into_deck(foe)
            self._draw(me, 5)
            self._draw(foe, 2)
        elif name == "judge":
            self._shuffle_hand_into_deck(me)
            self._shuffle_hand_into_deck(foe)
            self._draw(me, 4)
            self._draw(foe, 4)
        else:
            handled = False
            for eff in parse_trainer_effects(card.text or ""):
                self._resolve_parsed_trainer(
                    me, foe, who, card, card_i, eff, played_from_hand=played_from_hand
                )
                handled = True
            if not handled:
                self._draw(me, 1)

    def _tool_box(self, me: Player) -> None:
        """Printed Tool Box: look at the top 7; put any Pokémon Tools into the hand."""
        look = me.deck[:7]
        me.deck = me.deck[len(look) :]
        kept: list[int] = []
        rest: list[int] = []
        for card_i in look:
            if self._is_tool_card(me.card(card_i)):
                me.hand.append(card_i)
                kept.append(card_i)
            else:
                rest.append(card_i)
        me.deck = rest + me.deck
        self.rng.shuffle(me.deck)
        if kept:
            self._bump("tool_box", len(kept))
            self._log(f"{me.name} Tool Box finds {', '.join(me.card(i).name for i in kept)}")
        else:
            self._bump("tool_box_miss")
            self._log(f"{me.name} Tool Box finds no Tools")

    def _set_stadium(self, card: Card, owner: Player | None = None) -> None:
        old = list(self.stadium_effects or [])
        old_owner = self.stadium_owner
        self.stadium_name = None
        self.stadium_effects = []
        self.stadium_owner = None
        self._leave_raising_stadium(old, old_owner)
        self.stadium_name = card.name
        self.stadium_effects = parse_ability_effects(card.text)
        self.stadium_owner = owner
        self._bump(f"stadium:{card.name}")

    def _clear_stadium(self) -> None:
        old = list(self.stadium_effects or [])
        old_owner = self.stadium_owner
        self.stadium_name = None
        self.stadium_effects = []
        self.stadium_owner = None
        self._leave_raising_stadium(old, old_owner)

    def _leave_raising_stadium(self, effects: list[dict[str, Any]], owner: Player | None) -> None:
        """When a raising bench stadium leaves, discard down to its printed leave size."""
        leave = None
        owner_first = False
        for eff in effects:
            if eff.get("kind") != "stadium_bench_limit" or not eff.get("raises"):
                continue
            if eff.get("leave_limit") is None:
                continue
            leave = int(eff["leave_limit"])
            owner_first = bool(eff.get("owner_discards_first"))
        if leave is None:
            return
        if owner_first and owner is not None:
            other = self.players["b" if owner.name == "A" else "a"]
            order = [owner, other]
        else:
            order = [self.players["a"], self.players["b"]]
        for player in order:
            self._discard_bench_down_to(player, leave)

    def _is_tera_card(self, card: Card) -> bool:
        """Printed Tera rule, still true when Abilities are turned off."""
        for abi in card.abilities:
            if any(eff.get("kind") == "tera" for eff in parse_ability_effects(abi.text or "")):
                return True
        return False

    def _player_has_tera(self, player: Player) -> bool:
        return any(self._is_tera_card(player.card(mon.card_i)) for mon in player.in_play())

    def _mew_colorless_ready(self, me: Player) -> int:
        """Colorless units already on Mew ex, plus one attach still available this turn.

        Opening calls this before the opponent exists, so the count does not go
        through prize comparison.
        """
        mon = next((m for m in me.in_play() if me.card(m.card_i).name.lower() == "mew ex"), None)
        have = 0
        if mon is not None:
            host = me.card(mon.card_i)
            for energy_i in mon.energy:
                units = energy_provided(me.card(energy_i), prizes_behind=False, host=host)
                have += sum(1 for unit in units if unit in {"Colorless", "Any"})
        if not me.energy_attached and self._hand_has_attacker_counters(me):
            have += 1
        return have

    def _mew_tera_in_hand_or_deck(self, me: Player) -> bool:
        return any(self._is_tera_card(me.card(i)) for i in list(me.hand) + list(me.deck))

    def _mew_burst_ready(self, me: Player, *, holding: bool = False) -> bool:
        """Late Area Zero turn: babies are out, and either Beatdown is payable or the board is full.

        holding=True scores a copy that Petrel is about to put into the hand. The picker
        uses the same gate once that Stadium is actually held.
        """
        stadium = (self.stadium_name or "").lower() == "area zero underdepths"
        in_hand = holding or self._has_named(me, "Area Zero Underdepths")
        if not in_hand and not stadium:
            return False
        if stadium and self._player_has_tera(me):
            return True
        babies = sum(1 for mon in me.in_play() if (me.card(mon.card_i).hp or 0) == 30)
        if babies < 3:
            return False
        if self._mew_colorless_ready(me) >= 2:
            return True
        return self.turn >= 6 and len(me.bench) >= 4

    def _mew_hold_tera_slot(self, me: Player) -> bool:
        if not self._mew_burst_ready(me) or self._player_has_tera(me):
            return False
        return self._mew_tera_in_hand_or_deck(me)

    def _mew_keep_area_zero(self, me: Player) -> bool:
        return (self.stadium_name or "").lower() == "area zero underdepths" and self._player_has_tera(me)

    def _bench_raise_effect(self, effects: list[dict[str, Any]] | None) -> dict[str, Any] | None:
        """Printed Stadium sentence that raises the Bench cap for every player."""
        for eff in effects or []:
            if (
                eff.get("kind") == "stadium_bench_limit"
                and eff.get("raises")
                and not eff.get("require_tera")
                and eff.get("limit") is not None
            ):
                return eff
        return None

    def _mew_babies_waiting(self, me: Player) -> int:
        """30 HP Basics that are in hand, or that a held Poffin / Nest Ball would bench."""
        in_hand = sum(1 for i in me.hand if me.card(i).is_basic and (me.card(i).hp or 0) == 30)
        in_deck = sum(1 for i in me.deck if me.card(i).is_basic and (me.card(i).hp or 0) == 30)
        fetch = 0
        for i in me.hand:
            name = me.card(i).name.lower()
            if name in {"buddy-buddy poffin", "buddy buddy poffin"}:
                fetch += 2
            elif name in {"nest ball", "nesting ball"}:
                fetch += 1
        return in_hand + min(in_deck, fetch)

    def _mew_bench_raise_gain(self, me: Player, card: Card) -> int:
        """Babies this Stadium's printed Bench cap would add to the Bench this turn."""
        raise_eff = self._bench_raise_effect(parse_ability_effects(card.text or ""))
        if raise_eff is None or self._bench_raise_effect(self.stadium_effects) is not None:
            return 0
        extra = int(raise_eff["limit"]) - self._bench_limit(me)
        open_now = max(0, self._non_shield_bench_cap(me) - len(me.bench))
        return max(0, min(extra, self._mew_babies_waiting(me) - open_now))

    def _mew_keep_bench_raise(self, me: Player) -> bool:
        """A Stadium that raised the Bench stays while a replacement would discard Babies."""
        if self._bench_raise_effect(self.stadium_effects) is None:
            return False
        return len(me.bench) > self.rules.bench_size

    def _mew_needs_penny_for_tera(self, me: Player) -> bool:
        """Bench is already full, so Penny a Baby to make the Tera anchor's spot."""
        if not self._mew_hold_tera_slot(me):
            return False
        return len(me.bench) >= self._bench_limit(me)

    def _mew_tera_slot_bounce(self, me: Player) -> Pokemon | None:
        if not self._mew_needs_penny_for_tera(me):
            return None
        babies = [
            mon
            for mon in me.bench
            if me.card(mon.card_i).is_basic and (me.card(mon.card_i).hp or 0) == 30
        ]
        if not babies:
            return None
        return min(babies, key=lambda mon: (mon.tool is not None, len(mon.energy), mon.damage))

    def _mew_refresh_bench(self, me: Player, strat: StrategySpec) -> None:
        """After a stadium raises the cap, bench the Babies that were waiting in hand."""
        if strat.name not in {"mew_baby", "baby"}:
            return
        if not (
            self._player_has_tera(me)
            or self._mew_burst_ready(me)
            or (self.stadium_name or "").lower() == "area zero underdepths"
            or self._bench_raise_effect(self.stadium_effects) is not None
        ):
            return
        self._play_basics(me)

    def _bench_limit(self, player: Player | None = None) -> int:
        cap = self.rules.bench_size
        for eff in self.stadium_effects:
            if eff.get("kind") != "stadium_bench_limit" or eff.get("limit") is None:
                continue
            if eff.get("require_tera") and (player is None or not self._player_has_tera(player)):
                continue
            limit = int(eff["limit"])
            cap = limit if eff.get("raises") else min(cap, limit)
        return cap

    def _play_stadium(self, me: Player, foe: Player, card: Card) -> None:
        self._set_stadium(card, owner=me)
        for eff in self.stadium_effects:
            if eff.get("kind") != "stadium_bench_limit" or eff.get("raises"):
                continue
            if eff.get("limit") is None:
                continue
            limit = int(eff["limit"])
            first, second = (foe, me) if eff.get("opponent_discards_first") else (me, foe)
            self._discard_bench_down_to(first, limit)
            self._discard_bench_down_to(second, limit)

    def _enforce_tera_bench(self, player: Player) -> list[int]:
        """Losing the last Tera Pokémon drops that player to the printed bench size."""
        discarded: list[int] = []
        for eff in self.stadium_effects:
            if eff.get("kind") != "stadium_bench_limit" or not eff.get("require_tera"):
                continue
            if eff.get("lose_tera_limit") is None or self._player_has_tera(player):
                continue
            discarded.extend(self._discard_bench_down_to(player, int(eff["lose_tera_limit"])))
        return discarded

    def _asleep_face_prevents(self, owner: Player, mon: Pokemon) -> bool:
        """Sweet Sleeping Face: attack damage is prevented only while Asleep."""
        if not (mon.status & ST_ASLEEP):
            return False
        if self._abilities_suppressed(owner, mon):
            return False
        for abi in owner.card(mon.card_i).abilities:
            if any(
                eff.get("kind") == "prevent_attack_damage_while_asleep"
                for eff in self._ability_effects(abi)
            ):
                return True
        return False

    def _benched_attack_damage_prevented(self, owner: Player, mon: Pokemon) -> bool:
        if owner.active is mon:
            return False
        card = owner.card(mon.card_i)
        for abi in card.abilities:
            if any(
                eff.get("kind") == "prevent_attack_damage_while_benched"
                for eff in parse_ability_effects(abi.text or "")
            ):
                return True
        return False

    def _stadium_item_safe(self) -> bool:
        return any(eff.get("kind") == "stadium_item_safe" for eff in (self.stadium_effects or []))

    def _discard_bench_down_to(self, player: Player, limit: int) -> list[int]:
        who = "a" if player.name == "A" else "b"
        spare_non_babies = self.strats[who].name in {"mew_baby", "baby"}
        discarded: list[int] = []
        while len(player.bench) > limit:
            if spare_non_babies:
                # Bouncy Circle wants the 30 HP bodies. Drop the Tera anchor, then other non-30s.
                idx = max(
                    range(len(player.bench)),
                    key=lambda i: (
                        0 if (player.card(player.bench[i].card_i).hp or 0) == 30 else 1,
                        1 if self._is_tera_card(player.card(player.bench[i].card_i)) else 0,
                        player.card(player.bench[i].card_i).hp or 0,
                        -i,
                    ),
                )
            else:
                idx = min(
                    range(len(player.bench)),
                    key=lambda i: (player.card(player.bench[i].card_i).hp or 0, i),
                )
            mon = player.bench.pop(idx)
            player.discard.extend(self._pokemon_stack(mon))
            player.discard.extend(self._detach_cards(mon))
            mon.underneath.clear()
            discarded.append(mon.card_i)
            self._bump("collapsed_discard")
            self._log(f"{player.name} discards benched {player.card(mon.card_i).name}")
        return discarded

    def _is_pokemon_v(self, card: Card) -> bool:
        name = (card.name or "").lower().rstrip()
        return name.endswith(" v") or name.endswith(" vstar")

    def _is_bounce_supporter(self, card: Card) -> bool:
        return any(
            eff.get("kind") == "return_pokemon_to_hand" for eff in parse_trainer_effects(card.text or "")
        )

    def _hand_bounce_effects(self, me: Player) -> list[tuple[int, dict]]:
        found: list[tuple[int, dict]] = []
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_supporter:
                continue
            for eff in parse_trainer_effects(card.text or ""):
                if eff.get("kind") == "return_pokemon_to_hand":
                    found.append((card_i, eff))
                    break
        return found

    def _legal_bounce_targets(self, player: Player, eff: dict) -> list[Pokemon]:
        pool = list(player.bench if eff.get("bench_only") else player.in_play())
        legal: list[Pokemon] = []
        for mon in pool:
            card = player.card(mon.card_i)
            if eff.get("basic_only") and not card.is_basic:
                continue
            if eff.get("colorless_only") and "Colorless" not in (card.types or []):
                continue
            if eff.get("require_damage") and mon.damage <= 0:
                continue
            if eff.get("exclude_ex") and self._is_ex(card):
                continue
            legal.append(mon)
        return legal

    def _pick_bounce_target(self, player: Player, eff: dict) -> Pokemon | None:
        legal = self._legal_bounce_targets(player, eff)
        prefer = self._forced_bounce_target
        if prefer is not None and prefer in legal:
            return prefer
        if not legal:
            return None
        damaged = [mon for mon in legal if mon.damage > 0]

        def rank(mon: Pokemon) -> tuple:
            remaining = self._max_hp(player, mon) - mon.damage
            return (remaining, 0 if mon is player.active else 1)

        return min(damaged or legal, key=rank)

    def _return_in_play_to_hand(self, me: Player, foe: Player, card: Card, eff: dict) -> None:
        """Printed bounce. Damage counters leave with the in-play Pokémon."""
        if eff.get("both_players"):
            self._seeker_return(me, foe, card, eff)
            return
        target = self._pick_bounce_target(me, eff)
        if target is None or len(me.in_play()) < 2:
            self._bump("bounce_fail")
            self._bump(f"bounce_fail_{me.name.lower()}")
            return
        self._bounce_one(me, target, str(eff.get("attachments") or "hand"), card)

    def _seeker_return(self, me: Player, foe: Player, card: Card, eff: dict) -> None:
        """Each player returns one Bench Pokémon, you first.

        A player with no Bench Pokémon returns nothing. The other player still
        returns one when they have a Bench.
        """
        mine = self._pick_bounce_target(me, eff)
        if mine is not None:
            self._bounce_one(me, mine, "hand", card)
        if not foe.bench and mine is None:
            self._bump("bounce_fail")
            self._bump(f"bounce_fail_{me.name.lower()}")
            return
        if not foe.bench:
            return
        # Printed Seeker: each player chooses their own Bench Pokémon.
        # One Bench Pokémon is forced. Two or more is their pick, not ours.
        theirs = self._owner_seeker_pick(foe, me)
        if theirs is not None:
            self._bounce_one(foe, theirs, "hand", card)

    def _bounce_one(self, player: Player, mon: Pokemon, attachments: str, card: Card) -> None:
        healed = mon.damage
        stack = self._pokemon_stack(mon)
        attached = self._detach_cards(mon)
        mon.underneath.clear()
        player.hand.extend(stack)
        if attachments == "discard":
            player.discard.extend(attached)
        else:
            player.hand.extend(attached)
        self._unseat_mon(player, mon)
        self._promote_after_bounce(player)
        side = player.name.lower()
        self._bump("return_pokemon_to_hand")
        self._bump(f"bounce:{card.name}")
        self._bump(f"bounce_{side}:{card.name}")
        if healed > 0:
            self._bump("bounce_heal")
            self._bump(f"bounce_heal_{side}")
        self._log(f"{player.name} {card.name} returns {player.card(stack[0]).name}")
        self._enforce_tera_bench(player)

    def _promote_after_bounce(self, me: Player) -> None:
        if me.active is not None or not me.bench:
            return
        who = "a" if me.name == "A" else "b"
        idx = 0
        if self.strats[who].name == "party":
            for i, mon in enumerate(me.bench):
                if self._is_clefairy(me.card(mon.card_i)) and not mon.ability_used:
                    idx = i
                    break
        elif self.strats[who].name in {"mew_baby", "baby"}:
            idx = self._mew_bounce_promote_idx(me)
        me.active = me.bench.pop(idx)
        self._paint_promoted_active(me)

    def _commit_trainer(self, me: Player, foe: Player, who: str, card_i: int) -> bool:
        if card_i not in me.hand:
            return False
        card = me.card(card_i)
        if card.is_supporter and (me.supporter_used or not self._can_play_supporter(who)):
            return False
        if card.is_item and me.item_lock:
            return False
        if card.is_supporter:
            me.supporter_used = True
        me.hand.remove(card_i)
        me.discard.append(card_i)
        self._resolve_trainer(me, foe, card, who=who, card_i=card_i)
        self._log(f"{me.name} plays {card.name}")
        return True

    def _spend_switch_to(self, me: Player, who: str, idx: int) -> bool:
        switch_i = self._first_named(me, "Switch")
        if switch_i is None or me.item_lock:
            return False
        me.hand.remove(switch_i)
        me.discard.append(switch_i)
        return self._play_switch(me, who, idx)

    def _prankish_hand_index(self, me: Player) -> int | None:
        for card_i in me.hand:
            card = me.card(card_i)
            if card.name.lower() != "clefable":
                continue
            if any("prankish" in (abi.name or "").lower() for abi in card.abilities):
                return card_i
        return None

    def _is_metronome_clefable(self, card: Card) -> bool:
        return card.name.lower() == "clefable" and any(self._is_copy_attack(a) for a in card.attacks)

    def _is_prankish_clefable(self, card: Card) -> bool:
        return card.name.lower() == "clefable" and any(
            "prankish" in (a.name or "").lower() for a in card.abilities
        )

    def _pad_legal_in_deck(self, me: Player) -> bool:
        return any(me.card(i).is_pokemon and not self._has_rule_box(me.card(i)) for i in me.deck)

    def _print_in_hand_or_play(self, me: Player, pred) -> bool:
        return any(pred(me.card(m.card_i)) for m in me.in_play()) or any(
            pred(me.card(i)) for i in me.hand
        )

    def _print_in_deck(self, me: Player, pred) -> bool:
        return any(pred(me.card(i)) for i in me.deck)

    def _party_wants_pad_clefairy(self, me: Player) -> bool:
        cap = self._clefairy_play_cap(me)
        have = self._count_named_in_play(me, "Clefairy") + sum(
            1 for i in me.hand if self._is_clefairy(me.card(i))
        )
        if have >= cap:
            return False
        return any(self._is_clefairy(me.card(i)) for i in me.deck)

    def _party_wants_pad_metronome(self, me: Player) -> bool:
        """Vs Dragapult: fetch the copy Clefable when a Clefairy is already in play."""
        if self._print_in_hand_or_play(me, self._is_metronome_clefable):
            return False
        if not any(self._is_clefairy(me.card(m.card_i)) for m in me.in_play()):
            return False
        if not self._facing_phantom(me):
            return False
        return self._print_in_deck(me, self._is_metronome_clefable)

    def _party_wants_pad_prankish(self, me: Player) -> bool:
        if self._prankish_hand_index(me) is not None:
            return False
        if any(self._is_prankish_clefable(me.card(m.card_i)) for m in me.in_play()):
            return False
        if not any(self._is_clefairy(me.card(m.card_i)) for m in me.in_play()):
            return False
        return self._print_in_deck(me, self._is_prankish_clefable)

    def _party_wants_pad_clefable(self, me: Player) -> bool:
        return self._party_wants_pad_metronome(me) or self._party_wants_pad_prankish(me)

    def _g_copies(self, me: Player, name: str, zone: str) -> int:
        key = name.lower()
        if zone == "play":
            cards = (me.card(m.card_i) for m in me.in_play())
        elif zone == "hand":
            cards = (me.card(i) for i in me.hand)
        elif zone == "deck":
            cards = (me.card(i) for i in me.deck)
        else:
            return 0
        return sum(1 for card in cards if card.name.lower() == key)

    def _g_have(self, me: Player, name: str) -> int:
        return self._g_copies(me, name, "play") + self._g_copies(me, name, "hand")

    def _g_pad_hole(self, me: Player, who: str) -> str | None:
        """Poké Pad fetches one missing non-Rule-Box piece, or is held.

        Clefairy until three are in hand or play. Prankish only when two
        Clefairy are out and the opponent's Active has an Energy. Then Ledyba,
        Ledian, Munkidori, the next bird, Starly, Flutter Mane. Ultra Ball keeps
        the fixed search order.
        """
        foe = self.players["b" if who == "a" else "a"]
        if self._g_have(me, "Clefairy") < 3 and self._g_copies(me, "Clefairy", "deck"):
            return "Clefairy"
        if (
            foe.active
            and foe.active.energy
            and self._g_copies(me, "Clefairy", "play") >= 2
            and self._print_in_deck(me, self._is_prankish_clefable)
            and self._prankish_hand_index(me) is None
            and not any(self._is_prankish_clefable(me.card(m.card_i)) for m in me.in_play())
        ):
            return "Clefable"
        if (
            self._g_have(me, "Ledyba") == 0
            and self._g_have(me, "Ledian") == 0
            and self._g_copies(me, "Ledyba", "deck")
        ):
            return "Ledyba"
        if (
            self._g_have(me, "Ledian") == 0
            and self._g_have(me, "Ledyba") > 0
            and self._g_copies(me, "Ledian", "deck")
        ):
            return "Ledian"
        if self._g_have(me, "Munkidori") == 0 and self._g_copies(me, "Munkidori", "deck"):
            return "Munkidori"
        if (
            self._g_have(me, "Staraptor") == 0
            and self._g_copies(me, "Staravia", "play")
            and self._g_copies(me, "Staraptor", "deck")
        ):
            return "Staraptor"
        if (
            self._g_have(me, "Staraptor") == 0
            and self._g_have(me, "Staravia") == 0
            and self._g_copies(me, "Starly", "play")
            and self._g_copies(me, "Staravia", "deck")
        ):
            return "Staravia"
        bird = any(self._g_have(me, name) for name in ("Starly", "Staravia", "Staraptor"))
        if not bird and self._g_copies(me, "Starly", "deck"):
            return "Starly"
        if self._g_have(me, "Flutter Mane") == 0 and self._g_copies(me, "Flutter Mane", "deck"):
            return "Flutter Mane"
        return None

    def _poke_pad_prefer(self, me: Player, who: str) -> list[str]:
        """Printed Pad is a non-Rule-Box search. Party is Clefairy / Prankish /
        Metronome Clefable on demand. `_search` splits the two Clefable prints
        (copy bonus vs phantom, Moon Kick vs Demolish).
        """
        strat = self.strats[who]
        if strat.name == "party":
            if self._party_wants_pad_clefable(me):
                return ["Clefable"]
            return ["Clefairy"]
        if strat.name == "phantom":
            return ["Dreepy", "Drakloak", "Budew", "Dunsparce"]
        if strat.name == "g":
            hole = self._g_pad_hole(me, who)
            return [hole] if hole else []
        return list(self._pokemon_search_prefer(me, who))

    def _poke_pad_trainer_score(self, me: Player, strat: StrategySpec, missing_protect: list) -> float:
        if not self._pad_legal_in_deck(me):
            return -10.0
        if strat.name == "g":
            who = "a" if me.name == "A" else "b"
            return 12.0 if self._g_pad_hole(me, who) else -8.0
        if strat.name == "party":
            # Metronome this turn: beat Hop 17, stay under Boss 22 / Belt 21.
            # Prankish evo: above Nest 6, under Hop. Engine repair is cheaper.
            if self._party_wants_pad_metronome(me):
                return 18.0
            if self._party_wants_pad_prankish(me):
                return 13.0
            if self._party_wants_pad_clefairy(me):
                return 5.0
            return 1.0
        return 8.0 if missing_protect else 3.0

    def _eligible_clefairy(self, me: Player, who: str, evo: Card) -> list[Pokemon]:
        return [
            mon
            for mon in me.in_play()
            if self._is_clefairy(me.card(mon.card_i)) and self._can_evolve_now(me, who, mon, evo)
        ]

    def _bench_returned_basics(self, me: Player, stack: list[int]) -> None:
        for card_i in stack:
            if card_i not in me.hand or not me.card(card_i).is_basic:
                continue
            if len(me.bench) >= self._bench_limit(me) and me.active is not None:
                continue
            me.hand.remove(card_i)
            mon = Pokemon(card_i=card_i, played_turn=self.turn)
            if me.active is None:
                me.active = mon
                self._log(f"{me.name} promotes {me.card(card_i).name}")
            else:
                me.bench.append(mon)
                self._log(f"{me.name} benches {me.card(card_i).name}")
                self._on_benched(me, mon, from_hand=True)
            self._bump(f"saw_play:{me.card(card_i).name}")

    def _finish_bounce_followup(self, me: Player, foe: Player, who: str, stack: list[int]) -> None:
        self._bench_returned_basics(me, stack)
        if (
            me.active
            and self._is_clefairy(me.card(me.active.card_i))
            and not me.active.ability_used
            and any(self._is_clefairy(me.card(mon.card_i)) for mon in me.bench)
        ):
            self._moon_watching_party(me, me.active)
        self._evolve_prankish_eligible(me, foe, who)

    def _evolve_prankish_eligible(self, me: Player, foe: Player, who: str) -> bool:
        evo_i = self._prankish_hand_index(me)
        if evo_i is None:
            return False
        evo = me.card(evo_i)
        candidates = self._eligible_clefairy(me, who, evo)
        if not candidates:
            return False
        target = me.active if me.active in candidates else candidates[0]
        self._do_evolve(me, target, evo_i)
        return True

    def _choose_prankish_bounce(
        self,
        me: Player,
        foe: Player,
        options: list[tuple[int, dict]],
    ) -> tuple[int, dict] | None:
        def usable(eff: dict) -> bool:
            if eff.get("basic_only") or eff.get("colorless_only") or eff.get("require_damage"):
                return False
            if eff.get("exclude_ex"):
                return True
            return True

        seekers = [(i, eff) for i, eff in options if eff.get("both_players") and eff.get("bench_only") and usable(eff)]
        keep = [
            (i, eff)
            for i, eff in options
            if eff.get("attachments") == "hand" and not eff.get("bench_only") and usable(eff)
        ]
        discard = [
            (i, eff)
            for i, eff in options
            if eff.get("attachments") == "discard" and not eff.get("bench_only") and usable(eff)
        ]
        who = "a" if me.name == "A" else "b"
        evo_i = self._prankish_hand_index(me)
        eligible = self._eligible_clefairy(me, who, me.card(evo_i)) if evo_i is not None else []
        first, _needs_switch = (
            self._seeker_prankish_opening(me, who, eligible) if len(eligible) >= 2 else (None, False)
        )
        can_seek = bool(foe.bench) and first is not None
        if can_seek and seekers:
            return seekers[0]
        if keep:
            return keep[0]
        if discard:
            return discard[0]
        return None

    def _prankish_bounce_ready(self, me: Player, foe: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        if me.supporter_used or not self._can_play_supporter(who):
            return False
        if not foe.active or not foe.active.energy:
            return False
        evo_i = self._prankish_hand_index(me)
        if evo_i is None or not me.active:
            return False
        eligible = self._eligible_clefairy(me, who, me.card(evo_i))
        if len(eligible) < 2:
            return False
        chosen = self._choose_prankish_bounce(me, foe, self._hand_bounce_effects(me))
        if chosen is None:
            return False
        _card_i, eff = chosen
        if eff.get("bench_only"):
            first, _needs_switch = self._seeker_prankish_opening(me, who, eligible)
            return first is not None
        return me.active in eligible

    def _penny_line_pending(self, me: Player) -> bool:
        if self._first_named(me, "Penny") is None or not me.active:
            return False
        card = me.card(me.active.card_i)
        if not card.is_basic or not self._is_clefairy(card):
            return False
        bench_clef = [mon for mon in me.bench if self._is_clefairy(me.card(mon.card_i))]
        tele_ready = any(is_telepathic_energy(me.card(i)) for i in list(me.hand) + list(me.active.energy))
        if not bench_clef and not tele_ready:
            return False
        thin = any(
            sum(1 for i in mon.energy if "Psychic" in energy_provided(me.card(i))) < 2
            for mon in (bench_clef or [me.active])
        )
        return bool(tele_ready or thin or me.active.damage > 0)

    def _seeker_in_hand(self, me: Player) -> int | None:
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_supporter:
                continue
            for eff in parse_trainer_effects(card.text or ""):
                if (
                    eff.get("kind") == "return_pokemon_to_hand"
                    and eff.get("both_players")
                    and eff.get("bench_only")
                ):
                    return card_i
        return None

    def _can_ko_peeking_attach(self, me: Player, foe: Player) -> bool:
        """Active KO now, or after one Energy from hand on that Active."""
        if self._can_active_ko(me, foe):
            return True
        if me.energy_attached or not me.active:
            return False
        for energy_i in list(me.hand):
            if not me.card(energy_i).is_energy:
                continue
            at = me.hand.index(energy_i)
            me.hand.pop(at)
            me.active.energy.append(energy_i)
            try:
                if self._can_active_ko(me, foe):
                    return True
            finally:
                if energy_i in me.active.energy:
                    me.active.energy.remove(energy_i)
                me.hand.insert(at, energy_i)
        return False

    def _ko_without_bench(
        self,
        me: Player,
        foe: Player,
        removed: list[tuple[Player, Pokemon]],
        peek_attach: bool,
    ) -> bool:
        saved: list[tuple[Player, int, Pokemon]] = []
        for player, mon in removed:
            if mon not in player.bench:
                return False
            idx = player.bench.index(mon)
            saved.append((player, idx, player.bench.pop(idx)))
        try:
            if peek_attach:
                return self._can_ko_peeking_attach(me, foe)
            return self._can_active_ko(me, foe)
        finally:
            for player, idx, mon in reversed(saved):
                player.bench.insert(idx, mon)

    def _seeker_wipe_choice(
        self,
        me: Player,
        foe: Player,
        peek_attach: bool,
    ) -> tuple[int, Pokemon | None] | None:
        """Seeker index and the Bench Pokémon we return, when the KO still lands.

        The second item is None when we have no Bench: only the opponent returns one.
        """
        who = "a" if me.name == "A" else "b"
        if me.supporter_used or not self._can_play_supporter(who):
            return None
        if not me.active or not foe.active or len(foe.bench) != 1:
            return None
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return None
        seeker = self._seeker_in_hand(me)
        if seeker is None:
            return None
        foe_mon = foe.bench[0]
        if not me.bench:
            if self._ko_without_bench(me, foe, [(foe, foe_mon)], peek_attach):
                return (seeker, None)
            return None
        order = sorted(
            me.bench,
            key=lambda mon: (
                len(mon.energy),
                self._prizes_for_ko(me.card(mon.card_i)),
                self._max_hp(me, mon),
            ),
        )
        for mon in order:
            if self._ko_without_bench(me, foe, [(foe, foe_mon), (me, mon)], peek_attach):
                return (seeker, mon)
        return None

    def _seeker_wipe_after_retreat(self, me: Player, foe: Player) -> bool:
        """True when attach-then-retreat leaves a Seeker KO on the new Active."""
        if not me.active or not me.bench or me.retreated:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        cost = self._retreat_cost(me, me.active)
        if len(me.active.energy) < cost:
            return False
        attaches: list[int | None] = [None]
        if not me.energy_attached:
            attaches.extend(i for i in me.hand if me.card(i).is_energy)
        for idx in range(len(me.bench)):
            for energy_i in attaches:
                if self._retreat_peek_wipes(me, foe, idx, cost, energy_i):
                    return True
        return False

    def _retreat_peek_wipes(self, me: Player, foe: Player, idx: int, cost: int, energy_i: int | None) -> bool:
        attached = False
        hand_at: int | None = None
        if energy_i is not None:
            if energy_i not in me.hand or not me.active:
                return False
            hand_at = me.hand.index(energy_i)
            me.hand.pop(hand_at)
            me.active.energy.append(energy_i)
            attached = True
        if not me.active or len(me.active.energy) < cost or idx >= len(me.bench):
            if attached and me.active and energy_i is not None and energy_i in me.active.energy:
                me.active.energy.remove(energy_i)
                me.hand.insert(hand_at if hand_at is not None else len(me.hand), energy_i)
            return False
        removed = list(me.active.energy[:cost])
        del me.active.energy[:cost]
        old = me.active
        incoming = me.bench[idx]
        me.bench[idx] = old
        me.active = incoming
        try:
            return self._seeker_wipe_choice(me, foe, peek_attach=False) is not None
        finally:
            me.active = old
            me.bench[idx] = incoming
            old.energy[:0] = removed
            if attached and energy_i is not None:
                if energy_i in old.energy:
                    old.energy.remove(energy_i)
                me.hand.insert(hand_at if hand_at is not None else len(me.hand), energy_i)

    def _seeker_wipe_pending(self, me: Player, foe: Player, who: str) -> bool:
        if self._seeker_in_hand(me) is None:
            return False
        if self.turn == 1 and who == self.first and self.rules.first_player_no_attack:
            return False
        if self._seeker_wipe_choice(me, foe, peek_attach=True) is not None:
            return True
        return self._seeker_wipe_after_retreat(me, foe)

    def _play_defensive_seeker_saves(self, me: Player, foe: Player, who: str) -> None:
        """Return a KO-range ex. This does not need an attack to land."""
        if not me.supporter_used:
            self._try_seeker_save_ex(me, foe, who, park_active=True)
        if not me.supporter_used:
            self._try_seeker_save_ex(me, foe, who, park_active=False)

    def _seeker_then_attack(self, me: Player, foe: Player, who: str, can_attack: bool) -> bool:
        """Seeker, then the attack. A blocked attack still saves the ex.

        Returns True when a KO already ended the turn.
        """
        status_locked = bool(me.active and (me.active.status & (ST_PARALYZED | ST_ASLEEP)))
        fangs = bool(me.active and self._energy_attack_blocked(me, who))
        if can_attack and me.active and not status_locked and not fangs:
            self._play_attack_seeker_lines(me, foe, who)
            self._attack(me, foe, who)
            if getattr(self, "winner", None) or self._check_ko(foe, me, "b" if who == "a" else "a") or self._check_ko(me, foe, who):
                self._expire_disabled_attacks(me)
                self.energy_attack_lock.pop(who, None)
                return True
            return False
        if me.active and can_attack and not status_locked and fangs:
            self._log(f"{me.card(me.active.card_i).name} cannot attack (Frigid Fangs)")
        if me.active:
            self._play_defensive_seeker_saves(me, foe, who)
        return False

    def _play_attack_seeker_lines(self, me: Player, foe: Player, who: str) -> None:
        """Seeker lines that happen after attach and retreat.

        A wipe that only exists in an attach or retreat preview is not still
        pending: those steps already ran. If the wipe did not play, a Shooting
        Moons knockout or a full hand-discard still comes before the ex save.
        A smaller multi-Energy bump can use whatever Seeker is left.
        """
        self._try_seeker_board_wipe(me, foe, who)
        plan = self._seeker_moons_fuel_plan(me, foe, record=True)
        played = False
        # A full discard, or a knockout, is the attack. Save the ex only when this
        # Seeker is not what lets Shooting Moons reach that line.
        if plan is not None and (plan.kos or plan.reaches_cap) and not me.supporter_used:
            played = self._try_seeker_moons_fuel(me, foe, who)
        if not me.supporter_used:
            self._play_defensive_seeker_saves(me, foe, who)
        if plan is not None and me.supporter_used and not played:
            self._bump("seeker_moons_blocked")
        if not me.supporter_used:
            self._try_seeker_moons_fuel(me, foe, who)

    def _try_seeker_board_wipe(self, me: Player, foe: Player, who: str) -> bool:
        """Seeker, then the Active KO, when the opponent has exactly one Bench Pokémon."""
        found = self._seeker_wipe_choice(me, foe, peek_attach=False)
        if found is None:
            return False
        card_i, own = found
        self._forced_bounce_target = own
        try:
            played = self._commit_trainer(me, foe, who, card_i)
        finally:
            self._forced_bounce_target = None
        if played:
            self._bump("seeker_board_wipe")
        return played

    def _save_supporter_for_bounce(self, me: Player, foe: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        if self._seeker_wipe_pending(me, foe, who):
            return True
        if self._boss_closes_this_turn(me, foe, who):
            return False
        if self._metronome_boss_target(me, foe) is not None:
            return False
        if self._prankish_bounce_ready(me, foe) or self._penny_line_pending(me):
            return True
        if self._seeker_save_target(me, foe) is not None:
            return True
        if self._seeker_park_save_ready(me, foe, peek_attach=True):
            return True
        if self._seeker_reline_target(me, foe, who) is not None:
            return True
        if self._seeker_moons_should_lead(me, foe, who):
            return True
        return self._seeker_moons_fuel_target(me, foe) is not None

    def _seeker_prankish_opening(
        self, me: Player, who: str, eligible: list[Pokemon]
    ) -> tuple[Pokemon | None, bool]:
        """Evolve a Benched Clefairy first so Seeker can return it without Switch.

        Seeker only returns a Benched Pokémon. Two Clefairies on the Bench is
        enough: evolve one, return that Clefable, evolve the other.
        """
        del who
        for mon in eligible:
            if mon in me.bench:
                return mon, False
        return None, False

    def _would_ko_if_active(self, attacker: Player, owner: Player, mon: Pokemon) -> bool:
        """True when attacker's Active knocks out mon if mon is made Active."""
        if not attacker.active:
            return False
        saved_active = owner.active
        saved_bench = list(owner.bench)
        if mon is not saved_active and mon not in saved_bench:
            return False
        if mon is not saved_active:
            owner.bench.remove(mon)
            if saved_active is not None:
                owner.bench.append(saved_active)
            owner.active = mon
        try:
            return self._can_active_ko(attacker, owner)
        finally:
            owner.active = saved_active
            owner.bench[:] = saved_bench

    def _foe_bench_counter_damage(self, foe: Player, owner: Player) -> int:
        if not foe.active or self._stadium_blocks_bench_counters():
            return 0
        if self._has_bench_shield(owner, "prevent_bench_damage_and_attack_effects"):
            return 0
        best = 0
        attached = self._energy_pool(foe, foe.active)
        for atk in foe.card(foe.active.card_i).attacks:
            if not can_pay_energy(attached, atk.cost):
                continue
            for effect in atk.effects:
                if effect.get("kind") == "bench_damage_counters":
                    best = max(best, 10 * int(effect.get("counters") or 1))
        return best

    def _seeker_ko_bait(self, attacker: Player, owner: Player, mon: Pokemon) -> bool:
        if mon.damage <= 0:
            return False
        if self._would_ko_if_active(attacker, owner, mon):
            return True
        if mon not in owner.bench:
            return False
        snipe = self._foe_bench_counter_damage(attacker, owner)
        if snipe <= 0:
            return False
        target = min(owner.bench, key=lambda m: (owner.card(m.card_i).hp or 0) - m.damage)
        if target is not mon:
            return False
        return self._max_hp(owner, mon) - mon.damage <= snipe

    def _owner_seeker_pick(self, owner: Player, opponent: Player) -> Pokemon | None:
        """Bench Pokémon this player returns. One copy is forced; otherwise they choose."""
        if not owner.bench:
            return None
        if len(owner.bench) == 1:
            return owner.bench[0]
        threatened = [mon for mon in owner.bench if self._seeker_ko_bait(opponent, owner, mon)]
        if threatened:
            return max(
                threatened,
                key=lambda mon: (
                    self._prizes_for_ko(owner.card(mon.card_i)),
                    self._max_hp(owner, mon) - mon.damage,
                ),
            )
        return min(
            owner.bench,
            key=lambda mon: (
                self._prizes_for_ko(owner.card(mon.card_i)),
                len(mon.energy),
                self._max_hp(owner, mon),
            ),
        )

    def _seeker_save_target(self, me: Player, foe: Player) -> Pokemon | None:
        """Damaged benched ex Boss (or a bench snipe) can knock out."""
        if self._seeker_in_hand(me) is None:
            return None
        best: Pokemon | None = None
        best_key: tuple[int, int] | None = None
        for mon in me.bench:
            card = me.card(mon.card_i)
            if not self._is_ex(card) or not self._seeker_ko_bait(foe, me, mon):
                continue
            key = (self._prizes_for_ko(card), self._max_hp(me, mon) - mon.damage)
            if best_key is None or key > best_key:
                best, best_key = mon, key
        return best

    def _seeker_reline_target(self, me: Player, foe: Player, who: str) -> Pokemon | None:
        """Benched Prankish when ex/Mega needs that Clefairy and the Bench is full."""
        if self._seeker_in_hand(me) is None or len(me.bench) < self._bench_limit(me):
            return None
        if any(self._is_clefairy(me.card(m.card_i)) for m in me.in_play()):
            return None
        if self._want_four_one_line(me, foe):
            return None
        pranks = [m for m in me.bench if self._is_prankish_clefable(me.card(m.card_i))]
        if not pranks:
            return None
        prank = pranks[0]
        stack_names = {me.card(i).name.lower() for i in self._pokemon_stack(prank)}
        hand_names = {me.card(i).name.lower() for i in me.hand}
        for card_i in me.hand:
            card = me.card(card_i)
            name = card.name.lower()
            if name != "clefable ex" and "mega clefable" not in name:
                continue
            target = self._find_evolve_target(me, card)
            if target is not None and self._can_evolve_now(me, who, target, card):
                return None
            want = (card.evolves_from or "").lower()
            if want and (want in stack_names or want in hand_names):
                return prank
        return None

    def _basic_attached(self, me: Player, mon: Pokemon) -> list[int]:
        return [
            i
            for i in mon.energy
            if is_basic_energy(me.card(i), pokemon_as_energy=self.rules.pokemon_as_energy)
        ]

    def _energy_kept_if_benched(self, me: Player, mon: Pokemon) -> list[int]:
        """Energy still attached if this Active Pokémon moves to the Bench.

        Switch keeps every card. Retreat discards from the end, matching
        ``_do_retreat_into``.
        """
        if self._first_named(me, "Switch") is not None:
            return list(mon.energy)
        cost = self._retreat_cost(me, mon)
        if cost <= 0 or len(mon.energy) < cost:
            return list(mon.energy) if cost <= 0 else []
        return list(mon.energy[:-cost])

    def _seeker_moons_fuel_piles(self, me: Player, swinger: Pokemon) -> list[tuple[Pokemon, list[int]]]:
        """Bench Pokémon Seeker can return, and the Basic Energy that reaches hand."""
        piles: list[tuple[Pokemon, list[int]]] = []
        if swinger is me.active:
            for mon in me.bench:
                piles.append((mon, self._basic_attached(me, mon)))
            return piles
        for mon in me.bench:
            if mon is swinger:
                continue
            piles.append((mon, self._basic_attached(me, mon)))
        if me.active is not None and me.active is not swinger:
            kept = [
                i
                for i in self._energy_kept_if_benched(me, me.active)
                if is_basic_energy(me.card(i), pokemon_as_energy=self.rules.pokemon_as_energy)
            ]
            piles.append((me.active, kept))
        return piles

    def _peek_attack_damage(
        self,
        me: Player,
        foe: Player,
        mon: Pokemon,
        atk,
        extra_hand: list[int],
        extra_discard_n: int | None = None,
    ) -> int:
        """Damage preview. Does not keep the temporary hand or the coin stream."""
        state = self.rng.getstate()
        for energy_i in extra_hand:
            me.hand.append(energy_i)
        try:
            return self._raw_attack_damage(me, foe, mon, atk, extra_discard_n=extra_discard_n)
        finally:
            for energy_i in reversed(extra_hand):
                if energy_i in me.hand:
                    me.hand.remove(energy_i)
            self.rng.setstate(state)

    def _can_promote_mon(self, me: Player, mon: Pokemon) -> bool:
        """True when this Pokémon can be made Active before the attack."""
        if not me.active:
            return False
        if mon is me.active:
            return True
        if mon not in me.bench:
            return False
        if self._first_named(me, "Switch") is not None:
            return True
        if me.active.retreat_locked:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        return len(me.active.energy) >= self._retreat_cost(me, me.active)

    def _seeker_moons_wants_attach(self, me: Player, foe: Player) -> bool:
        """Put Shooting Moons' two Energy on Mega. Leave the Bench pile for Seeker.

        The discard fuel is Energy already attached to another Pokémon. This
        attach only finishes the attack cost, and only while Seeker is in hand.
        """
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name != "party" or me.energy_attached:
            return False
        if self._seeker_in_hand(me) is None or not me.active or not foe.active:
            return False
        mega = self._mega_mon(me)
        if mega is None or self._can_pay_shooting_moons(me, mega):
            return False
        if self._stance_prevents(me.card(mega.card_i), foe.card(foe.active.card_i), foe, foe.active):
            return False
        if (
            me.active is not mega
            and self._first_named(me, "Switch") is None
            and len(me.active.energy) < self._retreat_cost(me, me.active)
        ):
            return False
        state = self.rng.getstate()
        try:
            if self._photon_ko(me, foe) or self._moon_ko(me, foe):
                return False
            # Seeker returns a Benched Pokémon. Two or more Energy already on the
            # Bench are a discard pile. Energy on the Active is not, until Retreat
            # or Switch, and the smaller bump does not make that swap.
            if any(
                len(fuels) >= 2
                for mon, fuels in self._seeker_moons_fuel_piles(me, mega)
                if mon is not me.active
            ):
                return True
            spend = self._moons_attach_finisher(me, mega)
            if spend is None:
                return False
            hand_at = me.hand.index(spend)
            me.hand.pop(hand_at)
            try:
                plan = self._seeker_moons_fuel_plan(
                    me, foe, attacker=mega, assume_payable=True
                )
            finally:
                me.hand.insert(hand_at, spend)
            return plan is not None and (plan.kos or plan.reaches_cap)
        finally:
            self.rng.setstate(state)

    def _moons_attach_finisher(self, me: Player, mega: Pokemon) -> int | None:
        """One hand Energy that finishes Shooting Moons' cost. It is not a discard."""
        atk = self._shooting_moons_attack(me.card(mega.card_i))
        if atk is None or self._can_pay_shooting_moons(me, mega):
            return None
        for energy_i in list(me.hand):
            if not me.card(energy_i).is_energy:
                continue
            mega.energy.append(energy_i)
            try:
                if self._can_pay_shooting_moons(me, mega):
                    return energy_i
            finally:
                if energy_i in mega.energy:
                    mega.energy.remove(energy_i)
        return None

    def _seeker_moons_should_lead(self, me: Player, foe: Player, who: str) -> bool:
        """Bring Mega Active when Seeker fills a Shooting Moons KO or the discard cap.

        A smaller bump still plays if Mega is already Active and Seeker is left.
        It does not rearrange the board.
        """
        if self.strats[who].name != "party":
            return False
        if self._seeker_in_hand(me) is None or me.supporter_used or not self._can_play_supporter(who):
            return False
        if self.turn == 1 and who == self.first and self.rules.first_player_no_attack:
            return False
        if not me.active or not foe.active:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        mega = self._mega_mon(me)
        if mega is None or not self._can_pay_shooting_moons(me, mega):
            return False
        if not self._can_promote_mon(me, mega):
            return False
        state = self.rng.getstate()
        try:
            if self._photon_ko(me, foe) or self._moon_ko(me, foe):
                return False
            plan = self._seeker_moons_fuel_plan(me, foe, attacker=mega)
            if plan is None or not (plan.kos or plan.reaches_cap):
                return False
            if mega is not me.active and not plan.kos and self._would_ko_if_active(foe, me, mega):
                return False
            return True
        finally:
            self.rng.setstate(state)

    def _seeker_moons_fuel_plan(
        self,
        me: Player,
        foe: Player,
        *,
        record: bool = False,
        attacker: Pokemon | None = None,
        assume_payable: bool = False,
    ) -> _MoonsFuel | None:
        """Bench Pokémon whose Energy, back in hand, raises Shooting Moons.

        Printed Shooting Moons discards up to 4 Energy cards from hand. The
        count and the bonus come from that effect. A knockout still wins.
        Filling the printed discard count wins next. Otherwise the Bench
        Pokémon needs two or more Energy and has to add at least two discards.
        """
        swinger = attacker if attacker is not None else me.active
        if self._seeker_in_hand(me) is None or swinger is None or not me.active or not foe.active:
            return None
        if "mega clefable" not in me.card(swinger.card_i).name.lower():
            return None
        if swinger is me.active and not me.bench:
            return None
        if swinger is not me.active and swinger not in me.bench:
            return None
        atk = self._shooting_moons_attack(me.card(swinger.card_i))
        if atk is None:
            return None
        if not assume_payable and not can_pay_energy(self._energy_pool(me, swinger), atk.cost):
            return None
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        if hp <= 0:
            return None
        if record:
            self._bump("moons_window")
        current = self._peek_attack_damage(me, foe, swinger, atk, [])
        if current >= hp:
            if record:
                self._bump("moons_already_ko")
            return None
        if current <= 0:
            if record:
                self._bump("moons_no_fuel")
            return None
        eff = next((e for e in atk.effects if e.get("kind") == "discard_hand_energy_bonus"), None)
        max_n = int(eff.get("max") or 0) if eff else 0
        per = int(eff.get("per") or 0) if eff else 0
        cap = current
        if max_n:
            cap = self._peek_attack_damage(me, foe, swinger, atk, [], extra_discard_n=max_n)
        if current >= cap:
            if record:
                self._bump("moons_already_capped")
            return None
        best: _MoonsFuel | None = None
        best_key: tuple[int, int, int, int] | None = None
        for mon, fuels in self._seeker_moons_fuel_piles(me, swinger):
            if not fuels:
                continue
            dmg = self._peek_attack_damage(me, foe, swinger, atk, fuels)
            if dmg <= current:
                continue
            kos = dmg >= hp
            reaches_cap = cap > current and dmg >= cap
            gain = dmg - current
            multi = len(fuels) >= 2
            if not (kos or reaches_cap or (multi and gain >= per * 2)):
                continue
            key = (
                1 if kos else 0,
                dmg if not kos else 0,
                -self._prizes_for_ko(me.card(mon.card_i)),
                -len(fuels) if kos else len(fuels),
            )
            if best_key is None or key > best_key:
                best = _MoonsFuel(mon, dmg, kos, reaches_cap)
                best_key = key
        if best is None and record:
            self._bump("moons_no_fuel")
        return best

    def _seeker_moons_fuel_target(
        self,
        me: Player,
        foe: Player,
        *,
        record: bool = False,
        attacker: Pokemon | None = None,
    ) -> Pokemon | None:
        """Bench Pokémon Seeker returns before Shooting Moons.

        Callers use this as a predicate (hold a supporter, then play Seeker).
        Diagnostic bumps run only when ``record`` is set, once in the attack window.
        """
        plan = self._seeker_moons_fuel_plan(me, foe, record=record, attacker=attacker)
        return None if plan is None else plan.mon

    def _play_scripted_seeker(self, me: Player, foe: Player, who: str, target: Pokemon, event: str) -> bool:
        seeker = self._seeker_in_hand(me)
        if seeker is None or target not in me.bench:
            return False
        stack = self._pokemon_stack(target)
        self._forced_bounce_target = target
        try:
            played = self._commit_trainer(me, foe, who, seeker)
        finally:
            self._forced_bounce_target = None
        if not played:
            return False
        self._bump(event)
        if event != "seeker_save_ex":
            self._bench_returned_basics(me, stack)
        return True

    def _seeker_park_retreat_available(self, me: Player, *, peek_attach: bool) -> bool:
        """True when the Active can move to the Bench before Seeker returns it.

        ``peek_attach`` covers the trainer step, which runs before the one
        energy attach. Lunar Zone can drop retreat to 0 once that energy lands.
        """
        if not me.active or not me.bench:
            return False
        if self._first_named(me, "Switch") is not None:
            return True
        # Paralyzed or Asleep cannot pay a retreat. Switch still can.
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        if len(me.active.energy) >= self._retreat_cost(me, me.active):
            return True
        if not peek_attach or me.energy_attached:
            return False
        for energy_i in list(me.hand):
            if not me.card(energy_i).is_energy:
                continue
            me.active.energy.append(energy_i)
            try:
                if len(me.active.energy) >= self._retreat_cost(me, me.active):
                    return True
            finally:
                if me.active and energy_i in me.active.energy:
                    me.active.energy.remove(energy_i)
        return False

    def _seeker_park_save_ready(self, me: Player, foe: Player, *, peek_attach: bool = False) -> bool:
        """Damaged Active ex that should retreat, then return to hand."""
        if self._seeker_in_hand(me) is None or not me.active or not me.bench:
            return False
        card = me.card(me.active.card_i)
        if not self._is_ex(card) or me.active.damage <= 0:
            return False
        if (
            self._can_active_ko(me, foe)
            or self._photon_ko(me, foe)
            or self._shooting_moons_ko(me, foe, me.active)
        ):
            return False
        if not self._would_ko_if_active(foe, me, me.active):
            return False
        return self._seeker_park_retreat_available(me, peek_attach=peek_attach)

    def _try_seeker_save_ex(self, me: Player, foe: Player, who: str, park_active: bool) -> bool:
        if me.supporter_used or not self._can_play_supporter(who):
            return False
        if self._seeker_in_hand(me) is None:
            return False
        if park_active:
            if not self._seeker_park_save_ready(me, foe, peek_attach=False):
                return False
            doomed = me.active
            idx = next((i for i, mon in enumerate(me.bench) if mon.energy), 0)
            if doomed is None or not self._swap_to_bench(me, who, idx, allow_paid=True):
                return False
            if doomed not in me.bench:
                return False
            target = doomed
        else:
            target = self._seeker_save_target(me, foe)
            if target is None:
                return False
        return self._play_scripted_seeker(me, foe, who, target, "seeker_save_ex")

    def _try_seeker_reline(self, me: Player, foe: Player, who: str) -> bool:
        if me.supporter_used or not self._can_play_supporter(who):
            return False
        target = self._seeker_reline_target(me, foe, who)
        if target is None:
            return False
        return self._play_scripted_seeker(me, foe, who, target, "seeker_reline")

    def _try_seeker_moons_fuel(self, me: Player, foe: Player, who: str) -> bool:
        if me.supporter_used or not self._can_play_supporter(who):
            return False
        target = self._seeker_moons_fuel_target(me, foe)
        if target is None:
            return False
        return self._play_scripted_seeker(me, foe, who, target, "seeker_moons_fuel")

    def _try_double_prankish(self, me: Player, foe: Player, who: str) -> bool:
        if not self._prankish_bounce_ready(me, foe):
            return False
        options = self._hand_bounce_effects(me)
        chosen = self._choose_prankish_bounce(me, foe, options)
        if chosen is None or not me.active:
            return False
        card_i, eff = chosen
        evo_i = self._prankish_hand_index(me)
        if evo_i is None:
            return False
        eligible = self._eligible_clefairy(me, who, me.card(evo_i))
        if eff.get("bench_only"):
            return self._try_seeker_double_prankish(me, foe, who, card_i, evo_i, eligible)
        if me.active not in eligible:
            return False
        if not me.active.ability_used and any(self._is_clefairy(me.card(mon.card_i)) for mon in me.bench):
            self._moon_watching_party(me, me.active)
        self._do_evolve(me, me.active, evo_i)
        stack = self._pokemon_stack(me.active)
        self._forced_bounce_target = me.active
        try:
            played = self._commit_trainer(me, foe, who, card_i)
        finally:
            self._forced_bounce_target = None
        if played:
            self._finish_bounce_followup(me, foe, who, stack)
        return played

    def _try_seeker_double_prankish(
        self,
        me: Player,
        foe: Player,
        who: str,
        card_i: int,
        evo_i: int,
        eligible: list[Pokemon],
    ) -> bool:
        first, _needs_switch = self._seeker_prankish_opening(me, who, eligible)
        if first is None or not me.active:
            return False
        if (
            self._is_clefairy(me.card(me.active.card_i))
            and not me.active.ability_used
            and any(self._is_clefairy(me.card(mon.card_i)) for mon in me.bench)
        ):
            self._moon_watching_party(me, me.active)
        self._do_evolve(me, first, evo_i)
        stack = self._pokemon_stack(first)
        self._forced_bounce_target = first
        try:
            played = self._commit_trainer(me, foe, who, card_i)
        finally:
            self._forced_bounce_target = None
        if played:
            self._bump("seeker_double_prankish")
            self._finish_bounce_followup(me, foe, who, stack)
        return played

    def _try_penny_second_party(self, me: Player, foe: Player, who: str) -> bool:
        if me.supporter_used or not self._penny_line_pending(me):
            return False
        penny = self._first_named(me, "Penny")
        if penny is None or not me.active or not me.bench:
            return False
        if not me.active.ability_used and any(self._is_clefairy(me.card(mon.card_i)) for mon in me.bench):
            self._moon_watching_party(me, me.active)
        stack = self._pokemon_stack(me.active)
        self._forced_bounce_target = me.active
        try:
            played = self._commit_trainer(me, foe, who, penny)
        finally:
            self._forced_bounce_target = None
        if played:
            self._finish_bounce_followup(me, foe, who, stack)
        return played

    def _try_heal_bounce(self, me: Player, foe: Player, who: str) -> bool:
        if me.supporter_used or len(me.in_play()) < 2:
            return False
        options = self._hand_bounce_effects(me)
        if not options:
            return False
        hurt = [mon for mon in me.in_play() if mon.damage > 0]
        hurt.sort(key=lambda mon: self._max_hp(me, mon) - mon.damage)
        for mon in hurt:
            if mon is me.active and self._can_active_ko(me, foe):
                continue
            remaining = self._max_hp(me, mon) - mon.damage
            if remaining > 80 and mon.damage < 100:
                continue
            ranked: list[tuple[int, int, dict]] = []
            for card_i, eff in options:
                if eff.get("both_players") and eff.get("bench_only"):
                    # Seeker is the save / reline / Moons / double-Prankish lines.
                    continue
                if mon not in self._legal_bounce_targets(me, eff):
                    continue
                if eff.get("bench_only") and mon not in me.bench:
                    continue
                if eff.get("attachments") == "discard" and (remaining > 60 or len(mon.energy) >= 3):
                    continue
                keep = 0 if eff.get("attachments") == "hand" else 1
                ranked.append((keep, card_i, eff))
            if not ranked:
                continue
            _, card_i, _eff = min(ranked, key=lambda row: row[0])
            stack = self._pokemon_stack(mon)
            self._forced_bounce_target = mon
            try:
                played = self._commit_trainer(me, foe, who, card_i)
            finally:
                self._forced_bounce_target = None
            if played:
                self._bench_returned_basics(me, stack)
            return played
        return False

    def _party_bounce_combo(self, me: Player, foe: Player, who: str) -> None:
        if self._patch_storm_plan(me, foe, who) is not None:
            return
        if me.supporter_used or not self._can_play_supporter(who):
            return
        if self._seeker_wipe_pending(me, foe, who):
            return
        if self._boss_closes_this_turn(me, foe, who):
            return
        # Seeker is the Shooting Moons discard. Do not spend it on another bounce.
        if self._seeker_moons_should_lead(me, foe, who):
            return
        if self._try_double_prankish(me, foe, who):
            return
        if self._try_seeker_save_ex(me, foe, who, park_active=False):
            return
        if self._try_seeker_reline(me, foe, who):
            return
        # Park runs after attach, in the attack window. Keep the supporter.
        if self._seeker_park_save_ready(me, foe, peek_attach=True):
            return
        if self._try_penny_second_party(me, foe, who):
            return
        self._try_heal_bounce(me, foe, who)

    def _is_stage2(self, card: Card) -> bool:
        return (card.stage or "").lower() in {"stage2", "stage 2"}

    def _rosa_can_play(self, me: Player, foe: Player) -> bool:
        if len(me.prizes) <= len(foe.prizes):
            return False
        if not any(self._is_stage2(me.card(m.card_i)) for m in me.in_play()):
            return False
        return any(is_basic_energy(me.card(i), pokemon_as_energy=False) for i in me.discard)

    def _rosa_encouragement(self, me: Player, foe: Player) -> None:
        """Printed Rosa: more prizes remaining, attach up to 2 Basic Energy from discard to a Stage 2."""
        if not self._rosa_can_play(me, foe):
            self._bump("rosa_fail")
            return
        fuels = [i for i in list(me.discard) if is_basic_energy(me.card(i), pokemon_as_energy=False)]
        targets = [m for m in me.in_play() if self._is_stage2(me.card(m.card_i))]
        dest = next((m for m in targets if me.card(m.card_i).name.lower() == "dragapult ex"), targets[0])
        moved = 0
        for card_i in fuels[:2]:
            me.discard.remove(card_i)
            dest.energy.append(card_i)
            moved += 1
        self._bump("rosa_attach", moved)
        self._log(f"{me.name} Rosa's Encouragement attaches {moved} Energy to {me.card(dest.card_i).name}")

    def _special_red_card_can_play(self, foe: Player) -> bool:
        return len(foe.prizes) <= 3 and bool(foe.hand)

    def _special_red_card(self, foe: Player) -> None:
        """Printed Special Red Card: opponent has ≤3 prizes; hand to bottom, then draw 3."""
        if not self._special_red_card_can_play(foe):
            self._bump("special_red_card_fail")
            return
        n = len(foe.hand)
        cards = list(foe.hand)
        foe.hand.clear()
        self.rng.shuffle(cards)
        foe.deck.extend(cards)
        self._draw(foe, 3)
        self._bump("special_red_card")
        self._log(f"{foe.name} Special Red Card sends {n} to the bottom and draws 3")

    def _on_benched(self, me: Player, mon: Pokemon, from_hand: bool) -> None:
        self._apply_stadium_bench(me, mon)
        if from_hand:
            self._try_last_ditch_catch(me, mon)
            card = me.card(mon.card_i)
            for abi in card.abilities:
                for eff in self._ability_effects(abi):
                    if eff.get("kind") != "search_hyphen_ex_from_hand":
                        continue
                    self._scoundrel_ring(
                        me,
                        int(eff.get("count") or 0),
                        str(eff.get("except_name") or ""),
                    )
        self._refresh_last_frame()

    def _hand_pokemon_type_count(self, me: Player) -> int:
        """Different types among Pokémon in hand. A dual-type card counts as both."""
        seen: set[str] = set()
        for idx in me.hand:
            card = me.card(idx)
            if not card.is_pokemon:
                continue
            for typ in card.types or []:
                if typ:
                    seen.add(typ)
        return len(seen)

    def _kecleon_attack_is_sure(self, atk) -> bool:
        """A hold can use this attack only when the damage does not flip a coin."""
        if "flip a coin" in (atk.text or "").lower():
            return False
        return not any(str(eff.get("kind") or "").startswith("coin") for eff in atk.effects)

    def _kecleon_one_attach_pays(self, me: Player, mon: Pokemon, cost: list[str]) -> bool:
        """True when one Energy card in hand pays this attack. A Pokémon does not count."""
        behind, host = self._energy_context(me, mon)
        pool = self._energy_pool(me, mon)
        for idx in me.hand:
            card = me.card(idx)
            if not card.is_energy or card.is_pokemon:
                continue
            extra = energy_provided(card, prizes_behind=behind, host=host)
            if can_pay_energy([*pool, *extra], cost):
                return True
        return False

    def _kecleon_holding_doll(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        return self._doll_hold_mark == (self.turn, who)

    def _kecleon_mon_can_ko(
        self,
        me: Player,
        foe: Player,
        mon: Pokemon,
        remain: int,
        attach: bool,
        leave_basics: bool | None = None,
    ) -> bool:
        for atk in self._attacks_for(me, mon):
            if not self._kecleon_attack_is_sure(atk):
                continue
            cost = self._attack_cost(me, mon, atk, foe)
            paid = can_pay_energy(self._energy_pool(me, mon), cost)
            if not paid and attach and self._kecleon_one_attach_pays(me, mon, cost):
                paid = True
            if not paid:
                continue
            damage = self._raw_attack_damage(me, foe, mon, atk)
            if any(eff.get("kind") == "reveal_hand_types" for eff in atk.effects):
                # Basics still in hand are benched before the attack, so those
                # types are not in hand when Colorful Whip counts them.
                per = next(
                    (int(eff.get("per") or 0) for eff in atk.effects if eff.get("kind") == "reveal_hand_types"),
                    0,
                )
                # Doll hold skips the Basic plays, so those types stay in hand.
                if leave_basics is None:
                    leave_basics = not self._kecleon_holding_doll(me)
                types = (
                    self._kecleon_types_left_in_hand(me)
                    if leave_basics
                    else self._hand_pokemon_type_count(me)
                )
                damage = per * types
            one = next(
                (eff for eff in atk.effects if eff.get("kind") == "damage_one_pokemon"),
                None,
            )
            if one is not None and foe.active:
                # Cruel Arrow prints 0. The sentence does 100 to the Active,
                # and Weakness and Resistance apply there.
                amount = int(one.get("amount") or 0)
                attacker = me.card(mon.card_i)
                defender = foe.card(foe.active.card_i)
                amount *= weakness_multiplier(self._defender_weaknesses(me, foe, defender), attacker.types)
                amount = max(0, amount - resistance_reduce(defender.resistances, attacker.types))
                damage = max(damage, amount)
            special = any(
                eff.get("kind") in {"reveal_hand_types", "damage_one_pokemon"} for eff in atk.effects
            )
            # Ordinary attacks already pass the prevent tail of `_raw_attack_damage`.
            # Whip returns before that tail, and Cruel Arrow resolves in
            # `_damage_one_pokemon`. Both still go through `_add_attack_damage`.
            if special and foe.active:
                damage = self._kecleon_add_damage_prevention(foe, atk, foe.active, damage)
            if damage >= remain:
                return True
        return False

    def _kecleon_add_damage_prevention(
        self,
        foe: Player,
        atk,
        defender: Pokemon,
        damage: int,
    ) -> int:
        """Prevention that `_add_attack_damage` still applies after Whip or Cruel Arrow."""
        if damage <= 0:
            return 0
        ignore_effects = any(e.get("kind") == "ignore_active_effects" for e in atk.effects) or (
            "effects" in (atk.text or "").lower() and "isn't affected" in (atk.text or "").lower()
        )
        if not ignore_effects and getattr(defender, "prevent_attack_damage", False):
            return 0
        if not ignore_effects and self._asleep_face_prevents(foe, defender):
            return 0
        if self._benched_attack_damage_prevented(foe, defender):
            return 0
        return damage

    def _kecleon_prizes_from_mon(self, owner: Player, mon: Pokemon) -> int:
        """Prize cards from an attack Knock Out, after Life Dew and Black Market."""
        n = self._prizes_for_ko(owner.card(mon.card_i))
        cut = 0
        if mon.tool is not None:
            for eff in parse_trainer_effects(owner.card(mon.tool).text or ""):
                if eff.get("kind") == "fewer_prizes_on_ko":
                    cut += int(eff.get("count") or 0)
        card = owner.card(mon.card_i)
        for eff in self.stadium_effects or []:
            if eff.get("kind") != "fewer_prizes_on_ko":
                continue
            need_type = eff.get("require_type")
            if need_type and need_type not in (card.types or []):
                continue
            need_energy = eff.get("require_energy")
            if need_energy and self._typed_energy_units(owner, mon, str(need_energy)) <= 0:
                continue
            cut += int(eff.get("count") or 0)
        return max(0, n - cut)

    def _kecleon_sim_counts(self, me: Player, leaving: set[int]) -> dict[str, int]:
        counts: dict[str, int] = {}
        for mon in me.in_play():
            name = me.card(mon.card_i).name.lower()
            counts[name] = counts.get(name, 0) + 1
        for card_i in leaving:
            name = me.card(card_i).name.lower()
            counts[name] = counts.get(name, 0) + 1
        return counts

    def _kecleon_sim_wants(
        self,
        me: Player,
        card: Card,
        counts: dict[str, int],
        hand_names: set[str],
        active_empty: bool,
    ) -> bool:
        """Same play caps as `_wants_in_play`, using the simulated board."""
        if not self._is_playable_pokemon(card):
            return False
        name = card.name.lower()
        copies = counts.get(name, 0)
        whip_bodies = {"kecleon", "druddigon", "fezandipiti ex"}
        if name == "kecleon":
            return copies < 2
        if name == "druddigon":
            return copies < 1
        if name == "fezandipiti ex":
            return copies < 1
        if name == "hoopa-ex":
            if active_empty and hand_names & whip_bodies:
                return False
            return copies < 2
        if name in {"latias ex", "jirachi-ex"}:
            if copies >= 1:
                return False
            if active_empty and hand_names & whip_bodies:
                return False
            return True
        return False

    def _kecleon_sim_prio(
        self,
        me: Player,
        card_i: int,
        strat: StrategySpec,
        leaving: set[int],
        counts: dict[str, int],
    ) -> tuple:
        card = me.card(card_i)
        name = card.name.lower()
        aces = {n.lower() for n in strat.search_aces}
        backups = {n.lower() for n in strat.backups}
        insurance = {n.lower() for n in strat.insurance}
        closers = {n.lower() for n in strat.closers}
        if name == "latias ex":
            return (2, 0)
        if name == "jirachi-ex":
            hoopa_out = counts.get("hoopa-ex", 0) > 0
            hoopa_hand = any(
                idx not in leaving and me.card(idx).name.lower() == "hoopa-ex" for idx in me.hand
            )
            if not hoopa_out and hoopa_hand:
                return (6, 0)
            return (4, 0)
        if name in aces:
            bonus = 80 if self._invitation_attack(card) else 0
            return (0, -(bonus + self._print_value(card, strat)))
        if name in closers:
            return (1, 0)
        if name in backups:
            return (2, -(card.hp or 0))
        if name in insurance:
            return (3, -(card.hp or 0))
        return (9, 0)

    def _kecleon_types_left_in_hand(self, me: Player) -> int:
        """Types Colorful Whip can still reveal after this turn's Basic plays."""
        who = "a" if me.name == "A" else "b"
        strat = self.strats[who]
        leaving: set[int] = set()
        bench_n = len(me.bench)
        limit = self._bench_limit(me)
        active_empty = me.active is None
        for _ in range(2):
            counts = self._kecleon_sim_counts(me, leaving)
            hand_names = {
                me.card(idx).name.lower() for idx in me.hand if idx not in leaving
            }
            ordered = sorted(
                (
                    idx
                    for idx in me.hand
                    if idx not in leaving and self._is_playable_pokemon(me.card(idx))
                ),
                key=lambda idx: self._kecleon_sim_prio(me, idx, strat, leaving, counts),
            )
            for card_i in ordered:
                card = me.card(card_i)
                counts = self._kecleon_sim_counts(me, leaving)
                hand_names = {
                    me.card(idx).name.lower() for idx in me.hand if idx not in leaving
                }
                if not self._kecleon_sim_wants(me, card, counts, hand_names, active_empty):
                    continue
                if active_empty:
                    leaving.add(card_i)
                    active_empty = False
                    continue
                if bench_n < limit:
                    leaving.add(card_i)
                    bench_n += 1
        seen: set[str] = set()
        for card_i in me.hand:
            if card_i in leaving:
                continue
            card = me.card(card_i)
            if not card.is_pokemon:
                continue
            for typ in card.types or []:
                if typ:
                    seen.add(typ)
        return len(seen)

    def _kecleon_doll_hold_plays(self, me: Player) -> bool:
        """Against Doll, skip cards once a Pokémon already in play can take the Knock Out.

        The turn still attaches one Energy and retreats. Balls, Radar, and a Bench
        play would search the deck or take Pokémon out of the hand before Whip.
        """
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name != "kecleon":
            return False
        foe_who = "b" if who == "a" else "a"
        if self.strats[foe_who].name != "doll":
            return False
        if self.turn == 1 and who == self.first and self.rules.first_player_no_attack:
            return False
        foe = self.players[foe_who]
        if not me.active or not foe.active:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        remain = self._max_hp(foe, foe.active) - foe.active.damage
        if remain <= 0:
            return False
        attach_active = not me.energy_attached
        if self._kecleon_mon_can_ko(
            me, foe, me.active, remain, attach=attach_active, leave_basics=False
        ):
            self._mark_doll_hold(who)
            return True
        if not self._kecleon_can_retreat(me):
            return False
        target = self._kecleon_energy_target(me)
        for mon in me.bench:
            can_attach = attach_active and mon is target
            if self._kecleon_mon_can_ko(
                me, foe, mon, remain, attach=can_attach, leave_basics=False
            ):
                self._mark_doll_hold(who)
                return True
        return False

    def _kecleon_doll_hold_boss(self, me: Player, foe: Player, who: str) -> None:
        """During doll_hold, allow Boss's Orders (or VS Seeker into it) to take real prizes."""
        if me.supporter_used:
            return
        plan = self._kecleon_gust_plan(me, foe)
        if plan is None:
            return
        boss_i = next((i for i in me.hand if "boss" in me.card(i).name.lower()), None)
        if boss_i is None:
            vs_i = next((i for i in me.hand if me.card(i).name.lower() == "vs seeker"), None)
            has_boss_disc = any("boss" in me.card(i).name.lower() for i in me.discard)
            if vs_i is not None and has_boss_disc and self._kecleon_seeker_takes_boss(me, foe):
                vs_card = me.card(vs_i)
                me.hand.remove(vs_i)
                self._place_discarded(me, vs_i)
                self._vs_seeker(me)
                self._log(f"{me.name} plays {vs_card.name}")
                boss_i = next((i for i in me.hand if "boss" in me.card(i).name.lower()), None)
        if boss_i is None:
            return
        card = me.card(boss_i)
        me.supporter_used = True
        me.hand.remove(boss_i)
        self._place_discarded(me, boss_i)
        self._resolve_trainer(me, foe, card, who=who, card_i=boss_i)
        self._log(f"{me.name} plays {card.name}")

    def _kecleon_strikers(self, me: Player) -> list[Pokemon]:
        """Return the Pokémon Kecleon would attack with this turn."""
        if not me.active:
            return []
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return []
        if me.card(me.active.card_i).name.lower() != "kecleon" and self._kecleon_retreat_payable(me):
            for mon in me.bench:
                if me.card(mon.card_i).name.lower() == "kecleon":
                    return [mon]
        # Any Active with 30 HP or less retreats into the first Benched Pokémon
        # once the retreat is paid. Boss's Orders has to follow that attacker.
        hp_left = self._max_hp(me, me.active) - me.active.damage
        if hp_left <= 30 and self._kecleon_low_hp_retreats(me):
            return [me.bench[0]]
        return [me.active]

    def _kecleon_retreat_payable(self, me: Player) -> bool:
        if not me.active or not me.bench:
            return False
        if me.active.retreat_locked or self._proxy_cant_retreat(me.card(me.active.card_i)):
            return False
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        cost = self._retreat_cost(me, me.active)
        have = len(me.active.energy)
        if have >= cost:
            return True
        if me.energy_attached:
            return False
        if have + 1 < cost:
            return False
        if not any(me.card(i).is_energy and not me.card(i).is_pokemon for i in me.hand):
            return False
        # The attach lands on an unpaid Benched Kecleon first. Retreat still
        # needs that Energy on the Active.
        return self._kecleon_energy_target(me) is me.active

    def _kecleon_low_hp_retreats(self, me: Player) -> bool:
        return self._kecleon_retreat_payable(me)

    def _kecleon_seeker_takes_boss(self, me: Player, foe: Player) -> bool:
        if me.supporter_used:
            return False
        supporters = [i for i in me.discard if me.card(i).is_supporter]
        if not any(me.card(i).name.lower() == "boss's orders" for i in supporters):
            return False
        plan = self._kecleon_gust_plan(me, foe)
        if plan is None:
            return False
        active_prizes = self._kecleon_prizes_from_mon(foe, foe.active) if foe.active else 1
        need_teammates = me.ko_since_opp_turn and any(
            me.card(i).name.lower() == "teammates" for i in supporters
        )
        return plan[3] or (active_prizes == 0 and not need_teammates)

    def _kecleon_ko_prizes(
        self,
        me: Player,
        foe: Player,
        strikers: list[Pokemon],
        attach_ok: bool,
        attach_target: Pokemon,
    ) -> int:
        """Prizes taken if a sure attack from strikers KOs foe.active this turn."""
        if not foe.active:
            return 0
        remain = self._max_hp(foe, foe.active) - foe.active.damage
        if remain <= 0:
            return 0
        if self._is_survival_brace(foe, foe.active) and foe.active.damage == 0:
            return 0
        for mon in strikers:
            can_attach = attach_ok and mon is attach_target
            if self._kecleon_mon_can_ko(me, foe, mon, remain, attach=can_attach):
                return self._kecleon_prizes_from_mon(foe, foe.active)
        return 0

    def _kecleon_snipe_prizes(
        self,
        me: Player,
        foe: Player,
        strikers: list[Pokemon],
        attach_ok: bool,
        attach_target: Pokemon,
    ) -> int:
        if not foe.active or not foe.bench:
            return 0
        for mon in strikers:
            can_attach = attach_ok and mon is attach_target
            for atk in self._attacks_for(me, mon):
                one = next((eff for eff in atk.effects if eff.get("kind") == "damage_one_pokemon"), None)
                if one is None or not self._kecleon_attack_is_sure(atk):
                    continue
                cost = self._attack_cost(me, mon, atk, foe)
                paid = can_pay_energy(self._energy_pool(me, mon), cost)
                if not paid and can_attach and self._kecleon_one_attach_pays(me, mon, cost):
                    paid = True
                if not paid:
                    continue
                amount = int(one.get("amount") or 0)
                active_hit = amount * weakness_multiplier(
                    self._defender_weaknesses(me, foe, foe.card(foe.active.card_i)),
                    me.card(mon.card_i).types,
                )
                active_hit = max(
                    0,
                    active_hit - resistance_reduce(foe.card(foe.active.card_i).resistances, me.card(mon.card_i).types),
                )
                active_hit = self._kecleon_add_damage_prevention(foe, atk, foe.active, active_hit)
                active_left = self._max_hp(foe, foe.active) - foe.active.damage
                if active_hit >= active_left > 0:
                    return self._kecleon_prizes_from_mon(foe, foe.active)
                # Wave Veil, Spherical Shield, and Flower Curtain send the Bench
                # hit back to the Active. That Active already survived the first hit.
                if self._has_bench_shield(foe, "prevent_bench_damage_and_attack_effects"):
                    continue
                if self._bench_attack_damage_prevented(foe):
                    continue
                candidates = list(foe.bench)
                if self._has_bench_shield(foe, "prevent_bench_attack_damage_no_rulebox"):
                    rulebox = [item for item in candidates if self._has_rule_box(foe.card(item.card_i))]
                    if not rulebox:
                        continue
                    candidates = rulebox
                target = min(candidates, key=lambda item: self._max_hp(foe, item) - item.damage)
                left = self._max_hp(foe, target) - target.damage
                bench_hit = self._kecleon_add_damage_prevention(foe, atk, target, amount)
                if bench_hit >= left > 0:
                    return self._kecleon_prizes_from_mon(foe, target)
        return 0

    def _kecleon_gust_plan(
        self, me: Player, foe: Player
    ) -> tuple[Pokemon, int, int, bool] | None:
        """Best bench Pokémon to pull with Boss's Orders for Kecleon.

        Returns (target, pull_prizes, active_ko_prizes, closes_game) or None when
        Boss's Orders does not improve this turn's KO prize haul.
        """
        who = "a" if me.name == "A" else "b"
        if not me.active or not foe.active or not foe.bench:
            return None
        if self.turn == 1 and who == self.first and self.rules.first_player_no_attack:
            return None
        remaining = self.rules.prize_count - me.prizes_taken
        if remaining <= 0:
            return None
        strikers = self._kecleon_strikers(me)
        if not strikers:
            return None
        attach_ok = not me.energy_attached
        attach_target = self._kecleon_energy_target(me)
        without = self._kecleon_ko_prizes(me, foe, strikers, attach_ok, attach_target)
        # Cruel Arrow hits the Active only when that hit Knocks Out. Otherwise
        # it takes the lowest-HP Bench Pokémon, and Boss's Orders is wasted on
        # a prize the attack already collects.
        without = max(
            without,
            self._kecleon_snipe_prizes(me, foe, strikers, attach_ok, attach_target),
        )
        if without >= remaining:
            return None

        best: tuple[tuple[int, int, int, int, int], Pokemon, int, int, bool] | None = None
        for mon in list(foe.bench):
            restore = self._view_as_active(foe, mon)
            try:
                prizes = self._kecleon_ko_prizes(me, foe, strikers, attach_ok, attach_target)
                hp_max = self._max_hp(foe, mon)
            finally:
                restore()
            if prizes <= without:
                continue
            closes = prizes >= remaining
            if not closes and without > 0:
                if prizes < 2 or me.prizes_taken >= foe.prizes_taken:
                    continue
            key = (1 if closes else 0, min(prizes, remaining), prizes, len(mon.energy), hp_max)
            if best is None or key > best[0]:
                best = (key, mon, prizes, without, closes)
        if best is None:
            return None
        return (best[1], best[2], best[3], best[4])

    def _kecleon_replay_item_ready(self, me: Player) -> bool:
        """A bounce Item can open a Bench slot before Boss's Orders."""
        if me.item_lock:
            return False
        for card_i in me.hand:
            name = me.card(card_i).name.lower()
            if name == "scoop up net" and self._kecleon_net_target(me) is not None:
                return True
            if name == "scoop up cyclone" and self._kecleon_cyclone_target(me) is not None:
                return True
        return False

    def _kecleon_wait_for_item_before_boss(self, me: Player, foe: Player) -> bool:
        """Let search/replay Items resolve before a non-closing Boss's Orders."""
        if me.item_lock:
            return False
        if foe.active and self._kecleon_prizes_from_mon(foe, foe.active) == 0:
            return False
        has_other_supp = False
        has_search_item = False
        for i in me.hand:
            card = me.card(i)
            name = card.name.lower()
            if card.is_supporter and "boss" not in name:
                if name == "teammates" and not me.ko_since_opp_turn:
                    continue
                if name == "penny" and self._kecleon_penny_target(me) is None:
                    continue
                has_other_supp = True
            elif card.is_trainer and not card.is_supporter:
                if name in {
                    "dual ball",
                    "poké radar",
                    "poke radar",
                    "luxury ball",
                    "energy loto",
                    "scoop up net",
                    "scoop up cyclone",
                    "night stretcher",
                }:
                    if name == "luxury ball" and any(
                        me.card(d).name.lower() == "luxury ball" for d in me.discard
                    ):
                        continue
                    if name == "scoop up net" and self._kecleon_net_target(me) is None:
                        continue
                    if name == "scoop up cyclone" and self._kecleon_cyclone_target(me) is None:
                        continue
                    if name == "night stretcher" and not self._kecleon_stretcher_ready(me):
                        continue
                    has_search_item = True
        return has_search_item and not has_other_supp

    def _kecleon_can_retreat(self, me: Player) -> bool:
        if not me.active or not me.bench:
            return False
        if me.active.retreat_locked or self._proxy_cant_retreat(me.card(me.active.card_i)):
            return False
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        return len(me.active.energy) >= self._retreat_cost(me, me.active)

    def _mark_doll_hold(self, who: str) -> None:
        mark = (self.turn, who)
        if self._doll_hold_mark == mark:
            return
        self._doll_hold_mark = mark
        self._bump("doll_hold")
        self._bump(f"doll_hold_{who}")

    def _scoundrel_ring(self, me: Player, count: int, except_name: str) -> None:
        ban = (except_name or "").lower()

        def pred(card: Card) -> bool:
            return host_is_gx_or_hyphen_ex(card) and card.name.lower() != ban

        before = len(me.hand)
        prefer = [
            "M Gardevoir-EX",
            "M Steelix-EX",
            "Volcanion-EX",
            "M Sceptile-EX",
            "M Manectric-EX",
            "M Tyranitar-EX",
            "M Latios-EX",
        ]
        deck_names = {me.card(i).name.lower() for i in me.deck}
        have = {me.card(i).name.lower() for i in me.hand}
        have |= {me.card(mon.card_i).name.lower() for mon in me.in_play()}
        if "jirachi-ex" in deck_names and "jirachi-ex" not in have:
            duals = {
                "m gardevoir-ex",
                "m steelix-ex",
                "volcanion-ex",
                "m sceptile-ex",
                "m manectric-ex",
                "m tyranitar-ex",
                "m latios-ex",
            }
            missing = [name for name in prefer if name.lower() in duals and name.lower() not in have]
            # Two searches. A single ranked pass lets a 220 HP Mega outscore Jirachi-EX.
            take = min(2, len(missing), max(0, count))
            if take:
                self._search(me, pred, prefer=missing, n=take, source="scoundrel ring")
            if len(me.hand) - before < count:
                self._search(me, pred, prefer=["Jirachi-EX"], n=1, source="scoundrel ring")
            if len(me.hand) - before < count:
                self._search(
                    me,
                    pred,
                    prefer=prefer,
                    n=count - (len(me.hand) - before),
                    source="scoundrel ring",
                )
        else:
            self._search(
                me,
                pred,
                prefer=prefer,
                n=max(0, count),
                source="scoundrel ring",
            )
        if len(me.hand) > before:
            self._bump("scoundrel_ring", len(me.hand) - before)
            self._bump(f"scoundrel_ring_{me.name.lower()}", len(me.hand) - before)

    def _kecleon_hand_prefer(self, me: Player) -> list[str]:
        have = {me.card(i).name.lower() for i in me.hand}
        have |= {me.card(m.card_i).name.lower() for m in me.in_play()}
        order = [
            "Hoopa-EX",
            "M Gardevoir-EX",
            "M Steelix-EX",
            "Volcanion-EX",
            "M Sceptile-EX",
            "M Manectric-EX",
            "M Tyranitar-EX",
            "M Latios-EX",
            "Kecleon",
            "Druddigon",
            "Fezandipiti ex",
        ]
        missing = [name for name in order if name.lower() not in have]
        return missing or order

    def _kecleon_teammates_prefer(self, me: Player) -> list[str]:
        have = {me.card(i).name.lower() for i in me.hand}
        play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
        prefer: list[str] = []
        if "double colorless energy" not in have:
            prefer.append("Double Colorless Energy")
        if "counter energy" not in have:
            prefer.append("Counter Energy")
        if "prism energy" not in have:
            prefer.append("Prism Energy")
        if "latias ex" not in have and "latias ex" not in play:
            prefer.append("Latias ex")
        if "jirachi-ex" not in have and "jirachi-ex" not in play:
            prefer.append("Jirachi-EX")
        # Teammates searches two cards. `_search` still ranks a duplicate
        # Hoopa-EX or Mega above a late prefer name, so the Net has to sit
        # ahead of that hand list when the printed Item has a target.
        if "night stretcher" not in have and self._kecleon_stretcher_urgent(me):
            prefer.append("Night Stretcher")
        if "scoop up net" not in have and self._kecleon_net_target(me) is not None:
            prefer.append("Scoop Up Net")
        if "night stretcher" not in have and self._kecleon_stretcher_ready(me):
            prefer.append("Night Stretcher")
        prefer.extend(self._kecleon_hand_prefer(me))
        if "scoop up net" not in have and "Scoop Up Net" not in prefer:
            prefer.append("Scoop Up Net")
        prefer.extend(["Boss's Orders", "Arven", "Energy Loto", "Poké Radar", "Rescue Scarf"])
        return prefer

    def _kecleon_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        unpaid: list[Pokemon] = []
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() != "kecleon":
                continue
            whip = next((atk for atk in me.card(mon.card_i).attacks if "colorful whip" in atk.name.lower()), None)
            if whip is None:
                continue
            if not can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, whip)):
                unpaid.append(mon)
        if me.active in unpaid:
            return me.active
        if unpaid:
            return unpaid[0]
        # Whip is paid. The next energy goes to another Basic fighter that
        # still cannot attack, so one Prism Energy can be attached there.
        fighters = {"druddigon", "fezandipiti ex"}
        waiting: list[Pokemon] = []
        for mon in me.in_play():
            card = me.card(mon.card_i)
            if card.name.lower() not in fighters or not card.is_basic or not card.attacks:
                continue
            pool = self._energy_pool(me, mon)
            if any(can_pay_energy(pool, self._attack_cost(me, mon, atk)) for atk in card.attacks):
                continue
            waiting.append(mon)
        if me.active in waiting:
            return me.active
        if waiting:
            return waiting[0]
        return me.active

    def _kecleon_trainer_score(self, me: Player, foe: Player, card: Card) -> float:
        name = card.name.lower()
        ko = me.ko_since_opp_turn
        deck_names = {me.card(i).name.lower() for i in me.deck}
        hand_names = {me.card(i).name.lower() for i in me.hand}
        discard_names = {me.card(i).name.lower() for i in me.discard}
        play_names = {me.card(m.card_i).name.lower() for m in me.in_play()}
        if any(e.get("kind") == "coin_search_basic_to_hand" for e in parse_trainer_effects(card.text or "")):
            # The sentence puts Basics into the hand. Kecleon is the attacker.
            # Hoopa-EX and Jirachi-EX search only when played from the hand.
            if "kecleon" in deck_names and "kecleon" not in play_names and "kecleon" not in hand_names:
                return 24.0
            if "hoopa-ex" in deck_names and "hoopa-ex" not in hand_names and "hoopa-ex" not in play_names:
                return 18.0
            if "latias ex" in deck_names and "latias ex" not in play_names:
                return 16.0
            if "jirachi-ex" in deck_names and "jirachi-ex" not in hand_names and "jirachi-ex" not in play_names:
                return 14.0
            if any(me.card(i).is_basic for i in me.deck):
                return 4.0
            return -12.0
        if name == "teammates":
            return 40.0 if ko else -50.0
        if name == "arven":
            # Finding Scoop Up Net also finds a Tool, and the Item does not spend
            # the Supporter the way Penny does. Above Penny, below Teammates.
            if (
                "scoop up net" in deck_names
                and "scoop up net" not in hand_names
                and self._kecleon_net_target(me) is not None
            ):
                return 28.0
            # Night Stretcher is an Item. Arven finds it with a Tool when the
            # discard pile can return the attacker, Latias, Hoopa, or another piece.
            if (
                "night stretcher" in deck_names
                and "night stretcher" not in hand_names
                and self._kecleon_stretcher_ready(me)
            ):
                return 30.0 if self._kecleon_stretcher_urgent(me) else 26.0
            return 22.0
        if "boss" in name:
            plan = self._kecleon_gust_plan(me, foe)
            if plan is None:
                return -30.0
            # Net and Cyclone are Items. Playing them first lets the next Basic
            # play settle the hand before the gust, including a closing pull.
            if self._kecleon_replay_item_ready(me):
                # `_pick_trainer` already adds 8 when the foe has a Bench, so 16
                # stays below Scoop Up Net at 30 and still ahead of a dead card.
                return 16.0 if plan[3] else -10.0
            if plan[3]:
                return 48.0
            if self._kecleon_wait_for_item_before_boss(me, foe):
                return -10.0
            return 18.0
        if name == "battle compressor":
            if "teammates" in deck_names and "teammates" not in hand_names and "teammates" not in discard_names:
                return 18.0
            return -30.0
        if name == "vs seeker":
            if "boss's orders" in discard_names and not me.supporter_used:
                plan = self._kecleon_gust_plan(me, foe)
                if plan is not None and plan[3]:
                    return 52.0
                active_prizes = self._kecleon_prizes_from_mon(foe, foe.active) if foe.active else 1
                if plan is not None and active_prizes == 0 and not (ko and "teammates" in discard_names):
                    return 26.0
            if "teammates" in discard_names and ko:
                return 28.0
            if "arven" in discard_names and not me.supporter_used:
                return 8.0
            return -12.0
        if name == "energy loto":
            return 14.0
        if name in {"poké radar", "poke radar"}:
            return 16.0
        if name == "nest ball":
            slots = self._bench_limit(me) - len(me.bench)
            kec_out = sum(1 for n in play_names if n == "kecleon")
            if slots > 0 and "kecleon" in deck_names and kec_out < 1:
                return 12.0
            if slots > 0 and "latias ex" in deck_names and "latias ex" not in play_names:
                return 14.0
            if slots > 0 and "kecleon" in deck_names and kec_out < 2:
                return 12.0
            if slots > 0 and "druddigon" in deck_names and "druddigon" not in play_names:
                return 8.0
            if slots > 0 and "fezandipiti ex" in deck_names and "fezandipiti ex" not in play_names:
                return 8.0
            return -8.0
        if name == "ultra ball":
            fuel = {
                "hoopa-ex",
                "volcanion-ex",
                "m gardevoir-ex",
                "m steelix-ex",
                "m sceptile-ex",
                "m manectric-ex",
                "m tyranitar-ex",
                "m latios-ex",
            }
            if "hoopa-ex" not in hand_names and "hoopa-ex" not in play_names and "hoopa-ex" in deck_names and len(me.hand) >= 4:
                return 6.0
            if fuel - hand_names - play_names and len(me.hand) >= 4:
                return -4.0
            return -20.0
        if name == "rescue scarf":
            bare = any(
                mon.tool is None and me.card(mon.card_i).name.lower() == "kecleon" for mon in me.in_play()
            )
            return 20.0 if bare else -15.0
        if name == "counter gain":
            fez = any(
                mon.tool is None and me.card(mon.card_i).name.lower() == "fezandipiti ex" for mon in me.in_play()
            )
            return 12.0 if fez else -20.0
        if name == "penny":
            # Below Teammates after a Knock Out. Above Arven when Hoopa can search again
            # or a damaged Basic would return to hand.
            return 32.0 if self._kecleon_penny_target(me) is not None else -20.0
        if name == "scoop up cyclone":
            # Item, so it does not spend the Supporter. Above Arven when the
            # printed line has a Pokémon to return.
            return 30.0 if self._kecleon_cyclone_target(me) is not None else -20.0
        if any(eff.get("kind") == "scoop_non_v_gx_to_hand" for eff in parse_trainer_effects(card.text or "")):
            # Item. Same replay as Cyclone, and the attached cards go to the discard.
            return 30.0 if self._kecleon_net_target(me) is not None else -20.0
        if name == "night stretcher" or any(
            eff.get("kind") == "night_stretcher" for eff in parse_trainer_effects(card.text or "")
        ):
            # Item. Recover the attacker, Latias for a free retreat, or Hoopa for the
            # combo ahead of Scoop Up Net. A later Pokémon stays below Net.
            if self._kecleon_stretcher_urgent(me):
                return 24.0
            if any(me.card(i).is_pokemon for i in me.discard):
                return 18.0
            if any(is_basic_energy(me.card(i)) for i in me.discard):
                return 8.0
            return -20.0
        if name == "energy retrieval":
            basics = sum(1 for i in me.discard if is_basic_energy(me.card(i)))
            return 10.0 if basics else -15.0
        if name == "special charge":
            specials = sum(
                1 for i in me.discard if me.card(i).is_energy and not is_basic_energy(me.card(i))
            )
            return 10.0 if specials else -15.0
        if name == "switch":
            if (
                me.active
                and me.card(me.active.card_i).name.lower() != "kecleon"
                and any(me.card(m.card_i).name.lower() == "kecleon" for m in me.bench)
            ):
                return 16.0
            return -12.0
        return 0.0

    def _kecleon_penny_target(self, me: Player) -> Pokemon | None:
        """Basic Penny returns. Replay Hoopa-EX while the deck still has Pokémon-EX.

        Otherwise return a damaged Basic, preferring one whose type is not already in hand.
        """
        if len(me.in_play()) < 2:
            return None
        basics = [mon for mon in me.in_play() if me.card(mon.card_i).is_basic]
        if not basics:
            return None
        hoopas = [mon for mon in basics if me.card(mon.card_i).name.lower() == "hoopa-ex"]
        deck_ex = any(
            host_is_gx_or_hyphen_ex(me.card(i)) and me.card(i).name.lower() != "hoopa-ex" for i in me.deck
        )
        if hoopas and deck_ex:
            return max(hoopas, key=lambda mon: mon.damage)
        damaged = [mon for mon in basics if mon.damage > 0]
        if not damaged:
            return None
        hand_types: set[str] = set()
        for idx in me.hand:
            card = me.card(idx)
            if card.is_pokemon:
                hand_types.update(card.types or [])

        def adds(mon: Pokemon) -> int:
            return len(set(me.card(mon.card_i).types or []) - hand_types)

        return max(damaged, key=lambda mon: (adds(mon), mon.damage))

    def _kecleon_cyclone_target(self, me: Player) -> Pokemon | None:
        """Scoop Up Cyclone returns one Pokémon and every card attached to it.

        Replay Hoopa-EX while the deck still has another Pokémon-EX. Replay
        Jirachi-EX while the deck still has a Supporter, so Stellar Guidance
        can search again. Otherwise return a damaged Pokémon that is not Basic.
        A damaged Basic stays for Penny while Penny is in hand.
        """
        if len(me.in_play()) < 2:
            return None
        hoopas = [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == "hoopa-ex"]
        deck_ex = any(
            host_is_gx_or_hyphen_ex(me.card(i)) and me.card(i).name.lower() != "hoopa-ex" for i in me.deck
        )
        if hoopas and deck_ex:
            return max(hoopas, key=lambda mon: mon.damage)
        jirachi = [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == "jirachi-ex"]
        deck_supporter = any(me.card(i).is_supporter for i in me.deck)
        if jirachi and deck_supporter:
            return max(jirachi, key=lambda mon: mon.damage)
        damaged = [mon for mon in me.in_play() if mon.damage > 0 and not me.card(mon.card_i).is_basic]
        if not damaged:
            if self._first_named(me, "Penny") is not None:
                return None
            return self._kecleon_penny_target(me)
        hand_types: set[str] = set()
        for idx in me.hand:
            card = me.card(idx)
            if card.is_pokemon:
                hand_types.update(card.types or [])

        def adds(mon: Pokemon) -> int:
            return len(set(me.card(mon.card_i).types or []) - hand_types)

        return max(damaged, key=lambda mon: (adds(mon), mon.damage))

    def _is_scoop_net(self, card: Card) -> bool:
        return any(
            eff.get("kind") == "scoop_non_v_gx_to_hand" for eff in parse_trainer_effects(card.text or "")
        )

    def _kecleon_stretcher_ready(self, me: Player) -> bool:
        """Night Stretcher can take a Pokémon or a Basic Energy card from the discard pile."""
        return self._kecleon_stretcher_choice(me) is not None

    def _kecleon_named_in_hand_or_play(self, me: Player, name: str) -> bool:
        key = name.lower()
        if any(me.card(i).name.lower() == key for i in me.hand):
            return True
        return any(me.card(mon.card_i).name.lower() == key for mon in me.in_play())

    def _kecleon_discard_named(self, me: Player, name: str) -> int | None:
        key = name.lower()
        for card_i in me.discard:
            if me.card(card_i).name.lower() == key:
                return card_i
        return None

    def _kecleon_needs_free_retreat(self, me: Player) -> bool:
        """Active is not Kecleon, a Kecleon is waiting, and retreat still costs Energy.

        Skyliner says Basic Pokémon in play have no Retreat Cost. Recovering Latias ex
        and benching it saves the Energy that retreat would spend.
        """
        if not me.active or not me.bench:
            return False
        if me.card(me.active.card_i).name.lower() == "kecleon":
            return False
        if not any(me.card(mon.card_i).name.lower() == "kecleon" for mon in me.bench):
            return False
        if self._basics_retreat_free(me, me.active):
            return False
        return self._retreat_cost(me, me.active) > 0

    def _kecleon_can_play_recovered(self, me: Player) -> bool:
        """A recovered Basic can enter play this turn: as the Active, or onto an open Bench."""
        if me.active is None:
            return True
        return len(me.bench) < self._bench_limit(me)

    def _kecleon_stretcher_urgent(self, me: Player) -> bool:
        """True when Night Stretcher recovers the attacker, Latias, or Hoopa the board is missing."""
        if not self._kecleon_can_play_recovered(me):
            return False
        choice = self._kecleon_stretcher_choice(me)
        if choice is None:
            return False
        name = me.card(choice).name.lower()
        if name == "kecleon" and not self._kecleon_named_in_hand_or_play(me, "Kecleon"):
            return True
        if name == "latias ex" and self._kecleon_needs_free_retreat(me):
            return True
        if name == "hoopa-ex" and not any(me.card(i).name.lower() == "hoopa-ex" for i in me.hand):
            hoopa_out = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "hoopa-ex")
            if hoopa_out < 2:
                return True
        return False

    def _kecleon_stretcher_choice(self, me: Player) -> int | None:
        """Pick the discard card Night Stretcher puts into the hand.

        Printed line: one Pokémon or one Basic Energy. Important Pokémon come first.
        No Kecleon in play or in hand takes Kecleon. A stuck Active with Kecleon on
        the Bench takes Latias ex, so retreat does not spend Energy. Hoopa-EX in the
        discard and not in hand comes back so Scoundrel Ring can search again.
        """
        legal = [
            card_i
            for card_i in me.discard
            if me.card(card_i).is_pokemon
            or (me.card(card_i).is_energy and is_basic_energy(me.card(card_i)))
        ]
        if not legal:
            return None
        if not self._kecleon_named_in_hand_or_play(me, "Kecleon"):
            found = self._kecleon_discard_named(me, "Kecleon")
            if found is not None:
                return found
        if self._kecleon_needs_free_retreat(me) and not self._kecleon_named_in_hand_or_play(me, "Latias ex"):
            found = self._kecleon_discard_named(me, "Latias ex")
            if found is not None:
                return found
        # Two Hoopa-EX. Scoundrel Ring searches again when the second copy is
        # played from the hand, even if the first copy is still in play.
        hoopa_ready = sum(1 for i in me.hand if me.card(i).name.lower() == "hoopa-ex")
        hoopa_ready += sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "hoopa-ex")
        if hoopa_ready < 2 and not any(me.card(i).name.lower() == "hoopa-ex" for i in me.hand):
            found = self._kecleon_discard_named(me, "Hoopa-EX")
            if found is not None:
                return found
        if not self._kecleon_named_in_hand_or_play(me, "Latias ex"):
            found = self._kecleon_discard_named(me, "Latias ex")
            if found is not None:
                return found
        prefer = [
            "jirachi-ex",
            "fezandipiti ex",
            "kecleon",
            "hoopa-ex",
            "volcanion-ex",
            "m gardevoir-ex",
            "m steelix-ex",
            "m sceptile-ex",
            "m manectric-ex",
            "m tyranitar-ex",
            "m latios-ex",
            "psychic energy",
            "fire energy",
        ]
        scored: list[tuple[int, int]] = []
        for card_i in legal:
            name = me.card(card_i).name.lower()
            rank = prefer.index(name) if name in prefer else 20
            scored.append((rank, card_i))
        scored.sort()
        return scored[0][1]

    def _kecleon_net_target(self, me: Player) -> Pokemon | None:
        """Scoop Up Net returns one non-V, non-GX Pokémon and discards its attachments.

        Replay Hoopa-EX while another Pokémon-EX is in the deck, then Jirachi-EX
        while a Supporter is in the deck. That is the same order as Scoop Up Cyclone.
        """
        target = self._kecleon_cyclone_target(me)
        # Cyclone leaves a damaged Basic for Penny. Once the Supporter is spent,
        # Penny cannot be played, so Net takes that Basic.
        if target is None and me.supporter_used:
            target = self._kecleon_penny_target(me)
        if target is not None and self._kecleon_net_strands_attack(me, target):
            target = self._kecleon_net_bench_fallback(me, target)
        if target is None or not self._scoop_legal(me.card(target.card_i)):
            return None
        if self._kecleon_net_strands_attack(me, target):
            return None
        return target

    def _kecleon_mon_paid_attack(self, me: Player, mon: Pokemon) -> bool:
        foe = self.players["b" if me.name == "A" else "a"]
        for atk in self._attacks_for(me, mon):
            if can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk, foe)):
                return True
        return False

    def _kecleon_net_strands_attack(self, me: Player, target: Pokemon) -> bool:
        """Scoop Up Net discards attachments. Keep Energy on the attacker this turn."""
        if me.card(target.card_i).name.lower() not in {"kecleon", "druddigon", "fezandipiti ex"}:
            return False
        if target is not me.active:
            # A damaged Bench Basic with no Energy can still return after Penny is spent.
            return bool(target.energy) or self._kecleon_mon_paid_attack(me, target)
        # Asleep and Paralyzed cannot attack or retreat. Returning that Active
        # can still promote a Benched attacker that is already paid.
        if me.active.status & (ST_ASLEEP | ST_PARALYZED):
            if not me.bench:
                return True
            promoted = me.bench[self._kecleon_net_promote_idx(me)]
            return not self._kecleon_mon_paid_attack(me, promoted)
        if self._kecleon_mon_paid_attack(me, target):
            return True
        foe = self.players["b" if me.name == "A" else "a"]
        # Trainers resolve before the Energy attach. An unpaid Active that one
        # attach would pay still has to stay if the Bench cannot attack after Net.
        can_pay_later = (not me.energy_attached) and any(
            self._kecleon_one_attach_pays(me, target, self._attack_cost(me, target, atk, foe))
            for atk in self._attacks_for(me, target)
        )
        if not target.energy and not can_pay_later:
            return False
        # Retreat does not always bring up the paid Kecleon. A healthy Kecleon
        # stays Active, and a non-Kecleon retreats into the first Benched Kecleon.
        if self._kecleon_can_retreat(me) and me.bench:
            incoming = None
            if me.card(me.active.card_i).name.lower() != "kecleon":
                incoming = next(
                    (
                        mon
                        for mon in me.bench
                        if me.card(mon.card_i).name.lower() == "kecleon"
                    ),
                    None,
                )
            elif self._max_hp(me, me.active) - me.active.damage <= 30:
                incoming = me.bench[0]
            if incoming is not None and self._kecleon_mon_paid_attack(me, incoming):
                return True
        if not me.bench:
            return True
        promoted = me.bench[self._kecleon_net_promote_idx(me)]
        return not self._kecleon_mon_paid_attack(me, promoted)

    def _kecleon_net_promote_idx(self, me: Player) -> int:
        """After Net returns the Active, bring up a Pokémon that can already attack."""
        paid_kecleon = [
            i
            for i, mon in enumerate(me.bench)
            if me.card(mon.card_i).name.lower() == "kecleon" and self._kecleon_mon_paid_attack(me, mon)
        ]
        if paid_kecleon:
            return paid_kecleon[0]
        paid = [i for i, mon in enumerate(me.bench) if self._kecleon_mon_paid_attack(me, mon)]
        if paid:
            return paid[0]
        for i, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() == "kecleon":
                return i
        return 0

    def _kecleon_net_bench_fallback(self, me: Player, blocked: Pokemon) -> Pokemon | None:
        damaged = [
            mon
            for mon in me.bench
            if mon is not blocked
            and mon.damage > 0
            and self._scoop_legal(me.card(mon.card_i))
            and not self._kecleon_net_strands_attack(me, mon)
        ]
        if not damaged:
            return None
        return max(damaged, key=lambda mon: mon.damage)

    def _jirachi_supporter_prefer(self, me: Player, foe: Player) -> list[str]:
        """Stellar Guidance picks the Supporter the board can play."""
        deck = {me.card(i).name.lower() for i in me.deck}
        discard = {me.card(i).name.lower() for i in me.discard}
        order: list[str] = []

        def add(name: str) -> None:
            if name.lower() in deck and name not in order:
                order.append(name)

        hand_names = {me.card(i).name.lower() for i in me.hand}
        if not me.supporter_used and "boss's orders" in deck and "boss's orders" not in hand_names:
            plan = self._kecleon_gust_plan(me, foe)
            if plan is not None and plan[3]:
                add("Boss's Orders")
            else:
                active_prizes = self._kecleon_prizes_from_mon(foe, foe.active) if foe.active else 1
                if plan is not None and active_prizes == 0 and not me.ko_since_opp_turn:
                    add("Boss's Orders")
        if me.ko_since_opp_turn and "teammates" in discard and "teammates" not in deck:
            add("VS Seeker")
        if me.ko_since_opp_turn:
            add("Teammates")
        # Arven finds Scoop Up Net and a Tool. Penny finds neither, and it spends
        # the same Supporter. Prefer Arven while the Net is still in the deck.
        if (
            "night stretcher" in deck
            and "night stretcher" not in hand_names
            and self._kecleon_stretcher_urgent(me)
        ):
            add("Arven")
        if (
            "scoop up net" in deck
            and "scoop up net" not in hand_names
            and self._kecleon_net_target(me) is not None
        ):
            add("Arven")
        # Arven finds Night Stretcher and a Tool while the discard pile can pay
        # the printed line. Penny spends the same Supporter and finds neither.
        if (
            "night stretcher" in deck
            and "night stretcher" not in hand_names
            and self._kecleon_stretcher_ready(me)
        ):
            add("Arven")
        if self._kecleon_penny_target(me) is not None and not me.supporter_used:
            add("Penny")
        add("Arven")
        if foe.bench:
            add("Boss's Orders")
        add("VS Seeker")
        add("Penny")
        add("Teammates")
        return order or ["Arven", "Teammates", "Penny", "Boss's Orders", "VS Seeker"]

    def _look_top_pokemon(self, me: Player, look: int) -> None:
        n = min(int(look or 0), len(me.deck))
        if n <= 0:
            return
        seen = me.deck[:n]
        me.deck = me.deck[n:]
        rest: list[int] = []
        for idx in seen:
            if me.card(idx).is_pokemon:
                me.hand.append(idx)
                self._bump("poke_radar")
            else:
                rest.append(idx)
        me.deck.extend(rest)
        self.rng.shuffle(me.deck)

    def _search_if_ko_last_turn(self, me: Player, card_i: int | None, count: int) -> None:
        if not me.ko_since_opp_turn:
            if card_i is not None and card_i in me.discard:
                me.discard.remove(card_i)
                me.hand.append(card_i)
            me.supporter_used = False
            self._bump("teammates_illegal")
            return
        prefer = self._kecleon_teammates_prefer(me)
        left = max(0, count)
        who = "a" if me.name == "A" else "b"
        # Prefer adds at most 20. A Mega's printed damage and HP still outrank
        # Scoop Up Net, so the Net is taken first when the Item has a target.
        if (
            left
            and self.strats[who].name == "kecleon"
            and "Night Stretcher" in prefer
            and self._kecleon_stretcher_urgent(me)
        ):
            found = self._search(
                me,
                lambda card: card.name.lower() == "night stretcher",
                prefer=["Night Stretcher"],
                n=1,
                source="teammates",
            )
            if found is not None:
                left -= 1
        if (
            left
            and self.strats[who].name == "kecleon"
            and "Scoop Up Net" in prefer
            and self._kecleon_net_target(me) is not None
        ):
            found = self._search(
                me,
                lambda card: card.name.lower() == "scoop up net",
                prefer=["Scoop Up Net"],
                n=1,
                source="teammates",
            )
            if found is not None:
                left -= 1
        # Same Mega rank problem as Scoop Up Net. Night Stretcher is taken first
        # when the discard pile still holds a Pokémon or a Basic Energy card.
        if (
            left
            and self.strats[who].name == "kecleon"
            and "Night Stretcher" in prefer
            and self._kecleon_stretcher_ready(me)
        ):
            found = self._search(
                me,
                lambda card: card.name.lower() == "night stretcher",
                prefer=["Night Stretcher"],
                n=1,
                source="teammates",
            )
            if found is not None:
                left -= 1
        if left:
            self._search(
                me,
                lambda _card: True,
                prefer=prefer,
                n=left,
                source="teammates",
            )
        self._bump("teammates")

    def _apply_stadium_bench(self, me: Player, mon: Pokemon) -> None:
        card = me.card(mon.card_i)
        if not card.is_basic:
            return
        for eff in self.stadium_effects:
            if eff.get("kind") != "stadium_bench_damage":
                continue
            excl = (eff.get("exclude_type") or "")
            types = [t.lower() for t in (card.types or [])]
            if excl and excl.lower() in types:
                continue
            dmg = 10 * int(eff.get("counters") or 0)
            if dmg <= 0:
                continue
            mon.damage += dmg
            self._bump("risky_ruins", dmg)
            self._log(f"Risky Ruins puts {dmg} on {card.name}")

    def _try_last_ditch_catch(self, me: Player, mon: Pokemon) -> None:
        if self._abilities_suppressed(me, mon):
            return
        for abi in me.card(mon.card_i).abilities:
            for eff in self._ability_effects(abi):
                if eff.get("kind") != "search_supporter_on_bench":
                    continue
                lock = (eff.get("name_lock") or "").lower()
                if lock == "last-ditch" and self.last_ditch_used:
                    continue
                if lock and lock not in (abi.name or "").lower() and lock not in (abi.text or "").lower():
                    continue
                if me.card(mon.card_i).name.lower() == "jirachi-ex":
                    foe = self.players["b" if me.name == "A" else "a"]
                    prefer = self._jirachi_supporter_prefer(me, foe)
                else:
                    prefer = [
                        "Iono",
                        "Arven",
                        "Boss's Orders",
                        "Professor Turo's Scenario",
                        "Rosa's Encouragement",
                        "Lillie's Determination",
                        "Crispin",
                    ]
                found = self._search(me, lambda c: c.is_supporter, prefer=prefer, source="bench supporter search")
                if lock == "last-ditch":
                    self.last_ditch_used = True
                    self._bump("last_ditch_catch")
                else:
                    self._bump("luminous_sign")
                    if me.card(mon.card_i).name.lower() == "jirachi-ex":
                        self._bump("stellar_guidance")
                        self._bump(f"stellar_guidance_{me.name.lower()}")
                mon.ability_used = True
                if found:
                    self._log(f"{me.card(mon.card_i).name} finds {me.card(found).name}")
                return

    def _pokemon_stack(self, mon: Pokemon) -> list[int]:
        return [mon.card_i, *list(mon.underneath)]

    def _detach_cards(self, mon: Pokemon) -> list[int]:
        pile = list(mon.energy)
        if mon.tool is not None:
            pile.append(mon.tool)
        mon.energy.clear()
        mon.tool = None
        return pile

    def _unseat_mon(self, me: Player, mon: Pokemon) -> None:
        clearing_active = me.active is mon
        if me.active is mon:
            me.active = None
        elif mon in me.bench:
            me.bench.remove(mon)
        if clearing_active and self.trace_on:
            self._promote_paint_from = len(self.frames)
        self._enforce_tera_bench(me)

    def _promote_if_empty(self, me: Player) -> None:
        if me.active is None and me.bench:
            me.active = me.bench.pop(0)
            self._paint_promoted_active(me)
        elif me.active is None:
            self._promote_paint_from = None

    def _shuffle_mon_into_deck(self, me: Player, mon: Pokemon) -> None:
        pile = self._pokemon_stack(mon) + self._detach_cards(mon)
        mon.underneath.clear()
        me.deck.extend(pile)
        self._unseat_mon(me, mon)
        self.rng.shuffle(me.deck)
        self._promote_if_empty(me)

    def _switch_with_benched(self, me: Player) -> None:
        if not me.active or not me.bench:
            return
        who = "a" if me.name == "A" else "b"
        idx = self._switch_target_idx(me, who)
        if idx is None:
            idx = 0
        outgoing = me.active
        me.active = me.bench[idx]
        self._bench_outgoing(me, outgoing, idx)

    def _return_active_to_hand(self, me: Player) -> None:
        if not me.active:
            return
        self._return_mon_to_hand(me, me.active, event="tuck_tail", require_other=False)

    def _return_mon_to_hand(
        self,
        me: Player,
        mon: Pokemon,
        event: str = "return_self_to_hand",
        require_other: bool = True,
    ) -> bool:
        if require_other and len(me.in_play()) < 2:
            return False
        pile = self._pokemon_stack(mon) + self._detach_cards(mon)
        mon.underneath.clear()
        me.hand.extend(pile)
        self._unseat_mon(me, mon)
        self._promote_if_empty(me)
        self._bump(event)
        if event != "return_self_to_hand":
            self._bump("return_self_to_hand")
        return True

    def _wondrous_patch_can_take_discard(self, me: Player) -> bool:
        """Patch is in hand and a Benched Psychic Pokémon can receive it."""
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name != "party" or me.item_lock:
            return False
        if not self._has_named(me, "Wondrous Patch"):
            return False
        return any(self._wondrous_patch_rank(me, mon) is not None for mon in me.bench)

    def _clefairy_retreat_energy_reserve(self, me: Player) -> int | None:
        """The one hand Energy a 1-Energy Active Clefairy still needs to retreat."""
        if not me.active or me.energy_attached or me.retreated:
            return None
        if not self._is_clefairy(me.card(me.active.card_i)):
            return None
        cost = self._retreat_cost(me, me.active)
        if len(me.active.energy) >= cost or len(me.active.energy) + 1 < cost:
            return None
        return self._hand_energy_for_retreat(me)

    def _ultra_ball_patch_fuel(self, me: Player, retreat_reserve: int | None) -> set[int]:
        """Spare Basic Psychic Energy cards Ultra Ball should discard for Patch.

        One Patch attaches one energy. The retreat Energy stays in hand.
        """
        fuels = len(self._basic_psychic_discard_idxs(me))
        patches = sum(1 for i in me.hand if me.card(i).name.lower() == "wondrous patch")
        need = max(0, patches - fuels)
        chosen: set[int] = set()
        if need <= 0:
            return chosen
        for i in me.hand:
            if i == retreat_reserve or not self._is_basic_psychic_energy_card(me.card(i)):
                continue
            chosen.add(i)
            if len(chosen) == need:
                break
        return chosen

    def _ultra_ball_discards_are_safe(self, me: Player) -> bool:
        """True when two discards can avoid the retreat Energy and Wondrous Patch."""
        if not self._wondrous_patch_can_take_discard(me):
            return True
        reserve = self._clefairy_retreat_energy_reserve(me)
        safe = 0
        for i in me.hand:
            card = me.card(i)
            if card.name.lower() == "ultra ball":
                continue
            if card.name.lower() == "wondrous patch":
                continue
            if i == reserve:
                continue
            safe += 1
        return safe >= 2

    def _discard_for_ultra_ball(self, me: Player, n: int = 2) -> int:
        strat = self.strats["a" if me.name == "A" else "b"]
        protect = {n.lower() for n in strat.protect}
        spare_energy = sum(1 for i in me.hand if is_basic_energy(me.card(i))) > 1
        bench_room = len(me.bench) < self._bench_limit(me)
        protect_patch = self._wondrous_patch_can_take_discard(me)
        retreat_reserve = self._clefairy_retreat_energy_reserve(me) if protect_patch else None
        patch_fuel = self._ultra_ball_patch_fuel(me, retreat_reserve) if protect_patch else set()
        scored: list[tuple[float, int]] = []
        for i in list(me.hand):
            card = me.card(i)
            score = 0.0
            if strat.name == "g":
                # Energy Retrieval returns 2 Basic Energy. Boss and a bench Ball do not.
                key = card.name.lower()
                if key == "boss's orders":
                    score -= 6
                elif key in {"buddy-buddy poffin", "buddy buddy poffin", "nest ball"} and bench_room:
                    score -= 4
                elif spare_energy and is_basic_energy(card):
                    score += 3
            if card.name.lower() in protect:
                score -= 10
            if strat.name == "roast" and card.name.lower() in {
                "celebi ◇",
                "chandelure",
                "lampent",
                "litwick",
                "cleffa",
                "pichu",
                "slumbering forest",
                "level ball",
                "rescue scarf",
                "switch",
            }:
                score -= 50
            if strat.name in {"mew_baby", "baby"} and (
                card.name.lower() == "area zero underdepths" or self._is_tera_card(card)
            ):
                score -= 30
            if card.name.lower() in {
                "puzzle of time",
                "scoop up net",
                "enriching energy",
                "draw energy",
                "rare candy",
                "forest seal stone",
                "junk arm",
            }:
                score -= 40
            if card.name.lower() in {"ultra ball", "poké ball", "poke ball"}:
                score -= 5
            if card.name.lower() in {"rellor", "rabsca", "shaymin", "battle cage"} and self._facing_phantom(me):
                score -= 8
            if (
                strat.name in {"mew_baby", "baby"}
                and card.name.lower() == "manaphy"
                and self._mew_wants_manaphy(me)
            ):
                score -= 20
            if card.is_energy:
                score -= 1
            if i == retreat_reserve:
                # The Active Clefairy still needs this card to retreat. Patch
                # fuel is a different Basic Psychic Energy.
                score -= 15
            elif i in patch_fuel:
                # Ultra Ball's discard is the Wondrous Patch fuel.
                score += 8
            if (
                protect_patch
                and card.name.lower() == "wondrous patch"
            ):
                score -= 30
            if card.hp and card.hp >= 140:
                score -= 3
            if (
                strat.name in {"party", "kecleon"}
                and card.name.lower() == "latias ex"
                and self._count_named_in_play(me, "Latias ex") == 0
            ):
                # Keep the one Skyliner copy. A spare can pay the Ultra Ball.
                score -= 12
            if card.is_trainer:
                score += 2
            if card.is_pokemon and card.hp and card.hp <= 70:
                score += 3
            scored.append((score, i))
        scored.sort(reverse=True)
        taken = 0
        for _, i in scored[:n]:
            if i in me.hand:
                me.hand.remove(i)
                self._place_discarded(me, i)
                taken += 1
        return taken

    def _any_pokemon_prefer(self, me: Player, who: str) -> list[str]:
        """Search order for a sentence that says any Pokémon.

        Kecleon's order is the one Ultra Ball already uses.
        """
        if self.strats[who].name == "kecleon":
            return self._kecleon_hand_prefer(me)
        return self._pokemon_search_prefer(me, who)

    def _is_pokemon_lv_x(self, card: Card) -> bool:
        blob = f"{card.name} {card.stage}".lower().replace(" ", "")
        return "lv.x" in blob

    def _trainer_blocked_by_discard(self, me: Player, card: Card) -> bool:
        """The printed line names a card that locks the play once it is discarded."""
        for eff in parse_trainer_effects(card.text or ""):
            blocked = str(eff.get("unplayable_if_in_discard") or "").lower()
            if blocked and any(me.card(i).name.lower() == blocked for i in me.discard):
                return True
        return False

    def _search_pokemon_except_lvx_score(self, me: Player, who: str) -> float:
        prefer = {name.lower() for name in self._any_pokemon_prefer(me, who)}
        have = {me.card(i).name.lower() for i in me.hand}
        have |= {me.card(mon.card_i).name.lower() for mon in me.in_play()}
        other = False
        for idx in me.deck:
            card = me.card(idx)
            if not card.is_pokemon or self._is_pokemon_lv_x(card):
                continue
            if card.name.lower() in have:
                continue
            if card.name.lower() in prefer:
                return 8.0
            other = True
        return 3.0 if other else -12.0

    def _search_pokemon_except_lvx(self, me: Player, who: str, eff: dict, card_i: int | None) -> None:
        blocked = str(eff.get("unplayable_if_in_discard") or "").lower()
        key = blocked.replace(" ", "_") or "search_pokemon_except_lvx"
        if blocked and any(i != card_i and me.card(i).name.lower() == blocked for i in me.discard):
            self._bump(f"{key}_illegal")
            self._bump(f"{key}_illegal_{me.name.lower()}")
            return

        def ok(card: Card) -> bool:
            if not card.is_pokemon:
                return False
            return not (eff.get("exclude_lv_x") and self._is_pokemon_lv_x(card))

        found = self._search(me, ok, prefer=self._any_pokemon_prefer(me, who), source=blocked or key)
        if found is None:
            self.rng.shuffle(me.deck)
            self._bump(f"{key}_miss")
            self._bump(f"{key}_miss_{me.name.lower()}")
            return
        self._bump(key)
        self._bump(f"{key}_{me.name.lower()}")
        self._log(f"{me.name} finds {me.card(found).name}")

    def _pokemon_search_prefer(self, me: Player, who: str) -> list[str]:
        strat = self.strats[who]
        if strat.name == "roast":
            return self._roast_pokemon_prefer(me)
        if strat.name == "doll":
            return doll_ai.search_prefer(self, me)
        if strat.name == "kecleon":
            play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
            hand = {me.card(i).name.lower() for i in me.hand}
            have = play | hand
            prefer: list[str] = []
            if "kecleon" not in have:
                prefer.append("Kecleon")
            if "hoopa-ex" not in have:
                prefer.append("Hoopa-EX")
            if "latias ex" not in play:
                prefer.append("Latias ex")
            if "jirachi-ex" not in have:
                prefer.append("Jirachi-EX")
            prefer.extend(["Kecleon", "Druddigon", "Fezandipiti ex", "Hoopa-EX", "Latias ex", "Jirachi-EX"])
            return list(dict.fromkeys(prefer))
        if strat.name == "mill":
            names = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
            names |= {me.card(i).name.lower() for i in me.hand}
            wall = self._mill_wall_match(me)
            have_face = wall and (
                any(self._sweet_face(me.card(m.card_i)) for m in me.in_play())
                or any(self._sweet_face(me.card(i)) for i in me.hand)
            )
            have_playground = wall and (
                any(self._prints_playground(me.card(m.card_i)) for m in me.in_play())
                or any(self._prints_playground(me.card(i)) for i in me.hand)
            )
            prefer = []
            if wall and not have_playground:
                prefer.append("Pichu")
            if "manaphy" not in names:
                prefer.append("Manaphy")
            if wall and not have_face:
                prefer.extend(["Mime Jr.", "Smoochum"])
            if "wiglett" not in names:
                prefer.append("Wiglett")
            if "wugtrio" not in names:
                prefer.append("Wugtrio")
            # A Wiglett already in play cannot mill. The evolution comes before another wall.
            if (
                any(me.card(mon.card_i).name.lower() == "wiglett" for mon in me.in_play())
                and "wugtrio" not in names
            ):
                prefer.insert(0, "Wugtrio")
            if "victini" not in names:
                prefer.append("Victini")
            if "igglybuff" not in names:
                prefer.append("Igglybuff")
            tail = ["Wiglett", "Wugtrio", "Manaphy", "Victini"]
            if wall:
                tail[2:2] = ["Pichu", "Mime Jr.", "Smoochum"]
            prefer.extend(tail)
            return list(dict.fromkeys(prefer))
        if strat.name == "electro_rain":
            return self._electro_search_prefer(me)
        if strat.name == "regidrago":
            return self._regidrago_search_prefer(me)
        if strat.name == "starmie":
            have = {me.card(m.card_i).name.lower() for m in me.in_play()}
            have |= {me.card(i).name.lower() for i in me.hand}
            prefer: list[str] = []
            for missing in ("Staryu", "Snorunt", "Dunsparce"):
                if missing.lower() not in have:
                    prefer.append(missing)
            prefer.extend(
                [
                    "Staryu",
                    "Snorunt",
                    "Dunsparce",
                    "Munkidori",
                    "Budew",
                    "Yveltal",
                    "Meowth ex",
                    "Mega Starmie ex",
                    "Mega Froslass ex",
                    "Froslass",
                    "Dudunsparce ex",
                ]
            )
            return list(dict.fromkeys(prefer))
        if strat.name == "aura":
            prefer = []
            names = {me.card(m.card_i).name.lower() for m in me.in_play()}
            names |= {me.card(i).name.lower() for i in me.hand}
            if "riolu" not in names and "mega lucario ex" not in names:
                prefer.append("Riolu")
            if "lunatone" not in names:
                prefer.append("Lunatone")
            if "solrock" not in names:
                prefer.append("Solrock")
            if "makuhita" not in names:
                prefer.append("Makuhita")
            prefer.extend(["Riolu", "Mega Lucario ex", "Lunatone", "Solrock", "Makuhita", "Hariyama"])
            return list(dict.fromkeys(prefer))
        if strat.name in {"mew_baby", "baby"}:
            prefer = []
            if self._rulebox_lock_on_opponent(me):
                babies = ["Budew", "Igglybuff", "Cleffa", "Mime Jr."]
                if self._deck_has(me, "elekid"):
                    babies.insert(2, "Elekid")
                for baby in babies:
                    if not any(me.card(m.card_i).name.lower() == baby.lower() for m in me.in_play()):
                        prefer.append(baby)
                prefer.extend(babies)
                return list(dict.fromkeys(prefer))
            have_mew = any(me.card(m.card_i).name.lower() == "mew ex" for m in me.in_play())
            have_iggly = any(me.card(m.card_i).name.lower() == "igglybuff" for m in me.in_play())
            have_budew = any(me.card(m.card_i).name.lower() == "budew" for m in me.in_play())
            elekid_deck = self._deck_has(me, "elekid")
            have_elekid = any(me.card(m.card_i).name.lower() == "elekid" for m in me.in_play())
            have_mime = any("mime jr." in me.card(m.card_i).name.lower() for m in me.in_play())
            have_cleffa = any("cleffa" in me.card(m.card_i).name.lower() for m in me.in_play())
            have_zard = any("radiant charizard" in me.card(m.card_i).name.lower() for m in me.in_play())
            have_slaking = any("slaking v" in me.card(m.card_i).name.lower() for m in me.in_play())

            foe = self.players.get("b" if who == "a" else "a")
            foe_has_stance = foe is not None and any(
                "cornerstone" in foe.card(m.card_i).name.lower()
                or (
                    me.active
                    and self._stance_prevents(me.card(me.active.card_i), foe.card(m.card_i), foe, m)
                )
                for m in foe.in_play()
            )

            if not have_mew:
                prefer.append("Mew ex")
            # If facing Cornerstone Ogerpon or stance immunity, Mime Jr. (to copy Demolish) is the top priority!
            if foe_has_stance and not have_mime:
                prefer.append("Mime Jr.")
            if not have_iggly:
                prefer.append("Igglybuff")
            if not have_budew:
                prefer.append("Budew")
            if elekid_deck and not have_elekid:
                prefer.append("Elekid")
            if not have_mime:
                prefer.append("Mime Jr.")
            if not have_cleffa:
                prefer.append("Cleffa")
            if not have_zard:
                prefer.append("Radiant Charizard")
            if not have_slaking:
                prefer.append("Slaking V")
            if self._mew_wants_manaphy(me):
                prefer.append("Manaphy")
            prefer.extend([
                "Mime Jr.",
                "Igglybuff",
                "Budew",
                *(["Elekid"] if elekid_deck else []),
                "Cleffa",
                "Radiant Charizard",
                "Slaking V",
                "Snorlax",
                "Dunsparce",
                "Regigigas",
                "Blissey ex",
            ])
            if self._mew_burst_ready(me) and not self._player_has_tera(me):
                prefer.insert(0, "Terapagos ex")
            return list(dict.fromkeys(prefer))
        if strat.name == "party":
            prefer: list[str] = []
            # Vs D: 4+1 searches Party first; Charge combo also needs the second
            # Mewtwo once the engines and Belt/Zone/fodder pieces are ready.
            # Vs A/B keep Mewtwo tutor only while none is in play or hand.
            if self._clefairy_play_cap(me) > 0 and not self._invitation_held_for_dump(me, who):
                prefer.append("Clefairy")
            if self._facing_aura(me):
                if not self._has_lunar_zone(me) and not any(
                    self._is_clefable_ex(me.card(i)) for i in me.hand
                ):
                    prefer.append("Clefable ex")
                if self._mega_mon(me) is None and not any(
                    "mega clefable" in me.card(i).name.lower() for i in me.hand
                ):
                    prefer.append("Mega Clefable ex")
                return list(dict.fromkeys(prefer))
            mewtwo_out = self._count_named_in_play(me, "Mewtwo ex")
            mewtwo_hand = sum(1 for i in me.hand if self._is_mewtwo(me.card(i)))
            need = self._mewtwo_play_cap(me) - mewtwo_out
            if need > 0 and mewtwo_hand < need:
                prefer.append("Mewtwo ex")
            if (
                self._facing_phantom(me)
                and not any("lillie's clefairy" in me.card(m.card_i).name.lower() for m in me.in_play())
            ):
                prefer.append("Lillie's Clefairy ex")
            if self._facing_phantom(me):
                # Bench-shield tutors vs Dive. Rellor (Poffin-legal 50 HP) before
                # Rabsca; Shaymin only via Nest/Ultra (80 HP misses Poffin).
                in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
                in_hand = {me.card(i).name.lower() for i in me.hand}
                if "rellor" not in in_play and "rellor" not in in_hand and "rabsca" not in in_play:
                    prefer.append("Rellor")
                if (
                    "rabsca" not in in_play
                    and "rabsca" not in in_hand
                    and ("rellor" in in_play or "rellor" in in_hand)
                ):
                    prefer.append("Rabsca")
                if "shaymin" not in in_play and "shaymin" not in in_hand:
                    prefer.append("Shaymin")
            if self._count_named_in_play(me, "Latias ex") == 0 and not any(
                me.card(i).name.lower() == "latias ex" for i in me.hand
            ):
                # Nest Ball adds its own bump once a Clefairy is in play.
                prefer.append("Latias ex")
            return list(dict.fromkeys(prefer))
        if strat.name == "g":
            prefer: list[str] = []
            if self._count_named_in_play(me, "Clefairy") < 3:
                prefer.append("Clefairy")
            if not any(me.card(m.card_i).name.lower() == "starly" for m in me.in_play()):
                prefer.append("Starly")
            if not any(me.card(m.card_i).name.lower() == "ledyba" for m in me.in_play()):
                prefer.append("Ledyba")
            if not any(me.card(m.card_i).name.lower() == "flutter mane" for m in me.in_play()):
                prefer.append("Flutter Mane")
            prefer.extend(
                [
                    "Staravia",
                    "Staraptor",
                    "Ledian",
                    "Mismagius",
                    "Mega Clefable ex",
                    "Munkidori",
                    "Indeedee",
                    "Plusle",
                    "Iron Boulder",
                    "Tornadus",
                    "Oranguru",
                ]
            )
            # Ultra Ball can find the evolution. Nest Ball ignores non-basics.
            # Insert after the first missing Clefairy so the Party basic still comes first.
            if not self._has_lunar_zone(me) and not any(
                me.card(i).name.lower() == "clefable ex" for i in me.hand
            ):
                prefer.insert(1 if prefer and prefer[0] == "Clefairy" else 0, "Clefable ex")
            if (
                self._print_in_deck(me, self._is_prankish_clefable)
                and self._prankish_hand_index(me) is None
                and not any(self._is_prankish_clefable(me.card(m.card_i)) for m in me.in_play())
            ):
                insert_at = 1 if prefer and prefer[0] == "Clefairy" else 0
                prefer.insert(insert_at, "Clefable")
            return list(dict.fromkeys(prefer))
        if strat.name == "slash":
            prefer: list[str] = []
            if self._slash_tank_mon(me) is None and not any(self._is_slash_tank(me.card(i)) for i in me.hand):
                prefer.append("Wo-Chien ex")
            have_cat = any(
                me.card(m.card_i).name.lower() in {"sprigatito", "floragato"} for m in me.in_play()
            ) or any(me.card(i).name.lower() == "sprigatito" for i in me.hand)
            if not have_cat:
                prefer.append("Sprigatito")
            return list(dict.fromkeys(prefer))
        if strat.name == "phantom":
            prefer: list[str] = []
            have_line = any(
                me.card(m.card_i).name.lower() in {"dreepy", "drakloak", "dragapult ex"} for m in me.in_play()
            ) or any(me.card(i).name.lower() in {"dreepy", "drakloak", "dragapult ex"} for i in me.hand)
            if not have_line:
                prefer.append("Dreepy")
            if not any(me.card(m.card_i).name.lower() == "budew" for m in me.in_play()):
                prefer.append("Budew")
            prefer.extend(["Drakloak", "Dragapult ex", "Pidgeot ex", "Rare Candy", "Pidgey"])
            return list(dict.fromkeys(prefer))
        if strat.name == "celebration":
            prefer: list[str] = []
            in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
            in_hand = {me.card(i).name.lower() for i in me.hand}
            bounce_out = any(self._has_return_self_to_hand(me, mon) for mon in me.in_play())
            if not bounce_out:
                if "buneary" in in_play or "buneary" in in_hand:
                    prefer.append("Lopunny")
                else:
                    prefer.append("Buneary")
                if "hoppip" in in_play or "skiploom" in in_play or "hoppip" in in_hand:
                    if "skiploom" not in in_play and "skiploom" not in in_hand and "hoppip" in in_play:
                        prefer.append("Skiploom")
                    prefer.append("Jumpluff")
            if "porygon" in in_play and "porygon-z" not in in_play:
                prefer.append("Porygon-Z")
            if self._celebration_needs_ambipom(me):
                prefer.append("Ambipom")
            if self._count_named_in_play(me, "Ambipom") >= 1 and self._celebration_needs_aipom(me):
                prefer.append("Aipom")
            if "tynamo" in in_play and "eelektrik" not in in_play and "eelektrik" not in in_hand:
                prefer.append("Eelektrik")
            for name in ("Porygon", "Aipom", "Raikou V", "Buneary"):
                key = name.lower()
                if key not in in_play and key not in in_hand:
                    prefer.append(name)
            prefer.extend(["Lopunny", "Jumpluff", "Porygon-Z", "Ambipom", "Raikou V", "Buneary"])
            return list(dict.fromkeys(prefer))
        if strat.hold_as_energy:
            prefer = list(strat.search_aces)
            aces = {n.lower() for n in strat.search_aces}
            if aces and not self._name_in_zones(me, aces, "play+hand+deck"):
                prefer += list(strat.backups)
            return list(dict.fromkeys(prefer))
        prefer = list(strat.search_aces) + list(strat.protect)
        # Side defaults for carpet sets.
        if who == "a":
            prefer += ["Dondozo", "Orthworm", "Starly", "Flutter Mane", "Carbink"]
        else:
            prefer += ["Pikachu", "Emolga", "Spheal", "Electrike", "Wailmer"]
        return list(dict.fromkeys(prefer))

    def _energy_search_prefer(self, me: Player, who: str) -> list[str]:
        """What Energy Search should dig for under Family Cup."""
        strat = self.strats[who]
        if strat.name == "roast":
            return ["Fire Energy"]
        prefer: list[str] = []
        in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        in_hand = {me.card(i).name.lower() for i in me.hand}
        missing_aces = [n for n in strat.search_aces if n.lower() not in in_play and n.lower() not in in_hand]
        if strat.hold_as_energy and strat.search_aces:
            have_one = any(n.lower() in in_play or n.lower() in in_hand for n in strat.search_aces)
            missing_aces = [] if have_one else missing_aces
        # Family play: Energy Search can fetch the main attacker if it is still in the deck.
        if missing_aces and self.rules.pokemon_as_energy:
            prefer.extend(missing_aces)
        if strat.name == "party":
            if self._facing_aura(me):
                if (
                    self._count_named_in_play(me, "Clefairy")
                    + sum(1 for i in me.hand if self._is_clefairy(me.card(i)))
                    < self._clefairy_play_cap(me)
                ):
                    prefer.append("Clefairy")
                if not self._has_lunar_zone(me) and not any(
                    self._is_clefable_ex(me.card(i)) for i in me.hand
                ):
                    prefer.append("Clefable ex")
                if not any("mega clefable" in me.card(m.card_i).name.lower() for m in me.in_play()):
                    prefer.append("Mega Clefable ex")
                prefer.append("Psychic Energy")
                return list(dict.fromkeys(prefer))
            if not any(self._is_mewtwo(me.card(m.card_i)) for m in me.in_play()) and not any(
                self._is_mewtwo(me.card(i)) for i in me.hand
            ):
                prefer.insert(0, "Mewtwo ex")
            if self._count_named_in_play(me, "Clefairy") + sum(1 for i in me.hand if self._is_clefairy(me.card(i))) < self._clefairy_play_cap(me) and not self._invitation_held_for_dump(me, who):
                prefer.append("Clefairy")
            if not any("mega clefable" in me.card(m.card_i).name.lower() for m in me.in_play()):
                prefer.append("Mega Clefable ex")
            if not self._has_lunar_zone(me):
                prefer.append("Clefable ex")
            prefer.extend(["Clefable", "Clefable ex", "Mega Clefable ex"])
            if not self._invitation_held_for_dump(me, who):
                prefer.append("Clefairy")
            return list(dict.fromkeys(prefer))
        if strat.name == "g":
            munk = next((m for m in me.in_play() if me.card(m.card_i).name.lower() == "munkidori"), None)
            if munk is not None and "Darkness" not in self._energy_pool(me, munk):
                prefer.append("Darkness Energy")
            prefer.append("Psychic Energy")
            return list(dict.fromkeys(prefer))
        if strat.name == "demolish":
            if not any(self._is_ogerpon(me.card(m.card_i)) for m in me.in_play()) and not any(
                self._is_ogerpon(me.card(i)) for i in me.hand
            ):
                prefer.insert(0, "Cornerstone Mask Ogerpon ex")
            prefer.append("Fighting Energy")
            return list(dict.fromkeys(prefer))
        if strat.name == "slash":
            if self._slash_tank_mon(me) is None and not any(self._is_slash_tank(me.card(i)) for i in me.hand):
                prefer.insert(0, "Wo-Chien ex")
            have_flora = any(self._is_floragato(me.card(m.card_i)) for m in me.in_play()) or any(
                me.card(i).name.lower() == "floragato" for i in me.hand
            )
            if not have_flora:
                prefer.append("Floragato")
            prefer.extend(["Sprigatito", "Tangela", "Grass Energy", "Wo-Chien ex", "Floragato"])
            return list(dict.fromkeys(prefer))
        if strat.name == "invisible":
            have_mime = any(self._is_mr_mime(me.card(m.card_i)) for m in me.in_play()) or any(
                self._is_mr_mime(me.card(i)) for i in me.hand
            )
            if not have_mime:
                prefer.insert(0, "Mr. Mime")
            if not any(self._is_orthworm(me.card(m.card_i)) for m in me.in_play()) and not any(
                self._is_orthworm(me.card(i)) for i in me.hand
            ):
                prefer.append("Orthworm")
            prefer.extend(["Mr. Mime", "Orthworm", "Ferroseed", "Aron", "Metal Energy"])
            return list(dict.fromkeys(prefer))
        if strat.name == "crunch":
            have_worm = any(self._is_orthworm(me.card(m.card_i)) for m in me.in_play()) or any(
                self._is_orthworm(me.card(i)) for i in me.hand
            )
            if not have_worm:
                prefer.insert(0, "Orthworm")
            prefer.extend(["Orthworm", "Ferroseed", "Aron", "Metal Energy"])
            return list(dict.fromkeys(prefer))
        if strat.name == "phantom":
            if not any(me.card(m.card_i).name.lower() == "dreepy" for m in me.in_play()) and not any(
                me.card(i).name.lower() == "dreepy" for i in me.hand
            ):
                prefer.insert(0, "Dreepy")
            prefer.extend(["Fire Energy", "Psychic Energy", "Darkness Energy", "Dreepy", "Budew", "Munkidori", "Dunsparce", "Meowth ex", "Pidgey", "Rotom V", "Lumineon V", "Manaphy"])
            return list(dict.fromkeys(prefer))
        if me.active:
            need = self._needed_types(me, me.active)
            # Named energies first.
            for et in need:
                prefer.append(f"{et} Energy")
            # Then Pokémon that pay those types (and protected aces).
            type_prefer = {
                "Water": ["Walrein", "Sealeo", "Spheal", "Dondozo", "Seel", "Corphish", "Wailmer", "Poliwhirl"],
                "Metal": ["Orthworm", "Bronzor", "Metang", "Aron", "Ferroseed"],
                "Psychic": ["Mr. Mime", "Clefairy", "Clefable", "Clefable ex", "Mega Clefable ex", "Flutter Mane", "Pumpkaboo", "Kadabra"],
                "Lightning": ["Mewtwo ex", "Pikachu", "Electrike", "Emolga", "Plusle"],
                "Fire": ["Slugma", "Litwick", "Crocalor", "Salazzle"],
                "Grass": ["Roselia", "Tangela", "Oddish"],
                "Darkness": ["Spinarak"],
                "Fighting": ["Cornerstone Mask Ogerpon ex", "Rockruff", "Relicanth", "Carbink", "Gligar"],
                "Colorless": ["Boomerang Energy", "Staraptor", "Staravia", "Starly", "Aipom"],
            }
            for et in need:
                prefer.extend(type_prefer.get(et, []))
        prefer.extend(self._pokemon_search_prefer(me, who))
        if who == "b":
            prefer = prefer + ["Water Energy", "Lightning Energy", "Grass Energy", "Spheal", "Pikachu", "Electrike", "Emolga"]
        else:
            prefer = prefer + ["Psychic Energy", "Boomerang Energy", "Dondozo", "Starly", "Orthworm", "Flutter Mane"]
        return list(dict.fromkeys(prefer))

    def _search(self, me: Player, pred, prefer: list[str] | None = None, n: int = 1, source: str = "search") -> int | None:
        prefer_l = [p.lower() for p in (prefer or [])]
        in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        in_hand = {me.card(i).name.lower() for i in me.hand}
        who = "a" if me.name == "A" else "b"
        strat = self.strats[who]
        scored: list[tuple[float, int, int]] = []
        for idx, card_i in enumerate(me.deck):
            card = me.card(card_i)
            if not pred(card):
                continue
            score = 0.0
            name = card.name.lower()
            if name in prefer_l:
                score += 20 - prefer_l.index(name)
            if name in in_play or name in in_hand:
                score -= 8
            if strat.name == "roast":
                score += self._roast_search_bonus(me, card)
            if strat.hold_as_energy and name in {n.lower() for n in strat.search_aces}:
                copies = sum(1 for n in self._in_play_names(me) if n == name)
                cap = self._clefairy_play_cap(me) if strat.name == "party" else max(1, strat.max_ace_copies)
                if copies >= cap:
                    score -= 25
                elif copies:
                    score -= 4
            score += self._print_value(card, strat) / 20.0
            if (
                strat.name == "party"
                and name == "clefable"
                and any(self._is_copy_attack(a) for a in card.attacks)
                and self._facing_phantom(me)
            ):
                # CLC/TWM Metronome vs Prankish Moon Kick: we choose the copy (Dive).
                score += 15
            if strat.name == "party" and name == "clefairy":
                if self._invitation_attack(card):
                    score += 6 if self._invitation_mon(me) is None else -3
                elif any("moon-watching" in (abi.name or "").lower() for abi in card.abilities):
                    if self._invitation_mon(me) is not None:
                        score += 4
            if (
                strat.name == "mill"
                and name == "wugtrio"
                and name not in in_hand
                and name not in in_play
                and any(me.card(mon.card_i).name.lower() == "wiglett" for mon in me.in_play())
            ):
                # The basic bonus below would otherwise tie a wall with this Stage 1.
                score += 12
            if card.is_basic:
                score += 1
            if card.hp >= 140:
                score += 3
            if strat.name == "celebration" and name in {
                "lopunny",
                "jumpluff",
                "buneary",
                "hoppip",
                "porygon-z",
                "ambipom",
                "raikou v",
            }:
                score += 20
            scored.append((score, idx, card_i))
        if not scored:
            return None
        scored.sort(reverse=True)
        last = None
        for i, (_, idx, card_i) in enumerate(scored[:n]):
            # Recompute index each time since deck mutates.
            try:
                real_idx = me.deck.index(card_i)
            except ValueError:
                continue
            me.deck.pop(real_idx)
            me.hand.append(card_i)
            last = card_i
            found_name = me.card(card_i).name
            self._bump(f"tutor:{found_name}")
            self._bump(f"tutor:{found_name}:{source}")
            self._bump(f"tutor_{me.name.lower()}:{found_name}:{source}")
        self.rng.shuffle(me.deck)
        return last

    def _search_items(self, me: Player, count: int = 2, prefer_names: list[str] | None = None) -> list[int]:
        prefer = [n.lower() for n in (prefer_names or ["ultra ball", "poké ball", "poke ball", "energy search", "energy switch"])]
        in_hand = {me.card(i).name.lower() for i in me.hand}
        scored: list[tuple[float, int]] = []
        for card_i in me.deck:
            card = me.card(card_i)
            if not card.is_item and not (card.is_trainer and (card.trainer_kind or "").lower() == "item"):
                # Some seeds mark items with stage Item.
                if not (card.is_trainer and "item" in (card.stage or "").lower()):
                    if not card.is_trainer or card.is_supporter:
                        continue
                    if (card.trainer_kind or "").lower() == "supporter":
                        continue
            name = card.name.lower()
            score = 0.0
            if name in prefer:
                score += 30 - prefer.index(name)
            if name in in_hand:
                score -= 5
            if "ball" in name:
                score += 5
            scored.append((score, card_i))
        scored.sort(reverse=True)
        found: list[int] = []
        for _, card_i in scored[:count]:
            try:
                me.deck.remove(card_i)
            except ValueError:
                continue
            me.hand.append(card_i)
            found.append(card_i)
            self._bump("lucky_find_item")
            self._log(f"{me.name} Lucky Find gets {me.card(card_i).name}")
        self.rng.shuffle(me.deck)
        return found

    def _call_family(
        self,
        me: Player,
        who: str,
        count: int = 1,
        name: str | None = None,
        pokemon_type: str | None = None,
    ) -> None:
        strat = self.strats[who]
        prefer = [p.lower() for p in self._pokemon_search_prefer(me, who)]
        allow = {n.lower() for n in strat.search_aces}
        want = (name or "").lower()
        want_type = (pokemon_type or "").title()
        if strat.hold_as_energy:
            aces = {n.lower() for n in strat.search_aces}
            if aces and not self._name_in_zones(me, aces, "play+hand+deck"):
                allow |= {n.lower() for n in strat.backups}
        slots = self._bench_limit(me) - len(me.bench)
        take = min(count, max(0, slots))
        if want == "clefairy" and strat.name == "party":
            cap_left = max(0, self._clefairy_play_cap(me) - self._count_named_in_play(me, "Clefairy"))
            take = min(take, cap_left)
        if strat.name == "g" and not want_type:
            allow = {
                "clefairy",
                "starly",
                "ledyba",
                "indeedee",
                "flutter mane",
                "relicanth",
                "emolga",
                "trapinch",
                "hop's cramorant",
                "plusle",
                "iron boulder",
                "kecleon",
                "munkidori",
                "gimmighoul",
            }
        benched = 0
        for _ in range(take):
            scored: list[tuple[float, int]] = []
            in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
            for card_i in me.deck:
                card = me.card(card_i)
                if not card.is_basic:
                    continue
                card_name = card.name.lower()
                if want_type and want_type not in (card.types or []):
                    continue
                if want and card_name != want:
                    continue
                if (
                    not want
                    and not want_type
                    and strat.hold_as_energy
                    and allow
                    and card_name not in allow
                ):
                    continue
                if want_type and strat.name == "party":
                    if self._is_clefairy(card) and self._count_named_in_play(
                        me, "Clefairy"
                    ) >= self._clefairy_play_cap(me):
                        continue
                    if self._is_mewtwo(card) and len(self._mewtwo_mons(me)) >= self._mewtwo_play_cap(me):
                        continue
                score = 0.0
                if card_name in prefer:
                    score += 20 - prefer.index(card_name)
                if want_type and self._is_clefairy(card):
                    score += 12
                if want_type and self._is_mewtwo(card):
                    score += 8
                if card_name in in_play:
                    score -= 4
                if card.hp >= 140:
                    score += 2
                if want == "clefairy" and any(
                    "moon-watching" in (abi.name or "").lower() for abi in card.abilities
                ):
                    score += 8
                scored.append((score, card_i))
            if not scored:
                break
            scored.sort(reverse=True)
            card_i = scored[0][1]
            me.deck.remove(card_i)
            me.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
            benched += 1
            self._bump("call_family")
            if want:
                self._bump("moon_viewing_invitation")
            self._log(f"{me.name} Call for Family benches {me.card(card_i).name}")
            self.rng.shuffle(me.deck)
        if want_type and take > 0 and benched == 0:
            self.rng.shuffle(me.deck)

    def _playground(self, me: Player, foe: Player, who: str, user_first: bool = True) -> None:
        """Each player may bench as many Basics as they like. The user goes first.

        The printed sentence has no count. Open bench slots are the only cap.
        """
        # Per attacker. The bench counter is global, so a mirror must not
        # treat the opponent's Playground as this Pichu already having used it.
        self._bump(f"used_playground_{who}")
        foe_who = "b" if who == "a" else "a"
        seats = [(me, who), (foe, foe_who)]
        if not user_first:
            seats.reverse()
        for player, seat in seats:
            self._playground_bench(player, seat)

    def _playground_bench(self, player: Player, who: str) -> None:
        placed = 0
        while len(player.bench) < self._bench_limit(player):
            card_i = self._playground_pick(player, who)
            if card_i is None:
                break
            player.deck.remove(card_i)
            player.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
            placed += 1
            self._bump("playground")
            self._bump(f"saw_play:{player.card(card_i).name}")
            self._log(f"{player.name} Playground benches {player.card(card_i).name}")
        if placed:
            self.rng.shuffle(player.deck)

    def _playground_pick(self, player: Player, who: str) -> int | None:
        strat = self.strats[who]
        if strat.name == "roast":
            return self._roast_playground_pick(player)
        prefer = [p.lower() for p in self._pokemon_search_prefer(player, who)]
        in_play = {player.card(m.card_i).name.lower() for m in player.in_play()}
        best: tuple[float, int] | None = None
        for card_i in player.deck:
            card = player.card(card_i)
            if not card.is_basic or not card.is_pokemon:
                continue
            if not self._wants_in_play(player, card, strat):
                continue
            name = card.name.lower()
            score = 1.0
            if name in prefer:
                score += 20 - prefer.index(name)
            if name in {n.lower() for n in strat.search_aces}:
                score += 6
            if strat.name == "mill" and name == "manaphy":
                score += 15
            if strat.name == "mill" and self._sweet_face(card):
                score += 10
            if strat.name == "mill" and name == "wiglett":
                score += 6
            if name in in_play:
                score -= 2
            if best is None or score > best[0]:
                best = (score, card_i)
        return None if best is None else best[1]

    def _energy_switch(self, me: Player) -> None:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "party":
            mewtwo = self._mewtwo_mon(me)
            if mewtwo is not None and not self._mewtwo_can_pay_photon(me, mewtwo):
                for mon in me.in_play():
                    if mon is mewtwo:
                        continue
                    fuels = [
                        i
                        for i in mon.energy
                        if self._is_psychic_energy_card(me.card(i))
                        and is_basic_energy(me.card(i), pokemon_as_energy=self.rules.pokemon_as_energy)
                    ]
                    if not fuels:
                        continue
                    energy_i = fuels[0]
                    mon.energy.remove(energy_i)
                    mewtwo.energy.append(energy_i)
                    self._log(f"{me.name} Energy Switch onto {me.card(mewtwo.card_i).name}")
                    return
        donors = [m for m in me.in_play() if m.energy]
        if not donors or not me.active:
            return
        # Move one energy onto active if active needs it.
        if me.active.energy and all(len(m.energy) <= len(me.active.energy) for m in donors):
            return
        donor = max(donors, key=lambda m: len(m.energy))
        if donor is me.active and len(donors) == 1:
            return
        if donor is me.active:
            others = [m for m in donors if m is not me.active]
            if not others:
                return
            # Prefer charging active: take from bench instead.
            donor = max(others, key=lambda m: len(m.energy))
        fuels = [
            i
            for i in donor.energy
            if is_basic_energy(me.card(i), pokemon_as_energy=self.rules.pokemon_as_energy)
        ]
        if not fuels:
            return
        energy_i = fuels[-1]
        donor.energy.remove(energy_i)
        me.active.energy.append(energy_i)
        self._log(f"{me.name} Energy Switch onto {me.card(me.active.card_i).name}")

    def _tulip(self, me: Player) -> None:
        picked = []
        for i in list(me.discard):
            card = me.card(i)
            is_psychic_pkm = card.is_pokemon and card.types and card.types[0] == "Psychic"
            is_psychic_nrg = (
                card.is_energy
                and (card.energy_type or "") == "Psychic"
                and is_basic_energy(card)
            )
            if is_psychic_pkm or is_psychic_nrg:
                picked.append(i)
            if len(picked) >= 4:
                break
        for i in picked:
            me.discard.remove(i)
            me.hand.append(i)
        if picked:
            self._log(f"{me.name} Tulip recovers {len(picked)} Psychic cards")

    def _super_rod(self, me: Player) -> None:
        scored: list[tuple[int, int]] = []
        for i in me.discard:
            card = me.card(i)
            if not (card.is_pokemon or card.is_energy):
                continue
            name = card.name.lower()
            rank = 0
            if "clefairy" == name:
                rank = 5
            elif "clefable" in name:
                rank = 4
            elif "mewtwo" in name:
                rank = 3
            elif card.is_energy:
                rank = 2
            else:
                rank = 1
            scored.append((rank, i))
        scored.sort(reverse=True)
        taken = [i for _, i in scored[:3]]
        for i in taken:
            me.discard.remove(i)
            me.deck.append(i)
        if taken:
            self.rng.shuffle(me.deck)
            self._bump("super_rod", len(taken))
            self._log(f"{me.name} Super Rod shuffles {len(taken)} cards into the deck")

    def _earthen_vessel(self, me: Player, who: str) -> None:
        if not me.hand:
            return
        strat = self.strats[who]
        protect = {n.lower() for n in strat.protect}

        def discard_rank(card_i: int) -> int:
            card = me.card(card_i)
            name = card.name.lower()
            if name in protect or self._is_mewtwo(card):
                return 100
            if self._is_clefairy(card) and self._count_named_in_play(me, "Clefairy") < 2:
                return 80
            if card.is_supporter:
                return 40
            if "clefable" in name:
                return 5
            return 0

        victim = min(me.hand, key=discard_rank)
        if discard_rank(victim) >= 80:
            return
        me.hand.remove(victim)
        me.discard.append(victim)
        prefer = self._energy_search_prefer(me, who)
        self._search(
            me,
            lambda c: is_basic_energy(c, pokemon_as_energy=self.rules.pokemon_as_energy),
            prefer=prefer,
            n=2,
            source="earthen vessel",
        )

    def _attach_energy(self, me: Player, who: str) -> None:
        if not me.active or me.energy_attached:
            return
        strat = self.strats[who]
        if strat.name == "roast":
            return
        foe = self.players["b" if who == "a" else "a"]
        if strat.name == "g" and self._g_horn_attach(me, foe, who):
            return
        target = self._energy_target(me, strat)
        energy_i = self._choose_energy_card(me, target, strat)
        if energy_i is None:
            return
        me.hand.remove(energy_i)
        target.energy.append(energy_i)
        me.energy_attached = True
        src = me.card(energy_i)
        self._scrap_illegal_energy(me, target)
        self._log(f"{me.name} attaches {src.name} as {src.as_energy_type} energy to {me.card(target.card_i).name}")
        if src.is_pokemon:
            self._bump("pokemon_as_energy")
        if any(eff.get("kind") == "counters_on_attacker" for eff in parse_energy_effects(src.text or "")):
            self._bump("attach_spiky_energy")
        if "Any" in energy_provided(src, host=me.card(target.card_i)):
            self._bump("prism_any")
            self._bump(f"prism_any_{who}")
        self._resolve_energy_attach_from_hand(me, who, target, energy_i)

    def _resolve_energy_attach_from_hand(self, me: Player, who: str, target: Pokemon, energy_i: int) -> None:
        src = me.card(energy_i)
        for eff in parse_energy_effects(src.text):
            if eff.get("kind") == "draw_on_attach_from_hand":
                req = str(eff.get("require_attach_type") or "").title()
                if req and req not in (me.card(target.card_i).types or []):
                    continue
                n = int(eff.get("amount") or 0)
                if n:
                    self._draw(me, n)
                    self._bump("draw_on_attach_from_hand", n)
                    if req:
                        self._bump("speed_l_draw", n)
                    elif is_draw_energy(src):
                        self._bump("draw_energy_draw", n)
                    else:
                        self._bump("enriching_draw", n)
                    self._log(f"{me.name} draws {n} from {src.name}")
            if eff.get("kind") != "call_family":
                continue
            req = str(eff.get("require_attach_type") or "").title()
            if req and req not in (me.card(target.card_i).types or []):
                continue
            if len(me.bench) >= self._bench_limit(me):
                continue
            before = len(me.bench)
            self._call_family(
                me,
                who,
                count=int(eff.get("count") or 1),
                pokemon_type=eff.get("pokemon_type"),
            )
            added = len(me.bench) - before
            if added:
                self._bump("telepathic_bench", added)
            self._bump("telepathic_attach")

    def _telepathic_worth_attach(self, me: Player, who: str) -> bool:
        if len(me.bench) >= self._bench_limit(me):
            return False
        slots = min(2, self._bench_limit(me) - len(me.bench))
        if slots <= 0:
            return False
        strat = self.strats[who]
        found = 0
        for i in me.deck:
            card = me.card(i)
            if not card.is_basic or "Psychic" not in (card.types or []):
                continue
            if strat.name == "party":
                if self._is_clefairy(card) and self._count_named_in_play(
                    me, "Clefairy"
                ) >= self._clefairy_play_cap(me):
                    continue
                if self._is_mewtwo(card) and len(self._mewtwo_mons(me)) >= self._mewtwo_play_cap(me):
                    continue
            found += 1
            if found >= 1:
                return True
        return False

    def _telepathic_attach_target(self, me: Player) -> Pokemon | None:
        """Printed trigger needs a Psychic Pokémon. Seed Mewtwo ex is Lightning."""
        psych = [m for m in me.in_play() if "Psychic" in (me.card(m.card_i).types or [])]
        if not psych:
            return None

        def score(mon: Pokemon) -> tuple[int, int]:
            card = me.card(mon.card_i)
            name = card.name.lower()
            if "mega clefable" in name:
                return (4, len(mon.energy))
            if name == "clefable ex":
                return (3, len(mon.energy))
            if name == "clefable":
                return (2, len(mon.energy))
            if self._is_clefairy(card) and mon is me.active:
                return (1, len(mon.energy))
            if self._is_clefairy(card):
                return (0, len(mon.energy))
            return (-1, len(mon.energy))

        return max(psych, key=score)

    def _maybe_attach_telepathic_before_party(self, me: Player, who: str) -> None:
        if me.energy_attached or not me.active:
            return
        tele = next((i for i in me.hand if is_telepathic_energy(me.card(i))), None)
        if tele is None:
            return
        if not self._telepathic_worth_attach(me, who):
            return
        target = self._telepathic_attach_target(me)
        if target is None:
            return
        me.hand.remove(tele)
        target.energy.append(tele)
        me.energy_attached = True
        src = me.card(tele)
        self._log(f"{me.name} attaches {src.name} as {src.as_energy_type} energy to {me.card(target.card_i).name}")
        self._resolve_energy_attach_from_hand(me, who, target, tele)

    def _prizes_behind(self, me: Player) -> bool:
        foe = self.players["b" if me.name == "A" else "a"]
        return len(me.prizes) > len(foe.prizes)

    def _energy_context(self, me: Player, mon: Pokemon) -> tuple[bool, Card]:
        return self._prizes_behind(me), me.card(mon.card_i)

    def _energy_pool(self, me: Player, mon: Pokemon) -> list[str]:
        behind, host = self._energy_context(me, mon)
        pool: list[str] = []
        for energy_i in mon.energy:
            pool.extend(energy_provided(me.card(energy_i), prizes_behind=behind, host=host))
        return pool

    def _card_provides_type(self, me: Player, mon: Pokemon, energy_i: int, energy_type: str) -> bool:
        behind, host = self._energy_context(me, mon)
        units = energy_provided(me.card(energy_i), prizes_behind=behind, host=host)
        return energy_type in units or "Any" in units

    def _providing_cards(self, me: Player, mon: Pokemon, energy_type: str) -> list[int]:
        return [i for i in mon.energy if self._card_provides_type(me, mon, i, energy_type)]

    def _typed_energy_units(self, me: Player, mon: Pokemon, energy_type: str) -> int:
        behind, host = self._energy_context(me, mon)
        total = 0
        for energy_i in mon.energy:
            units = energy_provided(me.card(energy_i), prizes_behind=behind, host=host)
            total += sum(1 for unit in units if unit == energy_type or unit == "Any")
        return total

    def _freezing_shroud(self) -> None:
        """Pokémon Checkup: each Freezing Shroud places its printed counters."""
        sources: list[tuple[Player, dict[str, Any]]] = []
        for owner in self.players.values():
            for mon in owner.in_play():
                if self._abilities_suppressed(owner, mon):
                    continue
                for abi in owner.card(mon.card_i).abilities:
                    for eff in self._ability_effects(abi):
                        if eff.get("kind") == "checkup_counter_on_ability":
                            sources.append((owner, eff))
        for owner, eff in sources:
            except_name = str(eff.get("except_name") or "").lower()
            counters = int(eff.get("counters") or 1)
            for side in self.players.values():
                for target in side.in_play():
                    card = side.card(target.card_i)
                    if except_name and card.name.lower() == except_name:
                        continue
                    if not card.abilities or self._abilities_suppressed(side, target):
                        continue
                    if (
                        target is not side.active
                        and owner is not side
                        and self._stadium_blocks_bench_counters()
                    ):
                        self._bump("battle_cage")
                        continue
                    target.damage += counters * 10
                    self._bump("freezing_shroud")

    def _hilda(self, me: Player, who: str) -> None:
        if self.strats[who].name == "starmie":
            prefer_evo = [
                "Mega Starmie ex",
                "Mega Froslass ex",
                "Froslass",
                "Dudunsparce ex",
                "Dudunsparce",
            ]
            prefer_nrg = [
                "Water Energy",
                "Bubbly Water Energy",
                "Legacy Energy",
                "Prism Energy",
                "Darkness Energy",
                "Psychic Energy",
            ]
        elif self.strats[who].name == "mill":
            prefer_evo = ["Wugtrio"]
            prefer_nrg = self._mill_hilda_energy_prefer(me)
        else:
            prefer_evo = list(self._pokemon_search_prefer(me, who))
            prefer_nrg = ["Water Energy", "Psychic Energy", "Darkness Energy"]
        found_evo = self._search(
            me,
            lambda c: c.is_pokemon and bool(c.evolves_from),
            prefer=prefer_evo,
            n=1,
            source="hilda",
        )
        found_nrg = self._search(me, lambda c: c.is_energy, prefer=prefer_nrg, n=1, source="hilda")
        if found_evo is not None:
            self._bump("evo_from_hilda")
        if found_nrg is not None:
            self._bump("energy_from_hilda")
        if found_evo is not None or found_nrg is not None:
            self._bump("hilda")

    def _lucian(self, me: Player, foe: Player) -> None:
        """Printed Lucian: hands go on the bottom, then each player flips to draw."""
        put = False
        for player in (me, foe):
            if not player.hand:
                continue
            put = True
            bottom = list(player.hand)
            player.hand.clear()
            self.rng.shuffle(bottom)
            player.deck = bottom + player.deck
        if not put:
            return
        for player in (me, foe):
            draw_n = 6 if self.rng.random() < 0.5 else 3
            self._draw(player, draw_n)
        self._bump("lucian")

    def _named_in_play(self, me: Player, name: str) -> list[Pokemon]:
        want = name.lower()
        return [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == want]

    def _can_pay_named_attack(self, me: Player, mon: Pokemon, needle: str) -> bool:
        attached = self._energy_pool(me, mon)
        for atk in me.card(mon.card_i).attacks:
            if needle in atk.name.lower() and can_pay_energy(attached, atk.cost):
                return True
        return False

    def _surfing_can_switch(self, me: Player, who: str) -> bool:
        if who in self._water_switch_used:
            return False
        if not any(
            e.get("kind") == "switch_typed_active" and e.get("energy_type") == "Water"
            for e in (self.stadium_effects or [])
        ):
            return False
        if not me.active or not me.bench:
            return False
        active = me.card(me.active.card_i)
        if "Water" not in (active.types or []) or active.name.lower() == "mega starmie ex":
            return False
        return any(
            me.card(mon.card_i).name.lower() in {"mega starmie ex", "staryu"}
            and "Water" in (me.card(mon.card_i).types or [])
            for mon in me.bench
        )

    def _surfing_beach_switch(self, me: Player, who: str) -> bool:
        if not self._surfing_can_switch(me, who):
            return False
        incoming = None
        for idx, mon in enumerate(me.bench):
            card = me.card(mon.card_i)
            if card.name.lower() == "mega starmie ex" and "Water" in (card.types or []):
                incoming = idx
                break
        if incoming is None and me.card(me.active.card_i).name.lower() != "staryu":
            for idx, mon in enumerate(me.bench):
                card = me.card(mon.card_i)
                if card.name.lower() == "staryu" and "Water" in (card.types or []):
                    incoming = idx
                    break
        if incoming is None:
            return False
        nxt = me.bench.pop(incoming)
        self._bench_outgoing(me, me.active)
        me.active = nxt
        self._water_switch_used.add(who)
        self._bump("surfing_beach")
        self._log(f"{me.name} Surfing Beach switches to {me.card(me.active.card_i).name}")
        return True

    def _retreat_starmie(self, me: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        name = me.card(me.active.card_i).name.lower()
        if name == "mega starmie ex":
            return
        incoming = None
        for idx, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() == "mega starmie ex":
                incoming = idx
                break
        if incoming is None and name != "staryu":
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() == "staryu":
                    incoming = idx
                    break
        if incoming is None:
            return
        self._do_retreat_into(me, incoming)

    def _starmie_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        who = "a" if me.name == "A" else "b"
        megas = self._named_in_play(me, "Mega Starmie ex")
        if megas:
            unpaid = [mon for mon in megas if not self._can_pay_named_attack(me, mon, "jetting blow")]
            if unpaid:
                return me.active if me.active in unpaid else unpaid[0]
            if me.active not in megas and not self._surfing_can_switch(me, who):
                if len(me.active.energy) < self._retreat_cost(me, me.active):
                    return me.active
            return me.active if me.active in megas else megas[0]
        staryu = self._named_in_play(me, "Staryu")
        if staryu:
            return me.active if me.active in staryu else staryu[0]
        return me.active

    def _starmie_energy_card(self, me: Player, target: Pokemon) -> int | None:
        behind, host = self._energy_context(me, target)

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            if name == "water energy":
                return 0
            if name == "bubbly water energy":
                return 1
            if name == "legacy energy":
                return 2
            return 3

        found: list[int] = []
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_energy:
                continue
            units = energy_provided(card, prizes_behind=behind, host=host)
            if "Water" in units or "Any" in units:
                found.append(card_i)
        if not found:
            return None
        found.sort(key=rank)
        return found[0]

    def _energy_target(self, me: Player, strat: StrategySpec) -> Pokemon:
        assert me.active
        if strat.name == "kecleon":
            return self._kecleon_energy_target(me)
        if strat.name == "doll":
            return doll_ai.energy_target(self, me) or me.active
        if strat.name == "mill":
            return self._mill_energy_target(me)
        if strat.name == "thorns":
            return self._thorns_energy_target(me)
        if strat.name == "starmie":
            return self._starmie_energy_target(me)
        if strat.name == "electro_rain":
            return self._electro_energy_target(me)
        if strat.name == "regidrago":
            return self._regidrago_energy_target(me)
        if strat.name == "aura":
            return self._aura_energy_target(me)
        if strat.name in {"mew_baby", "baby"}:
            if (
                me.card(me.active.card_i).name.lower() == "manaphy"
                and len(me.active.energy) < self._retreat_cost(me, me.active)
            ):
                # Penny already ran. One Energy pays Retreat so Wave Veil stays in play.
                return me.active
            for mon in me.in_play():
                if "radiant charizard" in me.card(mon.card_i).name.lower() and not mon.energy:
                    return mon
            if self._hand_has_attacker_counters(me):
                return self._mew_counter_energy_target(me)
            return me.active
        if strat.name == "celebration":
            dest = self._celebration_energy_target(me)
            return dest or me.active
        if strat.name == "party":
            who = "a" if me.name == "A" else "b"
            foe = self.players["b" if who == "a" else "a"]
            if self._want_storm_line(me, foe, who):
                return self._storm_energy_target(me)
            if self._facing_aura(me):
                return self._party_vs_aura_energy_target(me)
            if self._seeker_moons_wants_attach(me, foe):
                mega = self._mega_mon(me)
                if mega is not None:
                    return mega
            if self._want_mega_rush(me, foe, who):
                mega = self._mega_mon(me)
                if mega is not None and not self._can_pay_shooting_moons(me, mega):
                    return mega
                if mega is None:
                    fueled = self._best_mega_evolve_target(me)
                    if fueled is not None:
                        return fueled
            if me.active:
                card = me.card(me.active.card_i)
                metro = next((a for a in card.attacks if self._is_copy_attack(a)), None)
                if metro is not None and not can_pay_energy(self._energy_pool(me, me.active), metro.cost):
                    if self._metronome_copy_worth_attacking(me, foe, me.active, card, extra_colorless=1):
                        return me.active
            evo_i = self._metronome_clefable_in_hand(me)
            if evo_i is not None and not self._photon_ko(me, foe):
                evo = me.card(evo_i)
                extra = 0 if me.energy_attached else 1
                for mon in me.in_play():
                    if not self._is_clefairy(me.card(mon.card_i)):
                        continue
                    if self._metronome_copy_worth_attacking(
                        me, foe, mon, evo, extra_colorless=extra, as_card_i=evo_i
                    ) and len(mon.energy) == 0:
                        return mon
            pivot = self.moonlight_pivot_mon.get(who)
            if pivot is not None and any(mon is pivot for mon in me.in_play()):
                # The Clefairy that just came up already has Party energy. Pay it here.
                return pivot
            # Wall Retreat: Mega 1, Clefable ex 2, Mewtwo 2. Set C has no Switch.
            # Lunar Zone zeros cost only after this Pokémon already has a Psychic.
            if self._facing_slash(me) and me.active and self._is_clefairy(me.card(me.active.card_i)):
                # Pay Clefairy Retreat 2 so Party can hide behind Mega / ex / Mewtwo.
                # Empty Active is the vs-D chump; vs Floragato that 60 HP is a free prize.
                need = self._retreat_cost(me, me.active)
                if need > 0 and len(me.active.energy) < need:
                    return me.active
            if self._facing_phantom(me):
                return self._party_vs_phantom_energy_target(me)
            if self._want_four_one_line(me, foe):
                # Empty Active Clefairy is the 1-prize chump; every attach goes on Mewtwo.
                mewtwo = self._mewtwo_mon(me)
                if mewtwo is not None:
                    return mewtwo
            if self._want_three_two_combo(me, foe):
                if (
                    me.active
                    and self._is_clefairy(me.card(me.active.card_i))
                    and not me.active.energy
                    and self._has_lunar_zone(me)
                    and self._best_fodder_idx(me) is not None
                    and self._ogerpon_threat(foe)
                ):
                    return me.active
                fodder = me.active if self._is_fodder_mon(me, me.active) else None
                if fodder is not None and self._is_clefable(me.card(fodder.card_i)) and len(fodder.energy) < 2:
                    return fodder
                main = self._main_mewtwo(me)
                if main is not None and not self._mewtwo_can_pay_photon(me, main):
                    return main
                support = self._support_mewtwo(me)
                if support is not None and not self._can_pay_transfer(me, support):
                    return support
                if main is not None:
                    return main
            if self._want_two_one_mega_wall(me, foe) or self._want_three_one_mega_wall(me, foe):
                if (
                    me.active
                    and self._retreat_cost(me, me.active) > 0
                    and len(me.active.energy) < self._retreat_cost(me, me.active)
                    and (
                        self._mega_dies_to_next_demolish(me)
                        or self._photon_ko(me, foe)
                    )
                ):
                    return me.active
                mewtwo = self._mewtwo_mon(me)
                if mewtwo is not None:
                    return mewtwo
            if self._support_transfer_turn(me, foe):
                if not self._can_pay_transfer(me, me.active):
                    return me.active
                return self._main_mewtwo(me) or me.active
            if (
                me.active
                and self._is_tank_mon(me, me.active)
                and not self._photon_ko(me, foe)
                and self._ogerpon_threat(foe)
                and self._retreat_cost(me, me.active) > 0
                and len(me.active.energy) < self._retreat_cost(me, me.active)
            ):
                return me.active
            if self._want_invitation_line(me, foe, who):
                invite = self._unpaid_invitation_mon(me)
                if invite is not None:
                    return invite
            unpaid = [m for m in self._mewtwo_mons(me) if not self._mewtwo_can_pay_photon(me, m)]
            if unpaid:
                # Finish Photon on one copy before fueling a second sponge.
                return max(
                    unpaid,
                    key=lambda m: (len(m.energy), 1 if self._belt_on(me, m) else 0),
                )
            fueled = self._mewtwo_mons(me)
            if fueled:
                return max(fueled, key=lambda m: (1 if self._belt_on(me, m) else 0, len(m.energy)))
            if me.active and self._is_wall_mon(me, me.active) and not me.active.energy:
                return me.active
            return me.active
        if strat.name == "slash":
            return self._slash_energy_target(me)
        if strat.name == "phantom":
            return self._phantom_energy_target(me)
        if strat.name == "shock":
            return self._shock_energy_target(me)
        if strat.name == "thrifty":
            return self._thrifty_energy_target(me)
        if strat.name == "invisible":
            for mon in me.in_play():
                if not self._is_orthworm(me.card(mon.card_i)):
                    continue
                attached = self._energy_pool(me, mon)
                rush = next((a for a in me.card(mon.card_i).attacks if "crunch" in a.name.lower()), None)
                if rush is None or not can_pay_energy(attached, rush.cost):
                    return mon
            if me.active and self._is_mr_mime(me.card(me.active.card_i)):
                meditate = next((a for a in me.card(me.active.card_i).attacks if "meditate" in a.name.lower()), None)
                if meditate and not can_pay_energy(self._energy_pool(me, me.active), meditate.cost):
                    return me.active
            return me.active
        if strat.name == "crunch":
            for mon in me.in_play():
                if self._is_orthworm(me.card(mon.card_i)):
                    return mon
            return me.active
        if strat.name == "g":
            foe = self.players["b" if me.name == "A" else "a"]
            plusle = self._plusle_mon(me)
            if plusle is not None:
                paid = can_pay_energy(self._energy_pool(me, plusle), ["Colorless", "Colorless"])
                if (
                    not paid
                    and self._g_plusle_kos(me, foe, plusle, extra_energy=2)
                    and not self._g_storm_would_ko(me, foe)
                ):
                    return plusle
            mega = self._mega_mon(me)
            if mega is not None and not self._can_pay_shooting_moons(me, mega) and not self._g_storm_would_ko(me, foe):
                if (
                    self._g_moons_would_ko(me, foe, mega, extra_energy=1)
                    or self._facing_demolish(me)
                    or self._facing_slash(me)
                ):
                    return mega
            boulder = self._iron_boulder_mon(me)
            horn = self._adjusted_horn(me.card(boulder.card_i)) if boulder is not None else None
            if boulder is not None and horn is not None:
                if not can_pay_energy(self._energy_pool(me, boulder), horn.cost) and not self._g_storm_would_ko(me, foe):
                    return boulder
            for mon in me.in_play():
                if me.card(mon.card_i).name.lower() != "munkidori":
                    continue
                if "Darkness" not in self._energy_pool(me, mon):
                    if any((me.card(i).as_energy_type or "") == "Darkness" for i in me.hand):
                        return mon
            storm_ready = any(
                self._is_clefairy(me.card(m.card_i)) and self._can_pay_wonder_storm(me, m) for m in me.in_play()
            )
            colorless_weak = self._colorless_weakness_on(foe)
            if colorless_weak:
                for mon in me.in_play():
                    card = me.card(mon.card_i)
                    if "Colorless" not in (card.types or []):
                        continue
                    attached = self._energy_pool(me, mon)
                    for atk in card.attacks:
                        if atk.damage < 80 or can_pay_energy(attached, atk.cost):
                            continue
                        if can_pay_energy(attached + ["Colorless"], atk.cost):
                            return mon
            oranguru = next((m for m in me.in_play() if me.card(m.card_i).name.lower() == "oranguru"), None)
            if (
                oranguru is not None
                and not colorless_weak
                and not can_pay_energy(self._energy_pool(me, oranguru), ["Colorless"])
                and (storm_ready or not any(self._is_clefairy(me.card(m.card_i)) for m in me.in_play()))
            ):
                return oranguru
            tornadus = next((m for m in me.in_play() if me.card(m.card_i).name.lower() == "tornadus"), None)
            if tornadus is not None and (colorless_weak or oranguru is not None) and not self._g_storm_would_ko(me, foe):
                barrier = next(
                    (
                        a
                        for a in me.card(tornadus.card_i).attacks
                        if any(e.get("kind") == "reduce_damage_next_turn" for e in a.effects)
                    ),
                    None,
                )
                if barrier and not can_pay_energy(self._energy_pool(me, tornadus), barrier.cost):
                    return tornadus
            for mon in me.in_play():
                if not self._is_clefairy(me.card(mon.card_i)):
                    continue
                if not self._can_pay_wonder_storm(me, mon):
                    return mon
            closers = {n.lower() for n in strat.closers}
            if self._active_can_chip(me, strat):
                for mon in me.bench:
                    if me.card(mon.card_i).name.lower() not in closers:
                        continue
                    attached = self._energy_pool(me, mon)
                    card = me.card(mon.card_i)
                    if not any(can_pay_energy(attached, atk.cost) for atk in card.attacks):
                        return mon
            return me.active
        closers = {n.lower() for n in strat.closers}
        if closers and self._active_can_chip(me, strat):
            for mon in me.bench:
                if me.card(mon.card_i).name.lower() not in closers:
                    continue
                attached = self._energy_pool(me, mon)
                card = me.card(mon.card_i)
                if not any(can_pay_energy(attached, atk.cost) for atk in card.attacks):
                    return mon
        return me.active

    def _active_can_chip(self, me: Player, strat: StrategySpec) -> bool:
        if not me.active:
            return False
        card = me.card(me.active.card_i)
        attached = self._energy_pool(me, me.active)
        if strat.prefer_chip:
            return any(
                can_pay_energy(attached, atk.cost)
                and atk.damage >= 20
                and "paralyze" in (atk.text or "").lower()
                for atk in card.attacks
            )
        return any(
            can_pay_energy(attached, atk.cost)
            and (atk.damage >= 10 or any(e.get("kind") == "status" for e in atk.effects))
            for atk in card.attacks
        )

    def _choose_energy_card(self, me: Player, target: Pokemon, strat: StrategySpec) -> int | None:
        if strat.name == "doll":
            return doll_ai.energy_card(self, me, target)
        if strat.name == "mill":
            return self._mill_energy_card(me, target)
        if strat.name == "starmie":
            return self._starmie_energy_card(me, target)
        if strat.name == "thorns":
            return self._thorns_energy_card(me, target)
        if strat.name == "electro_rain":
            return self._electro_energy_card(me, target)
        if strat.name == "regidrago":
            return self._regidrago_energy_card(me, target)
        if strat.name in {"mew_baby", "baby"} and "radiant charizard" not in me.card(target.card_i).name.lower():
            counters = self._attacker_counter_energies(me)
            if counters:
                return counters[0]
        need = self._needed_types(me, target)
        pool = self._energy_pool(me, target)
        card = me.card(target.card_i)
        if self._is_staraptor_line(card):
            boom = [i for i in me.hand if is_boomerang_energy(me.card(i))]
            if boom and not any(is_boomerang_energy(me.card(i)) for i in target.energy):
                return boom[0]
        tele = [i for i in me.hand if is_telepathic_energy(me.card(i))]
        if tele and "Psychic" in (card.types or []):
            who = "a" if me.name == "A" else "b"
            if self._telepathic_worth_attach(me, who):
                return tele[0]
        # DCE completes [F][C][C] after a Fighting is attached.
        dce = [i for i in me.hand if is_double_colorless(me.card(i))]
        if dce and any(atk.cost.count("Colorless") >= 2 and not can_pay_energy(pool, atk.cost) for atk in card.attacks):
            fighting_ok = "Fighting" not in need or "Fighting" in pool
            if fighting_ok:
                return dce[0]
        energies = [i for i in me.hand if me.card(i).is_energy]
        if strat.name == "celebration":
            energies = [
                i
                for i in energies
                if not is_enriching_energy(me.card(i)) and not is_speed_lightning_energy(me.card(i))
            ]
            draws = [i for i in energies if is_draw_energy(me.card(i))]
            if draws:
                return draws[0]
        matching_nrg = [
            i
            for i in energies
            if (me.card(i).as_energy_type in need or not need)
            and not is_double_colorless(me.card(i))
            and not (strat.name == "celebration" and me.card(i).as_energy_type == "Colorless" and need and "Colorless" not in need)
        ]
        if matching_nrg:
            typed = [i for i in matching_nrg if me.card(i).as_energy_type in need]
            return (typed or matching_nrg)[0]
        prism = self._kecleon_prism_choice(me, target, strat, need, pool)
        if prism is not None:
            return prism
        if strat.name == "celebration":
            return None
        if dce and (not need or "Colorless" in need or not need):
            return dce[0]
        if not self.rules.pokemon_as_energy:
            return energies[0] if energies else None
        if self.rng.random() > strat.attach_pokemon_as_energy:
            return energies[0] if energies else None
        candidates = []
        for i in me.hand:
            pkm = me.card(i)
            if not pkm.is_pokemon:
                continue
            if self._is_protected_from_energy(me, pkm, strat):
                continue
            et = pkm.as_energy_type
            score = 2 if et in need else 0
            score -= 1 if pkm.hp >= 120 else 0
            candidates.append((score, i))
        if not candidates:
            return energies[0] if energies else None
        candidates.sort(reverse=True)
        if candidates[0][0] >= 0 or need:
            return candidates[0][1]
        return energies[0] if energies else None

    def _kecleon_prism_choice(
        self, me: Player, target: Pokemon, strat: StrategySpec, need: set[str], pool: list[str]
    ) -> int | None:
        """White Flare Prism Energy provides every type on a Basic, one at a time."""
        if strat.name != "kecleon":
            return None
        host = me.card(target.card_i)
        if not host.is_basic:
            return None
        prisms = [i for i in me.hand if me.card(i).name.lower() == "prism energy"]
        if not prisms:
            return None
        if "Any" not in energy_provided(me.card(prisms[0]), host=host):
            return None
        basic_types = {
            me.card(i).as_energy_type
            for i in me.hand
            if is_basic_energy(me.card(i), pokemon_as_energy=False) and me.card(i).as_energy_type
        }
        missing = [t for t in need if t != "Colorless" and t not in pool and t not in basic_types]
        if missing:
            return prisms[0]
        return None

    def _needed_types(self, me: Player, target: Pokemon) -> set[str]:
        card = me.card(target.card_i)
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "celebration":
            name = card.name.lower()
            if name == "ambipom":
                return set()
            if "raikou" in name:
                return {"Lightning"}
        attached = self._energy_pool(me, target)
        needed: set[str] = set()
        for atk in card.attacks:
            if can_pay_energy(attached, atk.cost):
                continue
            for c in atk.cost:
                if c != "Colorless":
                    needed.add(c)
        if not needed and card.types:
            needed.add(card.types[0])
        return needed

    def _maybe_retreat(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        strat = self.strats[who]
        if strat.name == "roast":
            return
        if strat.name == "starmie" and self._surfing_beach_switch(me, who):
            return
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return
        if strat.name == "doll":
            doll_ai.retreat(self, me)
            return
        if strat.name == "mill":
            self._retreat_mill(me, who)
            return
        if strat.name == "starmie":
            self._retreat_starmie(me, who)
            return
        if strat.name == "thorns":
            self._retreat_thorns(me, foe, who)
            return
        if strat.name == "party":
            if me.active:
                card = me.card(me.active.card_i)
                extra = 0 if me.energy_attached else 1
                if any(self._is_copy_attack(a) for a in card.attacks) and self._metronome_copy_worth_attacking(
                    me, foe, me.active, card, extra_colorless=extra
                ):
                    return
            self._retreat_party(me, foe, who)
            return
        if strat.name == "slash":
            self._retreat_slash(me, foe, who)
            return
        if strat.name == "phantom":
            self._retreat_phantom(me, foe, who)
            return
        if strat.name == "shock":
            self._retreat_shock(me, foe, who)
            return
        if strat.name == "thrifty":
            self._retreat_thrifty(me, foe, who)
            return
        if strat.name == "demolish":
            self._retreat_demolish(me, who)
            return
        if strat.name == "invisible":
            self._retreat_invisible(me, foe, who)
            return
        if strat.name == "crunch":
            self._retreat_crunch(me, who)
            return
        if strat.name == "g":
            self._retreat_g(me, foe, who)
            return
        if strat.name == "celebration":
            return
        if strat.name == "aura":
            self._retreat_aura(me, foe)
            return
        if strat.name in {"mew_baby", "baby"}:
            self._retreat_baby(me, foe, who)
            return
        incoming_idx = None
        aces = {n.lower() for n in strat.search_aces}
        active_is_ace = me.card(me.active.card_i).name.lower() in aces
        if aces and not active_is_ace:
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() in aces:
                    incoming_idx = idx
                    break
        if incoming_idx is None and foe.active and strat.closers:
            closers = {n.lower() for n in strat.closers}
            foe_hp = max(0, foe.card(foe.active.card_i).hp - foe.active.damage)
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() not in closers:
                    continue
                for atk in me.card(mon.card_i).attacks:
                    attached = self._energy_pool(me, mon)
                    if not can_pay_energy(attached, atk.cost):
                        continue
                    if self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                        incoming_idx = idx
                        break
                if incoming_idx is not None:
                    break
        if incoming_idx is None and foe.active and strat.prefer_status >= 0.6:
            active_card = me.card(me.active.card_i)
            active_has_status = any("paralyze" in (a.text or "").lower() for a in active_card.attacks)
            if not active_has_status:
                for idx, mon in enumerate(me.bench):
                    bcard = me.card(mon.card_i)
                    if any("paralyze" in (a.text or "").lower() for a in bcard.attacks):
                        incoming_idx = idx
                        break
        hp_left = self._max_hp(me, me.active) - me.active.damage
        if incoming_idx is None and hp_left > 30:
            return
        cost = self._retreat_cost(me, me.active)
        if len(me.active.energy) < cost:
            return
        if incoming_idx is None:
            incoming_idx = 0
        self._do_retreat_into(me, incoming_idx)

    def _attack(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not foe.active:
            return
        strat = self.strats[who]
        if strat.name in {"mew_baby", "baby"}:
            babies = sum(1 for mon in me.bench if (me.card(mon.card_i).hp or 0) == 30)
            mews = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "mew ex")
            self._bump(f"bench30_sum_{who}", babies)
            self._bump(f"bench30_n_{who}", 1)
            self._bump(f"bench30_attack_{who}:{babies}")
            if mews >= 2:
                self._bump(f"two_mew_{who}")
        atk = self._choose_attack(me, foe, strat)
        if atk is None:
            return
        # Apex Dragon is replaced by the copied attack, which has no VSTAR sentence.
        uses_vstar = any(
            e.get("kind") == "once_per_game" and e.get("flag") == "vstar" for e in atk.effects
        )
        resolved = self._resolved_attack(me, foe, atk)
        attacker = me.card(me.active.card_i)
        defender = foe.card(foe.active.card_i)
        self._bump(f"attack:{attacker.name}:{atk.name}")
        self._bump(f"attack_by:{who}")
        if any(e.get("kind") == "reveal_hand_types" for e in atk.effects):
            self._bump("colorful_whip")
            self._bump("colorful_whip_types", self._hand_pokemon_type_count(me))
        me.fate_first_attack.setdefault(f"{attacker.name}|{atk.name}", me.own_turns)
        if resolved is not atk:
            self._bump(f"metronome:{resolved.name}")
            self._log(f"{attacker.name} Metronome copies {resolved.name}")
        atk = resolved
        ignore_effects = "effects" in (atk.text or "").lower() and "isn't affected" in (atk.text or "").lower()
        shielded = (
            foe.active is not None
            and getattr(foe.active, "prevent_attack_damage", False)
            and not ignore_effects
        )

        if me.active.status & ST_CONFUSED:
            if self.rng.random() < 0.5:
                me.active.damage += 30
                self._log(f"{attacker.name} hit itself in confusion")
                self._refresh_last_frame()
                return

        for effect in atk.effects:
            if effect.get("kind") == "coin_whiff" and self.rng.random() < 0.5:
                self._log(f"{attacker.name} used {atk.name} but it did nothing")
                return
            if effect.get("kind") == "require_equal_hands" and len(me.hand) != len(foe.hand):
                self._log(f"{attacker.name} used {atk.name} but it did nothing")
                return
            if effect.get("kind") == "require_opponent_prizes":
                allowed = {int(v) for v in (effect.get("values") or [])}
                if len(foe.prizes) not in allowed:
                    self._log(f"{attacker.name} used {atk.name} but it did nothing")
                    return
            if effect.get("kind") == "discard_defender_tools" and foe.active and foe.active.tool is not None:
                if shielded:
                    self._bump("prevent_attack_effect")
                    continue
                foe.discard.append(foe.active.tool)
                foe.active.tool = None
                self._bump("crushing_short")

        if uses_vstar:
            me.vstar_used = True
            self._bump("vstar_power")

        dmg = self._raw_attack_damage(me, foe, me.active, atk)
        moons = next((e for e in atk.effects if e.get("kind") == "discard_hand_energy_bonus"), None)
        if moons:
            dumped = self._plan_hand_energy_discards(me, foe, me.active, atk)
            for card_i in dumped:
                if card_i in me.hand:
                    me.hand.remove(card_i)
                    me.discard.append(card_i)
            if dumped:
                self._bump("shooting_moons_discard", len(dumped))
                self._log(f"{attacker.name} discards {len(dumped)} Energy from hand")
            dmg = self._raw_attack_damage(me, foe, me.active, atk, extra_discard_n=len(dumped))
        scrap = next((e for e in atk.effects if e.get("kind") == "tools_to_lost_zone_bonus"), None)
        if scrap:
            dumped_tools = self._tools_to_lost_zone(me)
            dmg = self._raw_attack_damage(me, foe, me.active, atk, extra_discard_n=dumped_tools)
            if dumped_tools:
                self._bump("scrap_short", dumped_tools)
                self._log(f"{attacker.name} puts {dumped_tools} Tools in the Lost Zone")
        was_undamaged = foe.active.damage == 0
        self._add_attack_damage(foe, foe.active, dmg, ignore_effects=ignore_effects)
        self._bump("damage_dealt", dmg)
        if dmg > 0 and any(e.get("kind") == "require_equal_hands" for e in atk.effects):
            self._bump("adjusted_horn")
        self._log(f"{attacker.name} used {atk.name} for {dmg} on {defender.name}")
        if any(e.get("kind") == "hand_count_times" for e in atk.effects):
            self._bump("hand_fling")
        if (
            atk.name.lower() == "demolish"
            and self._is_mewtwo(defender)
            and foe.active
            and self._max_hp(foe, foe.active) > foe.active.damage
            and was_undamaged
            and ("transfer_charge" in self.events or "fast_line_7p_belt" in self.events)
        ):
            self._bump("mewtwo_tank_demolish")

        if attacker.name not in me.first_attacks_turn:
            me.first_attacks_turn[attacker.name] = self.turn

        for effect in atk.effects:
            try:
                if (
                    shielded
                    and effect.get("kind") in _EFFECTS_ON_DEFENDER
                    and effect.get("target") != "self"
                ):
                    self._bump("prevent_attack_effect")
                    continue
                if effect.get("kind") == "status":
                    if effect.get("status") == "paralyzed" and any(
                        e.get("kind") == "paralyze_if_extra_energy" for e in atk.effects
                    ):
                        continue
                    need = effect.get("if_opponent_prizes")
                    if need is not None and len(foe.prizes) != int(need):
                        continue
                    if effect.get("coin") and self.rng.random() < 0.5:
                        self._bump(f"status_fail:{attacker.name}:{defender.name}:{effect['status']}")
                        continue
                    if effect.get("target") == "self":
                        target_mon = me.active
                        landed = attacker.name
                    else:
                        target_mon = foe.active
                        landed = defender.name
                    if target_mon is None:
                        continue
                    self._apply_status(target_mon, effect["status"])
                    self._bump(f"status:{attacker.name}:{landed}:{effect['status']}")
                    self._bump(f"status:{effect['status']}")
                elif effect.get("kind") == "heal":
                    me.active.damage = max(0, me.active.damage - int(effect.get("amount") or 0))
                elif effect.get("kind") == "shuffle_hand_then_draw":
                    self._shuffle_hand_into_deck(me)
                    self._draw(me, int(effect.get("amount") or 0))
                    self._bump("eeeeeeek_shuffle")
                elif effect.get("kind") == "draw":
                    self._draw(me, int(effect.get("amount") or 1))
                elif effect.get("kind") == "draw_until_hand":
                    target = int(effect.get("count") or 7)
                    needed = max(0, target - len(me.hand))
                    if needed > 0:
                        self._draw(me, needed)
                        self._bump("grasping_draw")
                        self._log(f"{attacker.name} drew {needed} cards (hand now {len(me.hand)})")
                elif effect.get("kind") == "move_own_energy_to_bench":
                    self._move_own_energy_to_bench(me)
                elif effect.get("kind") == "attach_basic_energy_to_bench":
                    self._attach_basic_energy_from_deck_to_bench(me, int(effect.get("count") or 0))
                elif effect.get("kind") == "call_family":
                    self._call_family(
                        me,
                        who,
                        count=int(effect.get("count") or 1),
                        name=effect.get("name"),
                        pokemon_type=effect.get("pokemon_type"),
                    )
                elif effect.get("kind") == "playground":
                    self._playground(me, foe, who, user_first=bool(effect.get("user_first", True)))
                elif effect.get("kind") == "topdeck_lost_zone" and effect.get("whose") == "opponent":
                    self._topdeck_lost_zone(foe, me)
                elif effect.get("kind") == "move_opponent_energy":
                    self._move_opponent_energy(foe)
                elif effect.get("kind") == "search_item":
                    prefer = ["Ultra Ball", "Poké Ball", "Poke Ball", "Energy Search", "Energy Switch", "Trekking Shoes"]
                    self._search_items(me, count=int(effect.get("count") or 2), prefer_names=prefer)
                elif effect.get("kind") == "swallow_energy":
                    look = int(effect.get("look") or 0)
                    if look > 0:
                        self._swallow_energy(me, look)
                elif effect.get("kind") == "bench_damage_counters":
                    self._bench_damage_counters(foe, int(effect.get("counters") or 1))
                elif effect.get("kind") == "active_damage_counters":
                    self._active_damage_counters(foe, int(effect.get("counters") or 0))
                elif effect.get("kind") == "lock_items":
                    foe.pending_item_lock = True
                    self._bump("itchy_pollen_lock")
                    self._bump(f"itchy_pollen_lock_{who}")
                    self._log(f"{attacker.name} locks Item cards next turn")
                elif effect.get("kind") == "no_retreat_next_turn" and foe.active:
                    foe.active.retreat_locked = True
                    self._bump("retreat_lock")
                    self._log(f"{attacker.name} prevents retreat next turn")
                elif effect.get("kind") == "damage_one_pokemon":
                    self._damage_one_pokemon(
                        me,
                        foe,
                        int(effect.get("amount") or 0),
                        bench_only=bool(effect.get("bench_only")),
                        finisher=atk.name == "Crackling Shot",
                    )
                elif effect.get("kind") == "discard_typed_energy_damage_per_card":
                    self._electro_rain(me, foe, me.active, effect)
                elif effect.get("kind") == "damage_each_with_counters":
                    self._damage_each_with_counters(me, foe, effect)
                elif effect.get("kind") == "damage_n_opponent_pokemon":
                    self._damage_n_opponent_pokemon(me, foe, effect)
                elif effect.get("kind") == "paralyze_if_extra_energy":
                    self._paralyze_if_extra_energy(me, foe, me.active, atk, effect)
                elif effect.get("kind") == "discard_all_typed_energy":
                    self._discard_typed_energy(me, me.active, str(effect.get("energy_type") or ""))
                elif effect.get("kind") == "discard_all_energy":
                    self._discard_all_energy(me, me.active)
                elif effect.get("kind") == "discard_top_attach_energy":
                    self._discard_top_attach_energy(me, me.active, int(effect.get("count") or 0))
                elif effect.get("kind") == "transfer_charge":
                    self._transfer_charge(me, count=int(effect.get("count") or 2))
                elif effect.get("kind") == "attach_typed_energy_from_discard":
                    self._attach_typed_energy_from_discard(
                        me,
                        str(effect.get("energy_type") or "Fighting"),
                        int(effect.get("count") or 3),
                        bench_only=bool(effect.get("bench_only", True)),
                    )
                elif effect.get("kind") == "mill_opponent":
                    count = int(effect.get("count") or 0)
                    if count > 0:
                        self._mill_opponent(me, foe, count)
                elif effect.get("kind") == "devolve_benched":
                    self._time_distortion(me, who)
                elif effect.get("kind") == "coin_mill_opponent":
                    flips = int(effect.get("flips") or 0)
                    per = int(effect.get("per") or 0)
                    heads = self._attack_coin_heads(me, flips)
                    total = heads * per
                    if total > 0:
                        self._mill_opponent(me, foe, total)
                elif effect.get("kind") == "coin_prevent_self_damage_next_turn":
                    heads = self._attack_coin_heads(me, 1) >= 1 and me.active is not None
                    if atk.name.lower() == "dig":
                        self._bump("dig")
                        self._bump(f"dig_{who}")
                        if heads:
                            self._bump("dig_heads")
                            self._bump(f"dig_heads_{who}")
                    elif heads:
                        self._bump("twisting_strike")
                    if heads:
                        me.active.prevent_attack_damage = True
                        self._log(f"{attacker.name} prevents damage and effects of attacks next turn")
                elif effect.get("kind") == "move_all_energy_to_bench":
                    self._move_all_energy_to_bench(me)
                elif effect.get("kind") == "recoil":
                    me.active.damage += int(effect.get("amount") or 0)
                    self._log(f"{attacker.name} takes {int(effect.get('amount') or 0)} recoil")
                elif effect.get("kind") == "energy_attack_lock":
                    foe_who = "b" if who == "a" else "a"
                    self.energy_attack_lock[foe_who] = int(effect.get("max_energy") or 2)
                    self._bump("frigid_fangs_lock")
                    self._log(f"{attacker.name} locks Pokémon with {self.energy_attack_lock[foe_who]} or less Energy")
                elif effect.get("kind") == "recycle_trainer_from_discard":
                    if effect.get("coin") and self.rng.random() < 0.5:
                        self._bump("take_back_tails")
                        continue
                    self._recycle_trainer_from_discard(me)
                elif effect.get("kind") == "disable_attack":
                    self._disable_attack(foe, attacker.name)
                elif effect.get("kind") == "disable_self_attack_next_turn":
                    me.active.disabled_self_pending = atk.name
                    self._bump("disable_self_attack")
                elif effect.get("kind") == "prevent_basic_damage":
                    me.active.prevent_basic_damage = True
                    self._bump("tailspin_away")
                    self._log(f"{attacker.name} prevents damage from Basic Pokémon next turn")
                elif effect.get("kind") == "reduce_damage_next_turn":
                    me.active.reduce_damage_next_turn = int(effect.get("amount") or 0)
                    self._bump("storm_barrier")
                    self._log(
                        f"{attacker.name} takes {me.active.reduce_damage_next_turn} less damage from attacks next turn"
                    )
                elif effect.get("kind") == "set_defender_weakness":
                    if foe.active:
                        wtype = str(effect.get("weakness") or "Colorless")
                        printed = foe.card(foe.active.card_i).weaknesses or []
                        value = (printed[0].get("value") if printed else "×2") or "×2"
                        foe.active.weakness_override = {"type": wtype, "value": value}
                        foe.active.weakness_override_expires = (self.turn + 2, who)
                        self._bump("now_youre_in_my_power")
                        self._log(f"{attacker.name} sets {foe.card(foe.active.card_i).name} Weakness to {wtype}")
                elif effect.get("kind") == "discard_energy":
                    self._discard_attack_energy(me, me.active, int(effect.get("count") or 1))
                elif effect.get("kind") == "move_psychic_energy":
                    self._move_psychic_energy(me, me.active)
                elif effect.get("kind") == "switch_with_benched":
                    self._switch_with_benched(me)
                elif effect.get("kind") == "return_self_to_hand":
                    self._return_active_to_hand(me)
                elif effect.get("kind") == "may_discard_stadium":
                    if self.stadium_name:
                        self._bump("discard_stadium")
                        stadium_frame = len(self.frames)
                        self._log(f"{attacker.name} discards Stadium {self.stadium_name}")
                        self._clear_stadium()
                        if self.trace_on and stadium_frame < len(self.frames):
                            frame = self.frames[stadium_frame]
                            frame.update(
                                self._frame_snapshot(
                                    str(frame.get("log") or ""),
                                    int(frame.get("log_index", -1)),
                                )
                            )
                elif effect.get("kind") == "shuffle_self_into_deck":
                    if len(me.in_play()) >= 2:
                        self._shuffle_mon_into_deck(me, me.active)
                        self._bump("aqua_return")
                elif effect.get("kind") == "recycle_energy_from_discard":
                    self._recycle_energy_from_discard(me, int(effect.get("count") or 2))
                elif effect.get("kind") == "evolve_from_deck":
                    self._evolve_from_deck(me, foe, who)
                elif effect.get("kind") == "self_bench_damage":
                    self._self_bench_damage(me, int(effect.get("amount") or 0))
                elif effect.get("kind") == "move_opp_active_energy_to_bench":
                    self._move_opp_active_energy_to_bench(foe)
                elif effect.get("kind") == "take_prizes_if_hand":
                    need = int(effect.get("hand") or 0)
                    n = int(effect.get("prizes") or 0)
                    if len(me.hand) == need and n > 0:
                        got = self._take_prizes(me, n)
                        self._bump("celebration", got)
                        self._bump("take_prizes_if_hand", got)
                        self._log(f"{attacker.name} Celebration takes {got} Prize cards")
                        if effect.get("shuffle_hand"):
                            self._shuffle_hand_into_deck(me)
                        if me.prizes_taken >= self.rules.prize_count or not me.prizes:
                            self.winner, self.reason = who, "took all prize cards"
                elif effect.get("kind") == "recycle_items_from_discard":
                    self._recycle_items_from_discard(me, int(effect.get("count") or 0))
            finally:
                self._refresh_last_frame()

    def _topdeck_lost_zone(self, owner: Player, actor: Player) -> None:
        """Sleepy Lost: the top card of that deck goes to the Lost Zone."""
        if not owner.deck:
            self._bump("sleepy_lost_miss")
            return
        card_i = owner.deck.pop(0)
        owner.lost_zone.append(card_i)
        self._bump("sleepy_lost")
        self._bump("sleepy_lost_" + ("a" if actor.name == "A" else "b"))
        self._log(f"{actor.name} puts {owner.card(card_i).name} in the Lost Zone")

    def _move_opponent_energy(self, foe: Player) -> None:
        """Energy Antics. Strip the Active attacker onto a Benched Pokémon when we can."""
        mons = [mon for mon in foe.in_play()]
        if len(mons) < 2:
            self._bump("energy_antics_fail")
            return
        options: list[tuple[int, Pokemon, Pokemon]] = []
        for src in mons:
            if not src.energy:
                continue
            for dst in mons:
                if dst is src:
                    continue
                score = 0
                if src is foe.active:
                    score += 10
                if dst is not foe.active:
                    score += 4
                else:
                    score -= 6
                options.append((score, src, dst))
        if not options:
            self._bump("energy_antics_fail")
            return
        options.sort(key=lambda item: item[0], reverse=True)
        _, src, dst = options[0]
        energy_i = src.energy.pop(0)
        dst.energy.append(energy_i)
        self._bump("energy_antics")
        self._log(
            f"{foe.name} moves {foe.card(energy_i).name} from "
            f"{foe.card(src.card_i).name} to {foe.card(dst.card_i).name}"
        )

    def _mill_opponent(self, me: Player, foe: Player, count: int = 1) -> int:
        milled = 0
        for _ in range(max(1, count)):
            if not foe.deck:
                break
            card_i = foe.deck.pop(0)
            self._place_discarded(foe, card_i)
            milled += 1
            self._bump("mill_opponent")
            self._log(f"{me.name} mills {foe.card(card_i).name} from {foe.name}'s deck")
        if milled:
            self._bump("mill_attack")
        return milled

    def _flip_coins(self, n: int) -> int:
        heads = 0
        for _ in range(max(0, n)):
            if self.rng.random() < 0.5:
                heads += 1
        return heads

    def _victory_star_ready(self, me: Player) -> bool:
        if me.victory_star_used:
            return False
        for mon in me.in_play():
            if self._abilities_suppressed(me, mon):
                continue
            for abi in me.card(mon.card_i).abilities:
                if any(
                    eff.get("kind") == "reflip_attack_coins" and eff.get("limit_name") == "victory star"
                    for eff in self._ability_effects(abi)
                ):
                    return True
        return False

    def _glimwood_ready(self, me: Player) -> bool:
        if me.glimwood_used:
            return False
        return any(
            eff.get("kind") == "reflip_attack_coins" and eff.get("each_player")
            for eff in (self.stadium_effects or [])
        )

    def _attack_coin_heads(self, me: Player, flips: int) -> int:
        """Flip the attack's coins. One optional reflip, Victory Star before Glimwood.

        Strategies with reflip_heads_at_most left unset decline the optional reflip,
        so other decks keep the same coin stream. Handiwork is not an attack and
        does not call this.
        """
        heads = self._flip_coins(flips)
        who = "a" if me.name == "A" else "b"
        limit = getattr(self.strats[who], "reflip_heads_at_most", None)
        if limit is None or heads > int(limit):
            return heads
        if self._victory_star_ready(me):
            me.victory_star_used = True
            self._bump("victory_star_reflip")
            self._log("Victory Star reflip")
            return self._flip_coins(flips)
        if self._glimwood_ready(me):
            me.glimwood_used = True
            self._bump("glimwood_reflip")
            self._log("Glimwood Tangle reflip")
            return self._flip_coins(flips)
        return heads

    def _nz_prevents_damage(self, attacker: Card, defender: Card) -> bool:
        if not any(
            eff.get("kind") == "prevent_ex_v_damage_no_rule_box" for eff in (self.stadium_effects or [])
        ):
            return False
        if self._has_rule_box(defender):
            return False
        return self._is_ex_or_v(attacker)

    def _is_ex_or_v(self, card: Card) -> bool:
        """Pokémon ex and Pokémon V, including VSTAR and VMAX. Pokémon-GX is not named."""
        name = (card.name or "").lower().rstrip()
        if name.endswith(" ex") or name.endswith("-ex"):
            return True
        if name.endswith(" v") or name.endswith(" vstar") or name.endswith(" vmax"):
            return True
        if " vstar" in name or " vmax" in name:
            return True
        return False

    def _basic_attack_cost_more(self, me: Player, mon: Pokemon) -> int:
        if not me.card(mon.card_i).is_basic:
            return 0
        extra = 0
        for eff in self.stadium_effects or []:
            if eff.get("kind") == "stadium_basic_attack_cost_more":
                extra += int(eff.get("colorless") or 0)
        return extra

    def _cannot_leave_discard(self, card: Card) -> bool:
        return any(
            eff.get("kind") == "cannot_leave_discard" for eff in parse_ability_effects(card.text or "")
        )

    def _move_all_energy_to_bench(self, me: Player) -> None:
        if not me.active or not me.active.energy or not me.bench:
            return
        who = "a" if me.name == "A" else "b"
        dest = me.bench[0]
        if self.strats[who].name == "mill":
            for mon in me.bench:
                if me.card(mon.card_i).name.lower() == "wugtrio":
                    dest = mon
                    break
        dest.energy.extend(me.active.energy)
        me.active.energy.clear()
        self._bump("stored_power")
        self._log(f"{me.name} moves Energy to {me.card(dest.card_i).name}")

    def _dawn_prefer(self, me: Player, who: str, stage: str) -> list[str]:
        if self.strats[who].name == "roast":
            if stage == "basic":
                return ["Pichu", "Litwick", "Celebi ◇", "Cleffa"]
            if stage == "stage1":
                return ["Lampent"]
            return ["Chandelure"]
        return list(self.strats[who].search_aces)

    def _dawn(self, me: Player, who: str) -> None:
        """One Basic, one Stage 1, and one Stage 2 from the deck into the hand.

        A stage the deck does not have is skipped. The cards are not played.
        """
        found: list[str] = []
        slots = (
            ("basic", lambda c: c.is_pokemon and c.is_basic),
            ("stage1", lambda c: c.is_pokemon and self._stage_token(c.stage or "") == "stage1"),
            ("stage2", lambda c: c.is_pokemon and self._stage_token(c.stage or "") == "stage2"),
        )
        for stage, pred in slots:
            card_i = self._search(me, pred, prefer=self._dawn_prefer(me, who, stage), source="dawn")
            if card_i is not None:
                found.append(me.card(card_i).name)
        if found:
            self._bump("dawn")
            self._bump("dawn_cards", len(found))
            self._log(f"{me.name} Dawn finds {', '.join(found)}")
        else:
            self._bump("dawn_miss")

    def _is_evolution_pokemon(self, card: Card) -> bool:
        return bool(card.is_pokemon and card.evolves_from)

    def _evolution_incense(self, me: Player, who: str, count: int) -> None:
        """Each printed search takes one Evolution Pokémon into the hand."""
        found: list[str] = []
        for _ in range(max(0, count)):
            chosen: str | None = None
            if self.strats[who].name == "roast":
                chosen = self._roast_incense_choice(me)
                prefer = [chosen] if chosen else ["Chandelure", "Lampent"]
            else:
                prefer = list(self.strats[who].search_aces)

            def pred(card: Card, chosen: str | None = chosen) -> bool:
                if not self._is_evolution_pokemon(card):
                    return False
                if not chosen:
                    return True
                return card.name.lower() == chosen.lower()

            card_i = self._search(
                me,
                pred,
                prefer=prefer,
                source="evolution incense",
            )
            if card_i is None:
                break
            found.append(me.card(card_i).name)
        if found:
            self._bump("evolution_incense")
            self._bump("evolution_incense_cards", len(found))
            self._log(f"{me.name} Evolution Incense finds {', '.join(found)}")
        else:
            self._bump("evolution_incense_miss")

    def _hyper_aroma(self, me: Player, who: str, count: int) -> None:
        """Up to the printed number of Stage 1 Pokémon. Roast takes Lampent for the four lines."""
        found: list[str] = []
        for _ in range(max(0, count)):
            roast = self.strats[who].name == "roast"
            if roast and self._roast_lampent_short(me) <= 0:
                break
            prefer = ["Lampent"] if roast else list(self.strats[who].search_aces)

            def pred(card: Card, roast: bool = roast) -> bool:
                if not card.is_pokemon or self._stage_token(card.stage) != "stage1":
                    return False
                if roast:
                    return card.name.lower() == "lampent"
                return True

            card_i = self._search(me, pred, prefer=prefer, source="hyper aroma")
            if card_i is None:
                break
            found.append(me.card(card_i).name)
        if found:
            self._bump("hyper_aroma")
            self._bump("hyper_aroma_cards", len(found))
            self._log(f"{me.name} Hyper Aroma finds {', '.join(found)}")
        else:
            self._bump("hyper_aroma_miss")

    def _roast_jacq(self, me: Player, who: str) -> None:
        """Up to 2 Evolution Pokémon. Each pick is chosen after the previous one is in hand.

        The live search passes an empty taken map. _search has already moved the
        earlier pick into the hand, so counting it again would skip a second Lampent.
        """
        found: list[str] = []
        for _ in range(2):
            choice = self._roast_jacq_choice(me, who, {})
            if not choice:
                break
            card_i = self._search(
                me,
                lambda c, choice=choice: self._is_evolution_pokemon(c) and c.name.lower() == choice.lower(),
                prefer=[choice],
                source="jacq",
            )
            if card_i is None:
                break
            found.append(me.card(card_i).name)
        if found:
            self._bump("jacq")
            self._bump("jacq_cards", len(found))
            self._log(f"{me.name} Jacq finds {', '.join(found)}")
        else:
            self._bump("jacq_miss")

    def _level_ball(self, me: Player, who: str, max_hp: int) -> None:
        if max_hp <= 0:
            return
        # Playground benches Basics from the deck after trainers. A certain
        # Playground keeps those Basics there and takes a Stage 1 instead.
        stage1 = self.strats[who].name == "roast" and self._roast_wants_playground(me, who)

        def pred(card: Card) -> bool:
            if not card.is_pokemon or not (0 < (card.hp or 0) <= max_hp):
                return False
            if stage1 and self._stage_token(card.stage) != "stage1":
                return False
            return True

        prefer = ["Lampent"] if stage1 else self._pokemon_search_prefer(me, who)
        if self.strats[who].name == "doll":
            only = doll_ai.level_ball_name(self, me)
            if only:
                prefer = [only]
        elif self.strats[who].name == "mill" and self._mill_veil_package(me):
            # Poffin and Nest bench Manaphy and Cleffa. This search keeps the line.
            prefer = [name for name in prefer if name.lower() not in {"manaphy", "cleffa"}]
        found = self._search(me, pred, prefer=prefer, n=1, source="level ball")
        if found:
            self._bump("level_ball")
            self._log(f"{me.name} Level Ball finds {me.card(found).name}")

    def _hisuian_heavy_ball(self, me: Player, who: str, card_i: int | None) -> None:
        """Face-down prizes only. A revealed Basic swaps with this card; a miss discards it.

        The play path has already put the Item in the discard. A hit pulls it
        back out and leaves it face-down in that prize slot. Prizes are shuffled
        either way, which is the last sentence of the card.
        """
        chosen = self._heavy_ball_basic(me, who)
        if chosen is not None and chosen in me.prizes and card_i is not None:
            me.prizes.remove(chosen)
            me.hand.append(chosen)
            for zone in (me.discard, me.hand, me.deck, me.lost_zone):
                if card_i in zone:
                    zone.remove(card_i)
                    break
            me.prizes.append(card_i)
            self._bump("hisuian_heavy_ball")
            self._log(f"{me.name} Hisuian Heavy Ball takes {me.card(chosen).name}")
        elif card_i is not None and card_i not in me.discard and card_i not in me.prizes:
            if card_i in me.hand:
                me.hand.remove(card_i)
            elif card_i in me.deck:
                me.deck.remove(card_i)
            me.discard.append(card_i)
            self._bump("hisuian_heavy_ball_miss")
        else:
            self._bump("hisuian_heavy_ball_miss")
        self.rng.shuffle(me.prizes)

    def _gladion(
        self,
        me: Player,
        who: str,
        card_i: int | None,
        eff: dict,
        played_from_hand: bool,
    ) -> None:
        """Put the printed count of prizes into the hand, then shuffle this card into the rest.

        The count is the effect dict. The last sentence does nothing when this card
        was not played from the hand. Doll's score picks which prize; the same turn
        plays whatever came to the hand.
        """
        side = me.name.lower()
        if eff.get("from_hand_only") and not played_from_hand:
            self._bump("gladion_not_from_hand")
            self._bump(f"gladion_not_from_hand_{side}")
            return
        count = int(eff.get("count") or 0)
        foe = self.players["b" if who == "a" else "a"]

        def _miss() -> None:
            self._bump("gladion_miss")
            self._bump(f"gladion_miss_{side}")

        if count <= 0 or card_i is None:
            _miss()
            return
        # This card is already in the discard. It leaves for the Prize cards
        # after the choice, so it is not a Puzzle of Time target.
        stashed = card_i in me.discard
        if stashed:
            me.discard.remove(card_i)
        picked: list[int] = []
        for _ in range(count):
            choice = doll_ai.gladion_prize(self, me, foe)
            if choice is None or choice not in me.prizes:
                break
            me.prizes.remove(choice)
            me.hand.append(choice)
            picked.append(choice)
        if stashed:
            me.discard.append(card_i)
        if len(picked) < count:
            for choice in picked:
                if choice in me.hand:
                    me.hand.remove(choice)
                me.prizes.append(choice)
            _miss()
            return
        for zone in (me.discard, me.hand, me.deck, me.lost_zone):
            if card_i in zone:
                zone.remove(card_i)
                break
        else:
            for choice in picked:
                if choice in me.hand:
                    me.hand.remove(choice)
                me.prizes.append(choice)
            _miss()
            return
        me.prizes.append(card_i)
        self.rng.shuffle(me.prizes)
        self._bump("gladion")
        self._bump(f"gladion_{side}")
        names = []
        for choice in picked:
            name = me.card(choice).name
            names.append(name)
            self._bump(f"gladion_into_{side}:{name}")
        self._log(f"{me.name} Gladion takes {', '.join(names)}")
        # The trainer loop is still going. Bench a Basic now, while the spot
        # this choice required is still open.
        strat = self.strats[who]
        for choice in picked:
            if choice not in me.hand:
                continue
            card = me.card(choice)
            if not self._is_playable_pokemon(card) or not self._wants_in_play(me, card, strat):
                continue
            if me.active is None:
                me.hand.remove(choice)
                me.active = Pokemon(card_i=choice, played_turn=self.turn)
                self._bump(f"saw_play:{card.name}")
                self._log(f"{me.name} promotes {card.name}")
            elif self._bench_room_for(me, card):
                me.hand.remove(choice)
                me.bench.append(Pokemon(card_i=choice, played_turn=self.turn))
                self._bump(f"saw_play:{card.name}")
                self._log(f"{me.name} benches {card.name}")
                self._on_benched(me, me.bench[-1], from_hand=True)

    def _heavy_ball_basic(self, me: Player, who: str) -> int | None:
        if self.strats[who].name == "roast":
            best = self._roast_heavy_best(me)
            return best[0] if best else None
        basics = [i for i in me.prizes if me.card(i).is_basic and me.card(i).is_pokemon]
        if not basics:
            return None
        prefer = [name.lower() for name in self._pokemon_search_prefer(me, who)]

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            return prefer.index(name) if name in prefer else len(prefer)

        basics.sort(key=rank)
        return basics[0]

    def _look_opp_discard_items(self, me: Player, foe: Player, look: int) -> None:
        n = min(int(look), len(foe.deck))
        if n <= 0:
            self._bump("sisters_miss")
            return
        top = [foe.deck.pop(0) for _ in range(n)]
        rest: list[int] = []
        discarded: list[int] = []
        for card_i in top:
            card = foe.card(card_i)
            if card.is_item:
                foe.discard.append(card_i)
                discarded.append(card_i)
                self._bump("sisters_item")
            else:
                rest.append(card_i)
        foe.deck.extend(rest)
        self.rng.shuffle(foe.deck)
        for card_i in discarded:
            self._log(f"{me.name} discards {foe.card(card_i).name}")
        self._bump("miss_fortune_sisters")
        if not discarded:
            self._bump("sisters_miss")

    def _coin_search_basic_to_hand(self, me: Player, who: str, eff: dict) -> None:
        """Dual Ball: one Basic into the hand for each heads, then one shuffle.

        The printed line does not rank the Basics. This deck's search order does,
        and it has to beat attack-damage scoring or Latias ex comes out first.
        """
        heads = self._flip_coins(int(eff.get("flips") or 0))
        exclude_baby = bool(eff.get("exclude_baby"))
        self._bump("dual_ball")
        self._bump(f"dual_ball_{me.name.lower()}")
        found = 0
        for _ in range(heads):
            card_i = self._take_ranked_basic(me, who, exclude_baby)
            if card_i is None:
                break
            found += 1
            name = me.card(card_i).name
            self._bump("dual_ball_basic")
            self._bump(f"dual_ball_basic_{me.name.lower()}")
            self._bump(f"tutor:{name}")
            self._bump("tutor:" + name + ":dual ball")
            self._bump(f"tutor_{me.name.lower()}:{name}:dual ball")
            self._log(f"{me.name} Dual Ball takes {name}")
        shuffle = str(eff.get("shuffle") or "after")
        if shuffle == "after" or (shuffle == "if_found" and found):
            self.rng.shuffle(me.deck)

    def _take_ranked_basic(self, me: Player, who: str, exclude_baby: bool) -> int | None:
        prefer = [name.lower() for name in self._pokemon_search_prefer(me, who)]
        ranked: list[tuple[int, int, int]] = []
        for idx, card_i in enumerate(me.deck):
            card = me.card(card_i)
            if not card.is_basic:
                continue
            if exclude_baby and (card.stage or "").lower() == "baby":
                continue
            name = card.name.lower()
            rank = prefer.index(name) if name in prefer else len(prefer)
            ranked.append((rank, idx, card_i))
        if not ranked:
            return None
        _, _, card_i = min(ranked)
        me.deck.pop(me.deck.index(card_i))
        me.hand.append(card_i)
        return card_i

    def _coin_mill_top(self, me: Player, foe: Player, flips: int, per: int) -> None:
        """Handiwork flips its own coins. Victory Star and Glimwood do not reflip them."""
        heads = self._flip_coins(flips)
        total = heads * per
        if total <= 0:
            self._bump("handiwork_tails")
            return
        self._mill_opponent(me, foe, total)
        self._bump("handiwork", heads)

    def _burst_energy_in_hand(self, me: Player) -> bool:
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_energy:
                continue
            kinds = {e.get("kind") for e in parse_energy_effects(card.text or "")}
            if "discard_attached_end_of_turn" in kinds or "provides_any_when" in kinds:
                return True
        return False

    def _mill_undersea(self, card: Card):
        for atk in card.attacks:
            if any(e.get("kind") == "coin_mill_opponent" for e in atk.effects):
                return atk
        return None

    def _proxy_effect(self, card: Card) -> dict | None:
        text = card.text or ""
        if "as if" not in text.lower():
            return None
        for eff in parse_trainer_effects(text):
            if eff.get("kind") == "play_as_pokemon":
                return eff
        return None

    def _no_prize_proxy(self, card: Card) -> bool:
        eff = self._proxy_effect(card)
        return bool(eff and eff.get("no_prize"))

    def _setup_proxy(self, card: Card) -> bool:
        eff = self._proxy_effect(card)
        return bool(eff and eff.get("setup_only") and eff.get("no_prize"))

    def _proxy_cant_retreat(self, card: Card) -> bool:
        eff = self._proxy_effect(card)
        return bool(eff and eff.get("cant_retreat"))

    def _proxy_hp(self, card: Card) -> int:
        eff = self._proxy_effect(card)
        if eff and eff.get("hp"):
            return int(eff["hp"])
        return card.hp or 0

    def _put_proxy_in_play(self, me: Player, card_i: int) -> bool:
        if me.active is None:
            me.active = Pokemon(card_i=card_i, played_turn=self.turn)
            return True
        if len(me.bench) >= self._bench_limit(me):
            return False
        mon = Pokemon(card_i=card_i, played_turn=self.turn)
        me.bench.append(mon)
        return True

    def _setup_bench_hold(self, player: Player) -> int:
        """Bench spots kept for setup-only proxies still in hand."""
        held = sum(1 for i in player.hand if self._setup_proxy(player.card(i)))
        return min(held, self._bench_limit(player))

    def _place_setup_proxy(self, player: Player) -> None:
        """Bench every setup-only proxy in hand that fits. Setup is the only time they enter."""
        while len(player.bench) < self._bench_limit(player):
            proxies = [i for i in player.hand if self._setup_proxy(player.card(i))]
            if not proxies:
                return
            card_i = max(proxies, key=lambda i: self._proxy_hp(player.card(i)))
            player.hand.remove(card_i)
            player.bench.append(Pokemon(card_i=card_i, played_turn=0))
            self._bump(f"saw_play:{player.card(card_i).name}")
            self._bump("proxy_setup")

    def _fill_active(self, me: Player) -> None:
        if me.active is not None or not me.bench:
            if me.active is not None:
                self._promote_paint_from = None
            return
        who = "a" if me.name == "A" else "b"
        idx = self._promote_idx(me, who)
        me.active = me.bench.pop(idx)
        self._paint_promoted_active(me)

    def _remove_proxy(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        eff = self._proxy_effect(card)
        if not eff:
            return False
        if eff.get("tuck_bottom"):
            if eff.get("active_only_tuck") and me.active is not mon:
                return False
        elif not eff.get("may_discard"):
            return False
        attached = self._detach_cards(mon)
        if eff.get("tuck_bottom"):
            me.discard.extend(attached)
            me.deck.insert(0, mon.card_i)
            self._bump("proxy_tuck")
        else:
            me.discard.append(mon.card_i)
            me.discard.extend(attached)
            self._bump("proxy_discard")
        self._unseat_mon(me, mon)
        if eff.get("tuck_bottom"):
            self._log(f"{me.name} puts {card.name} on the bottom of the deck")
        else:
            self._log(f"{me.name} discards {card.name}")
        self._fill_active(me)
        self._refresh_last_frame()
        return True

    def _bench_proxy_idx(self, me: Player) -> int | None:
        best: tuple[int, int] | None = None
        for idx, mon in enumerate(me.bench):
            card = me.card(mon.card_i)
            if not self._no_prize_proxy(card):
                continue
            rank = self._proxy_hp(card) - mon.damage
            if best is None or rank > best[0]:
                best = (rank, idx)
        return None if best is None else best[1]

    def _count_no_prize_proxies(self, me: Player) -> int:
        return sum(1 for mon in me.in_play() if self._no_prize_proxy(me.card(mon.card_i)))

    def _hand_has_playable_proxy(self, me: Player) -> bool:
        for card_i in me.hand:
            eff = self._proxy_effect(me.card(card_i))
            if eff and eff.get("no_prize") and not eff.get("setup_only"):
                return True
        return False

    def _proxy_available(self, me: Player) -> bool:
        if self._bench_proxy_idx(me) is not None:
            return True
        if me.active and self._no_prize_proxy(me.card(me.active.card_i)):
            return True
        return self._hand_has_playable_proxy(me)

    def _mill_can_bring_proxy_up(self, me: Player) -> bool:
        if me.active is None:
            return True
        if self._mill_can_retreat(me):
            return True
        return any(me.card(i).name.lower() == "switch" for i in me.hand)

    def _mill_active_would_die(self, me: Player, foe: Player) -> bool:
        if not me.active:
            return False
        self._next_turn_damage_cache = None
        remaining = self._max_hp(me, me.active) - me.active.damage
        return self._next_turn_damage(foe, me) >= remaining > 0

    def _mill_should_stall(self, me: Player, foe: Player) -> bool:
        """Spend this attack so a no-Prize body takes the Knock Out instead."""
        if not me.active:
            return False
        card = me.card(me.active.card_i)
        if self._no_prize_proxy(card) or self._prizes_for_ko(card) <= 0:
            return False
        if len(foe.deck) <= 9 or not self._mill_active_would_die(me, foe):
            return False
        if not self._proxy_available(me):
            return False
        if len(foe.prizes) <= self._prizes_for_ko(card):
            return True
        if len(foe.prizes) < len(me.prizes):
            return True
        line = sum(
            1
            for mon in me.in_play()
            if me.card(mon.card_i).name.lower() in {"wiglett", "wugtrio"}
        )
        return line <= 1

    def _mill_ready_line(self, me: Player) -> list[Pokemon]:
        return [
            mon
            for mon in me.bench
            if me.card(mon.card_i).name.lower() == "wugtrio" and self._mill_can_pay(me, mon)
        ]

    def _mill_release_proxy(self, me: Player, foe: Player) -> bool:
        """Tuck or discard the Active doll when a Wugtrio can attack and live."""
        if not me.active or not self._no_prize_proxy(me.card(me.active.card_i)):
            return False
        ready = self._mill_ready_line(me)
        if not ready:
            return False
        if len(foe.deck) <= 9:
            return True
        self._next_turn_damage_cache = None
        threat = self._next_turn_damage(foe, me)
        return any(threat < self._max_hp(me, mon) - mon.damage for mon in ready)

    def _mill_proxy_turn(self, me: Player, foe: Player) -> None:
        if not me.active or not self._no_prize_proxy(me.card(me.active.card_i)):
            return
        self._next_turn_damage_cache = None
        if self._mill_release_proxy(me, foe):
            self._remove_proxy(me, me.active)
            return
        self._bump("proxy_hold")

    def _mill_promote_rank(self, player: Player, mon: Pokemon) -> float:
        card = player.card(mon.card_i)
        name = card.name.lower()
        if name == "wugtrio" and self._mill_can_pay(player, mon):
            return 0
        if self._prints_eeeeeeek(card) and self._mill_wants_eeeeeeek(player):
            return 1.5
        if name == "wugtrio":
            return 1
        if name == "wiglett":
            return 2
        if self._sweet_face(card):
            return 3
        if self._no_prize_proxy(card):
            return 4
        if name == "victini":
            return 5
        return 6

    def _mill_proxy_play_score(self, me: Player, foe: Player, card: Card) -> float:
        eff = self._proxy_effect(card) or {}
        if eff.get("setup_only") or not eff.get("no_prize"):
            return -20
        slots = self._bench_limit(me) - len(me.bench)
        if me.active is not None and slots <= 0:
            return -8
        hp = self._proxy_hp(card)
        spread = not self._mill_wall_match(me)
        stall = self._mill_should_stall(me, foe)
        if spread and hp <= 60:
            if stall and self._count_no_prize_proxies(me) == 0 and self._mill_can_bring_proxy_up(me):
                return 26
            return -8
        if stall and self._count_no_prize_proxies(me) == 0:
            return 22
        if self._count_no_prize_proxies(me) >= 1:
            return -4
        wiglett_out = any(me.card(m.card_i).name.lower() == "wiglett" for m in me.in_play())
        wiglett_hand = any(me.card(i).name.lower() == "wiglett" for i in me.hand)
        if not wiglett_out and wiglett_hand and slots <= 1:
            return -4
        return 6

    def _mill_can_pay(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = self._mill_undersea(card)
        if atk is None:
            return False
        return can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk))

    def _mill_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        unpaid = [
            mon
            for mon in me.in_play()
            if me.card(mon.card_i).name.lower() == "wugtrio" and not self._mill_can_pay(me, mon)
        ]
        if me.active in unpaid:
            return me.active
        if unpaid:
            return unpaid[0]
        # The wall stalls in front. Energy lands on the line that will mill.
        active_card = me.card(me.active.card_i)
        if self._sweet_face(active_card) or self._no_prize_proxy(active_card):
            prep = [
                mon
                for mon in me.bench
                if me.card(mon.card_i).name.lower() in {"wiglett", "wugtrio"}
            ]
            if prep:
                # Stack onto one Pokémon. Spreading one Energy each never pays Undersea.
                return max(
                    prep,
                    key=lambda mon: (
                        1 if me.card(mon.card_i).name.lower() == "wugtrio" else 0,
                        len(mon.energy),
                    ),
                )
        return me.active

    def _mill_hand_completes(self, me: Player, mon: Pokemon) -> bool:
        """True when Undersea is paid, or one Energy still in hand would pay it."""
        if self._mill_can_pay(me, mon):
            return True
        if me.energy_attached:
            return False
        atk = self._mill_undersea(me.card(mon.card_i))
        if atk is None:
            return False
        cost = self._attack_cost(me, mon, atk)
        pool = self._energy_pool(me, mon)
        behind, host = self._energy_context(me, mon)
        for card_i in me.hand:
            if not me.card(card_i).is_energy:
                continue
            units = energy_provided(me.card(card_i), prizes_behind=behind, host=host)
            if can_pay_energy(pool + units, cost):
                return True
        return False

    def _mill_can_retreat(self, me: Player) -> bool:
        if not me.active or me.retreated or me.active.retreat_locked:
            return False
        if self._proxy_cant_retreat(me.card(me.active.card_i)):
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        return len(me.active.energy) >= self._retreat_cost(me, me.active)

    def _mill_can_attack_turn(self, me: Player) -> bool:
        """Playground is an attack. The first player cannot use it on turn 1."""
        who = "a" if me.name == "A" else "b"
        return not (self.turn == 1 and who == self.first and self.rules.first_player_no_attack)

    def _mill_hide_idx(self, me: Player) -> int | None:
        """A Basic to stand in front until a Sweet Sleeping Face can attack."""
        best: tuple[tuple[int, int], int] | None = None
        for idx, mon in enumerate(me.bench):
            card = me.card(mon.card_i)
            if not card.is_basic or self._sweet_face(card):
                continue
            rank = (card.hp or 0, 1 if card.name.lower() == "wiglett" else 0)
            if best is None or rank > best[0]:
                best = (rank, idx)
        return None if best is None else best[1]

    def _mill_wall_match(self, player: Player) -> bool:
        """Bench counters and spread make a 30 HP wall into prize cards."""
        return self._foe_strat_name(player) not in {"phantom", "starmie", "nuzzle"}

    def _mill_veil_package(self, me: Player) -> bool:
        """This 60 contains Manaphy or Eeeeeeek Cleffa."""
        return self._deck_has(me, "manaphy") or self._deck_has(me, "cleffa")

    def _attack_places_bench_counters(self, atk) -> bool:
        effects = parse_effects(atk.text or "", str(atk.damage or ""))
        return any(effect.get("kind") == "bench_damage_counters" for effect in effects)

    def _foe_places_bench_counters(self, me: Player) -> bool:
        """An opposing attack places damage counters on Benched Pokémon.

        Wave Veil prevents damage from attacks. It does not stop this sentence.
        """
        for card in self._foe_card_list(me):
            if not card.is_pokemon:
                continue
            if any(self._attack_places_bench_counters(atk) for atk in card.attacks):
                return True
        return False

    def _mill_cleffa_in_play(self, me: Player) -> bool:
        return any(self._prints_eeeeeeek(me.card(mon.card_i)) for mon in me.in_play())

    def _mill_cleffa_safe(self, me: Player) -> bool:
        """One Eeeeeeek Cleffa can sit on the bench.

        Wall matches already bench a 30 HP face. Bench-damage attacks become safe
        once Wave Veil is in play. Phantom Dive and Spooky Balloon place counters,
        and those matches leave Cleffa in the deck even with Manaphy out.
        """
        if self._foe_places_bench_counters(me):
            return False
        if self._mill_wall_match(me):
            return True
        return self._count_named_in_play(me, "Manaphy") >= 1

    def _mill_cleffa_pending(self, me: Player) -> bool:
        """Cleffa is still in the deck and would be benched by Poffin or Nest Ball."""
        if not self._mill_veil_package(me) or not self._mill_cleffa_safe(me):
            return False
        if self._mill_cleffa_in_play(me):
            return False
        if any(self._prints_eeeeeeek(me.card(i)) for i in me.hand):
            return False
        return any(self._prints_eeeeeeek(me.card(i)) for i in me.deck)

    def _mill_shield_needed(self, me: Player) -> bool:
        """Wave Veil is missing and an opposing attack can damage the bench."""
        return self._mill_veil_package(me) and self._mew_wants_manaphy(me)

    def _mill_bench_search_score(self, me: Player, card: Card) -> float:
        """Poffin and Nest Ball order once this list runs Manaphy or Cleffa.

        Called again for each body, so the second Poffin target sees the Manaphy
        this Item just benched. Wugtrio stays on Level Ball: it is not a Basic.
        """
        name = card.name.lower()
        if name == "manaphy" and self._mew_wants_manaphy(me):
            return 100
        if self._prints_playground(card) and self._mill_wall_match(me):
            have_play = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
                self._prints_playground(me.card(i)) for i in me.hand
            )
            if not have_play:
                return 90
        if self._prints_eeeeeeek(card) and self._mill_cleffa_safe(me):
            have_cleffa = self._mill_cleffa_in_play(me) or any(
                self._prints_eeeeeeek(me.card(i)) for i in me.hand
            )
            if not have_cleffa:
                return 80
        if name == "wiglett":
            have_wiglett = any(me.card(mon.card_i).name.lower() == "wiglett" for mon in me.in_play()) or any(
                me.card(i).name.lower() == "wiglett" for i in me.hand
            )
            return 70 if not have_wiglett else 40
        if self._sweet_face(card) and self._mill_wall_match(me):
            faces = sum(
                1
                for mon in me.in_play()
                if self._sweet_face(me.card(mon.card_i)) and not self._prints_eeeeeeek(me.card(mon.card_i))
            )
            faces += sum(
                1
                for i in me.hand
                if self._sweet_face(me.card(i)) and not self._prints_eeeeeeek(me.card(i))
            )
            if faces < 1:
                return 60
        if name == "victini" and self._count_named_in_play(me, "Victini") < 1 and not any(
            me.card(i).name.lower() == "victini" for i in me.hand
        ):
            return 30
        if self._sleepy_voice_card(card):
            # After the first Wiglett and the wall. Ahead of a second Wiglett.
            have = self._count_named_in_play(me, card.name) >= 1 or any(
                self._sleepy_voice_card(me.card(i)) for i in me.hand
            )
            if have:
                return 10
            wiglett = any(me.card(mon.card_i).name.lower() == "wiglett" for mon in me.in_play()) or any(
                me.card(i).name.lower() == "wiglett" for i in me.hand
            )
            return 50 if wiglett else 20
        return 10

    def _mill_line_idx(self, me: Player) -> int | None:
        """Bench Wiglett or Wugtrio to take over after Playground has been used."""
        best: tuple[tuple[int, int, int], int] | None = None
        for idx, mon in enumerate(me.bench):
            name = me.card(mon.card_i).name.lower()
            if name not in {"wiglett", "wugtrio"}:
                continue
            paid = 1 if name == "wugtrio" and self._mill_can_pay(me, mon) else 0
            rank = (paid, 1 if name == "wugtrio" else 0, len(mon.energy))
            if best is None or rank > best[0]:
                best = (rank, idx)
        return None if best is None else best[1]

    def _mill_face_idx(self, me: Player) -> int | None:
        """Bench face to promote. Playground first, so the call happens this turn."""
        best: tuple[int, int] | None = None
        for idx, mon in enumerate(me.bench):
            card = me.card(mon.card_i)
            if not self._sweet_face(card):
                continue
            rank = 2 if self._prints_playground(card) else 1
            if best is None or rank > best[0]:
                best = (rank, idx)
        return None if best is None else best[1]

    def _mill_switch_idx(self, me: Player) -> int | None:
        """Switch only when retreat cannot bring up the miller or the wall.

        Asleep Pichu cannot retreat. Switch is how the prepared Wugtrio attacks
        that turn. A free retreat waits until after the Energy attach.
        A no-Prize doll stays Active until its own sentence removes it.
        """
        if not me.active or not me.bench:
            return None
        active = me.card(me.active.card_i)
        if self._no_prize_proxy(active):
            return None
        foe = self.players["b" if me.name == "A" else "a"]
        if self._mill_should_stall(me, foe) and not self._mill_can_retreat(me):
            proxy = self._bench_proxy_idx(me)
            if proxy is not None:
                return proxy
        if self._mill_undersea(active) and self._mill_hand_completes(me, me.active):
            return None
        retreat_later = self._mill_can_retreat(me) and self._retreat_cost(me, me.active) == 0
        if not retreat_later:
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() != "wugtrio":
                    continue
                if self._mill_hand_completes(me, mon):
                    return idx
            if not self._sweet_face(active) and self._mill_can_attack_turn(me):
                face = self._mill_face_idx(me)
                if face is not None:
                    return face
        return None

    def _mill_energy_card(self, me: Player, target: Pokemon) -> int | None:
        """Ignition pays Undersea the turn it is attached to an Evolution, then leaves.

        Reversal stays. On an Evolution while this player has more Prize cards
        remaining, that one card pays Undersea by itself.
        """
        behind, host = self._energy_context(me, target)
        pool = self._energy_pool(me, target)
        card = me.card(target.card_i)
        if self._no_prize_proxy(card):
            return None
        atk = self._mill_undersea(card)
        cost = self._attack_cost(me, target, atk) if atk is not None else []
        paid = atk is not None and can_pay_energy(pool, cost)
        hand = [i for i in me.hand if me.card(i).is_energy]
        evolution = host_is_evolution(host)

        def leaves(card_i: int) -> bool:
            kinds = {e.get("kind") for e in parse_energy_effects(me.card(card_i).text or "")}
            return "discard_attached_end_of_turn" in kinds

        def units(card_i: int) -> list[str]:
            return energy_provided(me.card(card_i), prizes_behind=behind, host=host)

        def completes(card_i: int) -> bool:
            return atk is not None and can_pay_energy(pool + units(card_i), cost)

        def stay_rank(card_i: int) -> tuple[int, str]:
            name = me.card(card_i).name.lower()
            provided = units(card_i)
            if is_double_turbo(me.card(card_i)):
                return (0, name)
            if "Any" in provided and len(provided) >= 3:
                return (1, name)
            if name == "water energy":
                return (2, name)
            if name == "fighting energy":
                return (3, name)
            return (4, name)

        if paid or not evolution:
            staying = [i for i in hand if not leaves(i)]
            if not staying:
                return None
            return min(staying, key=stay_rank)
        staying_done = [i for i in hand if not leaves(i) and completes(i)]
        if staying_done:
            return min(staying_done, key=stay_rank)
        burst_done = [i for i in hand if leaves(i) and completes(i)]
        if burst_done:
            return burst_done[0]
        staying = [i for i in hand if not leaves(i)]
        if not staying:
            return None
        return min(staying, key=lambda i: (-len(units(i)), stay_rank(i)))

    def _retreat_mill(self, me: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        active = me.card(me.active.card_i)
        foe = self.players["b" if who == "a" else "a"]
        if self._no_prize_proxy(active):
            return
        if self._mill_should_stall(me, foe):
            proxy = self._bench_proxy_idx(me)
            if proxy is not None and self._do_retreat_into(me, proxy):
                self._bump("proxy_stall")
                return
        if active.name.lower() == "wugtrio":
            if self._mill_can_pay(me, me.active) or self._mill_hand_completes(me, me.active):
                return
            draw = self._mill_eeeeeeek_idx(me) if self._mill_wants_eeeeeeek(me) else None
            if draw is not None:
                self._do_retreat_into(me, draw)
            return
        for idx, mon in enumerate(me.bench):
            card = me.card(mon.card_i)
            if card.name.lower() != "wugtrio":
                continue
            if self._mill_can_pay(me, mon) and self._do_retreat_into(me, idx):
                return
        can_attack = self._mill_can_attack_turn(me)
        if self._prints_eeeeeeek(active):
            # Draw 6 only while Undersea cannot be paid. A ready line comes back up.
            if can_attack and self._mill_wants_eeeeeeek(me):
                return
            if self._mill_can_retreat(me):
                line = self._mill_line_idx(me)
                if line is not None and self._do_retreat_into(me, line):
                    return
            if not can_attack:
                hide = self._mill_hide_idx(me)
                if hide is not None:
                    self._do_retreat_into(me, hide)
            return
        if self._sweet_face(active):
            # Playground once. A later Playground only refills the opponent's bench.
            if (
                can_attack
                and self._prints_playground(active)
                and self.events.get(f"used_playground_{who}", 0) > 0
                and self._mill_can_retreat(me)
            ):
                if self._mill_wants_eeeeeeek(me):
                    draw = self._mill_eeeeeeek_idx(me)
                    if draw is not None and self._do_retreat_into(me, draw):
                        return
                line = self._mill_line_idx(me)
                if line is not None:
                    self._do_retreat_into(me, line)
                    return
            if can_attack:
                return
            hide = self._mill_hide_idx(me)
            if hide is not None:
                self._do_retreat_into(me, hide)
            return
        if not can_attack:
            return
        if self._mill_wants_eeeeeeek(me):
            draw = self._mill_eeeeeeek_idx(me)
            if draw is not None and self._do_retreat_into(me, draw):
                return
        face = self._mill_face_idx(me)
        if face is not None:
            self._do_retreat_into(me, face)

    def _mill_trainer_score(self, me: Player, foe: Player, card: Card) -> float:
        name = card.name.lower()
        if self._proxy_effect(card):
            return self._mill_proxy_play_score(me, foe, card)
        in_play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
        in_hand = {me.card(i).name.lower() for i in me.hand}
        have_wiglett = "wiglett" in in_play or "wiglett" in in_hand
        have_trio = "wugtrio" in in_play or "wugtrio" in in_hand
        if name == "level ball":
            # Finds Wugtrio. Nest Ball cannot. A live Wally still evolves first.
            who = "a" if me.name == "A" else "b"
            wally_live = "wally" in in_hand and self._mill_wally_score(me, who) >= 12
            if wally_live:
                return 8
            if not have_trio and any(me.card(i).name.lower() == "wugtrio" for i in me.deck):
                return 22
            if not have_wiglett:
                return 16
            return 4
        if name in {"nest ball", "nesting ball"}:
            slots = self._bench_limit(me) - len(me.bench)
            if slots <= 0:
                return -20
            # The generic picker adds its own Nest bonus. This keeps Level Ball ahead
            # while Wugtrio is still in the deck.
            if (
                "level ball" in in_hand
                and not have_trio
                and any(me.card(i).name.lower() == "wugtrio" for i in me.deck)
            ):
                return -16
            poffin_in_hand = "buddy-buddy poffin" in in_hand or "buddy buddy poffin" in in_hand
            manaphy_in_deck = any(me.card(i).name.lower() == "manaphy" for i in me.deck)
            if self._mill_shield_needed(me) and manaphy_in_deck:
                # One Poffin benches Manaphy and the next Pokémon of 70 HP or less.
                return -16 if poffin_in_hand else 16
            if self._mill_cleffa_pending(me):
                return -16 if poffin_in_hand else 14
            if not have_wiglett:
                return 10
            faces = sum(1 for mon in me.in_play() if self._sweet_face(me.card(mon.card_i)))
            faces += sum(1 for i in me.hand if self._sweet_face(me.card(i)))
            if faces < 1:
                return 8
            if not have_trio:
                return 4
            return -12
        if name in {"buddy-buddy poffin", "buddy buddy poffin"}:
            slots = self._bench_limit(me) - len(me.bench)
            if slots <= 0:
                return -20
            if self._mill_shield_needed(me) and any(me.card(i).name.lower() == "manaphy" for i in me.deck):
                # Above Level Ball. Wave Veil has to be on the bench before Cleffa.
                return 24
            if self._mill_cleffa_pending(me):
                if (
                    "level ball" in in_hand
                    and have_wiglett
                    and not have_trio
                    and any(me.card(i).name.lower() == "wugtrio" for i in me.deck)
                ):
                    return 8
                return 18
            if (
                "level ball" in in_hand
                and have_wiglett
                and not have_trio
                and any(me.card(i).name.lower() == "wugtrio" for i in me.deck)
            ):
                return -16
            if not have_wiglett:
                return 20
            return 4
        if name == "rescue carrier":
            return 12 if self._rescue_carrier_targets(me, 90) else -4
        if name == "crushing hammer":
            return 8 if foe.active and foe.active.energy else 1
        if name == "wally":
            who = "a" if me.name == "A" else "b"
            return self._mill_wally_score(me, who)
        if name == "hilda":
            who = "a" if me.name == "A" else "b"
            return self._mill_hilda_score(me, who)
        if name == "vs seeker":
            who = "a" if me.name == "A" else "b"
            wally_hand = any(me.card(i).name.lower() == "wally" for i in me.hand)
            wally_discard = any(me.card(i).name.lower() == "wally" for i in me.discard)
            if wally_discard and not wally_hand and self._mill_wally_score(me, who) >= 12:
                return 9
            return -6
        if name == "miss fortune sisters":
            return 9 if len(foe.deck) >= 5 else 2
        if name == "team rocket's handiwork":
            return 8 if foe.deck else -2
        if name == "boss's orders":
            return 6 if foe.bench else -8
        if name == "slumbering forest":
            if (self.stadium_name or "").lower() == name:
                return -6
            # Forest does nothing until a Sweet Sleeping Face is in play.
            # Playing it over Neutralization Zone turns Fezandipiti and friends back on.
            if not any(self._sweet_face(me.card(mon.card_i)) for mon in me.in_play()):
                return -8
            asleep = bool(me.active and me.active.status & ST_ASLEEP and self._sweet_face(me.card(me.active.card_i)))
            if asleep:
                return 20
            return 15
        if name == "neutralization zone":
            if (self.stadium_name or "").lower() == "slumbering forest" and me.active and me.active.status & ST_ASLEEP:
                return -8
            if (self.stadium_name or "").lower() == name:
                return -6
            return 7 if not self.stadium_name else 3
        if name in {"glimwood tangle", "pokémon league headquarters"}:
            if (self.stadium_name or "").lower() == name:
                return -6
            return 7 if not self.stadium_name else 3
        if name == "crispin":
            return 11 if not me.energy_attached else 4
        if name == "colress's tenacity":
            return 10 if not self.stadium_name else 4
        if name == "team rocket's petrel":
            return 6
        if name == "switch":
            # Positive only when a bench Pokémon should come in and retreat cannot.
            if self._mill_switch_idx(me) is not None:
                return 28
            return -12
        if name == "junk arm":
            # Above Nest Ball. The generic picker adds its own Nest bonus, and a
            # dead Nest would otherwise be played before these two discards.
            return 36 if self._mill_junk_plan(me, foe) else -12
        if name == "survival brace":
            # Full-HP Wugtrio survives one lethal hit at 10 HP. Demolish ignores it.
            return 13 if self._mill_brace_target(me) is not None else -6
        return 0

    def _mill_line_ready(self, me: Player) -> bool:
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() != "wugtrio":
                continue
            if self._mill_can_pay(me, mon) or self._mill_hand_completes(me, mon):
                return True
        return False

    def _mill_card_keeps(self, me: Player, card: Card) -> bool:
        """A card that still extends Undersea. Eeeeeeek would shuffle it away."""
        name = card.name.lower()
        if self._prints_eeeeeeek(card):
            return False
        if card.is_energy or card.is_pokemon:
            return True
        if name in {"wally", "level ball", "rescue carrier", "colress's tenacity", "survival brace"}:
            return True
        if name == "junk arm":
            # Opening runs inside _deal, before self.players exists. Keep the
            # Arm in hand so Cleffa is not benched just to shuffle that hand away.
            players = getattr(self, "players", None)
            if not players:
                return True
            foe = players["b" if me.name == "A" else "a"]
            return self._mill_junk_plan(me, foe)
        if name in {"nest ball", "buddy-buddy poffin"}:
            return not self._mill_setup_spent(me)
        if name in {"slumbering forest", "neutralization zone"}:
            return (self.stadium_name or "").lower() != name
        if name == "hilda":
            who = "a" if me.name == "A" else "b"
            players = getattr(self, "players", None)
            if not players:
                return True
            return self._mill_hilda_score(me, who) >= 16
        return False

    def _mill_setup_spent(self, me: Player) -> bool:
        """Nest Ball and Poffin no longer extend the line."""
        slots = self._bench_limit(me) - len(me.bench)
        if slots <= 0:
            return True
        if self._mill_cleffa_pending(me):
            return False
        if self._mill_shield_needed(me) and any(me.card(i).name.lower() == "manaphy" for i in me.deck):
            return False
        have_line = any(
            me.card(mon.card_i).name.lower() in {"wiglett", "wugtrio"} for mon in me.in_play()
        )
        have_face = any(self._sweet_face(me.card(mon.card_i)) for mon in me.in_play())
        return have_line and (have_face or not self._mill_wall_match(me))

    def _payable_attack(self, me: Player, mon: Pokemon, foe: Player, kind: str) -> bool:
        card = me.card(mon.card_i)
        for atk in card.attacks:
            if not any(effect.get("kind") == kind for effect in atk.effects):
                continue
            if can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk, foe)):
                return True
        return False

    def _mill_plan_attack(self, me: Player, foe: Player) -> bool:
        """Undersea, Sleepy Lost, a useful Eeeeeeek, and the first Playground.

        Headbutt is not one of these. The coin can replace a turn that would
        only chip. A later Playground only refills the opponent's Bench.
        """
        if not me.active or not self._mill_can_attack_turn(me):
            return False
        if me.active.status & (ST_ASLEEP | ST_PARALYZED):
            return False
        card = me.card(me.active.card_i)
        who = "a" if me.name == "A" else "b"
        if self._payable_attack(me, me.active, foe, "coin_mill_opponent"):
            return True
        if self._payable_attack(me, me.active, foe, "topdeck_lost_zone"):
            return True
        if self._prints_eeeeeeek(card) and self._mill_wants_eeeeeeek(me):
            if self._payable_attack(me, me.active, foe, "shuffle_hand_then_draw"):
                return True
        if (
            self._prints_playground(card)
            and self.events.get(f"used_playground_{who}", 0) == 0
            and self._payable_attack(me, me.active, foe, "playground")
        ):
            return True
        return False

    def _mill_wants_sleepy_voice(self, me: Player, foe: Player) -> bool:
        return doll_ai.benefit_sleepy_voice(self, me, foe, self._mill_plan_attack(me, foe))

    def _mill_wants_eeeeeeek(self, me: Player) -> bool:
        """Shuffle-draw when this hand cannot evolve or attach for Undersea."""
        if not me.deck:
            return False
        if self._mill_line_ready(me):
            return False
        return not any(self._mill_card_keeps(me, me.card(i)) for i in me.hand)

    def _mill_eeeeeeek_idx(self, me: Player) -> int | None:
        for idx, mon in enumerate(me.bench):
            if self._prints_eeeeeeek(me.card(mon.card_i)):
                return idx
        return None

    def _mill_brace_target(self, me: Player) -> Pokemon | None:
        """Survival Brace wants a full-HP Wugtrio. A damaged one never triggers it."""
        best: tuple[tuple[int, int], Pokemon] | None = None
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() != "wugtrio" or mon.tool is not None or mon.damage:
                continue
            rank = (1 if mon is me.active else 0, len(mon.energy))
            if best is None or rank > best[0]:
                best = (rank, mon)
        return None if best is None else best[1]

    def _mill_retrieve_rank(self, me: Player, foe: Player, name: str) -> int:
        in_hand = {me.card(i).name.lower() for i in me.hand}
        repeats = {"crushing hammer", "team rocket's handiwork", "miss fortune sisters"}
        if name in in_hand and name not in repeats:
            return -1
        who = "a" if me.name == "A" else "b"
        if name == "level ball":
            if any(me.card(i).name.lower() == "wugtrio" for i in me.deck):
                return 30
            return 8
        if name == "wally":
            return 28 if self._mill_wally_score(me, who) >= 12 else -1
        if name == "rescue carrier":
            return 26 if self._rescue_carrier_targets(me, 90) else -1
        if name == "colress's tenacity":
            return 22 if any(me.card(i).is_energy for i in me.deck) else -1
        if name == "survival brace":
            return 20 if self._mill_brace_target(me) is not None else -1
        if name in {"nest ball", "buddy-buddy poffin"} and not self._mill_setup_spent(me):
            return 16
        if name == "team rocket's handiwork":
            return 14 if len(foe.deck) >= 6 else -1
        if name == "crushing hammer":
            return 12 if foe.active and foe.active.energy else -1
        if name == "miss fortune sisters":
            return 11 if len(foe.deck) >= 5 else -1
        return -1

    def _mill_junk_target(self, me: Player, foe: Player) -> int | None:
        best: int | None = None
        best_rank = 9
        for idx in me.discard:
            card = me.card(idx)
            if not card.is_trainer or card.name.lower() == "junk arm" or self._cannot_leave_discard(card):
                continue
            rank = self._mill_retrieve_rank(me, foe, card.name.lower())
            if rank > best_rank:
                best_rank = rank
                best = idx
        return best

    def _mill_fodder_rank(self, me: Player, foe: Player, card: Card) -> int | None:
        if card.is_energy or card.is_pokemon or card.name.lower() == "junk arm":
            return None
        name = card.name.lower()
        if name in {"wally", "level ball", "rescue carrier", "colress's tenacity", "survival brace"}:
            return None
        if name in {"nest ball", "buddy-buddy poffin"} and self._mill_setup_spent(me):
            return 0
        if name in {"slumbering forest", "neutralization zone"} and (self.stadium_name or "").lower() == name:
            return 1
        if "poké doll" in name or "poke doll" in name:
            if self._count_no_prize_proxies(me) or not self._mill_wall_match(me):
                return 2
            return None
        if name == "crushing hammer" and not (foe.active and foe.active.energy):
            return 3
        return None

    def _mill_junk_fodder(self, me: Player, foe: Player) -> list[int]:
        ranked = []
        for idx in me.hand:
            rank = self._mill_fodder_rank(me, foe, me.card(idx))
            if rank is None:
                continue
            ranked.append((rank, idx))
        ranked.sort()
        return [idx for _rank, idx in ranked]

    def _mill_junk_plan(self, me: Player, foe: Player) -> bool:
        return self._mill_junk_target(me, foe) is not None and len(self._mill_junk_fodder(me, foe)) >= 2

    def _mill_junk_arm(self, me: Player, foe: Player, discard_n: int) -> None:
        """Discard two cards that no longer extend the line, then one Trainer from discard."""
        fodder = self._mill_junk_fodder(me, foe)
        target = self._mill_junk_target(me, foe)
        if target is None or len(fodder) < discard_n:
            self._bump("junk_arm_fail")
            return
        for idx in fodder[:discard_n]:
            me.hand.remove(idx)
            me.discard.append(idx)
        if target not in me.discard:
            self._bump("junk_arm_miss")
            return
        me.discard.remove(target)
        me.hand.append(target)
        found = me.card(target).name
        self._bump("junk_arm")
        self._bump(f"junk_arm_into:{found}")
        self._log(f"{me.name} Junk Arm finds {found}")

    def _count_psychic_energy_in_play(self, me: Player) -> int:
        """Count Psychic Energy attached to all of this player's Pokémon.

        Under Family Cup, a Pokémon card attached as energy counts if its type is Psychic.
        """
        total = 0
        for mon in me.in_play():
            for energy_i in mon.energy:
                card = me.card(energy_i)
                if card.is_energy and (card.energy_type or (card.types[0] if card.types else "")) == "Psychic":
                    total += 1
                elif card.is_pokemon and card.types and card.types[0] == "Psychic":
                    total += 1
        return total

    def _swallow_energy(self, me: Player, look: int, stop_when_powered: bool = False) -> None:
        """Supplemental Swallow-Up: look at printed N, then ask Strategy how many to attach.

        stop_when_powered is ignored leftover from v1; attach count is look_then_attach.how_many.
        """
        if not me.active:
            return
        who = "a" if me.name == "A" else "b"
        strat = self.strats[who]
        taken = min(look, len(me.deck))
        top = [me.deck.pop(0) for _ in range(taken)]
        attachable: list[int] = []
        rest: list[int] = []
        for card_i in top:
            card = me.card(card_i)
            can_attach = is_basic_energy(card, pokemon_as_energy=False) or (
                self.rules.pokemon_as_energy
                and card.is_pokemon
                and card.as_energy_type
                and not self._is_protected_from_energy(me, card, strat)
            )
            if can_attach:
                attachable.append(card_i)
            else:
                rest.append(card_i)
        observe = {
            "deck_len": len(me.deck) + taken,
            "hand_attachable": self._hand_has_attachable_energy(me, who),
            "can_pay": self._active_can_pay_damage(me),
        }
        chosen = decide(
            strat,
            DecisionContext(
                id=LOOK_THEN_ATTACH,
                source="card",
                legal=list(attachable),
                observe=observe,
                default=list(attachable),
            ),
        )
        chosen_list = [i for i in (chosen or []) if i in attachable]
        attached = 0
        chosen_set = set(chosen_list)
        swallowed: list[int] = []
        for card_i in attachable:
            if card_i in chosen_set:
                me.active.energy.append(card_i)
                attached += 1
                swallowed.append(card_i)
                card = me.card(card_i)
                if card.is_pokemon:
                    self._bump("pokemon_as_energy")
                self._bump("swallow_energy")
            else:
                rest.append(card_i)
        me.deck.extend(rest)
        self.rng.shuffle(me.deck)
        for card_i in swallowed:
            self._log(f"{me.name} swallows {me.card(card_i).name} onto {me.card(me.active.card_i).name}")
        self._bump(f"decision:{LOOK_THEN_ATTACH}")
        self._log(f"{me.name} {LOOK_THEN_ATTACH} attached {attached} of {len(attachable)} (looked at {taken})")
        if attached:
            self._log(f"{me.name} Supplemental Swallow-Up attached {attached} energy (looked at {taken})")

    def _stadium_blocks_bench_counters(self) -> bool:
        """Battle Cage: both benches ignore counter-placement from opp attack/ability effects."""
        return any(
            e.get("kind") == "stadium_prevent_bench_counters" for e in (self.stadium_effects or [])
        )

    def _has_bench_shield(self, owner: Player, kind: str) -> bool:
        for mon in owner.in_play():
            if self._abilities_suppressed(owner, mon):
                continue
            for abi in owner.card(mon.card_i).abilities:
                if any(e.get("kind") == kind for e in self._ability_effects(abi)):
                    return True
        return False

    def _bench_damage_counters(self, foe: Player, counters: int) -> None:
        """Attack effect placing counters on the bench (Phantom Dive, Hex Hurl).

        Damage-prevention shields (Manaphy, Shaymin) do NOT block counters; only
        Rabsca (attack effects) and Battle Cage (counter placement) do.
        """
        if not foe.bench:
            return
        if self._stadium_blocks_bench_counters():
            self._bump("battle_cage")
            self._log("Battle Cage prevents bench damage counters")
            return
        if self._has_bench_shield(foe, "prevent_bench_damage_and_attack_effects"):
            self._bump("spherical_shield")
            self._log("Spherical Shield prevents bench attack effects")
            return
        damage = 10 * max(1, counters)
        # Dump all counters onto the lowest-HP bench Pokémon (simple AI).
        target = min(foe.bench, key=lambda m: foe.card(m.card_i).hp - m.damage)
        target.damage += damage
        self._bump("bench_damage", damage)
        self._log(f"Bench {foe.card(target.card_i).name} took {damage} from Hex-style attack")

    def _active_damage_counters(self, foe: Player, counters: int) -> None:
        """Place the printed counters. Counters are not damage from an attack."""
        if counters <= 0 or foe.active is None:
            return
        damage = 10 * counters
        foe.active.damage += damage
        self._bump("active_damage_counters", damage)
        self._log(f"{foe.card(foe.active.card_i).name} took {damage} from damage counters")

    def _bench_attack_damage_prevented(self, owner: Player) -> bool:
        for mon in owner.in_play():
            if self._abilities_suppressed(owner, mon):
                continue
            for abi in owner.card(mon.card_i).abilities:
                if any(e.get("kind") == "prevent_bench_attack_damage" for e in self._ability_effects(abi)):
                    return True
        return False

    def _tools_to_lost_zone(self, me: Player) -> int:
        n = 0
        for mon in me.in_play():
            if mon.tool is None:
                continue
            me.lost_zone.append(mon.tool)
            mon.tool = None
            n += 1
        return n

    def _search_any_card(self, me: Player, who: str, source: str = "search any") -> bool:
        strat = self.strats[who]
        if strat.name == "celebration":
            prefer = [
                "Rare Candy",
                "Porygon-Z",
                "Lopunny",
                "Enriching Energy",
                "Draw Energy",
                "Raikou V",
                "Ambipom",
                "Buneary",
                "Broken Time-Space",
                "Wally",
                "Speed Lightning Energy",
                "Forest Seal Stone",
                "Scoop Up Net",
                "Puzzle of Time",
            ]
        else:
            prefer = [
                "Rare Candy",
                "Dragapult ex",
                "Pidgeot ex",
                "Iono",
                "Boss's Orders",
                "Nest Ball",
                "Counter Catcher",
                "Fire Energy",
                "Psychic Energy",
                "Pidgeotto",
                "Dreepy",
                "Arven",
                "Forest Seal Stone",
            ]
        found = self._search(me, lambda _c: True, prefer=prefer, source=source)
        return found is not None

    def _try_draw_end_turn(self, me: Player, who: str) -> bool:
        foe = self.players["b" if who == "a" else "a"]
        if self._can_active_ko(me, foe):
            return False
        if me.active and me.card(me.active.card_i).name.lower() == "dragapult ex":
            if can_pay_energy(self._energy_pool(me, me.active), ["Fire", "Psychic"]):
                return False
        for mon in me.in_play():
            if mon.ability_used or self._abilities_suppressed(me, mon):
                continue
            card = me.card(mon.card_i)
            for abi in card.abilities:
                for eff in self._ability_effects(abi):
                    if eff.get("kind") != "draw_end_turn":
                        continue
                    drawn = self._draw(me, int(eff.get("amount") or 3))
                    mon.ability_used = True
                    self.turn_ended_by_ability = True
                    self._bump("instant_charge")
                    self._log(f"{card.name} Instant Charge draws {len(drawn)} and ends the turn")
                    return True
        return False

    def _try_sleepy_voice(self, me: Player, who: str) -> bool:
        """Sleepy Voice. A Benched copy can use it. Heads sleeps the opponent's Active. The turn ends either way."""
        foe = self.players["b" if who == "a" else "a"]
        mons = list(me.bench)
        if me.active is not None:
            mons.append(me.active)
        for mon in mons:
            if mon.ability_used or self._abilities_suppressed(me, mon):
                continue
            card = me.card(mon.card_i)
            for abi in card.abilities:
                for eff in self._ability_effects(abi):
                    if eff.get("kind") != "sleepy_voice":
                        continue
                    strat_name = self.strats[who].name
                    if strat_name == "doll":
                        if not doll_ai.wants_sleepy_voice(self, me, foe):
                            return False
                    elif strat_name == "mill":
                        if not self._mill_wants_sleepy_voice(me, foe):
                            return False
                    elif strat_name == "roast":
                        if not self._roast_wants_sleepy_voice(me, foe, who):
                            return False
                    elif foe.active is None or (foe.active.status & ST_ASLEEP):
                        return False
                    heads = self.rng.random() < 0.5
                    mon.ability_used = True
                    self.turn_ended_by_ability = True
                    self._bump("sleepy_flip")
                    if heads:
                        self._bump("sleepy_heads")
                    if strat_name == "doll":
                        self._bump("doll_sleepy_flip")
                        if heads:
                            self._bump("doll_sleepy_heads")
                    slept = ""
                    if heads and foe.active is not None:
                        self._apply_status(foe.active, "asleep")
                        if foe.active.status & ST_ASLEEP:
                            slept = foe.card(foe.active.card_i).name
                    if slept:
                        self._log(f"{card.name} Sleepy Voice: heads, {slept} is Asleep, and the turn ends")
                    else:
                        face = "heads" if heads else "tails"
                        self._log(f"{card.name} Sleepy Voice: {face}, and the turn ends")
                    return True
        return False

    def _has_rule_box(self, card: Card) -> bool:
        return host_has_rule_box(card)

    def _shuffle_hand_into_deck(self, player: Player) -> None:
        player.deck.extend(list(player.hand))
        player.hand.clear()
        self.rng.shuffle(player.deck)

    def _bench_draw_count(self, me: Player, foe: Player, whose: str) -> int:
        """Benched Pokémon named by a shuffle-then-draw sentence. The Active is not benched."""
        if whose == "both":
            return len(me.bench) + len(foe.bench)
        if whose == "yours":
            return len(me.bench)
        if whose == "opponent":
            return len(foe.bench)
        return 0

    def _research_draw_amount(self, me: Player) -> int:
        """Printed draw on Professor's Research. The number stays on that card."""
        for card in me.cards:
            if "professor" not in card.name.lower() or "turo" in card.name.lower():
                continue
            amount = parse_discard_hand_draw(card.text or "")
            if amount:
                return amount
        from app.seed_data import fallback_named

        return int(parse_discard_hand_draw(fallback_named("Professor's Research").text or "") or 0)

    def _shuffle_draw_per_bench_score(
        self,
        me: Player,
        foe: Player,
        strat: StrategySpec,
        card: Card,
        missing_protect: list[str],
    ) -> float:
        spec = next(
            e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "shuffle_hand_draw_per_bench"
        )
        drawn = self._bench_draw_count(me, foe, str(spec.get("whose") or ""))
        research = self._research_draw_amount(me)
        if strat.name in {"mew_baby", "baby"}:
            if drawn >= research:
                slots = self._bench_limit(me) - len(me.bench)
                # Nest Ball scores 10 while an ace is missing and a Bench slot is open.
                if missing_protect and slots > 0:
                    return 9
                # Research is 8 or 4. Iono is 10 or 2. The hand is shuffled back, not discarded.
                return 11
            if drawn >= research - 2 and len(me.hand) > 4:
                # Research scores 4 once the hand is past 4 cards, and that hand would be discarded.
                return 5
            return -12
        return 8 if drawn >= research else -6

    def _shuffle_hand_draw_per_bench(self, me: Player, foe: Player, whose: str) -> None:
        drawn = self._bench_draw_count(me, foe, whose)
        self._shuffle_hand_into_deck(me)
        self._draw(me, drawn)
        side = me.name.lower()
        self._bump("shuffle_hand_draw_per_bench")
        self._bump(f"shuffle_hand_draw_per_bench_{side}")
        self._bump(f"colress_drawn_{side}", drawn)
        self._log(f"{me.name} shuffles the hand and draws {drawn}")

    def _hp_min_bench(self, foe: Player) -> Pokemon | None:
        if not foe.bench:
            return None
        return min(foe.bench, key=lambda m: self._max_hp(foe, m) - m.damage)

    def _boss_orders(self, me: Player, foe: Player) -> None:
        if not foe.bench or not foe.active:
            return
        who = "a" if me.name == "A" else "b"
        target = self._boss_pull_target(foe, me, who)
        if target is None or target not in foe.bench:
            return
        idx = foe.bench.index(target)
        incoming = foe.bench.pop(idx)
        self._bench_outgoing(foe, foe.active)
        foe.active = incoming
        self._bump("boss_orders")
        self._bump(f"boss_orders_{me.name.lower()}")
        self._log(f"Boss's Orders brings {foe.card(incoming.card_i).name} Active")

    def _boss_pull_target(
        self, foe: Player, me: Player | None = None, who: str | None = None
    ) -> Pokemon | None:
        hp_min = self._hp_min_bench(foe)
        if hp_min is None:
            return None
        if me is None or who is None:
            return hp_min
        if self.strats[who].name in {"mew_baby", "baby"}:
            plan = self._mew_gust_plan(me, foe)
            if plan is not None:
                return plan[0]
        if self.strats[who].name == "kecleon":
            plan = self._kecleon_gust_plan(me, foe)
            if plan is not None:
                return plan[0]
        if self.strats[who].name == "party" and self._boss_closes_this_turn(me, foe, who):
            return hp_min
        if self.strats[who].name == "party":
            metro = self._metronome_boss_target(me, foe)
            if metro is not None:
                return metro
        return hp_min

    def _party_would_ko(self, me: Player, foe: Player, defender: Pokemon) -> bool:
        """Photon (or Active attack) KOs defender, including Mewtwo still on the bench."""
        saved = foe.active
        foe.active = defender
        try:
            return self._photon_ko(me, foe) or self._can_active_ko(me, foe)
        finally:
            foe.active = saved

    def _boss_closes_this_turn(self, me: Player, foe: Player, who: str) -> bool:
        """True when Boss + a KO takes the last prize(s). Matches _boss_orders' HP-min pull."""
        if self.strats[who].name != "party":
            return False
        if not foe.bench or not foe.active:
            return False
        remaining = self.rules.prize_count - me.prizes_taken
        if remaining <= 0:
            return False
        if self._party_would_ko(me, foe, foe.active):
            if self._prizes_for_ko(foe.card(foe.active.card_i)) >= remaining:
                return False
        target = self._hp_min_bench(foe)
        if target is None or not self._party_would_ko(me, foe, target):
            return False
        return self._prizes_for_ko(foe.card(target.card_i)) >= remaining

    def _crispin(self, me: Player, who: str) -> None:
        types_seen: dict[str, int] = {}
        for i in list(me.deck):
            card = me.card(i)
            if not card.is_energy or not is_basic_energy(card):
                continue
            et = card.as_energy_type or ""
            if et and et not in types_seen:
                types_seen[et] = i
            if len(types_seen) >= 2:
                break
        picked = list(types_seen.values())[:2]
        if not picked:
            return
        for i in picked:
            me.deck.remove(i)
        self.rng.shuffle(me.deck)
        target = self._energy_target(me, self.strats[who]) if me.active else None
        if len(picked) == 1 or target is None:
            me.hand.extend(picked)
            return
        hand_i, attach_i = picked[1], picked[0]
        me.hand.append(hand_i)
        target.energy.append(attach_i)
        me.energy_attached = True
        self._bump("crispin_attach")
        self._log(f"{me.name} Crispin attaches {me.card(attach_i).name} to {me.card(target.card_i).name}")

    def _discard_one_energy_from_foe(self, foe: Player) -> None:
        mons = [m for m in foe.in_play() if m.energy]
        if not mons:
            return
        target = max(mons, key=lambda m: len(m.energy))
        energy_i = target.energy.pop()
        foe.discard.append(energy_i)
        self._log(f"Crushing Hammer discards energy from {foe.card(target.card_i).name}")

    def _night_stretcher(self, me: Player, who: str | None = None) -> None:
        strat_name = self.strats[who].name if who else ""
        if strat_name in {"mew_baby", "baby"}:
            strat = self.strats[who] if who else None
            mew_out = any(me.card(m.card_i).name.lower() == "mew ex" for m in me.in_play())
            if who and self._rulebox_lock_on_opponent(me):
                prefer = [
                    "budew",
                    "igglybuff",
                    "elekid",
                    "cleffa",
                    "mime jr.",
                    "mime jr",
                ]
            elif strat is not None and strat.one_mew and mew_out:
                prefer = [
                    "budew",
                    "igglybuff",
                    "elekid",
                    "cleffa",
                    "mime jr.",
                    "mime jr",
                    "mew ex",
                ]
            else:
                prefer = [
                    "mew ex",
                    "radiant charizard",
                    "slaking v",
                    "igglybuff",
                    "budew",
                    "elekid",
                    "cleffa",
                    "mime jr.",
                    "mime jr",
                    "snorlax",
                    "dunsparce",
                    "regigigas",
                    "blissey ex",
                ]
        elif strat_name == "party":
            prefer = [
                "mewtwo ex",
                "clefable ex",
                "mega clefable ex",
                "psychic energy",
                "clefable",
                "clefairy",
                "latias ex",
            ]
            if self._facing_phantom(me):
                prefer.extend(["rabsca", "rellor", "shaymin"])
        elif strat_name == "g":
            prefer = [
                "clefairy",
                "clefable ex",
                "mega clefable ex",
                "clefable",
                "munkidori",
                "ledian",
                "ledyba",
                "staraptor",
                "staravia",
                "starly",
                "psychic energy",
                "darkness energy",
            ]
        elif strat_name == "kecleon":
            card_i = self._kecleon_stretcher_choice(me)
            if card_i is None:
                return
            me.discard.remove(card_i)
            me.hand.append(card_i)
            self._bump("night_stretcher")
            self._bump(f"night_stretcher_{me.name.lower()}")
            self._log(f"{me.name} Night Stretcher takes {me.card(card_i).name}")
            return
        else:
            prefer = [
                "dragapult ex",
                "drakloak",
                "dreepy",
                "fezandipiti ex",
                "fire energy",
                "psychic energy",
                "darkness energy",
            ]
        scored: list[tuple[int, int]] = []
        for i in me.discard:
            card = me.card(i)
            if not (card.is_pokemon or (card.is_energy and is_basic_energy(card))):
                continue
            name = card.name.lower()
            rank = prefer.index(name) if name in prefer else 20
            scored.append((rank, i))
        if not scored:
            return
        scored.sort()
        card_i = scored[0][1]
        me.discard.remove(card_i)
        me.hand.append(card_i)
        self._bump("night_stretcher")
        self._bump(f"night_stretcher_{me.name.lower()}")
        self._log(f"{me.name} Night Stretcher takes {me.card(card_i).name}")

    def _rescue_carrier_targets(self, me: Player, max_hp: int) -> list[int]:
        """Discarded Pokémon whose printed HP is within the card's maximum."""
        found = []
        for card_i in me.discard:
            card = me.card(card_i)
            hp = card.hp or 0
            if card.is_pokemon and 0 < hp <= max_hp:
                found.append(card_i)
        return found

    def _rescue_carrier(self, me: Player, who: str, count: int, max_hp: int) -> None:
        if count <= 0 or max_hp <= 0:
            return
        baby_order = ("igglybuff", "mime jr.", "budew", "elekid", "cleffa", "manaphy")
        first = doll_ai.carrier_first(self, me) if self.strats[who].name == "doll" else None

        def rank(card_i: int) -> tuple:
            card = me.card(card_i)
            name = card.name.lower()
            hp = card.hp or 0
            if first and name == first:
                return (-1, 0, name)
            if self.strats[who].name in {"mew_baby", "baby"} and hp == 30:
                idx = baby_order.index(name) if name in baby_order else len(baby_order)
                return (0, idx, name)
            if name in baby_order:
                return (1, baby_order.index(name), name)
            return (2, -hp, name)

        targets = sorted(self._rescue_carrier_targets(me, max_hp), key=rank)[:count]
        if not targets:
            self._bump("carrier_miss")
            return
        for card_i in targets:
            me.discard.remove(card_i)
            me.hand.append(card_i)
            self._bump("rescue_carrier")
            self._bump(f"rescue_carrier_{me.name.lower()}")
            self._log(f"{me.name} Rescue Carrier takes {me.card(card_i).name}")

    def _tools_to_shuffle(self, me: Player, count: int) -> list[int]:
        """Pokémon Tools Eco Arm can shuffle back. Fewer than the printed count is illegal.

        Set M takes Hero's Cape first, then Bursting Balloon, then Bravery Charm.
        A Stadium such as Battle Cage is not a Tool.
        """
        if count <= 0:
            return []
        tools = [card_i for card_i in me.discard if self._is_tool_card(me.card(card_i))]
        if len(tools) < count:
            return []
        priority = ("hero's cape", "bursting balloon", "bravery charm")

        def rank(card_i: int) -> tuple:
            name = me.card(card_i).name.lower()
            if name in priority:
                return (0, priority.index(name), name)
            return (1, 0, name)

        return sorted(tools, key=rank)[:count]

    def _shuffle_tools_to_deck(self, me: Player, count: int) -> None:
        picks = self._tools_to_shuffle(me, count)
        if len(picks) < count:
            self._bump("eco_arm_fail")
            return
        for card_i in picks:
            me.discard.remove(card_i)
            me.deck.append(card_i)
            name = me.card(card_i).name.lower()
            if name == "hero's cape":
                self._bump("eco_arm_cape")
            elif name == "bursting balloon":
                self._bump("eco_arm_balloon")
            elif name == "bravery charm":
                self._bump("eco_arm_charm")
            self._log(f"{me.name} Eco Arm shuffles {me.card(card_i).name} into the deck")
        self.rng.shuffle(me.deck)
        self._bump("eco_arm")
        self._bump(f"eco_arm_{me.name.lower()}")

    def _damage_one_pokemon(
        self, me: Player, foe: Player, amount: int, bench_only: bool = False, finisher: bool = False
    ) -> None:
        if amount <= 0 or not foe.active:
            return
        if bench_only:
            if not foe.bench:
                return
            if self._bench_attack_damage_prevented(foe):
                self._bump("wave_veil")
                self._log("Wave Veil prevents the bench hit")
                return
            if self._has_bench_shield(foe, "prevent_bench_damage_and_attack_effects"):
                self._bump("spherical_shield")
                self._log("Spherical Shield prevents the bench hit")
                return
            candidates = list(foe.bench)
            if self._has_bench_shield(foe, "prevent_bench_attack_damage_no_rulebox"):
                rulebox = [m for m in candidates if self._has_rule_box(foe.card(m.card_i))]
                if not rulebox:
                    self._bump("flower_curtain")
                    self._log("Flower Curtain prevents the bench hit")
                    return
                candidates = rulebox
            target = min(candidates, key=lambda m: self._max_hp(foe, m) - m.damage)
            self._add_attack_damage(foe, target, amount)
            self._bump("bench_damage", amount)
            self._bump("damage_dealt", amount)
            self._log(f"Bench hit {foe.card(target.card_i).name} for {amount}")
            return
        who = "a" if me.name == "A" else "b"
        # Only Crackling Shot uses the prize picker. Cruel Arrow, including a Mimed Games copy, keeps its old target.
        if finisher and self.strats[who].name in {"mew_baby", "baby"}:
            self._bump(f"snipe_{who}")
            pick = self._snipe_pick(me, foe, amount)
            if pick is not None:
                target, _prizes = pick
                dmg = self._snipe_damage_on(me, foe, target, amount)
                self._add_attack_damage(foe, target, dmg)
                self._bump("damage_dealt", dmg)
                self._bump(f"snipe_ko_{who}")
                if target is not foe.active:
                    self._bump("bench_damage", dmg)
                    self._bump(f"snipe_ko_bench_{who}")
                where = "Active" if target is foe.active else "Bench"
                knocked_out = self._max_hp(foe, target) <= target.damage
                if knocked_out:
                    self._log(f"Snipe Knocks Out {where} {foe.card(target.card_i).name} for {dmg}")
                    if self.trace_on and self.frames:
                        self._snipe_watch_from = len(self.frames) - 1
                else:
                    self._log(f"Snipe hits {where} {foe.card(target.card_i).name} for {dmg}")
                return
        attacker = me.card(me.active.card_i) if me.active else None
        active_hp = self._max_hp(foe, foe.active) - foe.active.damage
        dmg = amount
        if attacker:
            dmg = amount * weakness_multiplier(
                self._defender_weaknesses(me, foe, foe.card(foe.active.card_i)), attacker.types
            )
            dmg = max(0, dmg - resistance_reduce(foe.card(foe.active.card_i).resistances, attacker.types))
        if dmg >= active_hp > 0 or not foe.bench:
            self._add_attack_damage(foe, foe.active, dmg)
            self._bump("damage_dealt", dmg)
            self._log(f"Cruel Arrow hits Active {foe.card(foe.active.card_i).name} for {dmg}")
            return
        # Bench damage shields (Cruel Arrow "does damage", not counters). Battle Cage
        # explicitly still takes attack damage, so it never blocks here. When the bench
        # is shielded the attacker pivots to the Active instead of fizzling.
        if self._has_bench_shield(foe, "prevent_bench_damage_and_attack_effects"):
            self._add_attack_damage(foe, foe.active, dmg)
            self._bump("spherical_shield")
            self._bump("damage_dealt", dmg)
            self._log("Spherical Shield redirects bench damage to Active")
            return
        if self._bench_attack_damage_prevented(foe):
            self._add_attack_damage(foe, foe.active, dmg)
            self._bump("wave_veil")
            self._bump("damage_dealt", dmg)
            self._log("Wave Veil redirects bench damage to Active")
            return
        if self._has_bench_shield(foe, "prevent_bench_attack_damage_no_rulebox"):
            rulebox_bench = [m for m in foe.bench if self._has_rule_box(foe.card(m.card_i))]
            if not rulebox_bench:
                self._add_attack_damage(foe, foe.active, dmg)
                self._bump("flower_curtain")
                self._bump("damage_dealt", dmg)
                self._log("Flower Curtain redirects bench damage to Active")
                return
            target = min(rulebox_bench, key=lambda m: self._max_hp(foe, m) - m.damage)
            self._add_attack_damage(foe, target, amount)
            self._bump("bench_damage", amount)
            self._log(f"Cruel Arrow hits Bench {foe.card(target.card_i).name} for {amount}")
            return
        target = min(foe.bench, key=lambda m: self._max_hp(foe, m) - m.damage)
        self._add_attack_damage(foe, target, amount)
        self._bump("bench_damage", amount)
        self._log(f"Cruel Arrow hits Bench {foe.card(target.card_i).name} for {amount}")

    def _phantom_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        dive = ["Fire", "Psychic"]
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() != "dragapult ex":
                continue
            if not can_pay_energy(self._energy_pool(me, mon), dive):
                return mon
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == "munkidori":
                if "Darkness" not in self._energy_pool(me, mon):
                    return mon
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() in {"drakloak", "dreepy"}:
                if not can_pay_energy(self._energy_pool(me, mon), dive):
                    return mon
        for mon in me.in_play():
            if "fezandipiti" in me.card(mon.card_i).name.lower():
                if not can_pay_energy(self._energy_pool(me, mon), ["Colorless", "Colorless", "Colorless"]):
                    return mon
        return me.active

    def _phantom_dive_ready(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = next((a for a in card.attacks if "phantom dive" in a.name.lower()), None)
        if atk is None:
            return False
        return can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _retreat_phantom(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        if self._phantom_dive_ready(me, me.active):
            return
        for idx, mon in enumerate(me.bench):
            if self._phantom_dive_ready(me, mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return
        name = me.card(me.active.card_i).name.lower()
        if name == "budew":
            return
        for idx, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() == "budew":
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return

    def _damage_counter_bonus(self, atk) -> int | None:
        for effect in atk.effects:
            if effect.get("kind") == "damage_counter_bonus":
                return int(effect.get("per") or 10)
        text = (atk.text or "").lower()
        if "damage counter" in text and "more damage" in text and ("opponent" in text or "defending" in text):
            return 10
        return None

    def _effective_damage_for(self, me: Player, foe: Player, mon: Pokemon, atk) -> int:
        return self._raw_attack_damage(me, foe, mon, atk)

    def _effective_damage(self, me: Player, foe: Player, atk) -> int:
        assert me.active
        return self._effective_damage_for(me, foe, me.active, atk)

    def _choose_attack(self, me: Player, foe: Player, strat: StrategySpec):
        assert me.active and foe.active
        if strat.name == "doll":
            return doll_ai.choose_attack(self, me, foe)
        card = me.card(me.active.card_i)
        who = "a" if me.name == "A" else "b"
        attached = self._energy_pool(me, me.active)
        locked = me.active.disabled_attack or getattr(me.active, "disabled_self", None)
        legal = []
        for atk in self._attacks_for(me, me.active):
            if atk.name == locked:
                continue
            if any(e.get("kind") == "no_attack_second_first_turn" for e in atk.effects):
                if who != self.first and self._is_players_first_turn(who):
                    continue
            if any(e.get("kind") == "copy_discard_dragon_attack" for e in atk.effects) and not self._discard_dragon_attacks(me):
                continue
            if not can_pay_energy(attached, self._attack_cost(me, me.active, atk, foe)):
                continue
            if (
                any(e.get("kind") == "once_per_game" and e.get("flag") == "vstar" for e in atk.effects)
                and me.vstar_used
            ):
                continue
            legal.append(atk)
        if not legal:
            return None
        foe_name = foe.card(foe.active.card_i).name
        foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
        already_para = bool(foe.active.status & ST_PARALYZED)
        has_big = any(a.damage >= 100 for a in legal)
        snipe_prizes = 0
        snipe_extreme = False
        active_prizes = 0
        if strat.name in {"mew_baby", "baby"} and self._has_snipe(me):
            # Crackling Shot is a finisher. A 1-prize Knock Out that does not win the game is not used.
            snipe_amount = self._snipe_amount(me, foe)
            snipe_pick = self._snipe_pick(me, foe, snipe_amount) if snipe_amount > 0 else None
            snipe_prizes = snipe_pick[1] if snipe_pick else 0
            active_prizes = self._prizes_for_ko(foe.card(foe.active.card_i))
            hit_prizes = 0
            if foe_hp > 0:
                for cand in legal:
                    if cand.name == "Crackling Shot":
                        continue
                    if self._effective_damage(me, foe, self._resolved_attack(me, foe, cand)) >= foe_hp:
                        hit_prizes = active_prizes
                        break
            remaining = self.rules.prize_count - me.prizes_taken
            snipe_extreme = self._crackling_is_extreme(snipe_prizes, hit_prizes, remaining)
            if not snipe_extreme:
                legal = [cand for cand in legal if cand.name != "Crackling Shot"]
                if not legal:
                    return None
        best = None
        best_score = -1e9
        for atk in legal:
            resolved = self._resolved_attack(me, foe, atk)
            effective = self._effective_damage(me, foe, resolved)
            score = float(effective)
            if strat.name in {"mew_baby", "baby"} and self._has_snipe(me):
                if atk.name == "Crackling Shot" and snipe_extreme:
                    score += 10000 * snipe_prizes
                elif effective >= foe_hp > 0:
                    score += 10000 * active_prizes
            has_status = any(e.get("kind") == "status" for e in resolved.effects)
            has_para = any(e.get("kind") == "status" and e.get("status") == "paralyzed" for e in resolved.effects)
            if effective >= foe_hp > 0:
                score += 1000
            elif strat.name == "party" and "mewtwo" in card.name.lower() and effective > 0:
                # Acerola resets a non-KO. Wait for 260+ unless Transfer Charge is setting up.
                # Vs Dragapult there is no Acerola: Photon chip after Party instead of passing.
                if self._facing_phantom(me):
                    score += 80
                elif any(e.get("kind") == "transfer_charge" for e in atk.effects):
                    score += 80
                else:
                    score -= 400
            if has_status:
                if has_para and already_para:
                    score -= 40
                elif effective < foe_hp:
                    score += 35 * strat.prefer_status
                    if foe_name.lower() in {n.lower() for n in strat.status_targets}:
                        score += 25 * strat.prefer_status
            if any(e.get("kind") == "lock_items" for e in resolved.effects):
                if not foe.pending_item_lock and not foe.item_lock:
                    score += 45
            if any(e.get("kind") == "benched_30hp_pokemon_times" for e in resolved.effects):
                score += 50
                if effective >= foe_hp > 0:
                    score += 1000
            if any(e.get("kind") == "draw_until_hand" for e in resolved.effects):
                if len(me.hand) <= 2 and effective < foe_hp:
                    score += 80
            spread = self._spread_value(me, foe, me.active, resolved)
            if spread:
                score += spread
            if strat.name == "starmie" and "jetting blow" in atk.name.lower():
                # 120+200 beats Nebula Beam's 210. A Nebula KO still wins on the +1000.
                score += 200
            if strat.name in {"mew_baby", "baby"}:
                if any(e.get("kind") == "benched_pokemon_times" for e in resolved.effects):
                    bouncy = next(
                        (
                            a
                            for a in legal
                            if any(e.get("kind") == "benched_30hp_pokemon_times" for e in a.effects)
                        ),
                        None,
                    )
                    bouncy_dmg = self._effective_damage(me, foe, bouncy) if bouncy else 0
                    if effective > bouncy_dmg:
                        score += 80
                if any(e.get("kind") == "lock_items" for e in resolved.effects):
                    if not foe.pending_item_lock and not foe.item_lock and effective < foe_hp:
                        score += 35
                if self._is_mimed_games(atk):
                    bouncy = next((a for a in legal if any(e.get("kind") == "benched_30hp_pokemon_times" for e in a.effects)), None)
                    bouncy_dmg = self._effective_damage(me, foe, bouncy) if bouncy else 0
                    foe_available = [
                        a
                        for mon in foe.in_play()
                        for a in foe.card(mon.card_i).attacks
                        if not self._is_copy_attack(a) and not self._is_mimed_games(a)
                    ]
                    foe_forced = (
                        len(foe_available) <= 1
                        or (foe_available and min(self._effective_damage_for(me, foe, me.active, a) for a in foe_available) >= 70)
                    )
                    if effective >= foe_hp > 0 and bouncy_dmg < foe_hp:
                        score += 150
                    elif bouncy_dmg == 0 and effective > 0:
                        score += 120
                    elif effective > bouncy_dmg:
                        score += 85 if foe_forced else 65
                    elif effective == bouncy_dmg and effective > 0:
                        score += 10
            if any(e.get("kind") == "bench_damage_counters" for e in resolved.effects):
                score += 20
                if strat.name == "party" and self._facing_phantom(me) and "phantom dive" in resolved.name.lower():
                    score += 180
            # 0-damage Nuzzle loses to a real hit once Volt Tackle / Thunder Shock is online.
            if atk.damage == 0 and has_status and any(self._effective_damage(me, foe, a) >= 40 for a in legal):
                score -= 80
            if any(e.get("kind") in {"psychic_energy_times", "psychic_energy_bonus"} for e in resolved.effects):
                score = max(score, float(effective) * max(0.6, strat.prefer_damage))
                if strat.name in {"party", "g"} and any(e.get("kind") == "psychic_energy_times" for e in resolved.effects):
                    # Wonder Storm is the glass-cannon plan: fire whenever it chips or KOs.
                    score += 40 if effective >= foe_hp > 0 else 25
            if strat.name == "party" and self._facing_phantom(me) and "wondrous moon" in atk.name.lower():
                # After Party, 170 chips Dragapult toward two-hit range (and 6-prize math).
                score += 80 if effective >= foe_hp > 0 else 40
            if strat.name == "aura" and any(
                e.get("kind") == "attach_typed_energy_from_discard" for e in atk.effects
            ):
                if effective < foe_hp and self._aura_bench_wants_energy(me):
                    score += 220
            if any(e.get("kind") == "transfer_charge" for e in atk.effects):
                who = "a" if me.name == "A" else "b"
                if strat.name == "party" and self._want_storm_line(me, foe, who):
                    # Do not stall on Transfer Charge when Clefairy should be storming.
                    score -= 80
                elif strat.name == "party" and self._facing_phantom(me):
                    score -= 80
                elif strat.name == "party" and self._support_transfer_turn(me, foe):
                    score += 500
                elif strat.name == "party" and not any(
                    self._effective_damage(me, foe, a) >= foe_hp > 0 for a in legal
                ):
                    score += 90
                else:
                    score -= 20
            if any(e.get("kind") == "swallow_energy" for e in atk.effects) and not has_big:
                score += 120 * max(0.4, strat.prefer_damage)
            if any(e.get("kind") == "deck_count_bonus" for e in atk.effects) and len(me.deck) <= 3:
                score += 150
            if strat.name == "crunch":
                if "crunch" in atk.name.lower():
                    if effective >= foe_hp > 0:
                        score += 500
                    elif len(me.deck) <= 3:
                        score += 80
                    else:
                        score += 20
                elif "punch" in atk.name.lower() and effective < foe_hp:
                    # Draw 2 while loading toward the thin-deck OHKO.
                    score += 40
            if any(e.get("kind") == "search_item" for e in atk.effects):
                need_balls = any(
                    me.card(i).name.lower() in {"ultra ball", "poké ball", "poke ball"} for i in me.deck
                ) and not any(
                    me.card(i).name.lower() in {"ultra ball", "poké ball", "poke ball"} for i in me.hand
                )
                hunt = [n.lower() for n in (strat.search_aces or strat.protect)]
                missing_ace = [
                    n
                    for n in hunt
                    if n not in {me.card(m.card_i).name.lower() for m in me.in_play()}
                    and n not in {me.card(i).name.lower() for i in me.hand}
                ]
                if strat.item_spend < 0.75:
                    score += 90 if need_balls and missing_ace else -15
                else:
                    score += 100 if need_balls else 25
            if any(e.get("kind") == "call_family" for e in atk.effects):
                fam = next(e for e in atk.effects if e.get("kind") == "call_family")
                slots = self._bench_limit(me) - len(me.bench)
                missing_ace = [
                    n
                    for n in strat.search_aces
                    if n.lower() not in {me.card(m.card_i).name.lower() for m in me.in_play()}
                    and n.lower() not in {me.card(i).name.lower() for i in me.hand}
                ]
                if strat.name == "party" and (fam.get("name") or "").lower() == "clefairy":
                    who = "a" if me.name == "A" else "b"
                    dump = self._invitation_dump_available(me, who, fam)
                    score += (90 + 20 * dump) if dump else -50
                elif strat.name in {"g", "party"} and slots > 0:
                    have = self._count_named_in_play(me, "Clefairy")
                    cap = 3 if strat.name == "g" else self._clefairy_play_cap(me)
                    deck_has = any(self._is_clefairy(me.card(i)) for i in me.deck)
                    if have < cap and deck_has:
                        score += 90
                    elif slots > 0:
                        score += 20
                    else:
                        score -= 40
                elif strat.hold_as_energy:
                    score += 80 if slots > 0 and missing_ace else -40
                else:
                    score += 70 if slots > 0 and missing_ace else (20 if slots > 0 else -20)
            if any(e.get("kind") == "recoil" for e in atk.effects):
                recoil = next(int(e.get("amount") or 0) for e in atk.effects if e.get("kind") == "recoil")
                self_hp = max(0, self._max_hp(me, me.active) - me.active.damage)
                if recoil >= self_hp > 0 and effective < foe_hp:
                    score -= 500
            if any(e.get("kind") == "energy_attack_lock" for e in atk.effects):
                max_e = next(int(e.get("max_energy") or 2) for e in atk.effects if e.get("kind") == "energy_attack_lock")
                if foe.active and len(foe.active.energy) <= max_e:
                    score += 80 * strat.prefer_status
            if any(e.get("kind") == "recycle_trainer_from_discard" for e in atk.effects):
                trainers = sum(1 for i in me.discard if me.card(i).is_trainer)
                score += 45 if trainers else -25
            if any(e.get("kind") == "disable_attack" for e in atk.effects) and foe.active:
                best_foe = max((a.damage for a in foe.card(foe.active.card_i).attacks), default=0)
                if best_foe >= 80 and effective < foe_hp:
                    score += 35
            if any(e.get("kind") == "evolve_from_deck" for e in atk.effects):
                score += 110 if self._g_nurturer_target(me) is not None else -25
            if any(e.get("kind") == "recycle_energy_from_discard" for e in atk.effects):
                nrg = sum(1 for i in me.discard if me.card(i).is_energy)
                score += 70 if nrg >= 2 else (25 if nrg else -30)
            if any(e.get("kind") == "require_equal_hands" for e in atk.effects):
                score += 90 if len(me.hand) == len(foe.hand) else -200
            if any(e.get("kind") == "require_opponent_prizes" for e in atk.effects):
                allowed = set()
                for e in atk.effects:
                    if e.get("kind") == "require_opponent_prizes":
                        allowed.update(int(v) for v in (e.get("values") or []))
                score += 80 if len(foe.prizes) in allowed else -90
            if any(e.get("kind") == "damage_one_pokemon" for e in atk.effects):
                amt = next(int(e.get("amount") or 0) for e in atk.effects if e.get("kind") == "damage_one_pokemon")
                score += min(60, amt)
            if any(e.get("kind") == "prevent_basic_damage" for e in atk.effects):
                if foe.active and foe.card(foe.active.card_i).is_basic and effective < foe_hp:
                    score += 70
            if any(e.get("kind") == "reduce_damage_next_turn" for e in atk.effects):
                score += 25 if not me.active.reduce_damage_next_turn else 8
            if any(e.get("kind") == "set_defender_weakness" for e in atk.effects):
                if self._colorless_weakness_on(foe):
                    score -= 50
                elif effective >= foe_hp > 0:
                    score += 10
                else:
                    follow = any("Colorless" in (me.card(m.card_i).types or []) for m in me.in_play())
                    score += 90 if follow else 45
            if any(e.get("kind") in {"mill_opponent", "coin_mill_opponent"} for e in atk.effects):
                score += 15 if strat.hold_as_energy else 55
                if strat.name == "mill" and any(e.get("kind") == "coin_mill_opponent" for e in atk.effects):
                    score += 40
            if strat.name == "roast" and any(e.get("kind") == "devolve_benched" for e in atk.effects):
                if any(me.card(m.card_i).name.lower() == "chandelure" for m in me.bench):
                    score += 2000
                else:
                    score -= 500
            if strat.name == "roast" and any(e.get("kind") == "playground" for e in atk.effects):
                if self._roast_wants_playground(me, who):
                    score += 2500
                else:
                    score -= 500
            if strat.name == "roast" and any(e.get("kind") == "shuffle_hand_then_draw" for e in atk.effects):
                score += 80 if self._roast_wants_eeek(me, who) else -500
            if (
                strat.name == "roast"
                and self._roast_attack_sleeps_opponent(atk)
                and foe.active
                and not (foe.active.status & ST_ASLEEP)
            ):
                score += 1800
            if strat.name == "mill" and any(e.get("kind") == "playground" for e in resolved.effects):
                score += 140
            if strat.name == "mill" and any(e.get("kind") == "topdeck_lost_zone" for e in resolved.effects):
                score += 120
            if strat.name == "mill" and any(e.get("kind") == "move_opponent_energy" for e in resolved.effects):
                score += 90 if any(mon.energy for mon in foe.in_play()) else 40
            if any(e.get("kind") == "draw" for e in atk.effects) and atk.damage <= 30:
                score += 15
            if any(e.get("kind") == "hand_count_times" for e in resolved.effects):
                if effective >= foe_hp > 0:
                    score += 10000
                else:
                    score -= 400
            if any(e.get("kind") == "take_prizes_if_hand" for e in resolved.effects):
                spec = next(e for e in resolved.effects if e.get("kind") == "take_prizes_if_hand")
                if len(me.hand) == int(spec.get("hand") or -1):
                    score += 10000
                else:
                    score -= 10000
            if strat.name == "celebration" and any(
                e.get("kind") == "recycle_items_from_discard" for e in resolved.effects
            ):
                if self._celebration_needs_junk_hunt(me):
                    score += 800
            if strat.name == "celebration" and "tantrum" in atk.name.lower():
                score -= 900
            if strat.name == "celebration" and "collect" in atk.name.lower():
                if effective < foe_hp:
                    score += 200
            if strat.name == "celebration" and "double draw" in atk.name.lower() and not self._hand_fling_would_ko(me, foe):
                score += 500
            if strat.name == "thorns" and "turbo energize" in atk.name.lower():
                cyclone_ko = any(
                    other.name.lower() == "volt cyclone"
                    and self._effective_damage(me, foe, other) >= foe_hp > 0
                    for other in legal
                )
                basics = any(is_basic_energy(me.card(i)) for i in me.deck)
                if me.bench and basics and not cyclone_ko:
                    score += 200
            if best is None or score > best_score:
                best, best_score = atk, score
        if strat.name == "party" and best is not None:
            effective = self._effective_damage(me, foe, self._resolved_attack(me, foe, best))
            setup = any(
                e.get("kind") in {"transfer_charge", "call_family"} for e in best.effects
            )
            moon_ko = (
                self._facing_phantom(me)
                and "wondrous moon" in best.name.lower()
                and effective >= foe_hp > 0
            )
            if effective <= 0 and not setup:
                return None
            if (
                effective < foe_hp
                and not setup
                and "mewtwo" in card.name.lower()
                and not self._facing_phantom(me)
            ):
                return None
            if (
                self._facing_phantom(me)
                and "wondrous moon" in best.name.lower()
                and effective <= 0
            ):
                return None
            if (
                self._facing_phantom(me)
                and "shooting moons" in best.name.lower()
                and effective <= 0
            ):
                return None
            if moon_ko:
                return best
        if strat.name == "celebration" and best is not None:
            resolved = self._resolved_attack(me, foe, best)
            effective = self._effective_damage(me, foe, resolved)
            if any(e.get("kind") == "hand_count_times" for e in resolved.effects) and effective >= foe_hp > 0:
                return best
            if self._celebration_needs_junk_hunt(me) and any(
                e.get("kind") == "recycle_items_from_discard" for e in resolved.effects
            ):
                return best
            if "collect" in best.name.lower() and effective < foe_hp:
                return best
            if "double draw" in best.name.lower() and not self._hand_fling_would_ko(me, foe):
                return best
            return None
        if strat.name == "slash" and best is not None:
            effective = self._effective_damage(me, foe, best)
            # Acerola resets a non-KO; 90 HP Floragato then dies to Demolish.
            if self._is_floragato(card) and effective < foe_hp:
                return None
            if self._is_slash_tank(card) and effective < foe_hp:
                return None
        if strat.name == "roast" and best is not None:
            kinds = {e.get("kind") for e in best.effects}
            if "devolve_benched" in kinds:
                if any(me.card(m.card_i).name.lower() == "chandelure" for m in me.bench):
                    return best
                return None
            if "playground" in kinds and self._roast_wants_playground(me, who):
                return best
            if "shuffle_hand_then_draw" in kinds and self._roast_wants_eeek(me, who):
                return best
            if self._roast_attack_sleeps_opponent(best) and foe.active and not (foe.active.status & ST_ASLEEP):
                return best
            return None
        return best

    def _apply_status(self, mon: Pokemon, status: str) -> None:
        bit = {
            "paralyzed": ST_PARALYZED,
            "asleep": ST_ASLEEP,
            "confused": ST_CONFUSED,
            "poisoned": ST_POISONED,
            "burned": ST_BURNED,
        }.get(status)
        if not bit:
            return
        owner = self._owner_of(mon)
        if owner is not None and self._status_blocked(owner, mon, status):
            self._bump("special_condition_blocked")
            return
        if bit & VOLATILE:
            mon.status &= ~VOLATILE
        mon.status |= bit

    def _check_ko(self, victim_owner: Player, slayer: Player, victim_who: str) -> bool:
        knocked = []
        if victim_owner.active and self._max_hp(victim_owner, victim_owner.active) <= victim_owner.active.damage:
            knocked.append(("active", victim_owner.active))
        for mon in victim_owner.bench:
            if self._max_hp(victim_owner, mon) <= mon.damage:
                knocked.append(("bench", mon))
        if not knocked:
            return False
        frame_start = len(self.frames)
        snipe_frame = self._snipe_watch_from
        self._snipe_watch_from = None
        if self.trace_on:
            self._promote_paint_from = frame_start
        won = False
        slayer_who = "a" if slayer.name == "A" else "b"
        for where, mon in knocked:
            if where == "bench" and mon in victim_owner.bench:
                victim_owner.bench.remove(mon)
            card = victim_owner.card(mon.card_i)
            name = card.name
            if victim_who == "a" and (card.hp or 0) == 30:
                self._bump("baby_ko_bench_a" if where == "bench" else "baby_ko_active_a")
            n = self._prizes_for_ko(card)
            cut, mill_n = self._ko_tool_mods(victim_owner, mon)
            stadium_cut = self._stadium_prize_cut(victim_owner, mon)
            cut += stadium_cut
            n = max(0, n - cut)
            if stadium_cut:
                self._bump("market_prize_cut", stadium_cut)
            self._discard_mon(victim_owner, mon)
            if mill_n:
                self._mill_opponent(victim_owner, slayer, mill_n)
                self._bump("shovel_mill")
            self._take_prizes(slayer, n)
            self._bump(f"ko:{name}")
            if n == 0:
                extra = " (no Prize cards)"
                self._bump("ko_no_prize")
            elif n > 1:
                extra = f" ({n} prize cards)"
            else:
                extra = ""
            self._log(f"{name} was Knocked Out{extra}")
            if self.current == slayer_who:
                victim_owner.ko_since_opp_turn = True
            if slayer.prizes_taken >= self.rules.prize_count or not slayer.prizes:
                won = True
        discard_start = len(self.frames)
        discarded = self._enforce_tera_bench(victim_owner)
        self._drop_bench_from_frames(frame_start, discard_start, victim_who, discarded)
        if victim_owner.active and self._max_hp(victim_owner, victim_owner.active) <= victim_owner.active.damage:
            victim_owner.active = None
        if won:
            self.winner, self.reason = slayer_who, "took all prize cards"
            self._promote_paint_from = None
            if snipe_frame is not None:
                self._refresh_frame(snipe_frame)
            return True
        if victim_owner.active is None:
            if not victim_owner.bench:
                self.winner, self.reason = slayer_who, "opponent has no Pokémon in play"
                self._promote_paint_from = None
                if snipe_frame is not None:
                    self._refresh_frame(snipe_frame)
                return True
            idx = self._promote_idx(victim_owner, victim_who)
            victim_owner.active = victim_owner.bench.pop(idx)
            self._paint_promoted_active(victim_owner)
        else:
            self._promote_paint_from = None
        if snipe_frame is not None:
            self._refresh_frame(snipe_frame)
        return False

    def _ko_tool_mods(self, owner: Player, mon: Pokemon) -> tuple[int, int]:
        """Prize cut and attack-KO mill from the tool sentence. The tool is still attached."""
        if mon.tool is None:
            return 0, 0
        attacked = id(mon) in self._attack_damaged_ids
        cut = 0
        mill_n = 0
        for eff in parse_trainer_effects(owner.card(mon.tool).text or ""):
            if eff.get("kind") == "fewer_prizes_on_ko":
                if eff.get("attack_only") and not attacked:
                    continue
                cut += int(eff.get("count") or 0)
            elif eff.get("kind") == "mill_top_on_attack_ko" and attacked:
                mill_n += int(eff.get("count") or 0)
        return cut, mill_n

    def _stadium_prize_cut(self, owner: Player, mon: Pokemon) -> int:
        """Black Market: Darkness Pokémon with Darkness Energy, Knocked Out by an attack."""
        attacked = id(mon) in self._attack_damaged_ids
        card = owner.card(mon.card_i)
        cut = 0
        for eff in self.stadium_effects or []:
            if eff.get("kind") != "fewer_prizes_on_ko":
                continue
            if eff.get("attack_only") and not attacked:
                continue
            need_type = eff.get("require_type")
            if need_type and need_type not in (card.types or []):
                continue
            need_energy = eff.get("require_energy")
            if need_energy and self._typed_energy_units(owner, mon, str(need_energy)) <= 0:
                continue
            cut += int(eff.get("count") or 0)
        return cut

    def _place_discarded(self, player: Player, card_i: int) -> None:
        if self._is_prism_star(player.card(card_i)):
            player.lost_zone.append(card_i)
            self._bump("prism_lost_zone")
            return
        player.discard.append(card_i)

    def _promote_idx(self, player: Player, who: str) -> int:
        if not player.bench:
            return 0
        strat = self.strats[who]
        foe = self.players["b" if who == "a" else "a"]
        if strat.name == "thorns":
            return self._thorns_promote_idx(player)
        if strat.name == "roast":
            return self._roast_promote_idx(player)
        storm = strat.name == "party" and self._want_storm_line(player, foe, who)

        def baby_prio(card: Card) -> int:
            return {"cleffa": 3, "igglybuff": 4}.get(card.name.lower(), 5)

        def prio(i: int) -> float:
            mon = player.bench[i]
            name = player.card(mon.card_i).name.lower()
            if strat.name == "kecleon":
                if name == "kecleon":
                    card = player.card(mon.card_i)
                    whip = next((atk for atk in card.attacks if "colorful whip" in atk.name.lower()), None)
                    if whip and can_pay_energy(
                        self._energy_pool(player, mon), self._attack_cost(player, mon, whip)
                    ):
                        return 0
                    return 1
                return {"druddigon": 2, "hoopa-ex": 3, "fezandipiti ex": 4, "latias ex": 6}.get(name, 5)
            if strat.name == "doll":
                return doll_ai.promote_rank(self, player, i)
            if strat.name == "mill":
                return self._mill_promote_rank(player, mon)
            if strat.name in {"electro_rain", "regidrago"}:
                best = self._best_spread_mon(player, foe)
                return 0 if best is mon else 5
            if strat.name in {"mew_baby", "baby"}:
                if self._rulebox_lock_on_opponent(player):
                    rank = self._baby_wall_rank(player.card(mon.card_i))
                    if rank < 9:
                        return self._baby_pick_rank(player, foe, mon)
                    if name == "mew ex":
                        return 20
                    return 10
                if name == "mew ex":
                    return 0
                if "radiant charizard" in name and bool(mon.energy):
                    return 1
                if name == "budew":
                    harder = self._baby_hits_harder(player, foe, mon)
                    if harder:
                        return min(baby_prio(player.card(other.card_i)) for other in harder) + 0.5
                    return 2
                if name == "cleffa":
                    return 3
                if name == "igglybuff":
                    return 4
                if name == "elekid":
                    return 4.5
                return 5
            if strat.name == "slash":
                if self._slash_ko(player, foe, mon):
                    return 0
                if self._is_slash_tank(player.card(mon.card_i)):
                    return 1
                if name == "floragato":
                    return 2
                if name == "sprigatito":
                    return 3
                return 9
            if strat.name == "shock":
                if self._shock_chip_ready(player, mon):
                    return 0
                if self._roselia_can_scent(player, mon):
                    return 1
                if self._spinarak_can_sting(player, mon):
                    return 2
                if name == "roselia":
                    return 3
                if name == "plusle":
                    return 4
                if name == "spinarak":
                    return 5
                return 9
            if strat.name == "party" and storm:
                if self._is_clefairy(player.card(mon.card_i)):
                    if self._can_pay_wonder_storm(player, mon):
                        return 0
                    return 5 + max(0, 6 - len(mon.energy))
                # Unpowered Clefairy into Thunder Shock is a free KO — promote Mewtwo first.
                if "mewtwo" in name:
                    return 1
                if name == "clefable ex":
                    return 2
                return 9
            if strat.name == "party":
                if self._facing_slash(player):
                    if self._photon_ko(player, foe) or self._photon_finish(player, foe, who):
                        if "mewtwo" in name:
                            return 0
                        return 9
                    if "mega clefable" in name:
                        return 0
                    if "mewtwo" in name:
                        return 1
                    if name == "clefable ex":
                        return 2
                    if self._is_clefairy(player.card(mon.card_i)):
                        return 11
                    return 12
                if self._facing_phantom(player):
                    if self._moon_ko(player, foe, mon):
                        return 0
                    if self._photon_ko(player, foe) or self._photon_finish(player, foe, who):
                        if "mewtwo" in name:
                            return 0
                        return 9
                    survives = self._survives_dive(player, mon)
                    if "mega clefable" in name:
                        return 0 if survives else 10
                    if "mewtwo" in name:
                        return 1 if survives else 9
                    if name == "clefable ex":
                        return 2 if survives else 8
                    if self._is_clefairy(player.card(mon.card_i)):
                        return 6
                    return 12
                if self._want_four_one_line(player, foe):
                    if self._photon_ko(player, foe) or not self._four_one_keep_partying(player, foe):
                        if "mewtwo" in name:
                            return 0
                        return 9
                    if self._is_clefairy(player.card(mon.card_i)):
                        return 0 if not mon.energy else 1
                    if "mewtwo" in name:
                        return 8
                    return 9
                if self._want_three_one_mega_wall(player, foe) and self._mega_mon(player) is None:
                    if self._is_clefairy(player.card(mon.card_i)):
                        return 0 if not mon.energy else 1
                    if "mewtwo" in name:
                        return 8
                    return 9
                if self._want_three_two_combo(player, foe):
                    if "mewtwo" in name:
                        return 1 + (5 if self._belt_on(player, mon) else 0) + min(len(mon.energy), 3)
                    if name == "clefable":
                        return 8
                    if name == "clefable ex":
                        return 9
                    return 12
                if "mega clefable" in name:
                    return 0
                if "mewtwo" in name:
                    # Promote Transfer support (no Belt, less energy) ahead of the main attacker.
                    return 1 + (5 if self._belt_on(player, mon) else 0) + min(len(mon.energy), 3)
                if name == "clefable ex":
                    return 8
                if name == "clefable":
                    return 9
                return 12
            if strat.name == "g":
                ko, _dmg = self._g_best_hit(player, foe, mon)
                if ko:
                    return 0
                if "mega clefable" in name and (self._facing_demolish(player) or self._facing_slash(player)):
                    return 1
                if name == "flutter mane" and self._g_wants_flutter_shutoff(foe):
                    return 2
                if self._is_clefairy(player.card(mon.card_i)) and not mon.ability_used:
                    return 3
                return 5
            if strat.name == "demolish" and "ogerpon" in name:
                return 0
            return 5

        return min(range(len(player.bench)), key=prio)

    def _is_prism_star(self, card: Card) -> bool:
        """A discard sends this card to the Lost Zone.

        Celebi ◇ carries Prism Star in its traits. Black Market ◇ prints the
        same rule as the same-name sentence and does not use those words.
        """
        blob = " ".join(card.traits or []).lower()
        if "prism star" in blob:
            return True
        text = (card.text or "").lower()
        if "prism star" in text and "discard pile" in text and "lost zone" in text:
            return True
        return "same name" in text and "discard pile" in text and "lost zone instead" in text

    def _put_discarded(self, player: Player, card_i: int) -> None:
        if self._is_prism_star(player.card(card_i)):
            player.lost_zone.append(card_i)
            self._bump("prism_lost_zone")
            return
        player.discard.append(card_i)

    def _scarf_saves(self, player: Player, mon: Pokemon) -> bool:
        if mon.tool is None:
            return False
        attacked = id(mon) in self._attack_damaged_ids
        for eff in parse_trainer_effects(player.card(mon.tool).text or ""):
            if eff.get("kind") != "ko_to_hand":
                continue
            if eff.get("attack_only") and not attacked:
                continue
            return True
        return False

    def _discard_mon(self, player: Player, mon: Pokemon) -> None:
        stack = self._pokemon_stack(mon)
        if self._scarf_saves(player, mon):
            top, *under = stack
            player.hand.append(top)
            for card_i in under:
                self._put_discarded(player, card_i)
            for card_i in self._detach_cards(mon):
                self._put_discarded(player, card_i)
            self._bump("rescue_scarf")
            mon.underneath.clear()
            if player.active is mon:
                player.active = None
            elif mon in player.bench:
                player.bench.remove(mon)
            self._log(f"{player.card(top).name} returns to {player.name}'s hand")
            return
        elif any(eff.get("kind") == "ko_to_lost_zone" for eff in (self.stadium_effects or [])):
            player.lost_zone.extend(stack)
            player.discard.extend(self._detach_cards(mon))
            self._bump("lost_city")
        else:
            for card_i in stack:
                self._put_discarded(player, card_i)
            player.discard.extend(self._detach_cards(mon))
        mon.underneath.clear()
        if player.active is mon:
            player.active = None

    def _take_prize(self, player: Player) -> None:
        self._take_prizes(player, 1)

    def _take_prizes(self, player: Player, n: int) -> int:
        got = 0
        for _ in range(max(0, n)):
            if not player.prizes:
                break
            player.hand.append(player.prizes.pop())
            player.prizes_taken += 1
            got += 1
        return got

    def _prizes_for_ko(self, card: Card) -> int:
        eff = self._proxy_effect(card)
        if eff and eff.get("no_prize"):
            return 0
        if not self.rules.extra_prize_for_ex:
            return 1
        if self._is_mega_ex(card):
            return 3
        if self._is_ex(card) or self._is_pokemon_v(card) or self._is_pokemon_gx(card):
            return 2
        return 1

    def _is_ex(self, card: Card) -> bool:
        return card.name.lower().rstrip().endswith(" ex")

    def _is_mega_ex(self, card: Card) -> bool:
        return card.name.lower().startswith("mega ") and self._is_ex(card)

    def _is_copy_attack(self, atk) -> bool:
        effects = atk.effects or []
        if any(e.get("kind") == "copy_discard_dragon_attack" for e in effects):
            return False
        return any(e.get("kind") == "copy_active_attack" for e in effects) or (
            "use it as this attack" in (atk.text or "").lower()
        )

    def _is_mimed_games(self, atk) -> bool:
        name = (atk.name or "").lower()
        text = (atk.text or "").lower()
        return name == "mimed games" or "use the chosen attack as this attack" in text

    def _resolved_mimed_games(self, me: Player, foe: Player, atk):
        if not self._is_mimed_games(atk) or not foe.active:
            return atk
        available = []
        for mon in foe.in_play():
            card = foe.card(mon.card_i)
            for a in card.attacks:
                if not self._is_copy_attack(a) and not self._is_mimed_games(a):
                    available.append(a)
        if not available:
            return atk

        def foe_cost(cand) -> float:
            dmg = self._effective_damage_for(me, foe, me.active, cand)
            foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
            score = float(dmg)
            if dmg >= foe_hp > 0:
                score += 1000.0  # Foe avoids choosing an attack that knocks out their own active!
            for e in (cand.effects or []):
                kind = e.get("kind")
                if kind == "bench_damage_counters":
                    score += float(int(e.get("counters") or 1) * 10)
                elif kind == "recoil":
                    score -= 50.0  # Foe prefers recoil on user
                elif kind == "status" and e.get("status") in {"paralyzed", "asleep"}:
                    score += 40.0
                elif kind == "lock_items":
                    score += 35.0
                elif kind in {"draw", "draw_until_hand"}:
                    score += 25.0
            return score

        return min(available, key=foe_cost)

    def _metronome_hit_score(self, me: Player, foe: Player, mon: Pokemon, atk) -> float:
        """We choose the copy: KO prizes + Active damage + bench counters, not Mime Jr's min."""
        if not foe.active:
            return 0.0
        dmg = self._raw_attack_damage(me, foe, mon, atk)
        score = float(dmg)
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        if dmg >= hp > 0:
            score += 1000.0 * self._prizes_for_ko(foe.card(foe.active.card_i))
        for effect in atk.effects or []:
            if effect.get("kind") == "bench_damage_counters":
                score += 10.0 * int(effect.get("counters") or 1)
        return score

    def _resolved_attack(self, me: Player, foe: Player, atk, attacker: Pokemon | None = None):
        """Pay Metronome or Mimed Games cost; resolve copied attack's damage and effects."""
        if any(e.get("kind") == "copy_discard_dragon_attack" for e in (atk.effects or [])):
            return self._resolved_discard_dragon(me, foe, atk)
        if self._is_mimed_games(atk):
            return self._resolved_mimed_games(me, foe, atk)
        if not self._is_copy_attack(atk) or not foe.active:
            return atk
        copies = [
            cand
            for cand in foe.card(foe.active.card_i).attacks
            if not self._is_copy_attack(cand) and not self._is_mimed_games(cand)
        ]
        if not copies:
            return atk
        mon = attacker or me.active
        if mon is None:
            return max(copies, key=lambda cand: cand.damage)
        return max(copies, key=lambda cand: self._metronome_hit_score(me, foe, mon, cand))

    def _metronome_clefable_in_hand(self, me: Player) -> int | None:
        best: tuple[int, int] | None = None
        for i in me.hand:
            card = me.card(i)
            if card.name.lower() != "clefable":
                continue
            metro = next((a for a in card.attacks if self._is_copy_attack(a)), None)
            if metro is None:
                continue
            cost = len(metro.cost)
            if best is None or cost < best[0]:
                best = (cost, i)
        return None if best is None else best[1]

    def _copy_would_ko(
        self,
        me: Player,
        foe: Player,
        mon: Pokemon,
        evo: Card,
        extra_colorless: int = 0,
        as_card_i: int | None = None,
    ) -> bool:
        if not foe.active:
            return False
        metro = next((a for a in evo.attacks if self._is_copy_attack(a)), None)
        pool = self._energy_pool(me, mon) + ["Colorless"] * extra_colorless
        if metro is None or not can_pay_energy(pool, metro.cost):
            return False
        old = mon.card_i
        if as_card_i is not None:
            mon.card_i = as_card_i
        try:
            copied = self._resolved_attack(me, foe, metro, attacker=mon)
            hp = self._max_hp(foe, foe.active) - foe.active.damage
            return self._raw_attack_damage(me, foe, mon, copied) >= hp > 0
        finally:
            mon.card_i = old

    def _metronome_extra_colorless(self, me: Player) -> int:
        return 0 if me.energy_attached else 1

    def _metronome_can_pay(
        self, me: Player, mon: Pokemon, evo: Card, extra_colorless: int = 0
    ) -> bool:
        metro = next((a for a in evo.attacks if self._is_copy_attack(a)), None)
        pool = self._energy_pool(me, mon) + ["Colorless"] * extra_colorless
        return metro is not None and can_pay_energy(pool, metro.cost)

    def _metronome_copy_worth_attacking(
        self,
        me: Player,
        foe: Player,
        mon: Pokemon,
        evo: Card,
        extra_colorless: int = 0,
        as_card_i: int | None = None,
    ) -> bool:
        """Fire Metronome on a KO, or copy Phantom Dive (200 + 6 bench counters)."""
        if not foe.active:
            return False
        if not self._metronome_can_pay(me, mon, evo, extra_colorless):
            return False
        old = mon.card_i
        if as_card_i is not None:
            mon.card_i = as_card_i
        try:
            metro = next(a for a in evo.attacks if self._is_copy_attack(a))
            copied = self._resolved_attack(me, foe, metro, attacker=mon)
            dmg = self._raw_attack_damage(me, foe, mon, copied)
            hp = self._max_hp(foe, foe.active) - foe.active.damage
            if dmg >= hp > 0:
                return True
            if any(e.get("kind") == "bench_damage_counters" for e in (copied.effects or [])):
                return dmg >= copied.damage > 0
            return False
        finally:
            mon.card_i = old

    def _metronome_ready_mon(self, me: Player, foe: Player) -> Pokemon | None:
        extra = self._metronome_extra_colorless(me)
        for mon in me.in_play():
            card = me.card(mon.card_i)
            if not any(self._is_copy_attack(a) for a in card.attacks):
                continue
            if self._metronome_copy_worth_attacking(me, foe, mon, card, extra_colorless=extra):
                return mon
        return None

    def _with_foe_active(self, foe: Player, mon: Pokemon, fn):
        """Run fn with mon as Active, not also sitting on the bench (Dive counters)."""
        if mon is foe.active:
            return fn()
        if mon not in foe.bench:
            return fn()
        saved = foe.active
        idx = foe.bench.index(mon)
        foe.bench.pop(idx)
        if saved is not None:
            foe.bench.append(saved)
        foe.active = mon
        try:
            return fn()
        finally:
            if saved is not None and saved in foe.bench:
                foe.bench.remove(saved)
            foe.active = saved
            foe.bench.insert(idx, mon)

    def _metronome_probe(self, me: Player) -> tuple[Pokemon, Card, int | None] | None:
        """Best in-play or evolvable Metronome that can pay this turn (attach still open)."""
        extra = self._metronome_extra_colorless(me)
        who = "a" if me.name == "A" else "b"
        ready: list[tuple[Pokemon, Card, int | None]] = []
        for mon in me.in_play():
            card = me.card(mon.card_i)
            if not any(self._is_copy_attack(a) for a in card.attacks):
                continue
            if self._metronome_can_pay(me, mon, card, extra):
                ready.append((mon, card, None))
        if ready:
            return max(ready, key=lambda row: (1 if row[0] is me.active else 0, len(row[0].energy)))
        evo_i = self._metronome_clefable_in_hand(me)
        if evo_i is None:
            return None
        evo = me.card(evo_i)
        cands: list[tuple[Pokemon, Card, int | None]] = []
        for mon in me.in_play():
            if not self._is_clefairy(me.card(mon.card_i)):
                continue
            if not self._can_evolve_now(me, who, mon, evo):
                continue
            if self._metronome_can_pay(me, mon, evo, extra):
                cands.append((mon, evo, evo_i))
        if not cands:
            return None
        return max(cands, key=lambda row: (len(row[0].energy), 1 if row[0] is me.active else 0))

    def _metronome_boss_target(self, me: Player, foe: Player) -> Pokemon | None:
        """Gust the bench Pokémon whose attack we most want to copy (Dragapult Dive)."""
        if not foe.bench or not foe.active:
            return None
        probe = self._metronome_probe(me)
        if probe is None:
            return None
        mon, evo, as_card_i = probe
        extra = self._metronome_extra_colorless(me)

        def vs(defender: Pokemon) -> float:
            def inner() -> float:
                old = mon.card_i
                if as_card_i is not None:
                    mon.card_i = as_card_i
                try:
                    if not self._metronome_copy_worth_attacking(
                        me, foe, mon, evo, extra_colorless=extra
                    ):
                        return -1.0
                    metro = next(a for a in evo.attacks if self._is_copy_attack(a))
                    copied = self._resolved_attack(me, foe, metro, attacker=mon)
                    return self._metronome_hit_score(me, foe, mon, copied)
                finally:
                    mon.card_i = old

            return float(self._with_foe_active(foe, defender, inner))

        best: Pokemon | None = None
        best_score = -1.0
        for benched in list(foe.bench):
            s = vs(benched)
            if s > best_score:
                best_score = s
                best = benched
        if best is None or best_score < 0:
            return None
        current_score = vs(foe.active)
        if current_score >= best_score:
            return None
        return best

    def _metronome_line_this_turn(self, me: Player, foe: Player) -> bool:
        probe = self._metronome_probe(me)
        if probe is not None:
            mon, evo, as_card_i = probe
            extra = self._metronome_extra_colorless(me)
            if self._metronome_copy_worth_attacking(
                me, foe, mon, evo, extra_colorless=extra, as_card_i=as_card_i
            ):
                return True
            if self._metronome_boss_target(me, foe) is not None:
                return True
        if me.item_lock or self._first_named(me, "Poké Pad") is None:
            return False
        return self._party_wants_pad_metronome(me)

    def _try_evolve_metronome(self, me: Player, foe: Player) -> bool:
        """Evolve 1-energy CLC Metronome onto a Clefairy when the copy KOs or copies Dive."""
        evo_i = self._metronome_clefable_in_hand(me)
        if evo_i is None or not me.active:
            return False
        if self._photon_ko(me, foe):
            return False
        who = "a" if me.name == "A" else "b"
        evo = me.card(evo_i)
        extra = 0 if me.energy_attached else 1
        candidates: list[Pokemon] = []
        for mon in me.in_play():
            if not self._is_clefairy(me.card(mon.card_i)):
                continue
            if not self._can_evolve_now(me, who, mon, evo):
                continue
            if self._metronome_copy_worth_attacking(
                me, foe, mon, evo, extra_colorless=extra, as_card_i=evo_i
            ):
                candidates.append(mon)
        if not candidates:
            return False
        target = max(candidates, key=lambda m: (len(m.energy), 1 if m is me.active else 0))
        self._do_evolve(me, target, evo_i)
        self._bump("metronome_evolve")
        return True

    def _is_ogerpon(self, card: Card) -> bool:
        return "ogerpon" in card.name.lower()

    def _is_mr_mime(self, card: Card) -> bool:
        return card.name.lower() in {"mr. mime", "mr mime"}

    def _is_orthworm(self, card: Card) -> bool:
        return "orthworm" in card.name.lower()

    def _is_clefairy(self, card: Card) -> bool:
        return card.name.lower() == "clefairy"

    def _is_dragon(self, card: Card) -> bool:
        return "Dragon" in (card.types or [])

    def _fairy_zone_in_play(self, me: Player) -> bool:
        for mon in me.in_play():
            if self._abilities_suppressed(me, mon):
                continue
            for abi in me.card(mon.card_i).abilities:
                if any(e.get("kind") == "fairy_zone" for e in self._ability_effects(abi)):
                    return True
        return False

    def _ability_blocks_ability_effects(self, card: Card) -> bool:
        for abi in card.abilities:
            t = (abi.text or "").lower()
            if "prevent all effects" in t and "abilities" in t:
                return True
        return False

    def _defender_weaknesses(self, me: Player, foe: Player, defender: Card) -> list[dict[str, str]]:
        if (
            foe.active
            and foe.card(foe.active.card_i) is defender
            and foe.active.weakness_override
        ):
            ov = foe.active.weakness_override
            return [{"type": ov.get("type") or "Colorless", "value": ov.get("value") or "×2"}]
        blocks_ability_effects = self._ability_blocks_ability_effects(defender)
        if (
            foe.active
            and foe.card(foe.active.card_i) is defender
            and self._abilities_suppressed(foe, foe.active)
        ):
            blocks_ability_effects = False
        if self._is_dragon(defender) and self._fairy_zone_in_play(me) and not blocks_ability_effects:
            return [{"type": "Psychic", "value": "×2"}]
        return list(defender.weaknesses or [])

    def _colorless_weakness_on(self, foe: Player) -> bool:
        if not foe.active:
            return False
        weaks = self._defender_weaknesses(
            self.players["a" if foe.name == "B" else "b"], foe, foe.card(foe.active.card_i)
        )
        return any((w.get("type") or "") == "Colorless" for w in weaks)

    def _is_mewtwo(self, card: Card) -> bool:
        return "mewtwo" in card.name.lower()

    def _is_slash_tank(self, card: Card) -> bool:
        return "wo-chien" in card.name.lower()

    def _slash_tank_mon(self, me: Player) -> Pokemon | None:
        return next((m for m in me.in_play() if self._is_slash_tank(me.card(m.card_i))), None)

    def _is_floragato(self, card: Card) -> bool:
        return card.name.lower() == "floragato"

    def _is_sprigatito(self, card: Card) -> bool:
        return card.name.lower() == "sprigatito"

    def _is_roselia(self, card: Card) -> bool:
        return card.name.lower() == "roselia"

    def _is_spinarak(self, card: Card) -> bool:
        return card.name.lower() == "spinarak"

    def _is_tool_card(self, card: Card) -> bool:
        if (card.trainer_kind or "").lower() == "tool":
            return True
        name = card.name.lower()
        if name in {"maximum belt", "bravery charm", "muscle band"}:
            return True
        text = (card.text or "").lower()
        return card.is_item and (
            "this card is attached" in text
            or "the pokemon this card is attached" in text
            or "pokemon v this card is attached" in text
        )

    def _tool_damage_bonus(self, me: Player, mon: Pokemon, defender: Card) -> int:
        """Bonus from the printed Tool text on `mon` (before Weakness / Resistance)."""
        if mon.tool is None:
            return 0
        tool = me.card(mon.tool)
        for eff in parse_trainer_effects(tool.text or ""):
            if eff.get("kind") == "tool_damage_vs_gx_ex":
                return int(eff.get("amount") or 0) if host_is_gx_or_hyphen_ex(defender) else 0
        text = (tool.text or "").lower().replace("pokémon", "pokemon")
        name = tool.name.lower()
        # Maximum Belt: +50 only vs Pokémon ex.
        if "maximum belt" in name or ("50 more" in text and " ex" in text):
            return 50 if self._is_ex(defender) else 0
        # Muscle Band: flat +20.
        if "muscle band" in name:
            return 20
        n = re.search(r"(\d+) more damage", text)
        if not n:
            return 0
        if "future" in text and "no retreat cost" in text and not self._is_future_card(me.card(mon.card_i)):
            return 0
        amount = int(n.group(1))
        if " ex" in text and not self._is_ex(defender):
            return 0
        return amount

    def _is_psychic_energy_card(self, card: Card) -> bool:
        return self._is_type_energy_card(card, "Psychic")

    def _is_type_energy_card(self, card: Card, energy_type: str) -> bool:
        et = (energy_type or "Psychic").title()
        if card.is_energy and (card.energy_type or "") == et:
            return True
        return bool(self.rules.pokemon_as_energy and card.is_pokemon and card.types and card.types[0] == et)

    def _has_psychic_energy_on(self, me: Player, mon: Pokemon) -> bool:
        return any(self._is_psychic_energy_card(me.card(i)) for i in mon.energy)

    def _has_lunar_zone(self, me: Player) -> bool:
        for mon in me.in_play():
            if self._abilities_suppressed(me, mon):
                continue
            for abi in me.card(mon.card_i).abilities:
                if "lunar zone" in (abi.name or "").lower():
                    return True
        return False

    def _max_hp(self, player: Player, mon: Pokemon) -> int:
        card = player.card(mon.card_i)
        eff = self._proxy_effect(card)
        if eff and eff.get("hp"):
            hp = int(eff["hp"])
        else:
            hp = card.hp or 0
        stage = (card.stage or "").lower().replace(" ", "")
        for eff in self.stadium_effects or []:
            if eff.get("kind") == "stage2_hp" and stage in {"stage2"}:
                hp = max(10, hp + int(eff.get("delta") or 0))
        if mon.tool is None:
            return hp
        tool = player.card(mon.tool)
        text = (tool.text or "").lower().replace("pokémon", "pokemon")
        bonus = re.search(r"gets \+(\d+) hp", text)
        if bonus:
            basic_only = "basic pokemon this card is attached" in text
            if not basic_only or card.is_basic:
                hp += int(bonus.group(1))
        elif "bravery charm" in tool.name.lower() and card.is_basic:
            hp += 50
        return hp

    def _blocks_special_conditions(self, player: Player, mon: Pokemon) -> bool:
        if mon.tool is None:
            return False
        text = (player.card(mon.tool).text or "").lower().replace("pokémon", "pokemon")
        return "special condition" in text and "can't be affected" in text

    def _status_blocked(self, player: Player, mon: Pokemon, status: str) -> bool:
        if self._blocks_special_conditions(player, mon):
            return True
        eff = self._proxy_effect(player.card(mon.card_i))
        if not eff:
            return False
        if eff.get("immune_special"):
            return True
        return status in (eff.get("immune_status") or [])

    def _owner_of(self, mon: Pokemon) -> Player | None:
        for player in self.players.values():
            if any(other is mon for other in player.in_play()):
                return player
        return None

    def _retreat_cost(self, me: Player, mon: Pokemon) -> int:
        card = me.card(mon.card_i)
        cost = int(card.retreat or 0)
        if mon.tool is not None:
            tool_text = (me.card(mon.tool).text or "").lower().replace("pokémon", "pokemon")
            if "no retreat cost" in tool_text and ("future" not in tool_text or self._is_future_card(card)):
                return 0
        if mon.tool is not None:
            text = (me.card(mon.tool).text or "").lower()
            if "retreat cost" in text and "less" in text:
                less = text.count("[c]") or text.count("colorless")
                cost = max(0, cost - less)
        if self.stadium_name == "Beach Court" and card.is_basic:
            cost = max(0, cost - 1)
        cost = self._apply_stadium_retreat(me, mon, cost)
        if self._basics_retreat_free(me, mon):
            cost = 0
        if self._has_lunar_zone(me) and self._has_psychic_energy_on(me, mon):
            return 0
        if self._retreat_zero_from_abilities(me, mon):
            return 0
        return max(0, cost)

    def _has_attached_energy_types(self, me: Player, mon: Pokemon, types: list[str]) -> bool:
        """True when an attached Energy card's own type is one of `types`.

        The energy-gated Moonlight Stadium prints ask for a Psychic or Darkness
        Energy card, not a Colorless Energy that could be paid as that type.
        """
        want = {str(t).title() for t in types}
        for energy_i in mon.energy:
            card = me.card(energy_i)
            if (card.energy_type or "") in want:
                return True
        return False

    def _retreat_effect_matches(self, me: Player, mon: Pokemon, eff: dict) -> bool:
        poke = [str(t) for t in (eff.get("pokemon_types") or [])]
        energy = [str(t) for t in (eff.get("energy_types") or [])]
        if not poke and not energy:
            return False
        if poke:
            have = {str(t).title() for t in (me.card(mon.card_i).types or [])}
            if not have.intersection(part.title() for part in poke):
                return False
        if energy and not self._has_attached_energy_types(me, mon, energy):
            return False
        return True

    def _apply_stadium_retreat(self, me: Player, mon: Pokemon, cost: int) -> int:
        for eff in self.stadium_effects or []:
            kind = eff.get("kind")
            if kind not in {"stadium_retreat_less", "stadium_retreat_zero"}:
                continue
            if not self._retreat_effect_matches(me, mon, eff):
                continue
            if kind == "stadium_retreat_zero":
                return 0
            cost = max(0, cost - int(eff.get("less") or 1))
        return cost

    def _stadium_retreat_applies(self, me: Player, mon: Pokemon) -> bool:
        for eff in self.stadium_effects or []:
            kind = eff.get("kind")
            if kind not in {"stadium_retreat_less", "stadium_retreat_zero"}:
                continue
            if self._retreat_effect_matches(me, mon, eff):
                return True
        return False

    def _basics_retreat_free(self, me: Player, mon: Pokemon) -> bool:
        """Printed 'Your Basic Pokémon in play have no Retreat Cost.'

        The Pokémon with that Ability has to be in play, and the Pokémon
        paying retreat has to be yours and Basic. The opponent's board does
        not change. Evolutions still pay their printed cost.
        """
        if not me.card(mon.card_i).is_basic:
            return False
        for source in me.in_play():
            if self._abilities_suppressed(me, source):
                continue
            for abi in me.card(source.card_i).abilities:
                if any(eff.get("kind") == "basic_retreat_zero" for eff in self._ability_effects(abi)):
                    return True
        return False

    def _stadium_type_retreat_zero(self, me: Player, mon: Pokemon) -> bool:
        """Great Encounters Moonlight Stadium: Psychic and Darkness Pokémon retreat for 0."""
        for eff in self.stadium_effects or []:
            if eff.get("kind") != "stadium_retreat_zero" or not eff.get("pokemon_types"):
                continue
            if self._retreat_effect_matches(me, mon, eff):
                return True
        return False

    def _moonlight_early(self, me: Player) -> bool:
        """Party is still the plan: no Lunar Zone, and the board is not loaded yet."""
        if self._has_lunar_zone(me):
            return False
        if self._count_psychic_energy_in_play(me) >= 6:
            return False
        clefs = self._count_named_in_play(me, "Clefairy")
        clefs += sum(1 for i in me.hand if self._is_clefairy(me.card(i)))
        return clefs >= 1 and bool(me.active)

    def _keep_moonlight_stadium(self, me: Player) -> bool:
        """Leave Moonlight Stadium up while the early pivot is still the plan.

        Versus Dive, Battle Cage replaces it once Psychic is stacked. Other
        matchups keep the free retreat; Cage was the card that can wait.
        """
        if self.stadium_name != "Moonlight Stadium":
            return False
        if not self._facing_phantom(me):
            return True
        return self._moonlight_early(me)

    def _stance_prevents(
        self,
        attacker: Card,
        defender: Card,
        defender_owner: Player | None = None,
        defender_mon: Pokemon | None = None,
    ) -> bool:
        if (
            defender_owner is not None
            and defender_mon is not None
            and self._abilities_suppressed(defender_owner, defender_mon)
        ):
            return False
        stance = any(
            "cornerstone stance" in (a.name or "").lower()
            or ("prevent all damage" in (a.text or "").lower() and "ability" in (a.text or "").lower())
            for a in defender.abilities
        )
        return stance and bool(attacker.abilities)

    def _invisible_wall_threshold(self, defender_mon: Pokemon, defender: Card) -> int | None:
        """Return the printed Invisible Wall threshold, or None if it does not apply."""
        if defender_mon.status & (ST_ASLEEP | ST_CONFUSED | ST_PARALYZED):
            return None
        for abi in defender.abilities:
            for eff in self._ability_effects(abi):
                if eff.get("kind") == "invisible_wall":
                    return int(eff.get("threshold") or 30)
            text = (abi.text or "").lower()
            if "30 or more" in text and "prevent" in text and "damage" in text:
                return 30
        return None

    def _raw_attack_damage(self, me: Player, foe: Player, mon: Pokemon, atk, extra_discard_n: int | None = None, ignore_hand_gate: bool = False) -> int:
        if not foe.active:
            return 0
        attacker = me.card(mon.card_i)
        defender = foe.card(foe.active.card_i)
        if any(e.get("kind") == "reveal_hand_types" for e in atk.effects):
            per = 0
            for effect in atk.effects:
                if effect.get("kind") == "reveal_hand_types":
                    per = int(effect.get("per") or 0)
            # Revealing every Pokémon in hand cannot lower the type count.
            return per * self._hand_pokemon_type_count(me)
        dmg = atk.damage
        if any(e.get("kind") == "require_equal_hands" for e in atk.effects):
            if not ignore_hand_gate and len(me.hand) != len(foe.hand):
                return 0
        for effect in atk.effects:
            if effect.get("kind") != "require_named_on_bench":
                continue
            want = str(effect.get("name") or "").lower()
            if not any(me.card(m.card_i).name.lower() == want for m in me.bench):
                return 0
        if any(e.get("kind") == "require_opponent_prizes" for e in atk.effects):
            allowed: set[int] = set()
            for effect in atk.effects:
                if effect.get("kind") == "require_opponent_prizes":
                    allowed.update(int(v) for v in (effect.get("values") or []))
            if len(foe.prizes) not in allowed:
                return 0
        if any(e.get("kind") == "attached_energy_times" for e in atk.effects):
            per = 0
            energy_type = "Colorless"
            for effect in atk.effects:
                if effect.get("kind") == "attached_energy_times":
                    per = int(effect.get("per") or 0)
                    energy_type = str(effect.get("energy_type") or "Colorless")
            dmg = per * self._typed_energy_units(me, mon, energy_type)
        elif any(e.get("kind") == "psychic_energy_times" for e in atk.effects):
            per = 20
            for effect in atk.effects:
                if effect.get("kind") == "psychic_energy_times":
                    per = int(effect.get("per") or atk.damage or 20)
            dmg = per * self._count_psychic_energy_in_play(me)
        elif any(e.get("kind") == "psychic_energy_bonus" for e in atk.effects):
            per = 30
            for effect in atk.effects:
                if effect.get("kind") == "psychic_energy_bonus":
                    per = int(effect.get("per") or 30)
            dmg = atk.damage + per * self._count_psychic_energy_in_play(me)
        elif any(e.get("kind") == "benched_pokemon_bonus" for e in atk.effects):
            per = 20
            sides = "both"
            for effect in atk.effects:
                if effect.get("kind") == "benched_pokemon_bonus":
                    per = int(effect.get("per") or 20)
                    sides = str(effect.get("sides") or "both")
            n = len(me.bench)
            if sides == "both":
                n += len(foe.bench)
            elif sides == "opponent":
                n = len(foe.bench)
            dmg = atk.damage + per * n
        elif any(e.get("kind") == "benched_pokemon_times" for e in atk.effects):
            per = 30
            for effect in atk.effects:
                if effect.get("kind") == "benched_pokemon_times":
                    per = int(effect.get("per") or 30)
            dmg = per * len(me.bench)
        elif any(e.get("kind") == "benched_30hp_pokemon_times" for e in atk.effects):
            per = 30
            for effect in atk.effects:
                if effect.get("kind") == "benched_30hp_pokemon_times":
                    per = int(effect.get("per") or 30)
            count = sum(1 for b in me.bench if (me.card(b.card_i).hp or 0) == 30)
            dmg = atk.damage + per * count
        elif self._damage_counter_bonus(atk) is not None:
            dmg = atk.damage + self._damage_counter_bonus(atk) * (foe.active.damage // 10)
        elif any(e.get("kind") == "damage_counter_on_self_bonus" for e in atk.effects):
            per = 30
            for effect in atk.effects:
                if effect.get("kind") == "damage_counter_on_self_bonus":
                    per = int(effect.get("per") or 30)
            counters = (mon.damage or 0) // 10
            dmg = atk.damage + per * counters
        elif any(e.get("kind") == "hand_count_times" for e in atk.effects):
            per = 0
            for effect in atk.effects:
                if effect.get("kind") == "hand_count_times":
                    per = int(effect.get("per") or atk.damage or 0)
            dmg = per * len(me.hand)
        elif any(e.get("kind") == "opponent_hand_times" for e in atk.effects):
            per = 0
            for effect in atk.effects:
                if effect.get("kind") == "opponent_hand_times":
                    per = int(effect.get("per") or 0)
            dmg = per * len(foe.hand)
        elif any(e.get("kind") == "opponent_ex_times" for e in atk.effects):
            per = 0
            for effect in atk.effects:
                if effect.get("kind") == "opponent_ex_times":
                    per = int(effect.get("per") or 0)
            exes = sum(1 for mon in foe.in_play() if foe.card(mon.card_i).name.lower().endswith(" ex"))
            dmg = per * exes
        elif any(e.get("kind") == "times" for e in atk.effects):
            dmg = atk.damage * max(1, sum(1 for i in me.discard if "tatsu" in me.card(i).name.lower()))
        elif any(e.get("kind") == "coin_times" for e in atk.effects):
            flips = 1
            per = atk.damage or 10
            for effect in atk.effects:
                if effect.get("kind") == "coin_times":
                    flips = int(effect.get("flips") or 1)
                    per = int(effect.get("per") or atk.damage or 10)
            dmg = per * sum(1 for _ in range(flips) if self.rng.random() < 0.5)
        for effect in atk.effects:
            if effect.get("kind") == "opponent_prize_bonus":
                need = int(effect.get("prizes") or 1)
                op = str(effect.get("op") or "eq")
                have = len(foe.prizes)
                if op == "at_most" and have <= need:
                    dmg += int(effect.get("bonus") or 0)
                elif op != "at_most" and have == need:
                    dmg += int(effect.get("bonus") or 0)
            if effect.get("kind") == "coin_damage_bonus" and self.rng.random() >= 0.5:
                dmg += int(effect.get("bonus") or 0)
            if effect.get("kind") == "energy_in_play_bonus":
                need = int(effect.get("count") or 4)
                et = str(effect.get("energy_type") or "Lightning")
                have = 0
                for m in me.in_play():
                    have += sum(1 for tok in self._energy_pool(me, m) if tok == et)
                if have >= need:
                    dmg += int(effect.get("bonus") or 0)
            if effect.get("kind") == "attached_named_energy_bonus":
                needle = str(effect.get("name") or "").lower()
                if any(needle in me.card(i).name.lower() for i in mon.energy):
                    dmg += int(effect.get("bonus") or 0)
            if effect.get("kind") == "deck_count_bonus" and len(me.deck) <= int(effect.get("max_deck") or 0):
                dmg += int(effect.get("bonus") or 0)
            if effect.get("kind") == "discard_hand_energy_bonus":
                per = int(effect.get("per") or 40)
                n = extra_discard_n
                if n is None:
                    n = len(self._plan_hand_energy_discards(me, foe, mon, atk))
                dmg += per * int(n)
            if effect.get("kind") == "tools_to_lost_zone_bonus":
                per = int(effect.get("per") or 40)
                n = extra_discard_n
                if n is None:
                    n = sum(1 for m in me.in_play() if m.tool is not None)
                dmg += per * int(n)
        if "Fighting" in (attacker.types or []) and me.fighting_boost:
            dmg += int(me.fighting_boost)
        if mon.tool is not None:
            dmg += self._tool_damage_bonus(me, mon, defender)
        dte = sum(1 for energy_i in mon.energy if is_double_turbo(me.card(energy_i)))
        if dte:
            dmg = max(0, dmg - 20 * dte)
        ignore_wr = any(e.get("kind") == "ignore_wr" for e in atk.effects) or "isn't affected by weakness" in (
            atk.text or ""
        ).lower()
        if not ignore_wr:
            dmg *= weakness_multiplier(self._defender_weaknesses(me, foe, defender), attacker.types)
            dmg = max(0, dmg - resistance_reduce(defender.resistances, attacker.types))
        ignore_effects = any(e.get("kind") == "ignore_active_effects" for e in atk.effects) or (
            "effects" in (atk.text or "").lower() and "isn't affected" in (atk.text or "").lower()
        )
        if not ignore_effects:
            shield = int(foe.active.reduce_damage_next_turn or 0)
            if shield:
                dmg = max(0, dmg - shield)
            if self._stance_prevents(attacker, defender, foe, foe.active):
                self._bump("stance_block")
                return 0
            if foe.active.prevent_basic_damage and attacker.is_basic:
                self._bump("prevent_basic_damage")
                return 0
            if getattr(foe.active, "prevent_attack_damage", False):
                self._bump("prevent_attack_damage")
                return 0
            if self._asleep_face_prevents(foe, foe.active):
                self._bump("sweet_sleeping_face")
                return 0
            if self._nz_prevents_damage(attacker, defender):
                self._bump("neutralization_zone")
                return 0
            if dmg > 0 and self._coin_prevents_attack_damage(foe, foe.active):
                self._bump("expert_hider")
                return 0
        wall = None if ignore_effects else self._invisible_wall_threshold(foe.active, defender)
        if wall is not None and dmg >= wall:
            self._bump("invisible_wall")
            return 0
        return dmg

    def _photon_ko(self, me: Player, foe: Player, mon: Pokemon | None = None) -> bool:
        if not foe.active:
            return False
        mons = [mon] if mon is not None else self._mewtwo_mons(me)
        return any(self._mewtwo_photon_kos(me, foe, m) for m in mons)

    def _mewtwo_photon_kos(self, me: Player, foe: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = next((a for a in card.attacks if "kinesis" in a.name.lower()), None)
        if atk is None:
            return False
        if not can_pay_energy(self._energy_pool(me, mon), atk.cost):
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, mon, atk) >= hp > 0

    def _photon_killer(self, me: Player, foe: Player) -> Pokemon | None:
        scored: list[tuple[int, int, Pokemon]] = []
        for mon in self._mewtwo_mons(me):
            if self._mewtwo_photon_kos(me, foe, mon):
                scored.append((1 if self._belt_on(me, mon) else 0, len(mon.energy), mon))
        if not scored:
            return None
        scored.sort(key=lambda row: (row[0], row[1]), reverse=True)
        return scored[0][2]

    def _foe_can_demolish(self, foe: Player) -> bool:
        if not foe.active:
            return False
        card = foe.card(foe.active.card_i)
        atk = next((a for a in card.attacks if a.name.lower() == "demolish"), None)
        if atk is None:
            return False
        return can_pay_energy(self._energy_pool(foe, foe.active), atk.cost)

    def _survival_brace_host(self, me: Player, who: str) -> Pokemon | None:
        """The sentence leaves a full-HP Pokémon at 10. A damaged one never triggers it.

        The strategy's search ace is the host when that Pokémon is still at full HP.
        """
        aces = {n.lower() for n in (self.strats[who].search_aces or [])}
        bare = [mon for mon in me.in_play() if mon.tool is None and mon.damage <= 0]
        for mon in bare:
            if mon is me.active and me.card(mon.card_i).name.lower() in aces:
                return mon
        for mon in bare:
            if me.card(mon.card_i).name.lower() in aces:
                return mon
        if me.active is not None and me.active in bare:
            return me.active
        return bare[0] if bare else None

    def _tool_target(self, me: Player, who: str, card: Card) -> Pokemon | None:
        if self.strats[who].name == "doll" and doll_ai.claims_tool(card):
            return doll_ai.tool_host(self, me, card)
        text = (card.text or "").lower().replace("pokémon", "pokemon")
        if card.name.lower() == "rescue scarf" or (
            "knocked out by damage from an attack" in text and "put that pokemon into your hand" in text
        ):
            if self.strats[who].name == "kecleon":
                kecleons = [
                    mon
                    for mon in me.in_play()
                    if mon.tool is None and me.card(mon.card_i).name.lower() == "kecleon"
                ]
                if me.active in kecleons:
                    return me.active
                return kecleons[0] if kecleons else None
            for mon in me.in_play():
                if mon.tool is None and "celebi" in me.card(mon.card_i).name.lower():
                    return mon
            return None
        if card.name.lower() == "counter gain" and self.strats[who].name == "kecleon":
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).name.lower() == "fezandipiti ex":
                    return mon
            return None
        if "no retreat cost" in text and "future" in text:
            futures = [
                mon
                for mon in me.in_play()
                if mon.tool is None and self._is_future_card(me.card(mon.card_i))
            ]
            if me.active in futures:
                return me.active
            return futures[0] if futures else None
        if "can use the attack on this card" in text and "discard it at the end of your turn" in text:
            if not me.bench or not me.active or not me.active.energy:
                return None
            if not any(is_basic_energy(me.card(i)) for i in me.deck):
                return None
            if me.active.tool is None:
                return me.active
            return None
        name = card.name.lower()
        if "forest seal" in name:
            for mon in me.in_play():
                if mon.tool is None and self._is_pokemon_v(me.card(mon.card_i)):
                    return mon
            return None
        if name == "survival brace" and self.strats[who].name == "mill":
            return self._mill_brace_target(me)
        if name == "survival brace":
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex":
                    return mon
            if self.strats[who].name in {"mew_baby", "baby"}:
                return None
            return self._survival_brace_host(me, who)
        if name == "hero's cape":
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex":
                    return mon
            if self.strats[who].name in {"mew_baby", "baby"}:
                return None
            for mon in me.in_play():
                if mon.tool is None:
                    return mon
            return None
        if name == "bravery charm":
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex":
                    return mon
            if self.strats[who].name in {"mew_baby", "baby"}:
                # +50 HP does not help a 30 HP Baby. Leave the Charm for Mew ex.
                return None
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).is_basic:
                    if (
                        self._is_ogerpon(me.card(mon.card_i))
                        or self._is_mewtwo(me.card(mon.card_i))
                        or self._is_orthworm(me.card(mon.card_i))
                        or self._is_mr_mime(me.card(mon.card_i))
                    ):
                        return mon
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).is_basic:
                    return mon
            return None
        if name == "maximum belt":
            for mon in me.in_play():
                if mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex":
                    return mon
            for mon in me.in_play():
                if mon.tool is None and self._is_floragato(me.card(mon.card_i)):
                    return mon
            if self.strats[who].name == "slash":
                # Belt on the tank bricks the Floragato OHKO.
                return None
            if self.strats[who].name == "party":
                foe = self.players["b" if who == "a" else "a"]
                if self._want_mega_rush(me, foe, who):
                    for mon in me.in_play():
                        if mon.tool is None and "mega clefable" in me.card(mon.card_i).name.lower():
                            return mon
                open_mewtwo = [m for m in self._mewtwo_mons(me) if m.tool is None]
                if open_mewtwo:
                    bench = [m for m in open_mewtwo if m is not me.active]
                    return max(bench or open_mewtwo, key=lambda m: len(m.energy))
            for mon in me.in_play():
                if mon.tool is None and self._is_orthworm(me.card(mon.card_i)):
                    return mon
            for mon in me.in_play():
                if mon.tool is None and self._is_mewtwo(me.card(mon.card_i)):
                    return mon
            for mon in me.in_play():
                if mon.tool is None and self._is_ex(me.card(mon.card_i)):
                    return mon
            return None
        if name == "air balloon" and self.strats[who].name == "aura":
            if me.active and me.active.tool is None and int(me.card(me.active.card_i).retreat or 0) >= 2:
                return me.active
            for mon in me.in_play():
                if mon.tool is None and "lucario" in me.card(mon.card_i).name.lower():
                    return mon
        if name == "muscle band":
            if self.strats[who].name == "slash":
                # Band is +20; 110×2 = 220 does not KO Charm 260 and occupies the Belt slot.
                return None
            for mon in me.in_play():
                if mon.tool is None and self._is_floragato(me.card(mon.card_i)):
                    return mon
            for mon in me.in_play():
                if mon.tool is None and self._is_mewtwo(me.card(mon.card_i)):
                    return mon
            for mon in me.in_play():
                if mon.tool is None and self._is_orthworm(me.card(mon.card_i)):
                    return mon
            for mon in me.in_play():
                if mon.tool is None:
                    return mon
            return None
        if any(eff.get("kind") == "counters_on_attacker" for eff in parse_trainer_effects(card.text or "")):
            bare = self._bare_babies(me)
            if not bare:
                return None
            if me.active in bare:
                return me.active
            return min(bare, key=lambda mon: self._baby_wall_rank(me.card(mon.card_i)))
        if self.strats[who].name in {"electro_rain", "regidrago"} and (
            "pokemon-gx" in text or "cost colorless less" in text or "more prize cards remaining" in text
        ):
            ranked = sorted(me.in_play(), key=self._line_rank)
            for mon in ranked:
                if mon.tool is None:
                    return mon
            return None
        for mon in me.in_play():
            if mon.tool is None:
                return mon
        return None

    def _is_survival_brace(self, player: Player, mon: Pokemon) -> bool:
        if mon.tool is None:
            return False
        text = (player.card(mon.tool).text or "").lower().replace("pokémon", "pokemon")
        return "full hp" in text and "would be knocked out" in text and "remaining hp becomes 10" in text

    def _maybe_survival_brace(self, owner: Player, mon: Pokemon, *, was_full: bool, ignore_effects: bool = False) -> None:
        """Printed Survival Brace: a full-HP Pokémon survives a lethal attack at 10 HP, then the tool is discarded.

        Damage counters placed by an attack are not damage from that attack, so callers
        must not use this for those counters. Demolish ignores effects on the Active.
        """
        if ignore_effects or not was_full or not self._is_survival_brace(owner, mon):
            return
        hp = self._max_hp(owner, mon)
        if hp <= 0 or mon.damage < hp:
            return
        mon.damage = max(0, hp - 10)
        owner.discard.append(mon.tool)
        mon.tool = None
        host_name = owner.card(mon.card_i).name
        self._bump("survival_brace")
        self._bump(f"survival_brace:{host_name}")
        self._log(f"Survival Brace leaves {host_name} with 10 HP")

    def _add_attack_damage(
        self,
        owner: Player,
        mon: Pokemon,
        amount: int,
        *,
        ignore_effects: bool = False,
        from_opponent: bool = True,
    ) -> None:
        if amount > 0 and not ignore_effects and getattr(mon, "prevent_attack_damage", False):
            self._bump("prevent_attack_damage")
            amount = 0
        if amount > 0 and not ignore_effects and self._asleep_face_prevents(owner, mon):
            self._bump("sweet_sleeping_face")
            amount = 0
        if amount > 0 and self._benched_attack_damage_prevented(owner, mon):
            self._bump("tera_bench_prevent")
            amount = 0
        was_full = mon.damage <= 0
        before = mon.damage
        mon.damage += amount
        if mon.damage > before and from_opponent:
            self._attack_damaged_ids.add(id(mon))
        if amount > 0:
            self._maybe_survival_brace(owner, mon, was_full=was_full, ignore_effects=ignore_effects)
            if owner.active is mon:
                attacker = self.players["b" if owner is self.players["a"] else "a"]
                self._apply_counters_on_attacker(owner, attacker, ignore_effects=ignore_effects)

    def _attacker_counter_energies(self, me: Player) -> list[int]:
        found: list[int] = []
        for card_i in me.hand:
            card = me.card(card_i)
            if not card.is_energy:
                continue
            if any(eff.get("kind") == "counters_on_attacker" for eff in parse_energy_effects(card.text or "")):
                found.append(card_i)
        return found

    def _hand_has_attacker_counters(self, me: Player) -> bool:
        return bool(self._attacker_counter_energies(me))

    def _mew_counter_energy_target(self, me: Player) -> Pokemon:
        """Printed counters only resolve in the Active Spot, and each copy stacks there.

        Attach to the Pokémon this strategy will leave Active, including one that
        already has a Tool or another copy.
        """
        assert me.active
        foe = self.players["b" if me.name == "A" else "a"]
        if self._rulebox_lock_on_opponent(me):
            if self._baby_wall_rank(me.card(me.active.card_i)) < 9:
                swap = self._baby_swap_idx(me, foe)
                return me.bench[swap] if swap is not None else me.active
            idx = self._baby_wall_bench_idx(me)
            if idx is not None:
                return me.bench[idx]
            return me.active
        if me.card(me.active.card_i).name.lower() == "mew ex":
            return me.active
        for mon in me.bench:
            if me.card(mon.card_i).name.lower() == "mew ex":
                return mon
        swap = self._baby_swap_idx(me, foe)
        return me.bench[swap] if swap is not None else me.active

    def _apply_counters_on_attacker(
        self, defender: Player, attacker: Player, *, ignore_effects: bool = False
    ) -> None:
        """Each attached card with this sentence places its own counters.

        Copies stack with each other and with a Tool that prints the same kind of
        sentence. An attack that is not affected by effects on the Active places none.
        The Active can already be Knocked Out; the counters still land.
        """
        if ignore_effects or defender.active is None or attacker.active is None:
            return
        mon = defender.active
        sources: list[tuple[str, int, str]] = []
        if mon.tool is not None:
            tool = defender.card(mon.tool)
            for eff in parse_trainer_effects(tool.text or ""):
                if eff.get("kind") == "counters_on_attacker":
                    sources.append((tool.name, int(eff.get("counters") or 0), "bursting_balloon"))
        for energy_i in list(mon.energy):
            energy = defender.card(energy_i)
            for eff in parse_energy_effects(energy.text or ""):
                if eff.get("kind") == "counters_on_attacker":
                    sources.append((energy.name, int(eff.get("counters") or 0), "spiky_energy"))
        for name, counters, event in sources:
            if counters <= 0:
                continue
            attacker.active.damage += 10 * counters
            self._bump(event, counters)
            if event == "bursting_balloon":
                self._bump("bursting_balloon_trigger")
            self._log(
                f"{name} puts {counters} damage counters on {attacker.card(attacker.active.card_i).name}"
            )

    def _discard_opponent_turn_tools(self, who: str) -> None:
        """who finished a turn. Tools on the other player that leave at the end of the opponent's turn."""
        other = self.players["b" if who == "a" else "a"]
        for mon in other.in_play():
            if mon.tool is None:
                continue
            effects = parse_trainer_effects(other.card(mon.tool).text or "")
            if not any(eff.get("kind") == "discard_end_of_opponents_turn" for eff in effects):
                continue
            other.discard.append(mon.tool)
            mon.tool = None
            self._bump("bursting_balloon_discard")

    def _attach_tool(self, me: Player, who: str, card_i: int) -> bool:
        target = self._tool_target(me, who, me.card(card_i))
        if target is None:
            return False
        target.tool = card_i
        if self._blocks_special_conditions(me, target):
            target.status = 0
        tool_name = me.card(card_i).name
        host_name = me.card(target.card_i).name
        self._bump(f"tool:{tool_name}")
        self._bump(f"tool:{tool_name}:{host_name}")
        self._log(f"{me.name} attaches {tool_name} to {host_name}")
        return True

    def _bench_basic_from_deck(self, me: Player, who: str, count: int = 1, max_hp: int | None = None, source: str = "ball") -> None:
        strat = self.strats[who]
        prefer = [p.lower() for p in self._pokemon_search_prefer(me, who)]
        room = max(0, self._bench_limit(me) - len(me.bench))
        if strat.name == "roast":
            room = min(room, self._roast_open_slots(me))
        if strat.name in {"mew_baby", "baby"} and self._mew_hold_tera_slot(me):
            tera_in_deck = any(self._is_tera_card(me.card(i)) for i in me.deck)
            if max_hp is not None or not tera_in_deck:
                # Poffin cannot find the 230 HP anchor. A hand anchor needs the open spot too.
                room = max(0, room - 1)
        take = min(count, room)
        for _ in range(take):
            scored: list[tuple[float, int]] = []
            in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
            for card_i in me.deck:
                card = me.card(card_i)
                if not card.is_basic:
                    continue
                if max_hp is not None and (card.hp or 0) > max_hp:
                    continue
                name = card.name.lower()
                if strat.name == "celebration" and not self._wants_in_play(me, card, strat):
                    continue
                if strat.name == "mill" and not self._wants_in_play(me, card, strat):
                    continue
                if strat.name == "doll" and not self._wants_in_play(me, card, strat):
                    continue
                if strat.name == "party" and self._is_mewtwo(card) and self._mewtwo_play_cap(me) <= 0:
                    continue
                if strat.name == "party" and name == "latias ex":
                    if self._count_named_in_play(me, "Latias ex") >= 1:
                        continue
                    if any(me.card(i).name.lower() == "latias ex" for i in me.hand):
                        continue
                if strat.name == "kecleon" and name in {"hoopa-ex", "volcanion-ex", "jirachi-ex"}:
                    continue
                if strat.name == "kecleon" and name == "latias ex" and "latias ex" in in_play:
                    continue
                if strat.name == "slash" and name not in {"wo-chien ex", "sprigatito"}:
                    continue
                if strat.name == "phantom" and name not in {
                    "dreepy",
                    "budew",
                    "munkidori",
                    "dunsparce",
                    "meowth ex",
                    "pidgey",
                    "rotom v",
                    "lumineon v",
                    "manaphy",
                }:
                    continue
                if strat.name in {"mew_baby", "baby"} and name == "manaphy" and not self._mew_wants_manaphy(me):
                    continue
                if (
                    strat.name in {"mew_baby", "baby"}
                    and self._mew_hold_manaphy_slot(me)
                    and name != "manaphy"
                    and len(me.bench) >= self._non_shield_bench_cap(me)
                ):
                    continue
                score = 0.0
                if strat.name == "mill" and self._mill_veil_package(me):
                    # Live board, not the snapshot from before this Item. The second
                    # Poffin body can be Cleffa once Manaphy has just been benched.
                    score = self._mill_bench_search_score(me, card)
                elif strat.name == "roast":
                    score = self._roast_bench_search_score(me, card)
                    if score < 0:
                        continue
                elif name in prefer:
                    score += 20 - prefer.index(name)
                if (
                    strat.name in {"mew_baby", "baby"}
                    and name == "mew ex"
                    and me.in_play()
                    and (
                        self._rulebox_lock_on_opponent(me)
                        or (strat.one_mew and any(me.card(m.card_i).name.lower() == "mew ex" for m in me.in_play()))
                    )
                ):
                    continue
                if strat.name in {"mew_baby", "baby"} and self._is_tera_card(card):
                    if not self._wants_in_play(me, card, strat):
                        continue
                    if not self._player_has_tera(me):
                        score += 30
                if strat.name == "party" and source == "nest ball" and name == "latias ex":
                    # Poffin still takes ≤70 HP Clefairy. Once one engine is out,
                    # Nest's job is the Basic that prints Skyliner.
                    clef_out = sum(1 for m in me.in_play() if self._is_clefairy(me.card(m.card_i)))
                    if clef_out >= 1 and name not in in_play:
                        score += 30
                if strat.name == "g" and source == "nest ball":
                    # Poffin already takes ≤70 HP. Nest's job on this list is Munkidori
                    # (110 HP) after the first Clefairy is down.
                    clef_out = sum(1 for m in me.in_play() if self._is_clefairy(me.card(m.card_i)))
                    if name == "clefairy" and clef_out == 0:
                        score += 40
                    elif name == "munkidori" and "munkidori" not in in_play:
                        score += 18
                if name in in_play:
                    score -= 3
                if strat.hold_as_energy and name in {n.lower() for n in strat.search_aces}:
                    copies = sum(1 for n in self._in_play_names(me) if n == name)
                    cap = self._clefairy_play_cap(me) if strat.name == "party" else max(1, strat.max_ace_copies)
                    if copies >= cap:
                        continue
                    if copies:
                        score -= 8
                scored.append((score, card_i))
            if not scored:
                break
            scored.sort(reverse=True)
            card_i = scored[0][1]
            me.deck.remove(card_i)
            me.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
            self._bump(f"saw_play:{me.card(card_i).name}")
            self._bump(f"tutor:{me.card(card_i).name}:{source}")
            self._log(f"{me.name} {source} benches {me.card(card_i).name}")
            self._on_benched(me, me.bench[-1], from_hand=False)
            self.rng.shuffle(me.deck)

    def _switch_target_idx(self, me: Player, who: str) -> int | None:
        if not me.bench:
            return None
        strat = self.strats[who]
        if strat.name == "doll":
            return doll_ai.switch_idx(self, me)
        if strat.name == "roast":
            return self._roast_switch_idx(me)
        if strat.name == "mill":
            return self._mill_switch_idx(me)
        if strat.name == "party":
            for idx, mon in enumerate(me.bench):
                if self._is_clefairy(me.card(mon.card_i)) and not mon.ability_used:
                    return idx
            for idx, mon in enumerate(me.bench):
                if self._is_mewtwo(me.card(mon.card_i)):
                    return idx
            for idx, mon in enumerate(me.bench):
                if "mega clefable" in me.card(mon.card_i).name.lower():
                    return idx
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() != "latias ex":
                    return idx
            return 0
        if strat.name == "demolish":
            for idx, mon in enumerate(me.bench):
                if self._is_ogerpon(me.card(mon.card_i)):
                    return idx
        if strat.name == "slash":
            foe = self.players["b" if who == "a" else "a"]
            for idx, mon in enumerate(me.bench):
                if self._slash_ko(me, foe, mon):
                    return idx
            for idx, mon in enumerate(me.bench):
                if self._is_slash_tank(me.card(mon.card_i)):
                    return idx
            return None
        if strat.name == "g":
            return self._g_incoming_idx(me, who)
        if strat.name == "celebration":
            return self._celebration_switch_idx(me)
        if strat.name == "aura":
            foe = self.players["b" if who == "a" else "a"]
            return self._aura_best_bench_idx(me, foe)
        if strat.name == "thorns":
            return self._thorns_promote_idx(me)
        if strat.name in {"mew_baby", "baby"}:
            if self._rulebox_lock_on_opponent(me):
                return self._baby_wall_bench_idx(me)
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() == "mew ex":
                    return idx
        if strat.name == "kecleon":
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() == "kecleon":
                    return idx
            return 0
        return 0

    def _play_switch(self, me: Player, who: str, target_idx: int | None = None) -> bool:
        if not me.active or not me.bench:
            return False
        idx = self._switch_target_idx(me, who) if target_idx is None else target_idx
        if idx is None:
            return False
        incoming = me.bench.pop(idx)
        self._bench_outgoing(me, me.active)
        me.active = incoming
        self._bump("switch")
        self._log(f"{me.name} Switch into {me.card(incoming.card_i).name}")
        return True

    @staticmethod
    def _bench_outgoing(owner: Player, mon: Pokemon, idx: int | None = None) -> None:
        """The Active Pokémon goes to the Bench. A Benched Pokémon has no Special Conditions."""
        mon.status = 0
        if idx is None:
            owner.bench.append(mon)
        else:
            owner.bench[idx] = mon

    def _do_retreat_into(self, me: Player, incoming_idx: int) -> bool:
        if not me.active or incoming_idx < 0 or incoming_idx >= len(me.bench):
            return False
        if me.active.retreat_locked or self._proxy_cant_retreat(me.card(me.active.card_i)):
            return False
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        cost = self._retreat_cost(me, me.active)
        if len(me.active.energy) < cost:
            return False
        who = "a" if me.name == "A" else "b"
        if cost == 0 and self.strats[who].name == "kecleon" and self._basics_retreat_free(me, me.active):
            self._bump("skyliner_retreat")
        for _ in range(cost):
            me.discard.append(me.active.energy.pop())
        incoming = me.bench.pop(incoming_idx)
        self._bench_outgoing(me, me.active)
        me.active = incoming
        me.retreated = True
        self._bump("retreat")
        self._log(f"{me.name} retreats into {me.card(incoming.card_i).name}")
        return True

    def _damaged_mews(self, me: Player) -> list[Pokemon]:
        return [
            mon
            for mon in me.in_play()
            if mon.damage > 0 and me.card(mon.card_i).name.lower() == "mew ex"
        ]

    def _mew_wants_max_potion_tutor(self, me: Player) -> bool:
        foe = self.players["b" if me.name == "A" else "a"]
        if not self._mew_should_max_potion(me, foe):
            return False
        in_hand = any(me.card(i).name.lower() == "max potion" for i in me.hand)
        in_deck = any(me.card(i).name.lower() == "max potion" for i in me.deck)
        return in_deck and not in_hand

    def _mew_bounce_promote_idx(self, me: Player) -> int:
        """Promote a non-Mew so the bounced Mew ex can be replayed, then retreated into."""
        if self._rulebox_lock_on_opponent(me):
            wall = self._baby_wall_bench_idx(me)
            if wall is not None:
                return wall
        for i, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() != "mew ex":
                return i
        return 0

    def _distinct_hand_energy(self, player: Player) -> list[int]:
        seen: set[tuple[str, ...]] = set()
        picked: list[int] = []
        for card_i in player.hand:
            card = player.card(card_i)
            if not card.is_energy:
                continue
            key = tuple(energy_provided(card))
            if key in seen:
                continue
            seen.add(key)
            picked.append(card_i)
        return picked

    def _view_as_active(self, player: Player, mon: Pokemon):
        """Make `mon` Active for a check. The returned callable restores the board."""
        if mon is player.active or player.active is None or mon not in player.bench:
            return lambda: None
        idx = player.bench.index(mon)
        incoming = player.bench.pop(idx)
        player.bench.append(player.active)
        player.active = incoming

        def restore() -> None:
            previous = player.bench.pop()
            player.bench.insert(idx, player.active)
            player.active = previous

        return restore

    def _can_become_attacker_next_turn(self, foe: Player, mon: Pokemon) -> bool:
        if mon is foe.active:
            return True
        if foe.active is None or mon not in foe.bench:
            return False
        switches = {"switch", "switch cart", "escape rope", "surfer"}
        if any(foe.card(i).name.lower() in switches for i in foe.hand):
            return True
        return len(foe.active.energy) >= self._retreat_cost(foe, foe.active)

    def _max_payable_damage(self, attacker: Player, defender: Player) -> int:
        if not attacker.active or not defender.active:
            return 0
        mon = attacker.active
        pool = self._energy_pool(attacker, mon)
        locked = mon.disabled_attack or getattr(mon, "disabled_self", None)
        best = 0
        for atk in self._attacks_for(attacker, mon):
            if atk.name == locked:
                continue
            cost = self._attack_cost(attacker, mon, atk, defender)
            if not can_pay_energy(pool, cost):
                continue
            best = max(best, self._raw_attack_damage(attacker, defender, mon, atk))
        return best

    def _compute_next_turn_damage(self, foe: Player, me: Player) -> int:
        """Highest damage the opponent can put on our Active next turn.

        Counts one Energy from their hand, and a Benched attacker they can
        retreat or switch into.
        """
        if not foe.active or not me.active:
            return 0
        best = 0
        energies = self._distinct_hand_energy(foe)
        mons = [foe.active] + [mon for mon in foe.bench if self._can_become_attacker_next_turn(foe, mon)]
        for mon in mons:
            restore = self._view_as_active(foe, mon)
            try:
                best = max(best, self._max_payable_damage(foe, me))
                for energy_i in energies:
                    foe.active.energy.append(energy_i)
                    try:
                        best = max(best, self._max_payable_damage(foe, me))
                    finally:
                        if foe.active and energy_i in foe.active.energy:
                            foe.active.energy.remove(energy_i)
            finally:
                restore()
        return best

    def _next_turn_damage(self, foe: Player, me: Player) -> int:
        cached = getattr(self, "_next_turn_damage_cache", None)
        if cached is not None and cached[0] is me and cached[1] is foe:
            return cached[2]
        damage = self._compute_next_turn_damage(foe, me)
        self._next_turn_damage_cache = (me, foe, damage)
        return damage

    def _ko_next_turn(self, foe: Player, me: Player) -> bool:
        if not me.active:
            return False
        remaining = self._max_hp(me, me.active) - me.active.damage
        return self._next_turn_damage(foe, me) >= remaining > 0

    def _printed_hp_bonus(self, card: Card, host_is_basic: bool) -> int:
        text = (card.text or "").lower().replace("pokémon", "pokemon")
        match = re.search(r"gets \+(\d+) hp", text)
        if not match:
            return 0
        if "basic pokemon this card is attached" in text and not host_is_basic:
            return 0
        return int(match.group(1))

    def _hand_hp_tool_prevents_ko(self, me: Player, foe: Player) -> bool:
        mon = me.active
        if mon is None or mon.tool is not None:
            return False
        host = me.card(mon.card_i)
        if host.name.lower() != "mew ex":
            return False
        threat = self._next_turn_damage(foe, me)
        remaining = self._max_hp(me, mon) - mon.damage
        if remaining <= 0 or threat < remaining:
            return False
        for card_i in me.hand:
            card = me.card(card_i)
            if not self._is_tool_card(card):
                continue
            bonus = self._printed_hp_bonus(card, host.is_basic)
            if bonus and threat < remaining + bonus:
                return True
        return False

    def _arven_hp_tool_bonus(self, me: Player) -> int:
        """HP the Tool Arven would actually find adds to an open Mew ex."""
        if me.active is None or me.active.tool is not None:
            return 0
        if me.card(me.active.card_i).name.lower() != "mew ex":
            return 0
        deck = [me.card(i) for i in me.deck]
        cape = next((card for card in deck if card.name.lower() == "hero's cape"), None)
        if cape is not None:
            return self._printed_hp_bonus(cape, True)
        if self._bare_babies(me) and any(card.name.lower() == "bursting balloon" for card in deck):
            return 0
        best = 0
        for card in deck:
            if self._is_tool_card(card):
                best = max(best, self._printed_hp_bonus(card, True))
        return best

    def _mew_arven_prevents_ko(self, me: Player, foe: Player) -> bool:
        mon = me.active
        if mon is None or not mon.energy or mon.tool is not None:
            return False
        if me.card(mon.card_i).name.lower() != "mew ex" or not self._ko_next_turn(foe, me):
            return False
        bonus = self._arven_hp_tool_bonus(me)
        if bonus <= 0:
            return False
        remaining = self._max_hp(me, mon) - mon.damage
        return self._next_turn_damage(foe, me) < remaining + bonus

    def _mew_penny_target(self, me: Player, foe: Player) -> Pokemon | None:
        mon = me.active
        if mon is None or not me.bench:
            return None
        if me.card(mon.card_i).name.lower() == "manaphy":
            # Printed Penny: one Basic and all attached cards return to hand.
            return mon
        if not mon.energy:
            return None
        if me.card(mon.card_i).name.lower() != "mew ex":
            return None
        if not self._ko_next_turn(foe, me) or self._hand_hp_tool_prevents_ko(me, foe):
            return None
        return mon

    def _mew_should_max_potion(self, me: Player, foe: Player) -> bool:
        damaged = self._damaged_mews(me)
        if not damaged:
            return False
        if any(not mon.energy for mon in damaged):
            return True
        if me.active not in damaged or not me.active.energy:
            return False
        if not self._ko_next_turn(foe, me):
            return False
        if self._hand_hp_tool_prevents_ko(me, foe):
            return False
        if self._mew_penny_target(me, foe) is not None and any(me.card(i).name.lower() == "penny" for i in me.hand):
            return False
        return True

    def _mew_potion_mon(self, me: Player, mews: list[Pokemon]) -> Pokemon:
        """The one Max Potion heals. A charged Active Mew ex that would be Knocked Out wins over a bare Bench Mew ex."""
        foe = self.players["b" if me.name == "A" else "a"]
        penny_saves = self._mew_penny_target(me, foe) is not None and any(
            me.card(i).name.lower() == "penny" for i in me.hand
        )
        active = me.active
        if (
            active in mews
            and active.energy
            and self._ko_next_turn(foe, me)
            and not self._hand_hp_tool_prevents_ko(me, foe)
            and not penny_saves
        ):
            return active
        bare = [mon for mon in mews if not mon.energy]
        return max(bare or mews, key=lambda m: (m is me.active, m.damage))

    def _attacker_can_ko_active(self, attacker: Player, defender: Player) -> bool:
        if not defender.active:
            return False
        remaining = self._max_hp(defender, defender.active) - defender.active.damage
        return self._max_payable_damage(attacker, defender) >= remaining > 0

    def _mew_strikers(self, me: Player) -> list[Pokemon]:
        """Pokémon that can hold the Active Spot for this turn's attack."""
        if not me.active:
            return []
        strikers = [me.active]
        if not me.bench or me.active.retreat_locked or (self.rules.one_retreat_per_turn and me.retreated):
            return strikers
        switches = {"switch", "switch cart", "escape rope", "surfer"}
        paid = len(me.active.energy) >= self._retreat_cost(me, me.active)
        if paid or any(me.card(i).name.lower() in switches for i in me.hand):
            strikers.extend(me.bench)
        return strikers

    def _mew_strike_prizes(self, me: Player, foe: Player, strikers: list[Pokemon]) -> int:
        """Prizes the best hit this turn takes from the foe's Active. 0 when nothing is Knocked Out."""
        if not foe.active:
            return 0
        hp_left = self._max_hp(foe, foe.active) - foe.active.damage
        if hp_left <= 0:
            return 0
        hit = max((self._baby_damage_if_active(me, foe, mon) for mon in strikers), default=0)
        prizes = self._prizes_for_ko(foe.card(foe.active.card_i)) if hit >= hp_left else 0
        if self._has_snipe(me):
            # A 1-prize snipe does not count, so a gust can still pull a bigger Knock Out.
            remaining = self.rules.prize_count - me.prizes_taken
            hit_prizes = prizes
            for mon in strikers:
                snipe_prizes = self._snipe_if_active(me, foe, mon)[1]
                if self._crackling_is_extreme(snipe_prizes, hit_prizes, remaining):
                    prizes = max(prizes, snipe_prizes)
        return prizes

    def _snipe_effect(self, atk) -> dict | None:
        """The printed hit on 1 of the opponent's Pokémon, Active or Benched (Crackling Shot)."""
        return next(
            (e for e in atk.effects if e.get("kind") == "damage_one_pokemon" and not e.get("bench_only")),
            None,
        )

    def _has_snipe(self, me: Player) -> bool:
        return any(
            self._snipe_effect(atk) is not None
            for mon in me.in_play()
            for atk in me.card(mon.card_i).attacks
        )

    def _snipe_amount(self, me: Player, foe: Player) -> int:
        """Biggest single-target hit the Active Spot can pay for, copied attacks included."""
        if not me.active:
            return 0
        mon = me.active
        pool = self._energy_pool(me, mon)
        locked = mon.disabled_attack or getattr(mon, "disabled_self", None)
        best = 0
        for atk in self._attacks_for(me, mon):
            effect = self._snipe_effect(atk)
            if effect is None or atk.name == locked:
                continue
            if can_pay_energy(pool, self._attack_cost(me, mon, atk, foe)):
                best = max(best, int(effect.get("amount") or 0))
        return best

    def _snipe_damage_on(self, me: Player, foe: Player, target: Pokemon, amount: int) -> int:
        """Damage the hit puts on `target`. Weakness and Resistance apply to the Active only."""
        if getattr(target, "prevent_attack_damage", False):
            return 0
        if target is not foe.active:
            return 0 if self._benched_attack_damage_prevented(foe, target) else amount
        if not me.active:
            return amount
        attacker = me.card(me.active.card_i)
        defender = foe.card(target.card_i)
        dmg = amount * weakness_multiplier(self._defender_weaknesses(me, foe, defender), attacker.types)
        return max(0, dmg - resistance_reduce(defender.resistances, attacker.types))

    def _snipe_pick(self, me: Player, foe: Player, amount: int) -> tuple[Pokemon, int] | None:
        """(target, prizes) for the Knock Out this hit takes the most prizes with. None when nothing falls.

        Prizes first, then the Active Spot (the opponent must promote), then Energy, then the least HP left.
        """
        best: tuple[tuple[int, bool, int, int], Pokemon] | None = None
        for target in self._spread_legal(foe):
            hp_left = self._max_hp(foe, target) - target.damage
            if hp_left <= 0 or self._snipe_damage_on(me, foe, target, amount) < hp_left:
                continue
            key = (
                self._prizes_for_ko(foe.card(target.card_i)),
                target is foe.active,
                len(target.energy),
                -hp_left,
            )
            if best is None or key > best[0]:
                best = (key, target)
        if best is None:
            return None
        return best[1], best[0][0]

    def _snipe_if_active(self, me: Player, foe: Player, mon: Pokemon) -> tuple[int, int, Pokemon | None]:
        """(amount, prizes, target) of the single-target hit `mon` makes from the Active Spot."""
        restore = self._view_as_active(me, mon)
        try:
            amount = self._snipe_amount(me, foe)
            pick = self._snipe_pick(me, foe, amount) if amount > 0 else None
        finally:
            restore()
        if pick is None:
            return amount, 0, None
        return amount, pick[1], pick[0]

    def _crackling_is_extreme(self, prizes: int, hit_prizes: int, remaining: int) -> bool:
        """Crackling Shot is taken only when it wins the game, or it takes at least 2 prizes the Active hit cannot.

        A 1-prize Knock Out that leaves prizes still to take is not enough. The shot also has to beat the
        prizes the Active attack already takes this turn.
        """
        if prizes <= hit_prizes or prizes <= 0 or remaining <= 0:
            return False
        if prizes >= remaining:
            return True
        return prizes >= 2

    def _mew_can_crackling(self, me: Player, foe: Player) -> bool:
        """A Mew ex that can hold the Active Spot this turn already has Crackling Shot via Memory Helix."""
        if self._rulebox_lock_on_opponent(me):
            return False
        for mon in self._mew_strikers(me):
            if me.card(mon.card_i).name.lower() != "mew ex":
                continue
            restore = self._view_as_active(me, mon)
            try:
                locked = mon.disabled_attack or getattr(mon, "disabled_self", None)
                for atk in self._attacks_for(me, mon):
                    if atk.name != "Crackling Shot" or atk.name == locked:
                        continue
                    if can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk, foe)):
                        return True
            finally:
                restore()
        return False

    def _snipe_holder(self, me: Player, foe: Player) -> Pokemon | None:
        """Elekid holds the Active Spot only for an extreme Crackling Shot that Mew ex cannot make.

        Mew ex copies the attack and stays Active. Elekid comes forward only when no Mew ex can use it
        (a Rule Box lock, or no Mew ex that can attack) and the Knock Out is extreme. None keeps the usual holder.
        """
        if not me.active or not foe.active or not self._has_snipe(me) or self._mew_can_crackling(me, foe):
            return None
        hp_left = self._max_hp(foe, foe.active) - foe.active.damage
        if hp_left <= 0:
            return None
        strikers = self._mew_strikers(me)
        hit = max((self._baby_damage_if_active(me, foe, mon) for mon in strikers), default=0)
        hit_prizes = self._prizes_for_ko(foe.card(foe.active.card_i)) if hit >= hp_left else 0
        remaining = self.rules.prize_count - me.prizes_taken
        best: tuple[tuple[int, int], Pokemon] | None = None
        for mon in strikers:
            if not any(atk.name == "Crackling Shot" for atk in me.card(mon.card_i).attacks):
                continue
            _amount, prizes, _target = self._snipe_if_active(me, foe, mon)
            if not self._crackling_is_extreme(prizes, hit_prizes, remaining):
                continue
            key = (prizes, 1 if mon is me.active else 0)
            if best is None or key > best[0]:
                best = (key, mon)
        return best[1] if best else None

    def _mew_gust_plan(self, me: Player, foe: Player) -> tuple[Pokemon, int, int] | None:
        """(target, prizes with the gust, prizes without) when a gust lets this turn's hit take more.

        A gust only pays for a bigger Knock Out this turn. Boss's Orders and Counter Catcher both
        switch in one Benched Pokémon. The target is the Knock Out that takes the most prizes,
        then the one carrying the most Energy.
        """
        if not me.active or not foe.active or not foe.bench:
            return None
        remaining = self.rules.prize_count - me.prizes_taken
        if remaining <= 0:
            return None
        strikers = self._mew_strikers(me)
        without = self._mew_strike_prizes(me, foe, strikers)
        if without >= remaining:
            return None
        best: tuple[tuple[int, int, int], Pokemon] | None = None
        for mon in list(foe.bench):
            restore = self._view_as_active(foe, mon)
            try:
                prizes = self._mew_strike_prizes(me, foe, strikers)
                hp_left = self._max_hp(foe, mon) - mon.damage
            finally:
                restore()
            if prizes <= without:
                continue
            key = (prizes, len(mon.energy), -hp_left)
            if best is None or key > best[0]:
                best = (key, mon)
        if best is None:
            return None
        return best[1], best[0][0], without

    def _mew_gust_score(self, me: Player, foe: Player) -> int:
        plan = self._mew_gust_plan(me, foe)
        if plan is None:
            return -6
        remaining = self.rules.prize_count - me.prizes_taken
        # Taking the last prize this turn beats picking Mew ex up.
        return 48 if plan[1] >= remaining else 30

    def _baby_wall_rank(self, card: Card) -> int:
        return {
            "budew": 0,
            "igglybuff": 1,
            "cleffa": 2,
            "mime jr.": 3,
            "mime jr": 3,
            "elekid": 4,
        }.get(card.name.lower(), 9)

    def _rulebox_lock_on_opponent(self, me: Player) -> bool:
        """The opponent's Active shuts off Rule Box Abilities. Memory Helix cannot copy."""
        foe = self.players["b" if me.name == "A" else "a"]
        if not foe.active:
            return False
        if any(e.get("kind") == "suppress_rulebox_abilities" for e in (self.stadium_effects or [])):
            return True
        if self._flutter_mane_suppresses(foe, foe.active) or self.blank_active_owner == foe.name:
            return False
        for abi in foe.card(foe.active.card_i).abilities:
            for eff in self._ability_effects(abi):
                if eff.get("kind") == "suppress_rulebox_abilities":
                    return True
        return False

    def _has_item_lock_attack(self, card: Card) -> bool:
        return any(e.get("kind") == "lock_items" for atk in card.attacks for e in atk.effects)

    def _baby_damage_if_active(self, me: Player, foe: Player, mon: Pokemon) -> int:
        """Best payable hit this Baby makes from the Active Spot, counted by the printed attack."""
        if not foe.active:
            return 0
        if mon is me.active:
            return self._max_payable_damage(me, foe)
        idx = next((i for i, other in enumerate(me.bench) if other is mon), None)
        if idx is None:
            return 0
        old = me.active
        me.bench.pop(idx)
        if old is not None:
            me.bench.append(old)
        me.active = mon
        try:
            return self._max_payable_damage(me, foe)
        finally:
            if old is not None:
                me.bench.pop()
            me.bench.insert(idx, mon)
            me.active = old

    def _baby_hits_harder(self, me: Player, foe: Player, mon: Pokemon) -> list[Pokemon]:
        """Other Babies that out-damage an Item-lock Baby from the Active Spot, best hit first.

        Itchy Pollen only chips for 10, so the lock does not pay for a Baby that hits harder
        (Bouncy Circle counts every Benched 30 HP Pokémon). Other Babies keep their order.
        """
        if not foe.active or not self._has_item_lock_attack(me.card(mon.card_i)):
            return []
        own = self._baby_damage_if_active(me, foe, mon)
        harder: list[tuple[int, Pokemon]] = []
        for other in me.in_play():
            card = me.card(other.card_i)
            if other is mon or self._baby_wall_rank(card) >= 9 or self._has_item_lock_attack(card):
                continue
            dmg = self._baby_damage_if_active(me, foe, other)
            if dmg > own:
                harder.append((dmg, other))
        harder.sort(key=lambda pair: (-pair[0], self._baby_wall_rank(me.card(pair[1].card_i))))
        return [other for _dmg, other in harder]

    def _baby_pick_rank(self, me: Player, foe: Player, mon: Pokemon) -> float:
        rank = float(self._baby_wall_rank(me.card(mon.card_i)))
        if rank >= 9:
            return rank
        harder = self._baby_hits_harder(me, foe, mon)
        if not harder:
            return rank
        return min(self._baby_wall_rank(me.card(other.card_i)) for other in harder) + 0.5

    def _baby_swap_idx(self, me: Player, foe: Player) -> int | None:
        """Bench index of the Baby an Active Item-lock Baby should give way to, if one hits harder."""
        if not me.active:
            return None
        harder = self._baby_hits_harder(me, foe, me.active)
        for other in harder:
            idx = next((i for i, mon in enumerate(me.bench) if mon is other), None)
            if idx is not None:
                return idx
        return None

    def _baby_wall_bench_idx(self, me: Player) -> int | None:
        foe = self.players["b" if me.name == "A" else "a"]
        walls = [idx for idx, mon in enumerate(me.bench) if self._baby_wall_rank(me.card(mon.card_i)) < 9]
        if not walls:
            return None
        return min(walls, key=lambda idx: self._baby_pick_rank(me, foe, me.bench[idx]))

    def _bare_babies(self, me: Player) -> list[Pokemon]:
        return [
            mon
            for mon in me.in_play()
            if mon.tool is None and self._baby_wall_rank(me.card(mon.card_i)) < 9
        ]

    def _mew_wants_balloon_tutor(self, me: Player) -> bool:
        if not self._bare_babies(me):
            return False
        in_hand = any(me.card(i).name.lower() == "bursting balloon" for i in me.hand)
        in_deck = any(me.card(i).name.lower() == "bursting balloon" for i in me.deck)
        return in_deck and not in_hand

    def _heal_all(self, me: Player, discard_energy: bool) -> None:
        """Printed Max Potion: heal all damage from 1 Pokémon; discard its Energy if you healed."""
        hurt = [mon for mon in me.in_play() if mon.damage > 0]
        if not hurt:
            self._bump("max_potion_whiff")
            return
        who = "a" if me.name == "A" else "b"
        mews = [mon for mon in hurt if me.card(mon.card_i).name.lower() == "mew ex"]
        if self.strats[who].name in {"mew_baby", "baby"} and mews:
            mon = self._mew_potion_mon(me, mews)
        else:
            free = [mon for mon in hurt if not mon.energy]
            pool = free or hurt
            mon = max(pool, key=lambda m: (m.damage, -len(m.energy)))
        healed = mon.damage
        mon.damage = 0
        discarded = 0
        if discard_energy and healed > 0 and mon.energy:
            discarded = len(mon.energy)
            me.discard.extend(list(mon.energy))
            mon.energy.clear()
            self._bump("max_potion_discard_energy", discarded)
        self._bump("max_potion")
        self._log(
            f"{me.name} Max Potion heals {me.card(mon.card_i).name}"
            + (f" and discards {discarded} Energy" if discarded else "")
        )

    def _is_future_card(self, card: Card) -> bool:
        return any(str(trait).lower() == "future" for trait in (card.traits or []))

    def _is_iron_thorns(self, card: Card) -> bool:
        return card.name.lower() == "iron thorns ex"

    def _thorns_can_pay(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = next((a for a in card.attacks if a.name.lower() == "volt cyclone"), None)
        if atk is None:
            return False
        return can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk))

    def _thorns_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        if not self._thorns_can_pay(me, me.active):
            return me.active
        unpaid = [
            mon
            for mon in me.bench
            if self._is_iron_thorns(me.card(mon.card_i)) and not self._thorns_can_pay(me, mon)
        ]
        if unpaid:
            return min(unpaid, key=lambda mon: len(mon.energy))
        return me.active

    def _thorns_energy_card(self, me: Player, target: Pokemon) -> int | None:
        lightning = [
            i
            for i in me.hand
            if me.card(i).is_energy
            and not is_special_energy(me.card(i))
            and (me.card(i).energy_type or "") == "Lightning"
        ]
        if lightning:
            return lightning[0]
        if any(is_double_turbo(me.card(i)) for i in target.energy):
            return None
        turbos = [i for i in me.hand if is_double_turbo(me.card(i))]
        return turbos[0] if turbos else None

    def _thorns_promote_idx(self, player: Player) -> int:
        def rank(i: int) -> tuple:
            mon = player.bench[i]
            card = player.card(mon.card_i)
            if not self._is_iron_thorns(card):
                return (2, 0)
            if self._thorns_can_pay(player, mon):
                return (0, -len(mon.energy))
            return (1, -len(mon.energy))

        return min(range(len(player.bench)), key=rank)

    def _retreat_thorns(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench or me.retreated:
            return
        if self._can_active_ko(me, foe):
            return
        charged = [
            idx
            for idx, mon in enumerate(me.bench)
            if self._is_iron_thorns(me.card(mon.card_i)) and self._thorns_can_pay(me, mon)
        ]
        if foe.active and charged:
            foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
            for idx in charged:
                mon = me.bench[idx]
                for atk in me.card(mon.card_i).attacks:
                    if atk.name.lower() != "volt cyclone":
                        continue
                    if not can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk, foe)):
                        continue
                    if self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                        self._do_retreat_into(me, idx)
                        return
        if not self._thorns_can_pay(me, me.active) and charged:
            self._do_retreat_into(me, charged[0])
            return
        if (
            me.active.damage >= 100
            and self._retreat_cost(me, me.active) == 0
            and charged
        ):
            self._do_retreat_into(me, charged[0])

    def _thorns_trainer_score(self, me: Player, foe: Player, card: Card) -> float:
        name = card.name.lower()
        text = (card.text or "").lower().replace("pokémon", "pokemon")
        if "no retreat cost" in text and "future" in text:
            open_future = any(
                mon.tool is None and self._is_future_card(me.card(mon.card_i)) for mon in me.in_play()
            )
            return 18 if open_future else -8
        if "can use the attack on this card" in text:
            ready = (
                bool(me.bench)
                and me.active is not None
                and bool(me.active.energy)
                and any(is_basic_energy(me.card(i)) for i in me.deck)
                and me.active.tool is None
            )
            return 16 if ready else -12
        if name == "lost city":
            return -6 if self.stadium_name == "Lost City" else 14
        if name == "crushing hammer":
            return 12 if foe.active is not None and foe.active.energy else -4
        if name in {"boss's orders", "prime catcher"}:
            return 10 if foe.bench else -6
        if name == "pokémon catcher":
            return 8 if foe.bench else -4
        if name == "judge":
            return 11 if len(foe.hand) >= 4 else 3
        if "professor" in name and "turo" not in name:
            return 6 if len(me.hand) <= 3 else -6
        if name == "arven":
            booster = any(
                "future booster" in me.card(i).name.lower() for i in list(me.hand) + [m.tool for m in me.in_play() if m.tool is not None]
            )
            return 6 if booster else 16
        if name == "pokégear 3.0":
            return 9
        if name == "techno radar":
            thorns_out = sum(1 for mon in me.in_play() if self._is_iron_thorns(me.card(mon.card_i)))
            if len(me.hand) < 2:
                return -8
            return 12 if thorns_out < 2 else 2
        if name == "canceling cologne":
            live = (
                foe.active is not None
                and bool(foe.card(foe.active.card_i).abilities)
                and not self._abilities_suppressed(foe, foe.active)
            )
            return 7 if live else -4
        if name == "colress's tenacity":
            return 4 if self.stadium_name == "Lost City" else 10
        if name == "giovanni's charisma":
            have = any(me.card(i).is_energy for i in me.hand)
            return 9 if foe.active is not None and foe.active.energy and have else -6
        if name == "penny":
            return 13 if me.active is not None and me.active.damage >= 80 and me.bench else -8
        if name == "iono":
            return 8 if len(foe.hand) >= 6 else 1
        if name == "earthen vessel":
            return 8 if len(me.hand) >= 2 else -6
        if name == "energy loto":
            return 6
        if name == "lost vacuum":
            foe_tool = any(mon.tool is not None for mon in foe.in_play())
            return 4 if foe_tool or (self.stadium_name and self.stadium_name != "Lost City") else -4
        return 0

    def _discard_attached_end_of_turn(self, who: str) -> None:
        """Printed 'discard it at the end of your turn' on an attached Energy."""
        me = self.players[who]
        for mon in list(me.in_play()):
            kept: list[int] = []
            for energy_i in mon.energy:
                kinds = {e.get("kind") for e in parse_energy_effects(me.card(energy_i).text or "")}
                if "discard_attached_end_of_turn" in kinds:
                    me.discard.append(energy_i)
                    self._bump("discard_attached_end_of_turn")
                else:
                    kept.append(energy_i)
            mon.energy = kept

    def _discard_end_of_turn_tools(self, who: str) -> None:
        me = self.players[who]
        for mon in me.in_play():
            if mon.tool is None:
                continue
            text = (me.card(mon.tool).text or "").lower()
            if "discard it at the end of your turn" in text:
                me.discard.append(mon.tool)
                mon.tool = None
                self._bump("end_of_turn_tool")

    def _move_own_energy_to_bench(self, me: Player) -> None:
        if not me.active or not me.active.energy or not me.bench:
            return
        unpaid = [
            mon
            for mon in me.bench
            if self._is_iron_thorns(me.card(mon.card_i)) and not self._thorns_can_pay(me, mon)
        ]
        dest = min(unpaid or list(me.bench), key=lambda mon: len(mon.energy))
        energy_i = me.active.energy.pop()
        dest.energy.append(energy_i)
        self._bump("volt_cyclone_move")

    def _attach_basic_energy_from_deck_to_bench(self, me: Player, count: int) -> None:
        if count <= 0 or not me.bench:
            return
        basics = [i for i in me.deck if is_basic_energy(me.card(i))]
        basics.sort(key=lambda i: 0 if (me.card(i).energy_type or "") == "Lightning" else 1)
        taken = basics[:count]
        for card_i in taken:
            me.deck.remove(card_i)
            unpaid = [
                mon
                for mon in me.bench
                if self._is_iron_thorns(me.card(mon.card_i)) and not self._thorns_can_pay(me, mon)
            ]
            dest = min(unpaid or list(me.bench), key=lambda mon: len(mon.energy))
            dest.energy.append(card_i)
        if taken:
            self.rng.shuffle(me.deck)
            self._bump("turbo_energize", len(taken))

    def _look_top_reveal(self, me: Player, who: str, look: int, want: str) -> None:
        n = min(int(look or 0), len(me.deck))
        if n <= 0:
            return
        seen = [me.deck.pop() for _ in range(n)]
        if want == "supporter":
            cands = [i for i in seen if me.card(i).is_supporter]
            prefer = [
                "arven",
                "professor's research",
                "boss's orders",
                "colress's tenacity",
                "judge",
                "giovanni's charisma",
                "penny",
                "iono",
            ]
        else:
            cands = [i for i in seen if me.card(i).is_energy]
            if self.strats[who].name == "kecleon":
                prefer = ["double colorless energy", "counter energy", "fire energy", "psychic energy"]
            else:
                prefer = ["lightning energy", "double turbo energy"]

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            return prefer.index(name) if name in prefer else 40

        pick = None
        if cands:
            pick = min(cands, key=rank)
            me.hand.append(pick)
            seen = [i for i in seen if i != pick]
            self._bump("look_top_take")
        else:
            self._bump("look_top_miss")
        me.deck.extend(seen)
        self.rng.shuffle(me.deck)
        if pick is not None:
            self._log(f"{me.name} looks and takes {me.card(pick).name}")

    def _coin_gust(self, me: Player, foe: Player) -> None:
        if self.rng.random() < 0.5:
            self._boss_orders(me, foe)
            self._bump("pokemon_catcher_heads")
        else:
            self._bump("pokemon_catcher_tails")

    def _gust_and_switch(self, me: Player, foe: Player, who: str) -> None:
        if not foe.bench or not foe.active:
            self._bump("prime_catcher_fail")
            return
        before = foe.active
        self._boss_orders(me, foe)
        if foe.active is before:
            self._bump("prime_catcher_fail")
            return
        self._play_switch(me, who)
        self._bump("prime_catcher")

    def _thorns_discard_choice(self, me: Player) -> int:
        def rank(card_i: int) -> int:
            card = me.card(card_i)
            name = card.name.lower()
            if name == "iron thorns ex":
                return 100
            if card.is_energy and not is_special_energy(card):
                return 90
            if is_double_turbo(card):
                return 80
            if self._is_tool_card(card) and self._is_future_card(card):
                return 70
            return 0

        return min(me.hand, key=rank)

    def _search_future(self, me: Player, count: int) -> None:
        if not me.hand:
            self._bump("techno_radar_fail")
            return
        junk = self._thorns_discard_choice(me)
        me.hand.remove(junk)
        me.discard.append(junk)
        thorns_out = sum(1 for mon in me.in_play() if self._is_iron_thorns(me.card(mon.card_i)))
        prefer = (
            ["Iron Thorns ex", "Future Booster Energy Capsule", "Technical Machine: Turbo Energize", "Techno Radar"]
            if thorns_out < 2
            else ["Future Booster Energy Capsule", "Technical Machine: Turbo Energize", "Iron Thorns ex", "Techno Radar"]
        )
        found = self._search(
            me,
            self._is_future_card,
            prefer=prefer,
            n=count,
            source="techno radar",
        )
        if found is None:
            self._bump("techno_radar_miss")
        else:
            self._bump("techno_radar")

    def _search_stadium_and_energy(self, me: Player) -> None:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "roast":
            # Grand Tree is the jump. Forest is the sleep stadium after that jump is done.
            stadium_prefer = ["Grand Tree", "Slumbering Forest"]
        elif self.strats[who].name == "mill":
            face_out = any(self._sweet_face(me.card(mon.card_i)) for mon in me.in_play())
            stadium_prefer = (
                ["Slumbering Forest", "Neutralization Zone"]
                if face_out
                else ["Neutralization Zone", "Slumbering Forest"]
            )
        else:
            stadium_prefer = ["Lost City"]
        self._search(
            me,
            lambda c: (c.trainer_kind or "").lower() == "stadium",
            prefer=stadium_prefer,
            source="colress",
        )
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "roast":
            energy_prefer = ["Fire Energy"]
        elif self.strats[who].name == "mill":
            # DTE stays ahead of Ignition and Reversal. Water and Fighting keep
            # the same unlisted score they had before those two existed.
            energy_prefer = ["Double Turbo Energy", "Ignition Energy", "Reversal Energy"]
        else:
            energy_prefer = ["Lightning Energy", "Double Turbo Energy"]
        self._search(
            me,
            lambda c: c.is_energy,
            prefer=energy_prefer,
            source="colress",
        )
        self._bump("colress")

    def _swap_active_energy_with_hand(self, me: Player, foe: Player) -> None:
        if not foe.active or not foe.active.energy:
            self._bump("giovanni_fail")
            return
        energy_i = foe.active.energy.pop()
        foe.hand.append(energy_i)
        self._bump("giovanni")
        if not me.active:
            return
        lightning = [
            i
            for i in me.hand
            if me.card(i).is_energy
            and not is_special_energy(me.card(i))
            and (me.card(i).energy_type or "") == "Lightning"
        ]
        energies = lightning or [i for i in me.hand if me.card(i).is_energy]
        if not energies:
            return
        pick = energies[0]
        me.hand.remove(pick)
        me.active.energy.append(pick)

    def _lost_zone_stadium(self) -> bool:
        name = (self.stadium_name or "").lower()
        if not name:
            return False
        for player in self.players.values():
            for card_i in list(player.discard):
                card = player.card(card_i)
                if card.name.lower() == name and (card.trainer_kind or "").lower() == "stadium":
                    player.discard.remove(card_i)
                    player.lost_zone.append(card_i)
                    self._clear_stadium()
                    return True
        self._clear_stadium()
        return True

    def _lost_vacuum(self, me: Player, foe: Player) -> None:
        tools = [i for i in me.discard if self._is_tool_card(me.card(i))]
        if not tools:
            self._bump("lost_vacuum_fail")
            return
        foe_tools = [mon for mon in foe.in_play() if mon.tool is not None]
        stadium = self.stadium_name not in {None, "Lost City"}
        if not foe_tools and not stadium:
            self._bump("lost_vacuum_skip")
            return
        tool_i = tools[0]
        me.discard.remove(tool_i)
        me.lost_zone.append(tool_i)
        if foe_tools:
            mon = foe_tools[0]
            foe.lost_zone.append(mon.tool)
            mon.tool = None
        else:
            self._lost_zone_stadium()
        self._bump("lost_vacuum")

    def _arven(self, me: Player, who: str) -> None:
        if self.strats[who].name == "kecleon":
            scarf_on = any(
                mon.tool is not None and me.card(mon.tool).name.lower() == "rescue scarf" for mon in me.in_play()
            )
            tool_prefer = ["Counter Gain", "Rescue Scarf"] if scarf_on else ["Rescue Scarf", "Counter Gain"]
            self._search(me, self._is_tool_card, prefer=tool_prefer, source="arven")
            item_prefer = [
                "Energy Loto",
                "Poké Radar",
                "Nest Ball",
                "VS Seeker",
                "Switch",
                "Energy Retrieval",
                "Special Charge",
                "Battle Compressor",
                "Ultra Ball",
            ]
            stretcher_in_deck = any(me.card(i).name.lower() == "night stretcher" for i in me.deck)
            net_in_deck = any(me.card(i).name.lower() == "scoop up net" for i in me.deck)
            if self._kecleon_stretcher_urgent(me) and stretcher_in_deck:
                item_prefer = ["Night Stretcher", *item_prefer]
            elif self._kecleon_net_target(me) is not None and net_in_deck:
                item_prefer = ["Scoop Up Net", *item_prefer]
            elif self._kecleon_stretcher_ready(me) and stretcher_in_deck:
                item_prefer = ["Night Stretcher", *item_prefer]
            self._search(
                me,
                lambda c: c.is_item and not self._is_tool_card(c),
                prefer=item_prefer,
                source="arven",
            )
            self._bump("arven")
            return
        if self.strats[who].name == "doll":
            foe = self.players["b" if who == "a" else "a"]
            doll_ai.play_arven(self, me, foe)
            return
        if self.strats[who].name == "roast":
            self._roast_arven(me)
            return
        if self.strats[who].name == "thorns":
            self._search(
                me,
                self._is_tool_card,
                prefer=["Future Booster Energy Capsule", "Technical Machine: Turbo Energize"],
                source="arven",
            )
            self._search(
                me,
                lambda c: c.is_item and not self._is_tool_card(c),
                prefer=["Crushing Hammer", "Techno Radar", "Pokémon Catcher", "Pokégear 3.0", "Earthen Vessel"],
                source="arven",
            )
            self._bump("arven")
            return
        tool_names = {
            "maximum belt",
            "bravery charm",
            "muscle band",
            "hero's cape",
            "survival brace",
            "bursting balloon",
        }
        # Item ranks stay on the pre-cape list. Hero's Cape is a Tool, and inserting
        # its name here shifts Counter Catcher onto a tie with a Nest Ball already in hand.
        item_prefer = ["Energy Search", "Nest Ball", "Switch", "Buddy-Buddy Poffin", "Tool Box", "Maximum Belt", "Muscle Band", "Bravery Charm", "Forest Seal Stone", "Counter Catcher"]
        if self.strats[who].name in {"mew_baby", "baby"} and self._damaged_mews(me):
            item_prefer = ["Max Potion", *item_prefer]
        baby_box = self.strats[who].name in {"mew_baby", "baby"}
        mew_open = any(
            mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex" for mon in me.in_play()
        )
        bare_baby = bool(self._bare_babies(me))
        # Separate searches so a missing cape does not change the other tools' prefer scores.
        # _search shuffles only when it finds a card.
        found_tool = None
        if (not baby_box) or mew_open:
            found_tool = self._search(
                me,
                lambda c: c.name.lower() == "hero's cape",
                prefer=["Hero's Cape"],
                source="arven",
            )
        if found_tool is None and baby_box and bare_baby:
            found_tool = self._search(
                me,
                lambda c: c.name.lower() == "bursting balloon",
                prefer=["Bursting Balloon"],
                source="arven",
            )
        if found_tool is None:
            prefer = ["Forest Seal Stone", "Maximum Belt", "Muscle Band", "Bravery Charm", "Survival Brace"]
            if baby_box and bare_baby:
                prefer = ["Bursting Balloon", *prefer]
            found_tool = self._search(
                me,
                lambda c: c.name.lower() in tool_names or self._is_tool_card(c),
                prefer=prefer,
                source="arven",
            )
        found_item = self._search(
            me,
            lambda c: c.is_item and c.name.lower() not in tool_names and (found_tool is None or c.name != me.card(found_tool).name),
            prefer=item_prefer,
            source="arven",
        )
        if found_tool or found_item:
            self._bump("arven")

    def _acerola_helps(self, me: Player, foe: Player, who: str) -> bool:
        if not me.active or me.active.damage <= 0:
            return False
        if len(me.in_play()) < 2:
            return False
        if self._foe_can_demolish(foe) is False and who == "a":
            return False
        remaining = self._max_hp(me, me.active) - me.active.damage
        if remaining <= 140 or (foe.active and self._photon_ko(foe, me) is False and remaining < self._max_hp(me, me.active)):
            if self.strats[who].name == "demolish" and not self._can_active_ko(me, foe):
                return True
        return self.strats[who].name == "demolish" and me.active.damage > 0 and not self._can_active_ko(me, foe)

    def _can_active_ko(self, me: Player, foe: Player) -> bool:
        if not me.active or not foe.active:
            return False
        attached = self._energy_pool(me, me.active)
        for atk in me.card(me.active.card_i).attacks:
            if can_pay_energy(attached, atk.cost) and self._raw_attack_damage(me, foe, me.active, atk) >= (
                self._max_hp(foe, foe.active) - foe.active.damage
            ) > 0:
                return True
        return False

    def _acerola(self, me: Player, who: str) -> None:
        damaged = [m for m in me.in_play() if m.damage > 0]
        if not damaged:
            return
        mon = me.active if me.active in damaged else damaged[0]
        if mon is me.active and not me.bench:
            return
        me.hand.append(mon.card_i)
        me.hand.extend(mon.energy)
        if mon.tool is not None:
            me.hand.append(mon.tool)
        self._bump("acerola")
        mon.energy = []
        mon.tool = None
        mon.damage = 0
        was_active = mon is me.active
        self._unseat_mon(me, mon)
        if was_active and me.bench:
            me.active = me.bench.pop(0)
            self._paint_promoted_active(me)
        self._log(f"{me.name} Acerola picks up {me.card(mon.card_i).name}")

    def _prankish_pick(self, foe: Player) -> int | None:
        if not foe.active or not foe.active.energy:
            return None

        def score(i: int) -> int:
            card = foe.card(i)
            name = card.name.lower()
            energy_type = (card.as_energy_type or card.energy_type or "")
            if energy_type == "Fighting" or "fighting" in name:
                return 3
            if is_double_colorless(card):
                return 1
            return 0

        return max(foe.active.energy, key=score)

    def _prankish_stops_demolish(self, foe: Player) -> bool:
        pick = self._prankish_pick(foe)
        if pick is None or not foe.active:
            return False
        pool: list[str] = []
        for i in foe.active.energy:
            if i == pick:
                continue
            pool.extend(energy_provided(foe.card(i)))
        atk = next((a for a in foe.card(foe.active.card_i).attacks if a.name.lower() == "demolish"), None)
        if atk is None:
            return False
        return not can_pay_energy(pool, atk.cost)

    def _on_evolve(self, me: Player, foe: Player, evolved: Pokemon, from_hand: bool = True) -> None:
        if self._abilities_suppressed(me, evolved):
            return
        card = me.card(evolved.card_i)
        if any("prankish" in (a.name or "").lower() for a in card.abilities):
            energy_i = self._prankish_pick(foe)
            if energy_i is not None and foe.active:
                foe.active.energy.remove(energy_i)
                foe.deck.insert(0, energy_i)
                self._bump("prankish")
                self._bump(f"prankish_{me.name.lower()}")
                self._bump("prankish_evo_eligible_turn")
                self._log(f"{me.name} Prankish puts {foe.card(energy_i).name} on top of {foe.name}'s deck")
        for abi in card.abilities:
            gusted_limited = False
            for eff in self._ability_effects(abi):
                if eff.get("kind") == "gust_low_hp_on_evolve":
                    self._gust_low_hp_bench(foe, int(eff.get("max_remaining") or 90))
                    gusted_limited = True
                elif eff.get("kind") == "force_opponent_active" and eff.get("trigger") == "on_evolve":
                    cap = eff.get("max_remaining_hp")
                    if cap is not None:
                        # Same printed sentence as gust_low_hp_on_evolve. Do not gust twice.
                        if not gusted_limited:
                            self._gust_low_hp_bench(foe, int(cap))
                    elif foe.bench:
                        self._boss_orders(me, foe)
                        self._bump("heave_ho_catcher")
        if from_hand:
            self._mill_on_play_from_hand(me, foe, evolved)

    def _mill_on_play_from_hand(self, me: Player, foe: Player, evolved: Pokemon) -> None:
        card = me.card(evolved.card_i)
        for abi in card.abilities:
            for eff in self._ability_effects(abi):
                if eff.get("kind") != "mill_on_play_from_hand":
                    continue
                count = int(eff.get("count") or 0)
                if count <= 0:
                    continue
                milled = self._mill_opponent(me, foe, count)
                if milled <= 0:
                    continue
                self._bump("mountain_roasting")
                self._bump("roast_mill_cards", milled)
                side = "a" if me.name == "A" else "b"
                self._roast_mill_this_turn[side] = self._roast_mill_this_turn.get(side, 0) + milled

    def _gust_low_hp_bench(self, foe: Player, max_remaining: int) -> bool:
        if not foe.active or not foe.bench:
            return False
        cands = [m for m in foe.bench if self._max_hp(foe, m) - m.damage <= max_remaining]
        if not cands:
            return False

        def score(mon: Pokemon) -> tuple:
            card = foe.card(mon.card_i)
            rem = self._max_hp(foe, mon) - mon.damage
            name = card.name.lower()
            snack = 1 if name in {
                "clefairy",
                "budew",
                "dreepy",
                "sprigatito",
                "starly",
                "ledyba",
                "pidgey",
                "misdreavus",
            } else 0
            return (self._prizes_for_ko(card), snack, -rem)

        pick = max(cands, key=score)
        idx = foe.bench.index(pick)
        outgoing = foe.active
        foe.active = foe.bench.pop(idx)
        self._bench_outgoing(foe, outgoing)
        self._bump("glittering_star")
        self._log(f"Glittering Star Pattern gusts {foe.card(foe.active.card_i).name}")
        return True

    def _abilities_suppressed(self, owner: Player, mon: Pokemon) -> bool:
        """Continuous locks: Midnight Fluttering, Initialization, or Canceling Cologne."""
        if mon is owner.active and self.blank_active_owner == owner.name:
            return True
        return self._flutter_mane_suppresses(owner, mon) or self._rulebox_abilities_suppressed(owner, mon)

    def _flutter_mane_suppresses(self, owner: Player, mon: Pokemon) -> bool:
        """Flutter Mane: opponent's Active Pokémon has no Abilities."""
        if mon is not owner.active:
            return False
        foe = self.players["b" if owner.name == "A" else "a"]
        if not foe.active:
            return False
        for abi in foe.card(foe.active.card_i).abilities:
            if any(e.get("kind") == "suppress_opponent_active_abilities" for e in self._ability_effects(abi)):
                return True
        return False

    def _rulebox_abilities_suppressed(self, owner: Player, mon: Pokemon) -> bool:
        """Initialization: Rule Box Pokémon in play have no Abilities, except the printed trait."""
        card = owner.card(mon.card_i)
        if not self._has_rule_box(card):
            return False
        traits = {str(t).lower() for t in (card.traits or [])}
        for eff in self.stadium_effects or []:
            if eff.get("kind") != "suppress_rulebox_abilities":
                continue
            except_trait = str(eff.get("except_trait") or "").lower()
            if except_trait and except_trait in traits:
                continue
            return True
        for player in self.players.values():
            for source in player.in_play():
                # Cologne and Flutter Mane turn Initialization off. Do not call
                # _abilities_suppressed here: that scans this same lock.
                if source is player.active and self.blank_active_owner == player.name:
                    continue
                if self._flutter_mane_suppresses(player, source):
                    continue
                for abi in player.card(source.card_i).abilities:
                    for eff in self._ability_effects(abi):
                        if eff.get("kind") != "suppress_rulebox_abilities":
                            continue
                        if eff.get("require_active") and source is not player.active:
                            continue
                        except_trait = str(eff.get("except_trait") or "").lower()
                        if except_trait and except_trait in traits:
                            continue
                        return True
        return False

    def _party_engines(self, me: Player) -> list[Pokemon]:
        return [m for m in me.in_play() if self._is_clefairy(me.card(m.card_i))]

    def _party_fuel_ok(self, me: Player, card_i: int, energy_type: str = "Psychic") -> bool:
        card = me.card(card_i)
        # Party searches a Psychic Energy card from the deck. Telepathic only
        # provides Psychic while attached, so it is not Party fuel.
        if is_special_energy(card):
            return False
        if not self._is_type_energy_card(card, energy_type):
            return False
        name = me.card(card_i).name.lower()
        if "mewtwo" in name:
            return False
        # Keep 1 Clefable-line copy in hand, play, or deck as a Pokémon; extras are energy.
        if "mega clefable" in name or name in {"clefable ex", "clefable"}:
            total = sum(
                1
                for i in list(me.hand) + list(me.deck) + [m.card_i for m in me.in_play()]
                if me.card(i).name.lower() == name
            )
            if name == "clefable ex" and not self._has_lunar_zone(me):
                who = "a" if me.name == "A" else "b"
                foe = self.players["b" if who == "a" else "a"]
                if self._want_storm_line(me, foe, who):
                    # Do not Party-fuel the Lunar Zone card before it hits the board.
                    return False
            return total >= 2
        return True

    def _mewtwo_mons(self, me: Player) -> list[Pokemon]:
        return [mon for mon in me.in_play() if self._is_mewtwo(me.card(mon.card_i))]

    def _mewtwo_mon(self, me: Player) -> Pokemon | None:
        mons = self._mewtwo_mons(me)
        return mons[0] if mons else None

    def _foe_strat_name(self, me: Player) -> str:
        who = "a" if me.name == "A" else "b"
        return self.strats["b" if who == "a" else "a"].name

    def _foe_has_stance(self, me: Player) -> bool:
        foe = self.players["b" if me.name == "A" else "a"]
        for mon in foe.in_play():
            if self._abilities_suppressed(foe, mon):
                continue
            if any("cornerstone stance" in (a.name or "").lower() for a in foe.card(mon.card_i).abilities):
                return True
        return False

    def _foe_card_list(self, me: Player) -> list[Card]:
        players = getattr(self, "players", None)
        if players:
            foe = players.get("b" if me.name == "A" else "a")
            if foe is not None:
                return foe.cards
        if me.name == "A":
            return list(getattr(self, "_list_b", []) or [])
        return list(getattr(self, "_list_a", []) or [])

    def _attack_damages_opponents_bench(self, atk) -> bool:
        effects = parse_effects(atk.text or "", str(atk.damage or ""))
        return any(effect.get("kind") in _OPP_BENCH_DAMAGE_KINDS for effect in effects)

    def _foe_has_bench_attack_damage(self, me: Player) -> bool:
        """An opposing attack does damage a Benched Pokémon can take.

        Phantom Dive and Adrena-Brain place damage counters. Battle Cage covers
        those. Wave Veil covers this list.
        """
        for card in self._foe_card_list(me):
            if not card.is_pokemon:
                continue
            if any(self._attack_damages_opponents_bench(atk) for atk in card.attacks):
                return True
        return False

    def _mew_wants_manaphy(self, me: Player) -> bool:
        if self._count_named_in_play(me, "Manaphy") >= 1:
            return False
        return self._foe_has_bench_attack_damage(me)

    def _manaphy_reachable(self, me: Player) -> bool:
        zones = list(me.hand) + list(me.deck) + list(me.discard)
        return any(me.card(i).name.lower() == "manaphy" for i in zones)

    def _mew_hold_manaphy_slot(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        strat = self.strats.get(who)
        if strat is None or strat.name not in {"mew_baby", "baby"}:
            return False
        if not self._manaphy_reachable(me):
            return False
        return self._mew_wants_manaphy(me)

    def _non_shield_bench_cap(self, me: Player) -> int:
        cap = self._bench_limit(me)
        if self._mew_hold_tera_slot(me):
            cap -= 1
        if self._mew_hold_manaphy_slot(me):
            cap -= 1
        return max(0, cap)

    def _bench_room_for(self, me: Player, card: Card) -> bool:
        if len(me.bench) >= self._bench_limit(me):
            return False
        if card.name.lower() == "manaphy":
            return self._mew_wants_manaphy(me)
        if self._is_tera_card(card) and self._mew_hold_tera_slot(me):
            # That held slot is for the Tera anchor. A Manaphy slot is separate.
            if self._mew_hold_manaphy_slot(me) and len(me.bench) >= self._bench_limit(me) - 1:
                return False
            return True
        return len(me.bench) < self._non_shield_bench_cap(me)

    def _facing_demolish(self, me: Player) -> bool:
        return self._foe_strat_name(me) == "demolish"

    def _facing_slash(self, me: Player) -> bool:
        return self._foe_strat_name(me) == "slash"

    def _facing_phantom(self, me: Player) -> bool:
        """Dragapult Phantom Dive 200 + 6 counters: 60 HP Clefairy is a double snack."""
        return self._foe_strat_name(me) == "phantom"

    def _facing_aura(self, me: Player) -> bool:
        """Mega Lucario ex is Psychic-weak. Photon is Lightning; Mewtwo is Fighting-weak."""
        if self._foe_strat_name(me) == "aura":
            return True
        foe = self.players["b" if me.name == "A" else "a"]
        return any(card.name.lower() == "mega lucario ex" for card in foe.cards)

    def _party_swing_damage(self, me: Player, foe: Player, mon: Pokemon) -> int:
        """Best payable non-setup hit from this Pokémon (vs Dragapult: chip counts)."""
        if not foe.active:
            return 0
        card = me.card(mon.card_i)
        pool = self._energy_pool(me, mon)
        best = 0
        for atk in card.attacks:
            if not can_pay_energy(pool, atk.cost):
                continue
            if any(e.get("kind") == "transfer_charge" for e in atk.effects):
                continue
            resolved = self._resolved_attack(me, foe, atk, attacker=mon)
            best = max(best, int(self._metronome_hit_score(me, foe, mon, resolved)))
        return best

    def _party_best_swing_mon(self, me: Player, foe: Player) -> Pokemon | None:
        scored = [(self._party_swing_damage(me, foe, mon), mon) for mon in me.in_play()]
        scored = [row for row in scored if row[0] > 0]
        if not scored:
            return None
        scored.sort(key=lambda row: row[0], reverse=True)
        return scored[0][1]

    def _slash_hit_damage(self, foe: Player) -> int:
        """Floragato Claw 90 (+Belt 50) or Wo-Chien Forest Blast 220."""
        if not foe.active:
            return 0
        card = foe.card(foe.active.card_i)
        name = card.name.lower()
        belt = 0
        if foe.active.tool is not None and "maximum belt" in foe.card(foe.active.tool).name.lower():
            belt = 50
        if name == "floragato":
            return 90 + belt
        if "wo-chien" in name:
            return 220
        if name == "sprigatito":
            return 90
        return 90

    def _survives_slash(self, me: Player, mon: Pokemon, foe: Player) -> bool:
        return self._max_hp(me, mon) - mon.damage > self._slash_hit_damage(foe)

    def _best_slash_tank_idx(self, me: Player, foe: Player, require_survive: bool = False) -> int | None:
        scored: list[tuple[int, int, int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_tank_mon(me, mon):
                continue
            survives = 1 if self._survives_slash(me, mon, foe) else 0
            if require_survive and not survives:
                continue
            scored.append((survives, self._tank_role(me, mon), self._max_hp(me, mon) - mon.damage, idx))
        if not scored:
            return None
        scored.sort(reverse=True)
        return scored[0][3]

    def _end_on_slash_tank(self, me: Player, foe: Player, who: str) -> bool:
        """Hide 60 HP Clefairy from Slashing Claw. Mega / Clefable ex / Mewtwo soak 90–140."""
        if not me.active or not me.bench:
            return False
        if self._photon_finish(me, foe, who):
            return False
        if self._is_tank_mon(me, me.active) and self._survives_slash(me, me.active, foe):
            return True
        idx = self._best_slash_tank_idx(me, foe, require_survive=True)
        if idx is None:
            idx = self._best_slash_tank_idx(me, foe, require_survive=False)
        if idx is None:
            return False
        return self._swap_to_bench(me, who, idx, allow_paid=True)

    def _survives_dive(self, me: Player, mon: Pokemon) -> bool:
        """Phantom Dive deals 200 to Active. A tank must still be standing after that hit."""
        return self._max_hp(me, mon) - mon.damage > 200

    def _wondrous_moon_attack(self, card):
        return next((a for a in card.attacks if "wondrous moon" in a.name.lower()), None)

    def _can_pay_wondrous_moon(self, me: Player, mon: Pokemon) -> bool:
        atk = self._wondrous_moon_attack(me.card(mon.card_i))
        return bool(atk) and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _moon_ko(self, me: Player, foe: Player, mon: Pokemon | None = None) -> bool:
        mon = mon or me.active
        if mon is None or not foe.active:
            return False
        atk = self._wondrous_moon_attack(me.card(mon.card_i))
        if atk is None or not can_pay_energy(self._energy_pool(me, mon), atk.cost):
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, mon, atk) >= hp > 0

    def _moon_cannon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if self._is_clefable_ex(me.card(mon.card_i)):
                return mon
        return None

    def _best_dive_tank_idx(self, me: Player, require_survive: bool = False) -> int | None:
        scored: list[tuple[int, int, int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_tank_mon(me, mon):
                continue
            survives = 1 if self._survives_dive(me, mon) else 0
            if require_survive and not survives:
                continue
            scored.append((survives, self._tank_role(me, mon), self._max_hp(me, mon) - mon.damage, idx))
        if not scored:
            return None
        scored.sort(reverse=True)
        return scored[0][3]

    def _end_on_dive_tank(self, me: Player, foe: Player, who: str) -> bool:
        """Hide 60 HP Clefairy / a 60 HP leftover ex from Phantom Dive."""
        if not me.active or not me.bench:
            return False
        if self._moon_ko(me, foe) or self._photon_ko(me, foe):
            return False
        metro = self._metronome_ready_mon(me, foe)
        if metro is not None:
            if metro is me.active:
                return True
            for idx, mon in enumerate(me.bench):
                if mon is metro:
                    return self._swap_to_bench(me, who, idx, allow_paid=True)
        if self._is_tank_mon(me, me.active) and self._survives_dive(me, me.active):
            return True
        idx = self._best_dive_tank_idx(me, require_survive=True)
        if idx is not None:
            return self._swap_to_bench(me, who, idx, allow_paid=True)
        # No body survives 200. Do not gift Mega (3) or an ex (2); keep a 1-prize snack.
        if self._prizes_for_ko(me.card(me.active.card_i)) <= 1:
            return True
        cheap = next(
            (
                i
                for i, mon in enumerate(me.bench)
                if self._prizes_for_ko(me.card(mon.card_i)) <= 1
            ),
            None,
        )
        if cheap is None:
            return False
        return self._swap_to_bench(me, who, cheap, allow_paid=True)

    def _retreat_party_vs_phantom(self, me: Player, foe: Player, who: str) -> None:
        """Moon / Photon / Metronome chip after Party; otherwise hide on a Dive tank."""
        if not me.active or not me.bench:
            return
        if self._moon_ko(me, foe):
            return
        cannon = self._moon_cannon(me)
        if cannon is not None and cannon is not me.active and self._moon_ko(me, foe, cannon):
            for idx, mon in enumerate(me.bench):
                if mon is cannon:
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        return
                    break
        swinger = self._party_best_swing_mon(me, foe)
        if swinger is not None:
            if swinger is me.active:
                return
            for idx, mon in enumerate(me.bench):
                if mon is swinger:
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        return
                    break
        self._end_on_dive_tank(me, foe, who)

    def _party_vs_phantom_energy_target(self, me: Player) -> Pokemon:
        """Pay Clefairy Retreat, then Photon, then PPP on a Moon cannon that already exists."""
        assert me.active
        foe = self.players["b" if me.name == "A" else "a"]
        ready = self._metronome_ready_mon(me, foe)
        if ready is not None:
            metro = next(a for a in me.card(ready.card_i).attacks if self._is_copy_attack(a))
            if not can_pay_energy(self._energy_pool(me, ready), metro.cost):
                return ready
        if me.active and self._is_clefairy(me.card(me.active.card_i)):
            need = self._retreat_cost(me, me.active)
            if need > 0 and len(me.active.energy) < need:
                return me.active
        unpaid = [m for m in self._mewtwo_mons(me) if not self._mewtwo_can_pay_photon(me, m)]
        if unpaid:
            return max(unpaid, key=lambda m: len(m.energy))
        cannon = self._moon_cannon(me)
        if cannon is not None and not self._can_pay_wondrous_moon(me, cannon):
            return cannon
        fueled = self._mewtwo_mons(me)
        if fueled:
            return max(fueled, key=lambda m: len(m.energy))
        return me.active

    def _party_vs_aura_energy_target(self, me: Player) -> Pokemon:
        """Wondrous Moon needs three Psychic. Shooting Moons needs two. Never Mewtwo first."""
        assert me.active
        unpaid_ex = [
            mon
            for mon in me.in_play()
            if self._is_clefable_ex(me.card(mon.card_i)) and not self._can_pay_wondrous_moon(me, mon)
        ]
        if unpaid_ex:
            return max(unpaid_ex, key=lambda mon: len(mon.energy))
        mega = self._mega_mon(me)
        if mega is not None and not self._can_pay_shooting_moons(me, mega):
            return mega
        clefs = [mon for mon in me.in_play() if self._is_clefairy(me.card(mon.card_i))]
        if clefs:
            return max(clefs, key=lambda mon: (len(mon.energy), 0 if mon is me.active else 1))
        exes = [mon for mon in me.in_play() if self._is_clefable_ex(me.card(mon.card_i))]
        if exes:
            return max(exes, key=lambda mon: len(mon.energy))
        if mega is not None:
            return mega
        return me.active

    def _aura_swing(self, foe: Player) -> int:
        if not foe.active:
            return 0
        card = foe.card(foe.active.card_i)
        pool = self._energy_pool(foe, foe.active)
        locked = foe.active.disabled_attack or getattr(foe.active, "disabled_self", None)
        best = 0
        for atk in card.attacks:
            if atk.name == locked:
                continue
            if not can_pay_energy(pool, atk.cost):
                continue
            dmg = int(atk.damage or 0)
            if "Fighting" in (card.types or []):
                dmg += int(foe.fighting_boost or 0)
            best = max(best, dmg)
        return best

    def _aura_incoming(self, foe: Player, card: Card) -> int:
        if not foe.active:
            return 0
        return self._aura_swing(foe) * weakness_multiplier(
            card.weaknesses or [], foe.card(foe.active.card_i).types or []
        )

    def _retreat_party_vs_aura(self, me: Player, foe: Player, who: str) -> None:
        """Psychic closer vs Mega Lucario. Mewtwo only stays when Photon already KOs."""
        if not me.active or not me.bench:
            return
        if self._moon_ko(me, foe):
            return
        for idx, mon in enumerate(me.bench):
            if self._moon_ko(me, foe, mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return
        if self._shooting_moons_ko(me, foe, me.active):
            return
        for idx, mon in enumerate(me.bench):
            if self._shooting_moons_ko(me, foe, mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return

        def hp_left(mon: Pokemon) -> int:
            return self._max_hp(me, mon) - mon.damage

        def incoming(mon: Pokemon) -> int:
            return self._aura_incoming(foe, me.card(mon.card_i))

        def moon_swing(mon: Pokemon) -> bool:
            return (
                self._is_clefable_ex(me.card(mon.card_i))
                and self._can_pay_wondrous_moon(me, mon)
                and hp_left(mon) > incoming(mon)
            )

        if moon_swing(me.active):
            return
        for idx, mon in enumerate(me.bench):
            if moon_swing(mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return

        def mega_swing(mon: Pokemon) -> bool:
            return (
                "mega clefable" in me.card(mon.card_i).name.lower()
                and self._can_pay_shooting_moons(me, mon)
                and hp_left(mon) > incoming(mon)
            )

        if mega_swing(me.active):
            return
        for idx, mon in enumerate(me.bench):
            if mega_swing(mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return
        if self._is_mewtwo(me.card(me.active.card_i)):
            for idx, mon in enumerate(me.bench):
                if self._is_clefairy(me.card(mon.card_i)) and not mon.ability_used:
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        return
            for idx, mon in enumerate(me.bench):
                name = me.card(mon.card_i).name.lower()
                if "mega clefable" in name or name == "clefable ex":
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        return
            return
        if hp_left(me.active) <= incoming(me.active):
            scored: list[tuple[int, int, int, int, int]] = []
            for idx, mon in enumerate(me.bench):
                survives = 1 if hp_left(mon) > incoming(mon) else 0
                mega = 1 if "mega clefable" in me.card(mon.card_i).name.lower() else 0
                prizes = self._prizes_for_ko(me.card(mon.card_i))
                scored.append((survives, mega, -prizes, hp_left(mon), idx))
            scored.sort(reverse=True)
            if scored and (
                scored[0][0] == 1
                or scored[0][1] == 1
                or -scored[0][2] < self._prizes_for_ko(me.card(me.active.card_i))
            ):
                self._swap_to_bench(me, who, scored[0][4], allow_paid=True)

    def _evolve_party_vs_aura(self, me: Player, who: str) -> None:
        """Clefable ex first (Wondrous Moon), then Mega, keeping a Party Clefairy when Moon is not ready."""

        def evo_in_hand(name: str) -> int | None:
            for i in me.hand:
                if me.card(i).name.lower() == name.lower():
                    return i
            return None

        def evolve_fueled(evo_name: str) -> bool:
            evo_i = evo_in_hand(evo_name)
            if evo_i is None:
                return False
            evo = me.card(evo_i)
            candidates = [
                mon
                for mon in me.in_play()
                if me.card(mon.card_i).name.lower() == (evo.evolves_from or "").lower()
                and self._can_evolve_now(me, who, mon, evo)
            ]
            if not candidates:
                return False
            candidates.sort(key=lambda mon: (len(mon.energy), 0 if mon is me.active else 1), reverse=True)
            self._do_evolve(me, candidates[0], evo_i)
            return True

        if self._moon_cannon(me) is None:
            evolve_fueled("Clefable ex")
        if self._mega_mon(me) is not None:
            return
        clefs = [mon for mon in me.in_play() if self._is_clefairy(me.card(mon.card_i))]
        cannon = self._moon_cannon(me)
        if cannon is None and evo_in_hand("Clefable ex") is not None:
            return
        cannon_ready = cannon is not None and self._can_pay_wondrous_moon(me, cannon)
        if len(clefs) >= 2 or cannon_ready or cannon is None:
            evolve_fueled("Mega Clefable ex")

    def _move_psychic_energy(self, me: Player, attacker: Pokemon) -> None:
        """Wondrous Moon: keep 3 Psychic on the cannon, dump surplus onto Mewtwo."""
        dest = self._mewtwo_mon(me)
        if dest is None or dest is attacker:
            dest = self._mega_mon(me)
        if dest is None or dest is attacker:
            return
        psychics = [i for i in list(attacker.energy) if self._is_psychic_energy_card(me.card(i))]
        extra = psychics[3:]
        moved = 0
        for card_i in extra:
            if card_i not in attacker.energy:
                continue
            attacker.energy.remove(card_i)
            dest.energy.append(card_i)
            moved += 1
        if moved:
            self._bump("wondrous_moon_move", moved)
            self._log(f"{me.card(attacker.card_i).name} moves {moved} Psychic Energy")

    def _mewtwo_play_cap(self, me: Player) -> int:
        """Vs D: 2 for Charge. 4+1 and the Mega-wall fallback keep one.

        Going-first 2+2 plays the second copy only when no more Clefairy can come
        down (otherwise wait for 3+2 / 4+1 — PR #33's 57.5% vs D).
        """
        if self._facing_aura(me):
            # Mega Brave is 270 Fighting. Weakness makes that 540 into Mewtwo.
            return 0
        if not self._facing_demolish(me):
            return 1
        if self._four_one_assembled(me):
            return 1
        n_clef = self._count_named_in_play(me, "clefairy")
        # Going-second 3+1 Mega wall: keep one Mewtwo while the extra copy is not in hand.
        if (
            self._went_second(me)
            and n_clef >= 2
            and self._two_one_mega_pieces_ready(me)
            and not self._mewtwo_copy_in_hand(me)
            and self._clefable_discarded(me) == 0
            and len(self._mewtwo_mons(me)) < 2
        ):
            return 1
        if self._three_two_combo_pieces_ok(me):
            if n_clef >= 3:
                return 2
            if not self._went_second(me) and self._clefable_discarded(me) >= 1:
                return 2
            if (
                not self._went_second(me)
                and n_clef >= 2
                and not self._clefairy_still_to_play(me)
            ):
                return 2
        return 1

    def _is_clefable(self, card) -> bool:
        return card.name.lower() == "clefable"

    def _is_clefable_ex(self, card) -> bool:
        return card.name.lower() == "clefable ex"

    def _has_belt_in_hand_or_play(self, me: Player) -> bool:
        if any(self._belt_on(me, m) for m in me.in_play()):
            return True
        return any("maximum belt" in me.card(i).name.lower() for i in me.hand)

    def _zone_piece_available(self, me: Player) -> bool:
        if self._has_lunar_zone(me):
            return True
        return any(self._is_clefable_ex(me.card(i)) for i in me.hand)

    def _fodder_piece_available(self, me: Player) -> bool:
        """Clefable, or a second Clefable ex once Zone is spoken for."""
        if any(self._is_clefable(me.card(m.card_i)) for m in me.in_play()):
            return True
        if any(self._is_clefable(me.card(i)) for i in me.hand):
            return True
        ex_play = sum(1 for m in me.in_play() if self._is_clefable_ex(me.card(m.card_i)))
        ex_hand = sum(1 for i in me.hand if self._is_clefable_ex(me.card(i)))
        need = 1 if self._has_lunar_zone(me) else 2
        return ex_play + ex_hand >= need

    def _three_two_pieces_ready(self, me: Player) -> bool:
        if not self._has_belt_in_hand_or_play(me) or not self._zone_piece_available(me):
            return False
        # Going second: Belt + Clefable ex Zone is enough for Transfer → free retreat → Photon.
        # Going first still needs a Clefable/ex Charge fodder.
        if self._went_second(me):
            return True
        return self._fodder_piece_available(me)

    def _who_of(self, me: Player) -> str:
        return "a" if me.name == "A" else "b"

    def _went_second(self, me: Player) -> bool:
        return self._who_of(me) != self.first

    def _clefairy_discarded(self, me: Player) -> int:
        return sum(1 for i in me.discard if self._is_clefairy(me.card(i)))

    def _four_one_assembled(self, me: Player) -> bool:
        """True while the 4+1 script is live, including after Clefairy chumps hit discard."""
        if len(self._mewtwo_mons(me)) != 1:
            return False
        n_play = self._count_named_in_play(me, "clefairy")
        n_disc = self._clefairy_discarded(me)
        if n_play >= 4:
            return True
        return n_play >= 1 and n_play + n_disc >= 4

    def _want_four_one_line(self, me: Player, foe: Player | None = None) -> bool:
        """4 Clefairy + 1 Mewtwo: empty Clefairy chumps, then Photon.

        Going first: one empty chump, then harvest. Going second: Belt required,
        two empty chumps while Party keeps firing, then harvest.
        """
        if not self._facing_demolish(me):
            return False
        if not self._four_one_assembled(me):
            return False
        if self._went_second(me) and not self._has_belt_in_hand_or_play(me):
            return False
        return True

    def _four_one_chumps_needed(self, me: Player) -> int:
        return 2 if self._went_second(me) else 1

    def _four_one_keep_partying(self, me: Player, foe: Player | None = None) -> bool:
        if not self._want_four_one_line(me, foe):
            return False
        if foe is not None and self._photon_ko(me, foe):
            return False
        return self._clefairy_discarded(me) < self._four_one_chumps_needed(me)

    def _clefable_discarded(self, me: Player) -> int:
        return sum(1 for i in me.discard if self._is_clefable(me.card(i)))

    def _three_two_combo_pieces_ok(self, me: Player) -> bool:
        if self._three_two_pieces_ready(me):
            return True
        # Going first 2+2: after Prankish/Clefable is KO'd, Belt+Zone still harvest.
        return (
            not self._went_second(me)
            and self._has_belt_in_hand_or_play(me)
            and self._zone_piece_available(me)
            and self._clefable_discarded(me) >= 1
        )

    def _want_three_two_combo(self, me: Player, foe: Player | None = None) -> bool:
        """Charge combo: 3+2, or going-first 2 Clefairy + 2 Mewtwo + Prankish + Zone.

        After the evolutions land (or the fodder is KO'd), Clefairy count drops;
        stay on the line while Belt, Zone, and both Mewtwo are still available.
        """
        if not self._facing_demolish(me):
            return False
        if len(self._mewtwo_mons(me)) < 2:
            return False
        if not self._three_two_combo_pieces_ok(me):
            return False
        if any(
            self._is_clefable(me.card(m.card_i)) or self._is_clefable_ex(me.card(m.card_i))
            for m in me.in_play()
        ):
            return True
        n_clef = self._count_named_in_play(me, "clefairy")
        if n_clef >= 3:
            return True
        # Going-first 2+2 only when no third Clefairy is left to play — otherwise
        # assemble 3+2 (PR #33). 2+2 is the assembled-board fallback.
        if (
            not self._went_second(me)
            and n_clef >= 2
            and not self._clefairy_still_to_play(me)
        ):
            return True
        return not self._went_second(me) and n_clef >= 1 and self._clefable_discarded(me) >= 1

    def _mega_piece_available(self, me: Player) -> bool:
        if self._mega_mon(me) is not None:
            return True
        return any("mega clefable" in me.card(i).name.lower() for i in me.hand)

    def _clefairy_still_to_play(self, me: Player) -> bool:
        """True if another Clefairy can still be put in play from hand or deck."""
        return any(self._is_clefairy(me.card(i)) for i in me.hand + me.deck)

    def _mewtwo_copy_in_hand(self, me: Player) -> bool:
        """True if a Mewtwo is still in hand (the extra copy for 2+2 Charge).

        On the 2+1 Mega wall the in-play Mewtwo is already out, so any hand copy
        is the second one and Charge takes priority over the wall.
        """
        return any(self._is_mewtwo(me.card(i)) for i in me.hand)

    def _two_one_mega_pieces_ready(self, me: Player) -> bool:
        return (
            self._has_belt_in_hand_or_play(me)
            and self._zone_piece_available(me)
            and self._mega_piece_available(me)
        )

    def _want_two_one_mega_wall(self, me: Player, foe: Player | None = None) -> bool:
        """Going first 2 Clefairy + 1 Mewtwo + Mega + Clefable ex + Belt.

        Mega (320) soaks two Demolishes, Zone Clefable ex soaks the third, then Photon.
        """
        if self._went_second(me) or not self._facing_demolish(me):
            return False
        if self._want_four_one_line(me, foe):
            return False
        if len(self._mewtwo_mons(me)) != 1:
            return False
        if not self._two_one_mega_pieces_ready(me):
            return False
        if self._mega_mon(me) is not None:
            return True
        # Do not start this line while a third/fourth Clefairy can still come down —
        # those boards are 4+1 or the PR #33 Mega wall.
        if self._count_named_in_play(me, "clefairy") >= 3:
            return False
        if self._clefairy_still_to_play(me):
            return False
        return self._count_named_in_play(me, "clefairy") >= 2

    def _want_three_one_mega_wall(self, me: Player, foe: Player | None = None) -> bool:
        """Going second 3 Clefairy + 1 Mewtwo + Mega + Clefable ex + Belt.

        T2 Party +3, T3 one empty Clefairy chump, T4 Party +2 and Mega (320 soaks
        T5 and T7). T8: evolve Lunar Zone and switch onto the ex. T10 Photon.
        """
        if not self._went_second(me) or not self._facing_demolish(me):
            return False
        if self._want_four_one_line(me, foe):
            return False
        if len(self._mewtwo_mons(me)) != 1:
            return False
        if not self._two_one_mega_pieces_ready(me):
            return False
        if self._mega_mon(me) is not None:
            return True
        if self._mewtwo_copy_in_hand(me):
            return False
        n_play = self._count_named_in_play(me, "clefairy")
        n_disc = self._clefairy_discarded(me)
        # A fourth Clefairy still to play is going-second 4+1, not this line.
        if self._clefairy_still_to_play(me):
            return False
        return n_play >= 3 or (n_play >= 2 and n_disc >= 1)

    def _want_empty_clefairy_chump(self, me: Player, foe: Player) -> bool:
        if not me.active:
            return False
        if not self._is_clefairy(me.card(me.active.card_i)):
            return False
        if self._four_one_keep_partying(me, foe):
            return True
        return self._want_three_one_mega_wall(me, foe) and self._clefairy_discarded(me) < 1

    def _is_fodder_mon(self, me: Player, mon: Pokemon) -> bool:
        if self._is_clefable(me.card(mon.card_i)):
            return True
        if not self._is_clefable_ex(me.card(mon.card_i)):
            return False
        return sum(1 for m in me.in_play() if self._is_clefable_ex(me.card(m.card_i))) >= 2

    def _best_fodder_idx(self, me: Player) -> int | None:
        scored: list[tuple[int, int, int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_fodder_mon(me, mon):
                continue
            is_clefable = 1 if self._is_clefable(me.card(mon.card_i)) else 0
            scored.append((is_clefable, len(mon.energy), self._max_hp(me, mon), idx))
        if not scored:
            return None
        scored.sort(reverse=True)
        return scored[0][3]

    def _main_mewtwo(self, me: Player) -> Pokemon | None:
        mons = self._mewtwo_mons(me)
        if not mons:
            return None
        return max(
            mons,
            key=lambda m: (
                1 if self._belt_on(me, m) else 0,
                len(m.energy),
                0 if m is me.active else 1,
            ),
        )

    def _support_mewtwo(self, me: Player) -> Pokemon | None:
        main = self._main_mewtwo(me)
        for mon in self._mewtwo_mons(me):
            if mon is not main:
                return mon
        return None

    def _transfer_attack(self, card):
        return next((a for a in card.attacks if "transfer charge" in (a.name or "").lower()), None)

    def _can_pay_transfer(self, me: Player, mon: Pokemon) -> bool:
        atk = self._transfer_attack(me.card(mon.card_i))
        return bool(atk) and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _need_zone_for_harvest(self, me: Player, foe: Player) -> bool:
        """Going-first 2+2: evolve Lunar Zone only when the closer is ready to swing."""
        if self._has_lunar_zone(me):
            return False
        if not me.active or not self._is_mewtwo(me.card(me.active.card_i)):
            return False
        main = self._main_mewtwo(me)
        if main is None or main is me.active:
            return False
        return bool(self._photon_ko(me, foe, main))

    def _support_transfer_turn(self, me: Player, foe: Player) -> bool:
        if not self._facing_demolish(me) or not me.active:
            return False
        if self._photon_ko(me, foe):
            return False
        if not self._is_mewtwo(me.card(me.active.card_i)):
            return False
        main = self._main_mewtwo(me)
        # Once the Belted closer can harvest, stop Transfer and free-retreat onto it.
        if main is not None and main is not me.active and self._photon_ko(me, foe, main):
            return False
        if not any(self._is_psychic_energy_card(me.card(i)) for i in me.discard):
            return False
        return True

    def _psychic_on(self, me: Player, mon: Pokemon) -> int:
        return sum(1 for i in mon.energy if self._is_psychic_energy_card(me.card(i)))

    def _is_wall_mon(self, me: Player, mon: Pokemon) -> bool:
        name = me.card(mon.card_i).name.lower()
        return "mega clefable" in name or name == "clefable ex"

    def _survives_demolish(self, me: Player, mon: Pokemon) -> bool:
        return self._max_hp(me, mon) - mon.damage > 140

    def _is_tank_mon(self, me: Player, mon: Pokemon) -> bool:
        name = me.card(mon.card_i).name.lower()
        return "mega clefable" in name or name == "clefable ex" or self._is_mewtwo(me.card(mon.card_i))

    def _tank_role(self, me: Player, mon: Pokemon) -> int:
        """Higher soaks more Demolishes. Mewtwo soaks one then must leave (Retreat 2)."""
        name = me.card(mon.card_i).name.lower()
        if "mega clefable" in name:
            return 3
        if name == "clefable ex":
            return 2
        if self._is_mewtwo(me.card(mon.card_i)):
            return 1
        return 0

    def _retreat_keeps_photon(self, me: Player, mon: Pokemon) -> bool:
        if not self._is_mewtwo(me.card(mon.card_i)):
            return True
        cost = self._retreat_cost(me, mon)
        return len(mon.energy) - cost >= 2

    def _best_tank_idx(self, me: Player, require_survive: bool = False) -> int | None:
        """Bench index of the next Demolish sponge.

        Prefer a body that survives 140. Mewtwo is last among sponges — Photon is the
        closer. We can rotate Mega / Clefable ex; Charm Ogerpon wants to stay Active.
        """
        scored: list[tuple[int, int, int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_tank_mon(me, mon):
                continue
            survives = 1 if self._survives_demolish(me, mon) else 0
            if require_survive and not survives:
                continue
            role = self._tank_role(me, mon)
            hp = self._max_hp(me, mon) - mon.damage
            scored.append((survives, role, hp, idx))
        if not scored:
            return None
        scored.sort(reverse=True)
        return scored[0][3]

    def _end_on_tank(self, me: Player, foe: Player, who: str) -> bool:
        """Hide from Demolish. 死保 Mewtwo: never let it eat a KO 140 if anything else can.

        Order: Photon this turn → caller brings the loaded copy. Else a body that
        survives 140 (Mega, then Clefable ex, then a full Mewtwo — including the
        other copy). Mewtwo at 90 leaves even if Retreat 2 dumps extra energy.
        """
        if not me.active or not me.bench:
            return False
        if self._photon_ko(me, foe):
            return False
        if self._want_empty_clefairy_chump(me, foe):
            return True
        if self._want_three_two_combo(me, foe):
            return False
        if (
            self._want_two_one_mega_wall(me, foe) or self._want_three_one_mega_wall(me, foe)
        ) and me.active and self._is_clefairy(me.card(me.active.card_i)):
            return True
        if not self._ogerpon_threat(foe):
            return False
        live = self._best_tank_idx(me, require_survive=True)
        if live is not None:
            dest = me.bench[live]
            if self._is_tank_mon(me, me.active) and self._survives_demolish(me, me.active):
                if self._tank_role(me, dest) <= self._tank_role(me, me.active):
                    return True
                # Don't strip Photon [P][P] just to put Mega up while Mewtwo still soaks this 140.
                if self._is_mewtwo(me.card(me.active.card_i)) and not self._retreat_keeps_photon(me, me.active):
                    return True
            return self._swap_to_bench(me, who, live, allow_paid=True)
        idx = self._best_tank_idx(me)
        if idx is None:
            return False
        return self._swap_to_bench(me, who, idx, allow_paid=True)

    def _discard_psychic_count(self, me: Player) -> int:
        return sum(1 for i in me.discard if self._is_psychic_energy_card(me.card(i)))

    def _hand_has_psychic_attach(self, me: Player, who: str) -> bool:
        strat = self.strats[who]
        for i in me.hand:
            card = me.card(i)
            if not self._is_psychic_energy_card(card):
                continue
            if card.is_pokemon and self._is_protected_from_energy(me, card, strat):
                continue
            return True
        return False

    def _clefairy_play_cap(self, me: Player) -> int:
        """How many Clefairies to put in play for Party.

        Vs Lightning (shock): 0 — Thunder Shock para-locks Wonder Storm into deck-out.
        Vs Dondozo (thrifty): at most 1 — Hydro Splash still prizes 60 HP bodies; one engine
        is enough while Mewtwo Photons. Vs Floragato (slash): 3 on the bench for Party,
        but never leave a 60 HP Active into Slashing Claw. Vs Dragapult (phantom): 3 for
        T1 Party +1+1; leftover unevolved Clefairy still dies to 60 spread. Vs Ogerpon:
        up to 4 for the empty-chump T3 line, or 3 once both Mewtwo are down for the Charge combo.
        """
        who = "a" if me.name == "A" else "b"
        foe_who = "b" if who == "a" else "a"
        foe_strat = self.strats[foe_who].name
        if foe_strat in {"shock", "nuzzle"}:
            return 0
        if foe_strat == "thrifty":
            return 1
        if foe_strat == "demolish":
            # 3+2 keeps three Party engines; otherwise assemble four for 4+1.
            # 2+2 / 2+1 are fallbacks on already-assembled boards — do not cap
            # Clefairy at 2 while extra engines can still come down.
            if len(self._mewtwo_mons(me)) >= 2:
                return 3
            return 4
        return 3

    def _invitation_attack(self, card) -> Attack | None:
        for atk in card.attacks:
            for effect in atk.effects:
                if effect.get("kind") == "call_family" and (effect.get("name") or "").lower() == "clefairy":
                    return atk
        return None

    def _invitation_dump_available(self, me: Player, who: str, fam: dict[str, Any] | None = None) -> int:
        slots = self._bench_limit(me) - len(me.bench)
        in_deck = sum(1 for i in me.deck if self._is_clefairy(me.card(i)))
        cap_left = max(0, self._clefairy_play_cap(me) - self._count_named_in_play(me, "Clefairy"))
        count = int((fam or {}).get("count") or 3)
        return min(count, slots, in_deck, cap_left)

    def _invitation_mon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if self._invitation_attack(me.card(mon.card_i)):
                return mon
        return None

    def _unpaid_invitation_mon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            atk = self._invitation_attack(me.card(mon.card_i))
            if atk is None:
                continue
            if not can_pay_energy(self._energy_pool(me, mon), atk.cost):
                return mon
        return None

    def _want_invitation_line(self, me: Player, foe: Player, who: str) -> bool:
        """Spend the attack on 151 Invitation to bench Party engines when Switch is gone.

        This ends the turn on 60 HP. Vs Ogerpon that is often a prize next turn; the
        dump still has to beat 4× Party with no rotation.
        """
        if self.strats[who].name != "party":
            return False
        if self._photon_ko(me, foe):
            return False
        inv = self._invitation_mon(me)
        if inv is None:
            return False
        atk = self._invitation_attack(me.card(inv.card_i))
        if atk is None:
            return False
        dump = self._invitation_dump_available(me, who, {"count": 3})
        if dump < 1:
            return False
        can_pay = can_pay_energy(self._energy_pool(me, inv), atk.cost)
        if not can_pay and not self._hand_has_psychic_attach(me, who):
            return False
        if dump >= 2:
            return True
        return self._count_named_in_play(me, "Clefairy") <= 1

    def _invitation_held_for_dump(self, me: Player, who: str) -> bool:
        if self._clefairy_play_cap(me) <= 1:
            return False
        if any(self._invitation_attack(me.card(m.card_i)) for m in me.in_play()):
            return True
        return any(self._invitation_attack(me.card(i)) for i in me.hand)

    def _vs_lightning_glass(self, who: str) -> bool:
        """Matchups where Mewtwo should open and Clefairy stays mostly as energy."""
        foe_who = "b" if who == "a" else "a"
        return self.strats[foe_who].name in {"shock", "nuzzle", "thrifty"}

    def _mega_mon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if "mega clefable" in me.card(mon.card_i).name.lower():
                return mon
        return None

    def _g_mega_evolve_target(self, me: Player) -> Pokemon | None:
        cands = [m for m in me.in_play() if self._is_clefairy(me.card(m.card_i))]
        if not cands:
            return None
        bench = [m for m in cands if m is not me.active]
        pool = bench or cands
        return max(pool, key=lambda m: (1 if m.ability_used else 0, len(m.energy)))

    def _g_moons_would_ko(self, me: Player, foe: Player, mon: Pokemon, extra_energy: int = 0) -> bool:
        if not foe.active:
            return False
        mega_i = next((i for i, card in enumerate(me.cards) if "mega clefable" in card.name.lower()), None)
        if mega_i is None:
            return False
        atk = self._shooting_moons_attack(me.card(mega_i))
        if atk is None:
            return False
        pool = self._energy_pool(me, mon) + (["Psychic"] * max(0, extra_energy))
        if not can_pay_energy(pool, atk.cost):
            return False
        probe = Pokemon(card_i=mega_i, energy=list(mon.energy), tool=mon.tool, damage=mon.damage)
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, probe, atk) >= hp > 0

    def _g_mega_evolve_ok(self, me: Player, foe: Player, who: str) -> bool:
        if not foe.active or self._mega_mon(me) is not None:
            return False
        if self._facing_phantom(me):
            return False
        target = self._g_mega_evolve_target(me)
        mega = next((me.card(i) for i in me.hand if "mega clefable" in me.card(i).name.lower()), None)
        if target is None or mega is None or not self._can_evolve_now(me, who, target, mega):
            return False
        if self._g_moons_would_ko(me, foe, target):
            return True
        extras = sum(1 for m in me.in_play() if self._is_clefairy(me.card(m.card_i))) >= 2
        return extras and (self._facing_demolish(me) or self._facing_slash(me))

    def _shooting_moons_attack(self, card: Card):
        return next((a for a in card.attacks if "shooting moons" in a.name.lower()), None)

    def _can_pay_shooting_moons(self, me: Player, mon: Pokemon) -> bool:
        atk = self._shooting_moons_attack(me.card(mon.card_i))
        return bool(atk) and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _hand_energy_discard_candidates(self, me: Player, _who: str) -> list[int]:
        scored: list[tuple[int, int]] = []
        for i in me.hand:
            card = me.card(i)
            if not is_basic_energy(card, pokemon_as_energy=self.rules.pokemon_as_energy):
                continue
            if self._is_mewtwo(card):
                continue
            name = card.name.lower()
            if "mega clefable" in name and self._mega_mon(me) is None:
                continue
            if self._is_clefairy(card) and self._count_named_in_play(me, "Clefairy") < self._clefairy_play_cap(me):
                continue
            rank = 0
            if name == "clefable":
                rank = 3
            elif name == "clefable ex":
                rank = 2
            elif "mega clefable" in name:
                rank = 1
            scored.append((rank, i))
        scored.sort(reverse=True)
        return [i for _, i in scored]

    def _plan_hand_energy_discards(self, me: Player, foe: Player, mon: Pokemon, atk) -> list[int]:
        eff = next((e for e in atk.effects if e.get("kind") == "discard_hand_energy_bonus"), None)
        if eff is None or not foe.active:
            return []
        who = "a" if me.name == "A" else "b"
        fuels = self._hand_energy_discard_candidates(me, who)
        max_n = min(int(eff.get("max") or 4), len(fuels))
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        if hp <= 0:
            return []
        for n in range(0, max_n + 1):
            if self._raw_attack_damage(me, foe, mon, atk, extra_discard_n=n) >= hp:
                return fuels[:n]
        if self._raw_attack_damage(me, foe, mon, atk, extra_discard_n=max_n) <= 0:
            return []
        return fuels[:max_n]

    def _shooting_moons_ko(self, me: Player, foe: Player, mon: Pokemon) -> bool:
        if not foe.active:
            return False
        atk = self._shooting_moons_attack(me.card(mon.card_i))
        if atk is None or not can_pay_energy(self._energy_pool(me, mon), atk.cost):
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, mon, atk) >= hp > 0

    def _best_mega_evolve_target(self, me: Player) -> Pokemon | None:
        clefs = [m for m in me.in_play() if self._is_clefairy(me.card(m.card_i))]
        if not clefs:
            return None
        return max(clefs, key=lambda m: (len(m.energy), 1 if m is me.active else 0))

    def _want_mega_rush(self, me: Player, foe: Player, who: str) -> bool:
        """Shooting Moons aggro: Hop-stocked hand discards for a two-KO prize race.

        Skip vs Cornerstone Stance — Mega has an Ability, so the attack deals 0.
        Photon still wins if it already KOs this turn.
        """
        if self.strats[who].name != "party" or not foe.active:
            return False
        if self._photon_ko(me, foe):
            return False
        if self._facing_phantom(me):
            # Wondrous Moon is the 2-prize dragon trade. Shooting Moons from Mega is a
            # 3-prize gift if Phantom Dive replies.
            return False
        mega_card = next((c for c in me.cards if "mega clefable" in c.name.lower()), None)
        if mega_card is None:
            return False
        if self._stance_prevents(mega_card, foe.card(foe.active.card_i), foe, foe.active):
            return False
        mega = self._mega_mon(me)
        in_hand = any("mega clefable" in me.card(i).name.lower() for i in me.hand)
        if mega is None and not in_hand:
            return False
        if mega is None and self._best_mega_evolve_target(me) is None:
            return False
        if self.rules.first_turn_no_evolve and self._is_players_first_turn(who) and mega is None:
            return False
        mon = mega or self._best_mega_evolve_target(me)
        if mon is None:
            return False
        atk = self._shooting_moons_attack(mega_card)
        if atk is None:
            return False
        if not can_pay_energy(self._energy_pool(me, mon), atk.cost):
            probe_pool = list(self._energy_pool(me, mon))
            if not me.energy_attached:
                probe_pool.append("Psychic")
            if not can_pay_energy(probe_pool, atk.cost):
                return False
        mega_i = next(i for i, card in enumerate(me.cards) if "mega clefable" in card.name.lower())
        probe = (
            mega
            if mega is not None
            else Pokemon(card_i=mega_i, energy=list(mon.energy), tool=mon.tool, damage=mon.damage)
        )
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, probe, atk) >= hp > 0

    def _belt_on(self, me: Player, mon: Pokemon) -> bool:
        return mon.tool is not None and "maximum belt" in me.card(mon.tool).name.lower()

    def _belt_available(self, me: Player, who: str, mewtwo: Pokemon | None = None) -> bool:
        if any(self._belt_on(me, m) for m in self._mewtwo_mons(me)):
            return True
        if any("maximum belt" in me.card(i).name.lower() for i in me.hand):
            return True
        if (
            any("maximum belt" in me.card(i).name.lower() for i in me.deck)
            and self._can_play_supporter(who)
            and not me.supporter_used
            and self._has_named(me, "Arven")
        ):
            return True
        return False

    def _mewtwo_can_pay_photon(self, me: Player, mon: Pokemon | None = None) -> bool:
        mon = mon or self._mewtwo_mon(me)
        if mon is None:
            return False
        atk = next((a for a in me.card(mon.card_i).attacks if "kinesis" in a.name.lower()), None)
        return bool(atk) and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _photon_damage_for(self, me: Player, foe: Player, psychic: int, belt: bool) -> int:
        dmg = 10 + 30 * psychic
        if belt and foe.active and self._is_ex(foe.card(foe.active.card_i)):
            dmg += 50
        return dmg

    def _photon_ko_with(self, me: Player, foe: Player, psychic: int, belt: bool) -> bool:
        if not foe.active:
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._photon_damage_for(me, foe, psychic, belt) >= hp > 0

    def _simulate_fast_line(self, me: Player, foe: Player, who: str) -> dict[str, int | bool] | None:
        """Net Psychic / Mewtwo PP after one exact-cost retreat + optional hand attach + Transfer Charge."""
        mewtwo = self._mewtwo_mon(me)
        if mewtwo is None or not me.active:
            return None
        psychic = self._count_psychic_energy_in_play(me)
        on_mewtwo = self._psychic_on(me, mewtwo)
        discard = self._discard_psychic_count(me)
        hand = 1 if (not me.energy_attached and self._hand_has_psychic_attach(me, who)) else 0
        if self._is_mewtwo(me.card(me.active.card_i)):
            cost = 0
            discarded = 0
        else:
            if self.rules.one_retreat_per_turn and me.retreated:
                return None
            cost = self._retreat_cost(me, me.active)
            if len(me.active.energy) < cost:
                return None
            discarded = cost
        psychic = psychic - discarded + hand
        discard = discard + discarded
        retrieved = min(2, discard)
        psychic += retrieved
        on_mewtwo = on_mewtwo + hand + retrieved
        belt = self._belt_available(me, who, mewtwo)
        next_psychic = psychic + 1
        return {
            "psychic": psychic,
            "on_mewtwo": on_mewtwo,
            "retrieved": retrieved,
            "discarded": discarded,
            "pp": on_mewtwo >= 2,
            "belt": belt,
            "ko_next": self._photon_ko_with(me, foe, next_psychic, belt),
            "ko_next_no_attach": self._photon_ko_with(me, foe, psychic, belt),
        }

    def _want_fast_line(self, me: Player, foe: Player, who: str) -> bool:
        if self._photon_ko(me, foe):
            return False
        sim = self._simulate_fast_line(me, foe, who)
        if sim is None or not sim["pp"]:
            return False
        if sim["ko_next"] or sim["ko_next_no_attach"]:
            # Photon finish is fine even in a Storm matchup (Mewtwo tank swinging).
            return True
        if self._want_storm_line(me, foe, who):
            return False
        # Vs D Clefairy-battery line: do not Transfer onto a Mewtwo that still has
        # to soak Demolish — the support copy Transfers after the 1-prize KO.
        if (
            self._want_empty_clefairy_chump(me, foe)
            or self._want_three_two_combo(me, foe)
            or self._support_transfer_turn(me, foe)
        ):
            return False
        return bool(
            self._ogerpon_threat(foe)
            and any(self._survives_demolish(me, m) for m in self._mewtwo_mons(me))
        )

    def _photon_finish(self, me: Player, foe: Player, who: str) -> bool:
        """True when Mewtwo should come Active for the last hit."""
        if self._photon_ko(me, foe):
            return True
        sim = self._simulate_fast_line(me, foe, who)
        return bool(sim and (sim["ko_next"] or sim["ko_next_no_attach"]))

    def _is_basic_psychic_energy_card(self, card: Card) -> bool:
        """Wondrous Patch fuel is a Basic Psychic Energy card, not a Pokémon or Special Energy."""
        return bool(
            card.is_energy
            and not is_special_energy(card)
            and not card.is_pokemon
            and (card.energy_type or "") == "Psychic"
        )

    def _basic_psychic_discard_idxs(self, me: Player) -> list[int]:
        return [i for i in me.discard if self._is_basic_psychic_energy_card(me.card(i))]

    def _wonder_storm_counts(self, me: Player, card_i: int) -> bool:
        card = me.card(card_i)
        if card.is_energy and (card.energy_type or (card.types[0] if card.types else "")) == "Psychic":
            return True
        return bool(card.is_pokemon and card.types and card.types[0] == "Psychic")

    def _hand_energy_for_retreat(self, me: Player) -> int | None:
        basic = [i for i in me.hand if self._is_basic_psychic_energy_card(me.card(i))]
        if basic:
            return basic[0]
        for i in me.hand:
            if me.card(i).is_energy:
                return i
        return None

    def _wondrous_patch_rank(self, me: Player, mon: Pokemon) -> tuple[int, int] | None:
        card = me.card(mon.card_i)
        if "Psychic" not in (card.types or []):
            return None
        psychic = self._psychic_on(me, mon)
        name = card.name.lower()
        if self._is_clefable_ex(card):
            return (0 if not self._can_pay_wondrous_moon(me, mon) else 3, psychic)
        if "mega clefable" in name:
            return (1 if not self._can_pay_shooting_moons(me, mon) else 3, psychic)
        if self._is_clefairy(card):
            return (2 if psychic < 3 else 5, -psychic)
        if name == "latias ex":
            return (6, psychic)
        return (4, psychic)

    def _wondrous_patch_target(self, me: Player, who: str) -> Pokemon | None:
        if not self._basic_psychic_discard_idxs(me):
            return None
        ranked: list[tuple[tuple[int, int], Pokemon]] = []
        for mon in me.bench:
            rank = self._wondrous_patch_rank(me, mon)
            if rank is None:
                continue
            ranked.append((rank, mon))
        if not ranked:
            return None
        ranked.sort(key=lambda row: row[0])
        return ranked[0][1]

    def _attach_wondrous_patch_energy(self, me: Player, target: Pokemon, count: int) -> int:
        """Printed: attach that many Basic Psychic Energy from discard to one Benched Psychic."""
        if target is me.active or target not in me.bench:
            return 0
        if "Psychic" not in (me.card(target.card_i).types or []):
            return 0
        moved = 0
        for _ in range(max(0, count)):
            fuels = self._basic_psychic_discard_idxs(me)
            if not fuels:
                break
            energy_i = fuels[0]
            me.discard.remove(energy_i)
            target.energy.append(energy_i)
            moved += 1
        if moved:
            self._bump("wondrous_patch", moved)
            self._log(
                f"{me.name} Wondrous Patch attaches {moved} Basic Psychic Energy "
                f"to {me.card(target.card_i).name}"
            )
        return moved

    def _spend_wondrous_patch(self, me: Player, target: Pokemon) -> bool:
        card_i = self._first_named(me, "Wondrous Patch")
        if card_i is None or not self._basic_psychic_discard_idxs(me):
            return False
        eff = next(
            (e for e in parse_trainer_effects(me.card(card_i).text or "") if e.get("kind") == "wondrous_patch"),
            None,
        )
        if eff is None:
            return False
        me.hand.remove(card_i)
        me.discard.append(card_i)
        return self._attach_wondrous_patch_energy(me, target, int(eff.get("count") or 1)) > 0

    def _play_held_wondrous_patches(self, me: Player, who: str) -> None:
        for _ in range(4):
            if self._first_named(me, "Wondrous Patch") is None:
                return
            target = self._wondrous_patch_target(me, who)
            if target is None or not self._spend_wondrous_patch(me, target):
                return

    def _patch_storm_plan(self, me: Player, foe: Player, who: str) -> dict[str, Any] | None:
        """Turn-2 Wonder Storm: retreat a 1-Energy Clefairy onto a fueled bench copy.

        Printed Patch only hits a Benched Psychic Pokémon. When the attacker has
        two Psychic Energy, the Patch lands before the retreat so Wonder Storm's
        three-Energy cost is paid. When Party already paid that cost, the Patch
        lands after the retreat, on whatever Psychic is still Benched.
        """
        if self.strats[who].name != "party" or not me.active or not me.bench or me.item_lock:
            return None
        if not self._has_named(me, "Wondrous Patch"):
            return None
        if self.turn == 1 and who == self.first and self.rules.first_player_no_attack:
            return None
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return None
        if self.rules.one_retreat_per_turn and me.retreated:
            return None
        if not self._is_clefairy(me.card(me.active.card_i)):
            return None
        if self._photon_ko(me, foe):
            return None
        storm_atk = self._wonder_storm_attack(me, me.active)
        if storm_atk is None:
            return None

        party_first = (
            not me.active.ability_used
            and not self._abilities_suppressed(me, me.active)
            and any(self._is_clefairy(me.card(m.card_i)) for m in me.bench)
        )
        fuels = [i for i in me.deck if self._party_fuel_ok(me, i, "Psychic")]
        fuel_n = len(fuels)
        projected: dict[int, int] = {}
        storm: Pokemon | None = None
        best_n = -1
        for mon in me.bench:
            n = self._psychic_on(me, mon)
            if party_first and self._is_clefairy(me.card(mon.card_i)) and fuel_n > 0:
                n += 1
                fuel_n -= 1
            projected[id(mon)] = n
            if self._is_clefairy(me.card(mon.card_i)) and n > best_n:
                best_n = n
                storm = mon
        if storm is None or best_n < 0:
            return None

        cost = self._retreat_cost(me, me.active)
        attach_i: int | None = None
        if len(me.active.energy) < cost:
            if me.energy_attached:
                return None
            attach_i = self._hand_energy_for_retreat(me)
            if attach_i is None or len(me.active.energy) + 1 < cost:
                return None
        paid = list(me.active.energy)
        if attach_i is not None:
            paid.append(attach_i)
        if cost > len(paid):
            return None
        kept, discarded = (paid[:-cost], paid[-cost:]) if cost else (paid, [])
        discard_now = len(self._basic_psychic_discard_idxs(me))
        retreat_fuel = sum(1 for i in discarded if self._is_basic_psychic_energy_card(me.card(i)))
        patch_before = False
        patch_after = False
        switch_pivot: Pokemon | None = None
        storm_n = best_n
        if storm_n >= 3 and discard_now + retreat_fuel >= 1:
            patch_after = True
        elif storm_n == 2 and discard_now >= 1:
            # Discard already holds the Patch fuel, so it lands before the retreat.
            patch_before = True
            storm_n += 1
        elif (
            storm_n == 2
            and retreat_fuel >= 1
            and self._has_named(me, "Switch")
            and any(m is not storm for m in me.bench)
        ):
            # Retreat discards the two Energy. Patch can only hit a Benched
            # Pokémon, so retreat into someone else, Patch, then Switch.
            others = [m for m in me.bench if m is not storm]
            switch_pivot = min(
                others,
                key=lambda m: (
                    0 if not self._is_clefairy(me.card(m.card_i)) else 1,
                    self._psychic_on(me, m),
                ),
            )
            storm_n += 1
        else:
            return None
        if not can_pay_energy(["Psychic"] * storm_n, storm_atk.cost):
            return None

        total = storm_n + sum(n for mon, n in ((m, projected[id(m)]) for m in me.bench) if mon is not storm)
        total += sum(1 for i in kept if self._wonder_storm_counts(me, i))
        party_after = not storm.ability_used
        if party_after:
            post_bench = [m for m in me.bench if m is not storm]
            if self._is_clefairy(me.card(me.active.card_i)):
                post_bench.append(me.active)
            for mon in post_bench:
                if fuel_n <= 0:
                    break
                if self._is_clefairy(me.card(mon.card_i)):
                    fuel_n -= 1
                    total += 1
        if patch_after:
            total += 1
        per = 20
        for effect in storm_atk.effects:
            if effect.get("kind") == "psychic_energy_times":
                per = int(effect.get("per") or storm_atk.damage or 20)
        # Four Psychic Energy is the turn-2 floor: printed 20 damage each is 80.
        if total * per < 4 * per:
            return None
        return {
            "storm": storm,
            "party_first": party_first,
            "patch_before": patch_before,
            "patch_after": patch_after,
            "attach_i": attach_i,
            "party_after": party_after,
            "switch_pivot": switch_pivot,
        }

    def _try_patch_storm(self, me: Player, foe: Player, who: str) -> bool:
        plan = self._patch_storm_plan(me, foe, who)
        if plan is None:
            return False
        storm: Pokemon = plan["storm"]
        if plan["party_first"] and me.active is not None:
            self._moon_watching_party(me, me.active)
        if plan["patch_before"] and not self._spend_wondrous_patch(me, storm):
            return False
        attach_i = plan["attach_i"]
        if attach_i is not None:
            if me.active is None or attach_i not in me.hand:
                return False
            me.hand.remove(attach_i)
            me.active.energy.append(attach_i)
            me.energy_attached = True
            src = me.card(attach_i)
            self._log(f"{me.name} attaches {src.name} as {src.as_energy_type} energy to {me.card(me.active.card_i).name}")
            self._resolve_energy_attach_from_hand(me, who, me.active, attach_i)
        pivot: Pokemon | None = plan["switch_pivot"]
        if pivot is not None:
            if pivot not in me.bench or not self._do_retreat_into(me, me.bench.index(pivot)):
                return False
            # Patch and Switch are what make this retreat a Wonder Storm. A failed
            # Patch leaves the pivot Active; do not record the line as played.
            if storm not in me.bench or not self._spend_wondrous_patch(me, storm):
                return False
            switch_i = self._first_named(me, "Switch")
            if switch_i is None or storm not in me.bench:
                return False
            me.hand.remove(switch_i)
            me.discard.append(switch_i)
            if not self._play_switch(me, who, me.bench.index(storm)):
                me.discard.remove(switch_i)
                me.hand.append(switch_i)
                return False
        else:
            if storm not in me.bench or not self._do_retreat_into(me, me.bench.index(storm)):
                return False
            if plan["patch_after"]:
                target = self._wondrous_patch_target(me, who)
                if target is not None:
                    self._spend_wondrous_patch(me, target)
        if plan["party_after"] and me.active is not None and not me.active.ability_used:
            self._moon_watching_party(me, me.active)
        self._patch_storm_lock = who
        self._bump("patch_storm")
        self._play_held_wondrous_patches(me, who)
        return True

    def _want_storm_line(self, me: Player, foe: Player, who: str) -> bool:
        """Wonder Storm vs Lightning looks free, but Thunder Shock para-locks 60 HP Clefairy.

        Empirically that line decks out (~40% B wins). Keep Mewtwo Active, burn Clefairy as
        Psychic Energy, and Photon — same plan as vs Dondozo, faster into glass HP.
        """
        return False

    def _wonder_storm_attack(self, me: Player, mon: Pokemon):
        card = me.card(mon.card_i)
        return next((a for a in card.attacks if "wonder storm" in a.name.lower()), None)

    def _can_pay_wonder_storm(self, me: Player, mon: Pokemon) -> bool:
        atk = self._wonder_storm_attack(me, mon)
        return bool(atk) and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _storm_energy_target(self, me: Player) -> Pokemon:
        """Fuel Active Clefairy for Wonder Storm; keep 1 Psychic on Mewtwo for free retreat."""
        assert me.active
        if self._is_clefairy(me.card(me.active.card_i)) and not self._can_pay_wonder_storm(me, me.active):
            return me.active
        for mon in me.in_play():
            if self._is_clefairy(me.card(mon.card_i)) and not self._can_pay_wonder_storm(me, mon):
                if len(mon.energy) >= 2:
                    return mon
        mewtwo = self._mewtwo_mon(me)
        if mewtwo is not None and self._psychic_on(me, mewtwo) < 1:
            return mewtwo
        if mewtwo is not None and not self._mewtwo_can_pay_photon(me, mewtwo):
            if not any(self._can_pay_wonder_storm(me, m) for m in me.in_play() if self._is_clefairy(me.card(m.card_i))):
                return mewtwo
        if self._is_clefairy(me.card(me.active.card_i)):
            return me.active
        for mon in me.in_play():
            if self._is_clefairy(me.card(mon.card_i)):
                return mon
        return me.active

    def _retreat_party_storm(self, me: Player, foe: Player, who: str, phase: str = "finish") -> None:
        """Setup on a Clefairy; finish on Wonder Storm or hide behind Mewtwo."""
        if not me.active or not me.bench:
            return
        if self._can_pay_wonder_storm(me, me.active):
            return
        for idx, mon in enumerate(me.bench):
            if self._can_pay_wonder_storm(me, mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return
        if phase == "setup":
            if not self._is_clefairy(me.card(me.active.card_i)):
                scored: list[tuple[int, int, int]] = []
                for idx, mon in enumerate(me.bench):
                    if not self._is_clefairy(me.card(mon.card_i)):
                        continue
                    unused = 0 if mon.ability_used else 1
                    scored.append((unused, len(mon.energy), idx))
                if scored:
                    scored.sort(reverse=True)
                    self._swap_to_bench(me, who, scored[0][2], allow_paid=True)
            return
        # finish: cannot Wonder Storm this turn — tank on Mewtwo vs Lightning chip/para.
        mewtwo_idx = next(
            (idx for idx, mon in enumerate(me.bench) if self._is_mewtwo(me.card(mon.card_i))),
            None,
        )
        if mewtwo_idx is not None and not self._is_mewtwo(me.card(me.active.card_i)):
            self._swap_to_bench(me, who, mewtwo_idx, allow_paid=True)
            self._bump("storm_tank_mewtwo")
            return
        # No Mewtwo yet — keep loading the heaviest Clefairy.
        if not self._is_clefairy(me.card(me.active.card_i)):
            scored = []
            for idx, mon in enumerate(me.bench):
                if self._is_clefairy(me.card(mon.card_i)):
                    scored.append((len(mon.energy), idx))
            if scored:
                scored.sort(reverse=True)
                self._swap_to_bench(me, who, scored[0][1], allow_paid=True)

    def _mega_dies_to_next_demolish(self, me: Player) -> bool:
        mega = self._mega_mon(me)
        if mega is None:
            return False
        return self._max_hp(me, mega) - mega.damage <= 140

    def _note_party_progress(self, me: Player, who: str) -> None:
        engines = self._party_engines(me)
        if len(engines) >= 4:
            self._bump("board_4_clefairy")
        if self._mega_mon(me) is not None and self._has_lunar_zone(me) and len(engines) >= 2:
            self._bump("wall_4_clefairy")
        psychic = self._count_psychic_energy_in_play(me)
        if psychic >= 7:
            self._bump("had_7p")
        if psychic >= 9:
            self._bump("had_9p")
        mewtwo = self._mewtwo_mon(me)
        if mewtwo is not None:
            self._bump("mewtwo_in_play")
            if self._mewtwo_can_pay_photon(me, mewtwo):
                self._bump("mewtwo_pp")
            if self._belt_on(me, mewtwo):
                self._bump("belt_on_mewtwo")
        unused = [m for m in self._party_engines(me) if not m.ability_used]
        if unused and self._switch_count(me) == 0 and me.retreated:
            self._bump("stranded_party")

    def _pick_party_fuel_from_deck(self, me: Player, energy_type: str = "Psychic") -> int | None:
        """Search the whole deck for one energy of the printed type. Prefer leftover Clefable-line copies."""
        fuels = [i for i in me.deck if self._party_fuel_ok(me, i, energy_type)]
        if not fuels:
            return None
        if self._count_named_in_play(me, "Clefairy") < self._clefairy_play_cap(me):
            others = [i for i in fuels if not self._is_clefairy(me.card(i))]
            if others:
                fuels = others

        def score(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            if name == "clefable":
                return 0
            if name == "clefable ex":
                return 1
            if "mega clefable" in name:
                return 2
            if self._is_clefairy(me.card(card_i)):
                return 3
            return 4

        return min(fuels, key=score)

    def _ability_effects(self, abi) -> list[dict[str, Any]]:
        """Always parse the printed ability text. Stored effect lists can be stale."""
        return parse_ability_effects(abi.text)

    def _move_damage_counters(self, me: Player, foe: Player, src_mon: Pokemon, eff: dict[str, Any]) -> bool:
        """Printed Adrena-Brain: move up to N counters from one of yours to one of theirs."""
        need = eff.get("require_energy")
        if need and str(need) not in self._energy_pool(me, src_mon):
            return False
        max_counters = int(eff.get("counters") or 0)
        if max_counters <= 0:
            return False
        donors = [m for m in me.in_play() if m.damage >= 10]
        if not donors or not foe.in_play():
            return False
        donor = max(donors, key=lambda m: m.damage)
        moved = min(max_counters * 10, donor.damage)

        def prize_if_ko(mon: Pokemon) -> int:
            leftover = self._max_hp(foe, mon) - mon.damage
            if leftover <= moved:
                return self._prizes_for_ko(foe.card(mon.card_i))
            return 0

        targets = list(foe.in_play())
        if self._stadium_blocks_bench_counters():
            # Battle Cage: bench placement vanishes, so a smart Munkidori aims Active.
            # Rabsca does not block Abilities, so only the stadium filters here.
            active_only = [m for m in targets if m is foe.active]
            if active_only:
                targets = active_only
            elif donor.damage < 30:
                return False
        targets.sort(key=lambda m: (prize_if_ko(m), 1 if m is foe.active else 0, m.damage), reverse=True)
        dest = targets[0]
        if prize_if_ko(dest) <= 0 and dest.damage == 0 and donor.damage < 30:
            # Nothing to snipe and no meaningful chip — keep the counters.
            return False
        donor.damage -= moved
        if dest is not foe.active and self._stadium_blocks_bench_counters():
            # Printed Battle Cage ruling: removed counters vanish instead of landing.
            self._bump("battle_cage")
            self._log("Battle Cage vanishes moved bench counters")
            return True
        dest.damage += moved
        return True

    def _use_passive_abilities(self, me: Player, who: str, foe: Player | None = None) -> None:
        foe = foe or self.players["b" if who == "a" else "a"]
        self._crazy_code_attach(me, who)
        for mon in me.in_play():
            if mon.ability_used:
                continue
            if self._abilities_suppressed(me, mon):
                continue
            card = me.card(mon.card_i)
            for abi in card.abilities:
                for eff in self._ability_effects(abi):
                    kind = eff.get("kind")
                    if kind == "look_top_put_hand":
                        self._look_top_put_hand(me, mon, int(eff.get("look") or 0), str(eff.get("rest") or "bottom"))
                    elif kind == "draw_if_ko_last_turn":
                        if not me.ko_since_opp_turn:
                            continue
                        if eff.get("once_per_turn") and self.flip_script_used:
                            continue
                        self._draw(me, int(eff.get("amount") or 3))
                        self.flip_script_used = True
                        mon.ability_used = True
                        self._bump("flip_the_script")
                        self._log(f"{card.name} Flip the Script draws")
                    elif kind == "attach_basic_energy_from_hand":
                        if self._attach_basic_energy_from_hand(me, who, mon):
                            mon.ability_used = True
                            self._bump("energy_carnival")
                            self._log(f"{card.name} Energy Carnival attaches from hand")
                    elif kind == "lunar_cycle":
                        if self._lunar_cycle(me, mon, eff):
                            mon.ability_used = True
                            if self.turn_ended_by_ability:
                                return
                    elif kind == "attach_energy_from_discard_except_gx_ex":
                        if self._extra_energy_bomb(me, foe, who, mon, eff):
                            mon.ability_used = True
                            if getattr(self, "winner", None):
                                return
                    elif kind == "bench_attach_discard_energy_lost_zone":
                        if self._dance_of_the_ancients(me, mon, eff):
                            mon.ability_used = True
                    elif kind == "draw":
                        if eff.get("require_active") and mon is not me.active:
                            continue
                        n = int(eff.get("amount") or 1)
                        if n <= 0:
                            continue
                        self._draw(me, n)
                        mon.ability_used = True
                        self._bump("fleet_footed", n)
                        self._log(f"{card.name} draws {n}")
                    elif kind == "move_damage_counters":
                        if self._move_damage_counters(me, foe, mon, eff):
                            mon.ability_used = True
                            self._bump("adrena_brain")
                            self._log(f"{card.name} Adrena-Brain moves damage counters")
                            if self._check_ko(foe, me, "b" if who == "a" else "a") or self._check_ko(me, foe, who):
                                return
                    elif kind == "draw_then_shuffle_self":
                        if len(me.in_play()) < 2:
                            continue
                        if len(me.hand) >= 6:
                            continue
                        drawn = self._draw(me, int(eff.get("amount") or 3))
                        if drawn:
                            self._shuffle_mon_into_deck(me, mon)
                            self._bump("run_away_draw")
                            self._log(f"{card.name} Run Away Draw")
                            return
                    elif kind == "search_any_card":
                        if eff.get("once_per_turn") and me.quick_search_used:
                            continue
                        if self._search_any_card(me, who, source="quick search"):
                            me.quick_search_used = True
                            mon.ability_used = True
                            self._bump("quick_search")
                            self._log(f"{card.name} Quick Search")
                    elif kind == "draw_until_hand":
                        target = int(eff.get("count") or 0)
                        if target <= 0 or len(me.hand) >= target:
                            continue
                        self._draw(me, max(0, target - len(me.hand)))
                        mon.ability_used = True
                        self._bump("abyssal_hand")
                        self._log(f"{card.name} draws until {target}")
                    elif kind == "shuffle_self_into_deck":
                        if self.strats[who].name == "celebration":
                            continue
                        if eff.get("require_active") and mon is not me.active:
                            continue
                        if len(me.in_play()) < 2:
                            continue
                        self._shuffle_mon_into_deck(me, mon)
                        self._bump("teleporter")
                        self._log(f"{card.name} Teleporter")
                        return
        for mon in me.in_play():
            if mon.tool is None or me.vstar_used:
                continue
            tool = me.card(mon.tool)
            for eff in parse_ability_effects(tool.text):
                if eff.get("kind") != "search_any_card":
                    continue
                if eff.get("require_attached_v") and not self._is_pokemon_v(me.card(mon.card_i)):
                    continue
                if self._search_any_card(me, who, source="star alchemy"):
                    me.vstar_used = True
                    self._bump("star_alchemy")
                    self._log(f"{tool.name} Star Alchemy")
                    return

    def _attach_basic_energy_from_hand(self, me: Player, who: str, source_mon: Pokemon) -> bool:
        """Printed Energy Carnival: attach one Basic Energy from hand to 1 of your Pokémon."""
        fuel: list[int] = []
        protect = {n.lower() for n in self.strats[who].protect}
        for i in list(me.hand):
            card = me.card(i)
            if is_basic_energy(card, pokemon_as_energy=False):
                fuel.append(i)
            elif (
                self.rules.pokemon_as_energy
                and card.is_pokemon
                and card.as_energy_type
                and card.name.lower() not in protect
                and not self._wants_in_play(me, card, self.strats[who])
            ):
                fuel.append(i)
        if not fuel:
            return False
        targets = list(me.in_play())
        if not targets:
            return False
        # Prefer Active ace / Quaquaval, then lowest energy count.
        aces = {n.lower() for n in self.strats[who].search_aces}

        def tscore(mon: Pokemon) -> tuple:
            name = me.card(mon.card_i).name.lower()
            return (0 if name in aces else 1, len(mon.energy), -(me.card(mon.card_i).hp or 0))

        target = sorted(targets, key=tscore)[0]
        card_i = fuel[0]
        me.hand.remove(card_i)
        target.energy.append(card_i)
        if me.card(card_i).is_pokemon:
            self._bump("pokemon_as_energy")
        return True

    def _look_top_put_hand(self, me: Player, mon: Pokemon, look: int, rest: str) -> None:
        look = int(look or 0)
        if look <= 0 or not me.deck:
            return
        n = min(look, len(me.deck))
        seen = [me.deck.pop() for _ in range(n)]
        prefer = [
            "dragapult ex",
            "rare candy",
            "fire energy",
            "psychic energy",
            "lillie's determination",
            "buddy-buddy poffin",
            "dreepy",
            "ultra ball",
            "drakloak",
        ]

        def score(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            return prefer.index(name) if name in prefer else 40

        keep = min(seen, key=score)
        me.hand.append(keep)
        leftover = [i for i in seen if i != keep]
        if rest == "bottom":
            leftover.reverse()
            me.deck[0:0] = leftover
        else:
            me.deck.extend(leftover)
            self.rng.shuffle(me.deck)
        mon.ability_used = True
        self._bump("recon_directive")
        self._log(f"{me.card(mon.card_i).name} Recon Directive takes {me.card(keep).name}")

    def _drayton(self, me: Player, who: str) -> None:
        """Printed Drayton: look at the top 7; put a Pokémon and a Trainer into the hand."""
        if not me.deck:
            return
        n = min(7, len(me.deck))
        seen = [me.deck.pop(0) for _ in range(n)]
        prefer = [p.lower() for p in self._pokemon_search_prefer(me, who)]
        pokemon = [i for i in seen if me.card(i).is_pokemon]
        trainers = [i for i in seen if me.card(i).is_trainer]
        take: list[int] = []
        if pokemon:
            pokemon.sort(
                key=lambda i: (
                    prefer.index(me.card(i).name.lower())
                    if me.card(i).name.lower() in prefer
                    else 40,
                    -(me.card(i).hp or 0),
                )
            )
            take.append(pokemon[0])
        if trainers:
            item_prefer = [
                "nest ball",
                "ultra ball",
                "energy search",
                "energy retrieval",
                "trekking shoes",
                "lacey",
                "drayton",
            ]
            trainers.sort(
                key=lambda i: (
                    item_prefer.index(me.card(i).name.lower())
                    if me.card(i).name.lower() in item_prefer
                    else 40
                )
            )
            take.append(trainers[0])
        for card_i in take:
            me.hand.append(card_i)
            self._bump(f"tutor:{me.card(card_i).name}:drayton")
        leftover = [i for i in seen if i not in take]
        me.deck.extend(leftover)
        self.rng.shuffle(me.deck)
        for card_i in take:
            self._log(f"{me.name} Drayton finds {me.card(card_i).name}")
        self._bump("drayton")

    def _iris_discard_choice(self, me: Player, who: str) -> int | None:
        """Printed Iris's Fighting Spirit: discard another card from the hand."""
        if not me.hand:
            return None
        protect = {n.lower() for n in self.strats[who].protect}
        scored: list[tuple[int, int]] = []
        for i in me.hand:
            card = me.card(i)
            name = card.name.lower()
            score = 0
            if name in protect:
                score += 8
            if card.is_pokemon:
                score += 4
            if card.is_energy:
                score += 3
            scored.append((score, i))
        scored.sort()
        return scored[0][1]

    def _iono_refills_deck(self, me: Player, hand_after: int, deck: int) -> bool:
        """Iono shuffles the hand into the deck, then draws one card per remaining Prize card.

        With 5 or fewer cards left in the deck, it is the play that keeps the deck from running
        out whenever the hand it shuffles in is larger than the draw.
        """
        return deck <= 5 and hand_after > len(me.prizes)

    def _iono(self, me: Player, foe: Player) -> None:
        """Printed Iono: shuffle hands; draw 1 per remaining Prize card."""
        me.deck.extend(me.hand)
        me.hand.clear()
        self.rng.shuffle(me.deck)
        foe.deck.extend(foe.hand)
        foe.hand.clear()
        self.rng.shuffle(foe.deck)
        self._draw(me, len(me.prizes))
        self._draw(foe, len(foe.prizes))
        self._bump("iono")

    def _benched_named(self, me: Player, name: str) -> list[Pokemon]:
        want = (name or "").lower()
        if not want:
            return []
        return [m for m in me.bench if me.card(m.card_i).name.lower() == want]

    def _attach_energy_from_deck_per_benched(self, me: Player, active: Pokemon, eff: dict[str, Any]) -> int:
        benched = self._benched_named(me, str(eff.get("benched_name") or ""))
        if not benched:
            return 0
        energy_type = str(eff.get("energy_type") or "Psychic")
        attached = 0
        for target in benched:
            card_i = self._pick_party_fuel_from_deck(me, energy_type)
            if card_i is None:
                break
            me.deck.remove(card_i)
            target.energy.append(card_i)
            attached += 1
            if me.card(card_i).is_pokemon:
                self._bump("pokemon_as_energy")
        self.rng.shuffle(me.deck)
        return attached

    def _attach_energy_from_top(self, me: Player, active: Pokemon, eff: dict[str, Any]) -> int:
        look = int(eff.get("look") or 0)
        if look <= 0:
            return 0
        benched = self._benched_named(me, str(eff.get("benched_name") or ""))
        if not benched:
            return 0
        energy_type = str(eff.get("energy_type") or "Psychic")
        n = min(look, len(me.deck))
        top = [me.deck.pop() for _ in range(n)]
        fuels = [i for i in top if self._party_fuel_ok(me, i, energy_type)]
        others = [i for i in top if i not in fuels]
        attached = 0
        for card_i in fuels:
            target = sorted(benched, key=lambda m: len(m.energy))[0]
            target.energy.append(card_i)
            attached += 1
            if me.card(card_i).is_pokemon:
                self._bump("pokemon_as_energy")
        me.deck.extend(others)
        self.rng.shuffle(me.deck)
        return attached

    def _moon_watching_party(self, me: Player, active: Pokemon) -> None:
        """Run attach-energy abilities printed on the Active Pokémon. No hardcoded look-N."""
        if self._abilities_suppressed(me, active):
            return
        attached = 0
        found = False
        for abi in me.card(active.card_i).abilities:
            for eff in self._ability_effects(abi):
                kind = eff.get("kind")
                if kind == "attach_energy_from_deck_per_benched":
                    attached += self._attach_energy_from_deck_per_benched(me, active, eff)
                    found = True
                elif kind == "attach_energy_from_top":
                    attached += self._attach_energy_from_top(me, active, eff)
                    found = True
        if found:
            active.ability_used = True
        if attached:
            self._bump("moon_watching_party")
            self._bump("party_energy", attached)
            self._log(f"{me.name} ability attached {attached} Energy from the printed text")

    def _moonlight_incoming_idx(self, me: Player) -> int | None:
        """Benched Clefairy that Party just paid, so it can Party again once Active."""
        fueled: list[tuple[int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_clefairy(me.card(mon.card_i)) or mon.ability_used:
                continue
            if not self._has_psychic_energy_on(me, mon):
                continue
            fueled.append((len(mon.energy), idx))
        if not fueled:
            return None
        fueled.sort()
        return fueled[0][1]

    def _moonlight_pivot_hostile(self, me: Player, foe: Player) -> bool:
        """Ending the turn on 60 HP Clefairy is a prize. Keep a Switch to leave."""
        if self._facing_phantom(me) or self._facing_slash(me):
            return True
        return bool(self._ogerpon_threat(foe) and self._best_tank_idx(me) is not None)

    def _try_moonlight_party_pivot(self, me: Player, foe: Player, who: str) -> bool:
        """Party already fired. Retreat once onto a 1-energy Clefairy and Party again.

        Great Encounters Moonlight Stadium makes each Psychic Pokémon's Retreat
        Cost 0, so an empty Active Clefairy retreats without discarding Energy
        and without playing Switch. Skyliner does the same for your Basics while
        that Pokémon is in play. The energy-gated prints still pay whatever
        cost is left. Versus Dive, Claw, or a ready Demolish, a Switch must still
        be in hand so the tank line can hide after the second Party. Lunar Zone
        alone does not take this path.
        """
        if not me.active or not me.bench or me.retreated:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return False
        if not self._is_clefairy(me.card(me.active.card_i)):
            return False
        stadium = self._stadium_retreat_applies(me, me.active)
        skyliner = self._basics_retreat_free(me, me.active)
        if not stadium and not skyliner:
            return False
        printed = int(me.card(me.active.card_i).retreat or 0)
        cost = self._retreat_cost(me, me.active)
        # Cost 0 is a legal retreat: the Great Encounters type gate, or an
        # energy-gated print that says "no Retreat Cost" once that Energy is
        # attached. A print that only cuts [C] still pays whatever is left.
        # Lunar Zone alone never reaches here.
        if printed <= 0 or cost >= printed or len(me.active.energy) < cost:
            return False
        incoming = self._moonlight_incoming_idx(me)
        if incoming is None:
            return False
        if self._moonlight_pivot_hostile(me, foe) and self._switch_count(me) < 1:
            return False
        if not self._do_retreat_into(me, incoming):
            return False
        self.moonlight_pivot_mon[who] = me.active
        if stadium:
            self._bump("moonlight_party_pivot")
        if skyliner:
            self._bump("skyliner_party_pivot")
        source = " and ".join(
            part for part, on in (("Skyliner", skyliner), ("Moonlight Stadium", stadium)) if on
        )
        self._log(f"{me.name} {source} pivots into {me.card(me.active.card_i).name}")
        if not me.active.ability_used:
            self._moon_watching_party(me, me.active)
        return True

    def _swap_to_bench(self, me: Player, who: str, idx: int, allow_paid: bool = False) -> bool:
        if not me.active or idx < 0 or idx >= len(me.bench):
            return False
        # Slash saves Switch for Wo-Chien's Retreat 4; pay Sprigatito's 1 when we can.
        if allow_paid and self.strats[who].name == "slash":
            if self._do_retreat_into(me, idx):
                return True
        switch_i = self._first_named(me, "Switch")
        if switch_i is not None:
            me.hand.remove(switch_i)
            me.discard.append(switch_i)
            return self._play_switch(me, who, idx)
        if self.rules.one_retreat_per_turn and me.retreated:
            return False
        if self._retreat_cost(me, me.active) == 0 or allow_paid:
            return self._do_retreat_into(me, idx)
        return False

    def _switch_count(self, me: Player) -> int:
        return sum(1 for i in me.hand if me.card(i).name.lower() == "switch")

    def _can_reboard_wall(self, me: Player, dest: Pokemon) -> bool:
        """Leave the wall only if we can still restore it (Switch + at most one retreat)."""
        switches = self._switch_count(me)
        leave_cost = self._retreat_cost(me, me.active)
        can_leave = switches >= 1 or (
            not me.retreated and (leave_cost == 0 or len(me.active.energy) >= leave_cost)
        )
        if not can_leave:
            return False
        leave_uses_switch = switches >= 1
        dest_cost = self._retreat_cost(me, dest)
        dest_return = dest_cost == 0 or len(dest.energy) >= dest_cost
        if leave_uses_switch:
            return dest_return or (not me.retreated) or switches >= 2
        return dest_return or switches >= 1

    def _restore_wall(self, me: Player, who: str) -> bool:
        if not me.active or not me.bench:
            return False
        if "mega clefable" in me.card(me.active.card_i).name.lower():
            return True
        for idx, mon in enumerate(me.bench):
            if "mega clefable" in me.card(mon.card_i).name.lower():
                if self._swap_to_bench(me, who, idx, allow_paid=True):
                    self._bump("wall_restore")
                    return True
                return False
        if me.card(me.active.card_i).name.lower() == "clefable ex":
            return True
        for idx, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() == "clefable ex":
                if self._swap_to_bench(me, who, idx, allow_paid=True):
                    self._bump("wall_restore")
                    return True
                return False
        return False

    def _attach_self_as_tools(self, me: Player, who: str) -> None:
        """Vessel of Life: discard attachments and the pre-evolution, then become a Tool."""
        for mon in list(me.in_play()):
            if mon.ability_used or self._abilities_suppressed(me, mon):
                continue
            card = me.card(mon.card_i)
            if not any(
                eff.get("kind") == "attach_self_as_tool"
                for abi in card.abilities or []
                for eff in parse_ability_effects(abi.text or "")
            ):
                continue
            host = self._vessel_host(me, who, mon)
            if host is None:
                continue
            mon.ability_used = True
            attached = self._detach_cards(mon)
            underneath = list(mon.underneath)
            mon.underneath.clear()
            me.discard.extend(attached)
            me.discard.extend(underneath)
            was_active = me.active is mon
            host.tool = mon.card_i
            self._unseat_mon(me, mon)
            self._bump("vessel")
            self._log(f"{me.name} attaches {card.name} to {me.card(host.card_i).name} as a Pokémon Tool")
            if was_active and me.active is None and me.bench:
                if self.strats[who].name == "doll":
                    idx = self._promote_idx(me, who)
                    me.active = me.bench.pop(idx)
                    self._paint_promoted_active(me)
                else:
                    self._promote_if_empty(me)
            self._refresh_last_frame()

    def _vessel_host(self, me: Player, who: str, shed: Pokemon) -> Pokemon | None:
        if self.strats[who].name == "doll":
            return doll_ai.vessel_host(self, me, shed)
        for mon in me.in_play():
            if mon is shed or mon.tool is not None:
                continue
            return mon
        return None

    def _use_abilities(self, me: Player, foe: Player, who: str) -> bool:
        self._use_passive_abilities(me, who, foe)
        if getattr(self, "winner", None):
            return True
        self._attach_self_as_tools(me, who)
        if getattr(self, "winner", None):
            return True
        if (
            me.active
            and not me.active.ability_used
            and not self._abilities_suppressed(me, me.active)
            and any(
                "moon-watching" in (abi.name or "").lower()
                for abi in me.card(me.active.card_i).abilities
            )
            and any(self._is_clefairy(me.card(m.card_i)) for m in me.bench)
            and self.strats[who].name == "g"
        ):
            self._moon_watching_party(me, me.active)
        if self.strats[who].name != "party":
            return False
        if not me.active:
            return False
        if getattr(self, "_patch_storm_lock", None) == who or self._patch_storm_plan(me, foe, who) is not None:
            # Party once on the Active Clefairy, then the Patch line retreats
            # onto the fueled bench copy. Do not spend that retreat here.
            if (
                self._is_clefairy(me.card(me.active.card_i))
                and not me.active.ability_used
                and not self._abilities_suppressed(me, me.active)
                and any(self._is_clefairy(me.card(m.card_i)) for m in me.bench)
            ):
                self._moon_watching_party(me, me.active)
            return False
        walling = any(self._is_tank_mon(me, mon) for mon in me.in_play())
        storm = self._want_storm_line(me, foe, who)
        if self._want_empty_clefairy_chump(me, foe) or (
            (
                self._want_three_two_combo(me, foe)
                or self._want_two_one_mega_wall(me, foe)
                or self._want_three_one_mega_wall(me, foe)
            )
            and self._is_clefairy(me.card(me.active.card_i))
        ):
            # Printed Party fuels every benched Clefairy in one use. Stay Active
            # on Clefairy while the 4+1 / 3+2 / 2+1 engines are still firing.
            if not me.active.ability_used:
                self._moon_watching_party(me, me.active)
            return False
        if self._facing_slash(me):
            # One Party from Active Clefairy fuels every benched copy. Do not spend
            # the retreat rotating more 60 HP bodies into Slashing Claw.
            if self._is_clefairy(me.card(me.active.card_i)) and not me.active.ability_used:
                self._moon_watching_party(me, me.active)
            # Free Moonlight retreat keeps Switch, so the tank line can still hide.
            self._try_moonlight_party_pivot(me, foe, who)
            return False
        if self._facing_phantom(me):
            # Same as vs Floragato: one Party. Extra Active Clefairy is a Dive snack.
            if self._is_clefairy(me.card(me.active.card_i)) and not me.active.ability_used:
                self._moon_watching_party(me, me.active)
            self._try_moonlight_party_pivot(me, foe, who)
            return False
        for _ in range(6):
            if not me.active:
                return False
            if not me.active.ability_used:
                before = self.events.get("moon_watching_party", 0)
                self._moon_watching_party(me, me.active)
                if walling and self.events.get("moon_watching_party", 0) > before:
                    self._bump("party_while_wall")
                if (
                    self._is_clefairy(me.card(me.active.card_i))
                    and not any(self._is_clefairy(me.card(m.card_i)) for m in me.bench)
                ):
                    me.active.ability_used = True
            # Storm line: do not spend the one retreat on Party rotation — save it to
            # bring a loaded Clefairy Active for Wonder Storm after the attach step.
            if storm:
                break
            if self._want_invitation_line(me, foe, who):
                # Stay on Invitation so the 0-damage dump can fire; Party rotation would steal the attack.
                break
            unused_fueled = next(
                (
                    idx
                    for idx, mon in enumerate(me.bench)
                    if self._is_clefairy(me.card(mon.card_i))
                    and not mon.ability_used
                    and self._has_psychic_energy_on(me, mon)
                ),
                None,
            )
            unused = unused_fueled if unused_fueled is not None else next(
                (
                    idx
                    for idx, mon in enumerate(me.bench)
                    if self._is_clefairy(me.card(mon.card_i)) and not mon.ability_used
                ),
                None,
            )
            if unused is None:
                break
            dest = me.bench[unused]
            threatened = self._ogerpon_threat(foe)
            if (
                self._is_tank_mon(me, me.active)
                and threatened
                and not self._can_reboard_wall(me, dest)
            ):
                break
            other_clef = self._is_clefairy(me.card(me.active.card_i)) or any(
                self._is_clefairy(me.card(m.card_i)) for i, m in enumerate(me.bench) if i != unused
            )
            if not other_clef:
                break
            # Save the one retreat for the tank whenever Demolish is coming and no Switch is left.
            if threatened and self._best_tank_idx(me) is not None and self._first_named(me, "Switch") is None:
                break
            # Moonlight: Party, free retreat onto the fueled Clefairy, Party again.
            # Switch stays in hand. A free Lunar Zone retreat still uses the swap below.
            if self._try_moonlight_party_pivot(me, foe, who):
                break
            if not self._swap_to_bench(me, who, unused):
                break
        if storm:
            # Prefer ending the ability phase on the heaviest / storm-ready Clefairy only via Switch.
            if me.active and self._can_pay_wonder_storm(me, me.active):
                return
            switch_i = self._first_named(me, "Switch")
            if switch_i is not None:
                best: tuple[int, int] | None = None
                for idx, mon in enumerate(me.bench):
                    if not self._is_clefairy(me.card(mon.card_i)):
                        continue
                    score = 100 if self._can_pay_wonder_storm(me, mon) else len(mon.energy)
                    if best is None or score > best[0]:
                        best = (score, idx)
                if best is not None and (
                    not me.active
                    or not self._is_clefairy(me.card(me.active.card_i))
                    or (not self._can_pay_wonder_storm(me, me.active) and len(me.active.energy) < best[0])
                ):
                    self._swap_to_bench(me, who, best[1], allow_paid=False)
            return False
        if self._photon_ko(me, foe):
            return False
        if self._ogerpon_threat(foe):
            self._end_on_tank(me, foe, who)
        return False

    def _evolve_party(self, me: Player, foe: Player, who: str) -> None:
        if self._patch_storm_plan(me, foe, who) is not None or getattr(self, "_patch_storm_lock", None) == who:
            # Leave the Clefairy that is about to Wonder Storm as a Basic.
            return
        if self.rules.first_turn_no_evolve and self._is_players_first_turn(who):
            return
        if self._facing_aura(me):
            self._evolve_party_vs_aura(me, who)
            return
        engines = self._party_engines(me)
        can_kill = self._photon_ko(me, foe)
        fast = self._want_fast_line(me, foe, who)
        storm = self._want_storm_line(me, foe, who)

        def evo_in_hand(name: str, skip_metronome: bool = False) -> int | None:
            for i in me.hand:
                card = me.card(i)
                if card.name.lower() != name.lower():
                    continue
                if skip_metronome and any(self._is_copy_attack(a) for a in card.attacks):
                    continue
                return i
            return None

        def evolve_named(evo_name: str, prefer_active: bool, require_used: bool = False) -> bool:
            skip_metro = evo_name.lower() == "clefable"
            evo_i = evo_in_hand(evo_name, skip_metronome=skip_metro)
            if evo_i is None:
                return False
            evo = me.card(evo_i)
            candidates = []
            for mon in me.in_play():
                if me.card(mon.card_i).name.lower() != (evo.evolves_from or "").lower():
                    continue
                if not self._can_evolve_now(me, who, mon, evo):
                    continue
                candidates.append(mon)
            if not candidates:
                return False
            used = [m for m in candidates if m.ability_used]
            fueled_used = [m for m in used if m.energy]
            fueled = [m for m in candidates if m.energy]
            if require_used and not used:
                return False
            if "mega clefable" in evo_name.lower():
                if (
                    prefer_active
                    and self._facing_demolish(me)
                    and me.active in candidates
                ):
                    # Vs D, evolve the Active Clefairy into Mega (320 HP Demolish sponge).
                    target = me.active
                elif self._facing_phantom(me):
                    # Keep the most-fueled Clefairy for Clefable ex (Moon needs PPP).
                    ranked = sorted(
                        candidates,
                        key=lambda m: (0 if m is not me.active else 1, len(m.energy)),
                    )
                    target = ranked[0]
                else:
                    ranked = sorted(
                        candidates,
                        key=lambda m: (len(m.energy), 1 if m is me.active else 0),
                        reverse=True,
                    )
                    target = ranked[0]
            elif prefer_active and me.active in candidates:
                target = me.active
            elif prefer_active:
                target = (fueled_used or fueled or used or candidates)[0]
            else:
                # Prefer a fueled benched Clefairy so Lunar Zone sits in back
                # and the Active Clefairy stays the 1-prize battery.
                bench = [m for m in candidates if m is not me.active]
                bench_fueled = [m for m in bench if m.energy]
                bench_used = [m for m in used if m is not me.active]
                target = (bench_fueled or bench_used or bench or fueled_used or fueled or used or candidates)[0]
            self._do_evolve(me, target, evo_i)
            return True

        # Metronome Clefable: T2 evolve on a fueled Active Clefairy and copy a KO.
        if self._try_evolve_metronome(me, foe):
            return

        if can_kill:
            if self._facing_demolish(me) and not self._has_lunar_zone(me) and len(engines) >= 1:
                if not self._want_four_one_line(me, foe):
                    evolve_named("Clefable ex", prefer_active=False, require_used=False)
            return
        if self._want_four_one_line(me, foe):
            # Keep all four Clefairy. The empty Active is the 1-prize sacrifice.
            return
        if self._want_three_two_combo(me, foe):
            # Zone on the bench (free retreat). Going first with 3 engines: Zone now.
            # Going first 2+2: keep the last Party Clefairy until the harvest turn, then
            # evolve Zone so Retreat 2 does not dump Photon energy after the tank.
            # Going second: keep Clefairy engines; support Transfers, then free-retreat.
            if not self._has_lunar_zone(me):
                if self._went_second(me) and len(engines) >= 2:
                    evolve_named("Clefable ex", prefer_active=False, require_used=False)
                elif not self._went_second(me) and len(engines) >= 3:
                    evolve_named("Clefable ex", prefer_active=False, require_used=False)
                elif not self._went_second(me) and self._need_zone_for_harvest(me, foe):
                    evolve_named("Clefable ex", prefer_active=False, require_used=False)
            if not self._went_second(me):
                # One Prankish/Clefable sponge. After it is KO'd, hold the last
                # Clefairy for Lunar Zone on the harvest turn.
                need_fodder = self._clefable_discarded(me) == 0
                if need_fodder and not any(self._is_clefable(me.card(m.card_i)) for m in me.in_play()):
                    if not evolve_named("Clefable", prefer_active=True, require_used=False):
                        if self._has_lunar_zone(me) and len(engines) >= 2:
                            evolve_named("Clefable ex", prefer_active=True, require_used=False)
                if (
                    need_fodder
                    and foe.active
                    and self._is_ogerpon(foe.card(foe.active.card_i))
                    and foe.active.energy
                    and self._prankish_stops_demolish(foe)
                    and len(engines) >= 2
                ):
                    evolve_named("Clefable", prefer_active=False, require_used=False)
            return
        if self._want_two_one_mega_wall(me, foe):
            # T3: evolve Active Clefairy into Mega (320 HP sponge). T5 Zone on the
            # leftover Clefairy after Mega has been in play a turn (first Demolish T4).
            if self._mega_mon(me) is None:
                evolve_named("Mega Clefable ex", prefer_active=True)
            elif not self._has_lunar_zone(me):
                mega = self._mega_mon(me)
                if mega is not None and (mega.damage > 0 or mega.played_turn < self.turn):
                    evolve_named("Clefable ex", prefer_active=False, require_used=False)
            return
        if self._want_three_one_mega_wall(me, foe):
            # T2: empty Clefairy chump. T4: Mega on Active after the 1-prize KO.
            # T8: evolve Zone and switch onto the ex (Mega is at 40 HP). T10 Photon.
            if self._mega_mon(me) is None:
                if self._clefairy_discarded(me) >= 1:
                    evolve_named("Mega Clefable ex", prefer_active=True)
                return
            if not self._has_lunar_zone(me) and self._mega_dies_to_next_demolish(me):
                evolve_named("Clefable ex", prefer_active=False, require_used=False)
            return
        if self._facing_slash(me):
            # Mega soaks Claw; Lunar Zone zeros Clefairy Retreat 2 so Party can hide
            # the same turn. Keep a Clefairy Active for the ability.
            if self._mega_mon(me) is None:
                evolve_named("Mega Clefable ex", prefer_active=False)
            if not self._has_lunar_zone(me) and len(engines) >= 2:
                evolve_named("Clefable ex", prefer_active=False, require_used=False)
            if self._want_mega_rush(me, foe, who) and self._mega_mon(me) is not None:
                return
            return
        if self._facing_phantom(me):
            # Rabsca first: Spherical Shield blocks Dive bench counters and costs no
            # Clefairy engine (evolves from Rellor). Then Clefable ex on a fueled
            # bench Clefairy (Moon / Lunar Zone). Mega on another Clefairy only when
            # Mewtwo is already the second Dive tank — otherwise Mega is a 3-prize gift.
            evolve_named("Rabsca", prefer_active=False, require_used=False)
            if not self._has_lunar_zone(me):
                evolve_named("Clefable ex", prefer_active=False, require_used=False)
            if self._mega_mon(me) is None and self._mewtwo_mon(me) is not None:
                evolve_named("Mega Clefable ex", prefer_active=False)
            if self._has_lunar_zone(me):
                evolve_named("Clefable", prefer_active=False, require_used=False)
            return
        if self._want_mega_rush(me, foe, who) and self._mega_mon(me) is None:
            evolve_named("Mega Clefable ex", prefer_active=True)
        if fast:
            return

        # Plan Storm: only Lunar Zone so Party can free-retreat and stack Psychic in one turn.
        # Wonder Storm needs [C][C][C] on Active; Party attaches to the bench — without Zone
        # we cannot rotate and the 60 HP body dies waiting for three hand attaches.
        if storm:
            if not self._has_lunar_zone(me) and len(engines) >= 2:
                evolve_named("Clefable ex", prefer_active=False, require_used=True)
            return

        # Prankish only if bouncing energy actually delays Demolish and a used engine exists.
        if (
            foe.active
            and self._is_ogerpon(foe.card(foe.active.card_i))
            and foe.active.energy
            and self._prankish_stops_demolish(foe)
            and len(engines) >= 2
        ):
            evolve_named("Clefable", prefer_active=False, require_used=True)

        if self._foe_can_demolish(foe) and not self._facing_demolish(me):
            mewtwo = self._mewtwo_mon(me)
            mewtwo_tanks = mewtwo is not None and self._survives_demolish(me, mewtwo)
            # Plan B only: do not spend a Clefairy on Mega while Mewtwo can still eat one 140.
            if not mewtwo_tanks or len(engines) >= 4:
                evolve_named("Mega Clefable ex", prefer_active=True)

        mega_out = self._mega_mon(me) is not None
        mewtwo_out = self._mewtwo_mon(me) is not None
        engines_after_zone = len(self._party_engines(me)) - 1
        # Lunar Zone costs a Clefairy. Worth it to keep Party rotating while a tank is Active.
        zone_worth = engines_after_zone >= 2 and (
            mega_out
            or (mewtwo_out and self._ogerpon_threat(foe))
            or (self._mega_dies_to_next_demolish(me) and self._switch_count(me) == 0)
        )
        if self._facing_demolish(me) and mewtwo_out and len(engines) >= 1:
            zone_worth = True
        if not self._has_lunar_zone(me) and zone_worth:
            # Bench Clefairy never uses Moon-Watching Party; do not require ability_used vs D.
            evolve_named(
                "Clefable ex",
                prefer_active=False,
                require_used=not self._facing_demolish(me),
            )

    def _ogerpon_threat(self, foe: Player) -> bool:
        if not foe.active or not self._is_ogerpon(foe.card(foe.active.card_i)):
            return False
        # One more attach completes Demolish (F then DCE), or it is already payable.
        return bool(foe.active.energy) or self._foe_can_demolish(foe)

    def _should_transfer_combo(self, me: Player, foe: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        if self._want_empty_clefairy_chump(me, foe) or self._support_transfer_turn(me, foe):
            return False
        if self._photon_ko(me, foe):
            return False
        # Hop-stocked Shooting Moons can take this prize now; do not retreat to Transfer Charge.
        if self._want_mega_rush(me, foe, who):
            return False
        if self._ogerpon_threat(foe) and not self._photon_ko(me, foe):
            if me.active and self._is_tank_mon(me, me.active) and self._survives_demolish(me, me.active):
                return False
            live = self._best_tank_idx(me, require_survive=True)
            if live is not None and not self._is_mewtwo(me.card(me.bench[live].card_i)):
                return False
        return self._want_fast_line(me, foe, who)

    def _retreat_for_transfer(self, me: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        scored: list[tuple[int, int]] = []
        for idx, mon in enumerate(me.bench):
            if not self._is_mewtwo(me.card(mon.card_i)):
                continue
            scored.append((1 if self._survives_demolish(me, mon) else 0, idx))
        if not scored:
            return
        if self._is_mewtwo(me.card(me.active.card_i)) and self._survives_demolish(me, me.active):
            return
        scored.sort(reverse=True)
        self._do_retreat_into(me, scored[0][1])

    def _retreat_party(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        if self._want_storm_line(me, foe, who):
            self._retreat_party_storm(me, foe, who)
            return
        if self._want_invitation_line(me, foe, who):
            if me.active and self._invitation_attack(me.card(me.active.card_i)):
                atk = self._invitation_attack(me.card(me.active.card_i))
                if atk and can_pay_energy(self._energy_pool(me, me.active), atk.cost):
                    return
            for idx, mon in enumerate(me.bench):
                atk = self._invitation_attack(me.card(mon.card_i))
                if atk is None:
                    continue
                if can_pay_energy(self._energy_pool(me, mon), atk.cost):
                    self._swap_to_bench(me, who, idx, allow_paid=True)
                    return
            return
        if self._want_mega_rush(me, foe, who):
            for idx, mon in enumerate(me.bench):
                if "mega clefable" in me.card(mon.card_i).name.lower() and (
                    self._shooting_moons_ko(me, foe, mon) or self._can_pay_shooting_moons(me, mon)
                ):
                    self._swap_to_bench(me, who, idx, allow_paid=True)
                    return
        if self._seeker_moons_should_lead(me, foe, who):
            mega = self._mega_mon(me)
            if mega is not None and mega is not me.active and mega in me.bench:
                self._swap_to_bench(me, who, me.bench.index(mega), allow_paid=True)
            return
        if (
            (self._want_two_one_mega_wall(me, foe) or self._want_three_one_mega_wall(me, foe))
            and not self._photon_ko(me, foe)
        ):
            if me.active and self._is_clefairy(me.card(me.active.card_i)):
                return
            if self._ogerpon_threat(foe):
                self._end_on_tank(me, foe, who)
            return
        if self._want_four_one_line(me, foe) and not self._photon_ko(me, foe):
            if self._four_one_keep_partying(me, foe):
                if me.active and self._is_clefairy(me.card(me.active.card_i)):
                    return
                empty = next(
                    (idx for idx, mon in enumerate(me.bench) if self._is_clefairy(me.card(mon.card_i)) and not mon.energy),
                    None,
                )
                if empty is not None:
                    self._swap_to_bench(me, who, empty, allow_paid=True)
                    return
                clef = next((idx for idx, mon in enumerate(me.bench) if self._is_clefairy(me.card(mon.card_i))), None)
                if clef is not None:
                    self._swap_to_bench(me, who, clef, allow_paid=True)
                return
            mewtwo_idx = next(
                (idx for idx, mon in enumerate(me.bench) if self._is_mewtwo(me.card(mon.card_i))),
                None,
            )
            if mewtwo_idx is not None and not self._is_mewtwo(me.card(me.active.card_i)):
                self._swap_to_bench(me, who, mewtwo_idx, allow_paid=True)
            return
        if self._want_three_two_combo(me, foe):
            if self._photon_ko(me, foe):
                killer = self._photon_killer(me, foe)
                if killer is not None and killer is not me.active:
                    for idx, mon in enumerate(me.bench):
                        if mon is killer:
                            self._swap_to_bench(me, who, idx, allow_paid=True)
                            return
                return
            if self._support_transfer_turn(me, foe):
                return
            if self._ogerpon_threat(foe) and not self._is_fodder_mon(me, me.active):
                fodder_idx = self._best_fodder_idx(me)
                if fodder_idx is not None:
                    self._swap_to_bench(me, who, fodder_idx, allow_paid=True)
                    return
            if self._is_fodder_mon(me, me.active):
                return
            if me.active and self._is_clefairy(me.card(me.active.card_i)):
                return
        if self._support_transfer_turn(me, foe):
            return
        # Photon this turn only. 死保 Mewtwo: do not park it for a maybe-next KO.
        if self._photon_ko(me, foe):
            killer = self._photon_killer(me, foe)
            if killer is None or killer is me.active:
                return
            for idx, mon in enumerate(me.bench):
                if mon is killer:
                    self._swap_to_bench(me, who, idx, allow_paid=True)
                    return
        if self._facing_aura(me):
            self._retreat_party_vs_aura(me, foe, who)
            return
        if self._facing_demolish(me):
            if me.active and self._is_mewtwo(me.card(me.active.card_i)) and not self._survives_demolish(me, me.active):
                for idx, mon in enumerate(me.bench):
                    if self._is_mewtwo(me.card(mon.card_i)) and self._survives_demolish(me, mon):
                        self._swap_to_bench(me, who, idx, allow_paid=True)
                        return
            if self._ogerpon_threat(foe):
                self._end_on_tank(me, foe, who)
            return
        if self._facing_slash(me):
            if self._photon_finish(me, foe, who):
                if self._is_mewtwo(me.card(me.active.card_i)):
                    return
                for idx, mon in enumerate(me.bench):
                    if self._is_mewtwo(me.card(mon.card_i)):
                        self._swap_to_bench(me, who, idx, allow_paid=True)
                        return
            self._end_on_slash_tank(me, foe, who)
            return
        if self._facing_phantom(me):
            if self._photon_finish(me, foe, who):
                if self._is_mewtwo(me.card(me.active.card_i)):
                    return
                for idx, mon in enumerate(me.bench):
                    if self._is_mewtwo(me.card(mon.card_i)):
                        self._swap_to_bench(me, who, idx, allow_paid=True)
                        return
            self._retreat_party_vs_phantom(me, foe, who)
            return
        if self._ogerpon_threat(foe):
            self._end_on_tank(me, foe, who)
            return
        if not self._is_clefairy(me.card(me.active.card_i)):
            for idx, mon in enumerate(me.bench):
                if self._is_clefairy(me.card(mon.card_i)) and not mon.ability_used:
                    self._swap_to_bench(me, who, idx)
                    return

    def _retreat_demolish(self, me: Player, who: str) -> None:
        if not me.active or self._is_ogerpon(me.card(me.active.card_i)):
            return
        for idx, mon in enumerate(me.bench):
            if self._is_ogerpon(me.card(mon.card_i)):
                self._do_retreat_into(me, idx)
                return

    def _retreat_baby(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        holder = self._snipe_holder(me, foe)
        if holder is not None:
            if holder is not me.active:
                idx = next((i for i, mon in enumerate(me.bench) if mon is holder), None)
                if idx is not None:
                    self._do_retreat_into(me, idx)
            return
        if self._rulebox_lock_on_opponent(me):
            # Iron Thorns ex turns Memory Helix off. A Baby still attacks; Mew ex does not.
            if self._baby_wall_rank(me.card(me.active.card_i)) < 9:
                swap = self._baby_swap_idx(me, foe)
                if swap is not None:
                    self._do_retreat_into(me, swap)
                return
            idx = self._baby_wall_bench_idx(me)
            if idx is not None:
                self._do_retreat_into(me, idx)
            return
        if me.card(me.active.card_i).name.lower() == "mew ex":
            return
        for idx, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() == "mew ex":
                self._do_retreat_into(me, idx)
                return
        swap = self._baby_swap_idx(me, foe)
        if swap is not None:
            self._do_retreat_into(me, swap)

    def _slash_ko(self, me: Player, foe: Player, mon: Pokemon | None = None) -> bool:
        if not foe.active:
            return False
        mon = mon or me.active
        if mon is None:
            return False
        card = me.card(mon.card_i)
        atk = None
        if self._is_floragato(card):
            atk = next((a for a in card.attacks if "slashing claw" in a.name.lower()), None)
        elif self._is_slash_tank(card):
            atk = next((a for a in card.attacks if "forest blast" in a.name.lower()), None)
        if atk is None or not can_pay_energy(self._energy_pool(me, mon), atk.cost):
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, mon, atk) >= hp > 0

    def _slash_energy_target(self, me: Player) -> Pokemon:
        """Pay Slashing Claw first, then Forest Blast on the Grass sponge."""
        assert me.active
        cats = [
            m
            for m in me.in_play()
            if self._is_floragato(me.card(m.card_i)) or self._is_sprigatito(me.card(m.card_i))
        ]
        unpaid = [m for m in cats if not can_pay_energy(self._energy_pool(me, m), ["Grass", "Colorless"])]
        if unpaid:
            floras = [m for m in unpaid if self._is_floragato(me.card(m.card_i))]
            return (floras or unpaid)[0]
        tanks = [m for m in me.in_play() if self._is_slash_tank(me.card(m.card_i))]
        blast = ["Grass", "Grass", "Grass", "Colorless"]
        unpaid_tanks = [m for m in tanks if not can_pay_energy(self._energy_pool(me, m), blast)]
        if unpaid_tanks:
            return unpaid_tanks[0]
        if cats:
            return cats[0]
        if tanks:
            return tanks[0]
        return me.active

    def _evolve_slash(self, me: Player, who: str) -> None:
        if self.rules.first_turn_no_evolve and self._is_players_first_turn(who):
            return
        evo_i = next((i for i in me.hand if self._is_floragato(me.card(i))), None)
        if evo_i is None:
            return
        evo = me.card(evo_i)
        candidates = [
            mon
            for mon in me.in_play()
            if me.card(mon.card_i).name.lower() == (evo.evolves_from or "").lower()
            and self._can_evolve_now(me, who, mon, evo)
        ]
        if not candidates:
            return
        # Prefer a benched Sprigatito so Active Wo-Chien can keep tanking.
        bench = [m for m in candidates if m is not me.active]
        target = (bench or candidates)[0]
        self._do_evolve(me, target, evo_i)

    def _retreat_slash(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        if self._slash_ko(me, foe, me.active):
            return
        for idx, mon in enumerate(me.bench):
            if self._slash_ko(me, foe, mon):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return
        # Stay on the 230 HP Grass sponge until a Grass attack KOs this turn.
        if self._is_slash_tank(me.card(me.active.card_i)):
            return
        for idx, mon in enumerate(me.bench):
            if self._is_slash_tank(me.card(mon.card_i)):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return

    def _is_staraptor_line(self, card: Card) -> bool:
        return card.name.lower() in {"starly", "staravia", "staraptor"}

    def _power_blast_ready(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = next((a for a in card.attacks if "power blast" in a.name.lower()), None)
        if atk is None:
            return len(self._energy_pool(me, mon)) >= 3 if self._is_staraptor_line(card) else False
        return can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _staraptor_can_ko(self, me: Player, foe: Player, mon: Pokemon) -> bool:
        if not foe.active:
            return False
        card = me.card(mon.card_i)
        if card.name.lower() != "staraptor":
            return False
        attached = self._energy_pool(me, mon)
        foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
        for atk in card.attacks:
            if can_pay_energy(attached, atk.cost) and self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                return True
        return False

    def _thrifty_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        dondozo = next((m for m in me.in_play() if me.card(m.card_i).name.lower() == "dondozo"), None)
        if dondozo is not None and not any(
            can_pay_energy(self._energy_pool(me, dondozo), atk.cost) and atk.damage >= 180
            for atk in me.card(dondozo.card_i).attacks
        ):
            return dondozo
        birds = [m for m in me.in_play() if self._is_staraptor_line(me.card(m.card_i)) and not self._power_blast_ready(me, m)]
        if birds:
            return birds[0]
        return me.active

    def _retreat_thrifty(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        if foe.active:
            for idx, mon in enumerate(me.bench):
                if self._staraptor_can_ko(me, foe, mon):
                    self._do_retreat_into(me, idx)
                    return
        if self._staraptor_can_ko(me, foe, me.active):
            return
        aces = {n.lower() for n in self.strats[who].search_aces}
        if me.card(me.active.card_i).name.lower() not in aces:
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() in aces:
                    self._do_retreat_into(me, idx)
                    return

    def _discard_attack_energy(self, me: Player, mon: Pokemon, count: int) -> None:
        if not mon.energy or count <= 0:
            return
        ordered = sorted(list(mon.energy), key=lambda i: 0 if is_boomerang_energy(me.card(i)) else 1)
        dumped: list[int] = []
        for energy_i in ordered[:count]:
            mon.energy.remove(energy_i)
            me.discard.append(energy_i)
            dumped.append(energy_i)
            self._log(f"{me.card(mon.card_i).name} discards {me.card(energy_i).name}")
        for energy_i in dumped:
            if not is_boomerang_energy(me.card(energy_i)):
                continue
            if energy_i in me.discard:
                me.discard.remove(energy_i)
                mon.energy.append(energy_i)
                self._bump("boomerang_return")
                self._log("Boomerang Energy returns after the attack")

    def _is_walrein_line(self, card: Card) -> bool:
        return card.name.lower() in {"spheal", "sealeo", "walrein"}

    def _megaton_ready(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        attached = self._energy_pool(me, mon)
        atk = next((a for a in card.attacks if "megaton" in a.name.lower()), None)
        if atk is not None:
            return can_pay_energy(attached, atk.cost)
        if not self._is_walrein_line(card):
            return False
        return sum(1 for t in attached if t == "Water") >= 2

    def _walrein_can_ko(self, me: Player, foe: Player, mon: Pokemon) -> bool:
        if not foe.active:
            return False
        card = me.card(mon.card_i)
        if card.name.lower() != "walrein":
            return False
        attached = self._energy_pool(me, mon)
        foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
        for atk in card.attacks:
            if can_pay_energy(attached, atk.cost) and self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                return True
        return False

    def _expire_disabled_attacks(self, me: Player) -> None:
        if me.active:
            me.active.disabled_attack = None
        for mon in me.bench:
            mon.disabled_attack = None

    def _recycle_trainer_from_discard(self, me: Player) -> None:
        trainers = [
            i
            for i in me.discard
            if me.card(i).is_trainer and not self._cannot_leave_discard(me.card(i))
        ]
        if not trainers:
            return
        prefer = [
            "ultra ball",
            "poké ball",
            "poke ball",
            "energy search",
            "tulip",
            "surfer",
            "drayton",
            "energy switch",
        ]

        def rank(idx: int) -> int:
            name = me.card(idx).name.lower()
            return prefer.index(name) if name in prefer else 20

        card_i = min(trainers, key=rank)
        me.discard.remove(card_i)
        me.hand.append(card_i)
        self._bump("take_back")
        self._log(f"{me.name} Take Back finds {me.card(card_i).name}")

    def _disable_attack(self, foe: Player, attacker_name: str) -> None:
        if not foe.active:
            return
        card = foe.card(foe.active.card_i)
        if not card.attacks:
            return
        pick = max(card.attacks, key=lambda a: a.damage)
        foe.active.disabled_attack = pick.name
        self._bump("disable_attack")
        self._log(f"{attacker_name} Upper Hand locks {card.name}'s {pick.name}")

    def _coin_prevents_attack_damage(self, owner: Player, mon: Pokemon) -> bool:
        if self._abilities_suppressed(owner, mon):
            return False
        for abi in owner.card(mon.card_i).abilities:
            if any(e.get("kind") == "coin_prevent_attack_damage" for e in self._ability_effects(abi)):
                return self.rng.random() < 0.5
        return False

    def _recycle_energy_from_discard(self, me: Player, count: int = 2) -> None:
        fuels = [i for i in me.discard if me.card(i).is_energy]
        if not fuels:
            return

        def rank(idx: int) -> int:
            et = (me.card(idx).energy_type or me.card(idx).as_energy_type or "").lower()
            if et == "psychic":
                return 0
            if et == "darkness":
                return 1
            return 2

        fuels.sort(key=rank)
        taken = 0
        for card_i in fuels[: max(1, count)]:
            me.discard.remove(card_i)
            me.hand.append(card_i)
            taken += 1
        if taken:
            self._bump("into_the_deep", taken)
            self._log(f"{me.name} Into the Deep recovers {taken} Energy")

    def _g_nurturer_target(self, me: Player, foe: Player | None = None, who: str | None = None) -> tuple[Pokemon, int] | None:
        in_play = {me.card(m.card_i).name.lower(): m for m in me.in_play()}
        prefer = ["staraptor", "ledian", "staravia", "mismagius", "kilowattrel"]
        scored: list[tuple[int, Pokemon, int]] = []
        foe = foe or self.players["b" if me.name == "A" else "a"]
        who = who or ("a" if me.name == "A" else "b")
        for evo_i in me.deck:
            evo = me.card(evo_i)
            parent = (evo.evolves_from or "").lower()
            if not parent or parent not in in_play:
                continue
            if "mega clefable" in evo.name.lower():
                if not self._g_mega_evolve_ok(me, foe, who):
                    continue
                rank = 8
            else:
                rank = prefer.index(evo.name.lower()) if evo.name.lower() in prefer else 20
            scored.append((rank, in_play[parent], evo_i))
        if not scored:
            return None
        scored.sort()
        return scored[0][1], scored[0][2]

    def _evolve_from_deck(self, me: Player, foe: Player, who: str) -> None:
        hit = self._g_nurturer_target(me, foe, who)
        if hit is None:
            return
        target, evo_i = hit
        me.deck.remove(evo_i)
        me.hand.append(evo_i)
        self._do_evolve(me, target, evo_i)
        self._bump("expert_nurturer")
        self.rng.shuffle(me.deck)

    def _self_bench_damage(self, me: Player, amount: int) -> None:
        if amount <= 0 or not me.bench:
            return
        protect = {"clefairy", "munkidori", "flutter mane", "indeedee"}
        # Printed Tera rule: attack damage, including your own, does nothing on the Bench.
        open_bench = [m for m in me.bench if not self._benched_attack_damage_prevented(me, m)]
        pool = open_bench or me.bench
        dest = max(
            pool,
            key=lambda m: (
                0 if me.card(m.card_i).name.lower() in protect else 1,
                self._max_hp(me, m) - m.damage,
            ),
        )
        self._add_attack_damage(me, dest, amount, from_opponent=False)
        taken = 0 if self._benched_attack_damage_prevented(me, dest) else amount
        self._log(f"{me.card(dest.card_i).name} takes {taken} from own attack")

    def _move_opp_active_energy_to_bench(self, foe: Player) -> None:
        if not foe.active or not foe.active.energy or not foe.bench:
            return
        energy_i = foe.active.energy.pop()
        dest = min(foe.bench, key=lambda m: len(m.energy))
        dest.energy.append(energy_i)
        self._bump("jamming_wing")
        self._log(f"Jamming Wing moves energy onto {foe.card(dest.card_i).name}")

    def _plusle_mon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == "plusle":
                return mon
        return None

    def _plus_damage_attack(self, card: Card):
        for atk in card.attacks:
            if any(e.get("kind") == "damage_counter_bonus" for e in atk.effects) or atk.name.lower() == "plus damage":
                return atk
        return None

    def _g_plusle_kos(self, me: Player, foe: Player, mon: Pokemon, extra_energy: int = 0) -> bool:
        if not foe.active:
            return False
        atk = self._plus_damage_attack(me.card(mon.card_i))
        if atk is None:
            return False
        pool = self._energy_pool(me, mon) + (["Colorless"] * max(0, extra_energy))
        if not can_pay_energy(pool, atk.cost):
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        return self._raw_attack_damage(me, foe, mon, atk) >= hp > 0

    def _iron_boulder_mon(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == "iron boulder":
                return mon
        return None

    def _adjusted_horn(self, card: Card):
        for atk in card.attacks:
            if any(e.get("kind") == "require_equal_hands" for e in atk.effects):
                return atk
        return None

    def _g_horn_can_pay(self, me: Player, mon: Pokemon) -> bool:
        horn = self._adjusted_horn(me.card(mon.card_i))
        if horn is None:
            return False
        pool = self._energy_pool(me, mon)
        if can_pay_energy(pool, horn.cost):
            return True
        if me.energy_attached:
            return False
        for i in me.hand:
            extra = energy_provided(me.card(i))
            if extra and can_pay_energy(pool + extra, horn.cost):
                return True
        return False

    def _g_storm_would_ko(self, me: Player, foe: Player) -> bool:
        if not foe.active:
            return False
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        for mon in me.in_play():
            if not self._is_clefairy(me.card(mon.card_i)) or not self._can_pay_wonder_storm(me, mon):
                continue
            storm = next((a for a in me.card(mon.card_i).attacks if "wonder storm" in a.name.lower()), None)
            if storm and self._raw_attack_damage(me, foe, mon, storm) >= hp > 0:
                return True
        return False

    def _g_can_match_hands(self, me: Player, foe: Player) -> bool:
        need = len(foe.hand)
        have = len(me.hand)
        if have == need:
            return True
        names = [me.card(i).name.lower() for i in me.hand]
        if have > need:
            dump = names.count("potion") + names.count("energy switch")
            if "ultra ball" in names and len(me.hand) >= 3:
                dump += 2
            dump += sum(1 for i in me.hand if me.card(i).is_basic and me.card(i).name.lower() != "clefairy")
            if not me.energy_attached:
                dump += 1
            return have - dump <= need
        if any("iris" in n and "fighting spirit" in n for n in names) and need <= 6:
            return True
        nrg_disc = sum(1 for i in me.discard if me.card(i).is_energy)
        if "energy retrieval" in names and nrg_disc and have + 1 >= need:
            return True
        psychic_disc = sum(
            1
            for i in me.discard
            if (me.card(i).is_energy and (me.card(i).energy_type or "") == "Psychic")
            or (me.card(i).is_pokemon and me.card(i).types and me.card(i).types[0] == "Psychic")
        )
        if "tulip" in names and have - 1 + min(4, psychic_disc) >= need:
            return True
        if "drayton" in names and have + 1 >= need:
            return True
        return False

    def _g_wants_horn_swing(self, me: Player, foe: Player, who: str) -> bool:
        if self.strats[who].name != "g" or not foe.active:
            return False
        boulder = self._iron_boulder_mon(me)
        if boulder is None or not self._g_horn_can_pay(me, boulder):
            return False
        if self._g_storm_would_ko(me, foe):
            return False
        horn = self._adjusted_horn(me.card(boulder.card_i))
        if horn is None:
            return False
        dmg = self._raw_attack_damage(me, foe, boulder, horn, ignore_hand_gate=True)
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        if dmg <= 0:
            return False
        if me.active is boulder:
            return True
        if dmg >= hp > 0:
            return True
        if me.active and self._stance_prevents(
            me.card(me.active.card_i), foe.card(foe.active.card_i), foe, foe.active
        ):
            return True
        return False

    def _g_horn_attach(self, me: Player, foe: Player, who: str) -> bool:
        """Attach or skip for Adjusted Horn. True means this function handled the attach step."""
        boulder = self._iron_boulder_mon(me)
        if boulder is None:
            return False
        horn = self._adjusted_horn(me.card(boulder.card_i))
        if horn is None:
            return False
        payable = can_pay_energy(self._energy_pool(me, boulder), horn.cost)
        if not payable:
            if self._g_storm_would_ko(me, foe):
                return False
            energy_i = self._choose_energy_card(me, boulder, self.strats[who])
            if energy_i is None:
                return False
            me.hand.remove(energy_i)
            boulder.energy.append(energy_i)
            me.energy_attached = True
            src = me.card(energy_i)
            self._log(f"{me.name} attaches {src.name} as {src.as_energy_type} energy to {me.card(boulder.card_i).name}")
            if src.is_pokemon:
                self._bump("pokemon_as_energy")
            return True
        if not self._g_wants_horn_swing(me, foe, who):
            return False
        gap = len(me.hand) - len(foe.hand)
        if gap == 0:
            return True
        if gap != 1:
            return True
        energy_i = self._choose_energy_card(me, boulder, self.strats[who])
        if energy_i is None:
            return payable
        me.hand.remove(energy_i)
        boulder.energy.append(energy_i)
        me.energy_attached = True
        src = me.card(energy_i)
        self._log(f"{me.name} attaches {src.name} as {src.as_energy_type} energy to {me.card(boulder.card_i).name}")
        if src.is_pokemon:
            self._bump("pokemon_as_energy")
        return True

    def _g_horn_trainer_score(self, me: Player, foe: Player, who: str, card_i: int) -> float:
        pending = 0
        boulder = self._iron_boulder_mon(me)
        if boulder is not None:
            horn = self._adjusted_horn(me.card(boulder.card_i))
            payable = horn is not None and can_pay_energy(self._energy_pool(me, boulder), horn.cost)
            if not payable and not me.energy_attached:
                pending = 1
            elif payable and not me.energy_attached and len(me.hand) - 1 == len(foe.hand):
                pending = 1
        target = len(foe.hand)
        before = abs(len(me.hand) - pending - target)
        after_hand = self._g_horn_hand_after_trainer(me, foe, who, card_i)
        if after_hand is None:
            return -8
        after = abs(after_hand - pending - target)
        if before == 0 and after > 0:
            return -30
        if after < before:
            return 18
        if after > before:
            return -22
        return 0

    def _g_horn_hand_after_trainer(self, me: Player, foe: Player, who: str, card_i: int) -> int | None:
        card = me.card(card_i)
        name = card.name.lower()
        h = len(me.hand) - 1
        if name == "potion":
            return h
        if name == "energy switch":
            return h
        if name == "energy search":
            return h + 1 if any(is_basic_energy(me.card(i), pokemon_as_energy=self.rules.pokemon_as_energy) for i in me.deck) else h
        if name in {"trekking shoes"}:
            return h + 1 if me.deck else h
        if name == "energy retrieval":
            n = min(2, sum(1 for i in me.discard if me.card(i).is_energy))
            return h + n
        if name == "tulip":
            n = min(
                4,
                sum(
                    1
                    for i in me.discard
                    if (me.card(i).is_energy and (me.card(i).energy_type or "") == "Psychic")
                    or (me.card(i).is_pokemon and me.card(i).types and me.card(i).types[0] == "Psychic")
                ),
            )
            return h + n
        if name == "ultra ball":
            if h < 2:
                return None
            return h - 2 + 1
        if name == "surfer":
            if me.active and me.card(me.active.card_i).name.lower() == "iron boulder":
                return None
            return 5 if h < 5 else h
        if "iris" in name and "fighting spirit" in name:
            after_disc = h - 1
            return 6 if after_disc < 6 else after_disc
        if name == "drayton":
            return h + 1
        if name in {"poké ball", "poke ball"}:
            return h + 1
        return h

    def _g_play_trainer_i(self, me: Player, foe: Player, who: str, found: int) -> bool:
        card = me.card(found)
        if card.is_supporter:
            if me.supporter_used or not self._can_play_supporter(who):
                return False
            me.supporter_used = True
        if card.is_item and me.item_lock:
            return False
        me.hand.remove(found)
        if card.name.lower() not in {"ultra ball"}:
            me.discard.append(found)
        self._resolve_trainer(me, foe, card, who=who, card_i=found)
        self._log(f"{me.name} plays {card.name} (horn match)")
        return True

    def _g_horn_dump_one(self, me: Player, foe: Player, who: str) -> bool:
        prefer = ("potion", "energy switch", "ultra ball")
        names = {i: me.card(i).name.lower() for i in me.hand}
        for want in prefer:
            if want == "ultra ball" and len(me.hand) < 3:
                continue
            hit = next((i for i, n in names.items() if n == want), None)
            if hit is not None:
                return self._g_play_trainer_i(me, foe, who, hit)
        protect = {n.lower() for n in self.strats[who].protect}
        for i in list(me.hand):
            card = me.card(i)
            if not card.is_basic or card.name.lower() in protect:
                continue
            if len(me.bench) >= self._bench_limit(me):
                break
            me.hand.remove(i)
            me.bench.append(Pokemon(card_i=i, played_turn=self.turn))
            self._bump(f"saw_play:{card.name}")
            self._log(f"{me.name} benches {card.name} (horn dump)")
            return True
        return False

    def _g_horn_draw_toward(self, me: Player, foe: Player, who: str, target: int) -> bool:
        names = {i: me.card(i).name.lower() for i in me.hand}
        gap = target - len(me.hand)
        if gap <= 0:
            return False
        if target <= 6:
            iris = next((i for i, n in names.items() if "iris" in n and "fighting spirit" in n), None)
            if iris is not None and len(me.hand) >= 2:
                return self._g_play_trainer_i(me, foe, who, iris)
        if gap == 1:
            retr = next((i for i, n in names.items() if n == "energy retrieval"), None)
            if retr is not None and any(me.card(i).is_energy for i in me.discard):
                return self._g_play_trainer_i(me, foe, who, retr)
        tulip = next((i for i, n in names.items() if n == "tulip"), None)
        if tulip is not None:
            return self._g_play_trainer_i(me, foe, who, tulip)
        drayton = next((i for i, n in names.items() if n == "drayton"), None)
        if drayton is not None:
            return self._g_play_trainer_i(me, foe, who, drayton)
        return False

    def _g_match_horn_hands(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or me.card(me.active.card_i).name.lower() != "iron boulder":
            return
        if not self._g_horn_can_pay(me, me.active):
            return
        target = len(foe.hand)
        for _ in range(8):
            gap = len(me.hand) - target
            if gap == 0:
                self._bump("horn_match")
                return
            if gap > 0:
                if not self._g_horn_dump_one(me, foe, who):
                    return
                continue
            if not self._g_horn_draw_toward(me, foe, who, target):
                return
        if len(me.hand) == target:
            self._bump("horn_match")

    def _g_best_hit(self, me: Player, foe: Player, mon: Pokemon) -> tuple[bool, int]:
        if not foe.active:
            return False, 0
        hp = self._max_hp(foe, foe.active) - foe.active.damage
        attached = self._energy_pool(me, mon)
        locked = mon.disabled_attack
        best = 0
        ko = False
        for atk in me.card(mon.card_i).attacks:
            if atk.name == locked or not can_pay_energy(attached, atk.cost):
                continue
            gate = any(e.get("kind") == "require_equal_hands" for e in atk.effects)
            dmg = self._raw_attack_damage(
                me,
                foe,
                mon,
                atk,
                ignore_hand_gate=bool(gate and self._g_can_match_hands(me, foe)),
            )
            if gate and not self._g_can_match_hands(me, foe):
                dmg = 0
            best = max(best, dmg)
            if dmg >= hp > 0:
                ko = True
        return ko, best

    def _g_wants_flutter_shutoff(self, foe: Player) -> bool:
        if not foe.active:
            return False
        return bool(foe.card(foe.active.card_i).abilities)

    def _g_incoming_idx(self, me: Player, who: str) -> int | None:
        foe = self.players["b" if who == "a" else "a"]
        if not me.active or not me.bench:
            return None
        active_ko, _active_dmg = self._g_best_hit(me, foe, me.active)
        best_ko: int | None = None
        best_ko_dmg = -1
        for idx, mon in enumerate(me.bench):
            ko, dmg = self._g_best_hit(me, foe, mon)
            if ko and dmg > best_ko_dmg:
                best_ko = idx
                best_ko_dmg = dmg
        if best_ko is not None and not active_ko:
            return best_ko
        if active_ko:
            return None
        unused_party = (
            self._is_clefairy(me.card(me.active.card_i))
            and not me.active.ability_used
            and any(self._is_clefairy(me.card(m.card_i)) for m in me.bench)
            and not self._abilities_suppressed(me, me.active)
        )
        if self._g_wants_horn_swing(me, foe, who):
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() != "iron boulder":
                    continue
                horn = self._adjusted_horn(me.card(mon.card_i))
                kos = False
                if horn is not None:
                    dmg = self._raw_attack_damage(me, foe, mon, horn, ignore_hand_gate=True)
                    kos = dmg >= (self._max_hp(foe, foe.active) - foe.active.damage) > 0
                stance = self._stance_prevents(
                    me.card(me.active.card_i), foe.card(foe.active.card_i), foe, foe.active
                )
                if unused_party and not kos and not stance:
                    break
                return idx
        if unused_party:
            return None
        storm: list[tuple[int, int]] = []
        for idx, mon in enumerate(me.bench):
            if self._is_clefairy(me.card(mon.card_i)) and self._can_pay_wonder_storm(me, mon):
                storm.append((self._psychic_on(me, mon) + len(mon.energy), idx))
        if storm:
            storm.sort(reverse=True)
            if not self._can_pay_wonder_storm(me, me.active):
                return storm[0][1]
            active_fuel = self._psychic_on(me, me.active) + len(me.active.energy)
            if storm[0][0] > active_fuel + 1:
                return storm[0][1]
        if (
            not self._colorless_weakness_on(foe)
            and not self._g_best_hit(me, foe, me.active)[0]
        ):
            follow = any(
                me.card(m.card_i).name.lower() in {"tornadus", "staraptor", "hop's cramorant", "oranguru"}
                for m in me.in_play()
            )
            if follow:
                for idx, mon in enumerate(me.bench):
                    if me.card(mon.card_i).name.lower() != "oranguru":
                        continue
                    if can_pay_energy(self._energy_pool(me, mon), ["Colorless"]):
                        return idx
        if self._colorless_weakness_on(foe):
            best_idx = None
            best_dmg = -1
            active_dmg = self._g_best_hit(me, foe, me.active)[1]
            for idx, mon in enumerate(me.bench):
                if "Colorless" not in (me.card(mon.card_i).types or []):
                    continue
                _ko, dmg = self._g_best_hit(me, foe, mon)
                if dmg > best_dmg:
                    best_dmg = dmg
                    best_idx = idx
            if best_idx is not None and best_dmg > active_dmg + 20:
                return best_idx
        if self._g_wants_flutter_shutoff(foe) and me.card(me.active.card_i).name.lower() != "flutter mane":
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() == "flutter mane":
                    return idx
        return None

    def _retreat_g(self, me: Player, foe: Player, who: str) -> None:
        idx = self._g_incoming_idx(me, who)
        if idx is None:
            return
        incoming = me.bench[idx]
        ko, _dmg = self._g_best_hit(me, foe, incoming)
        cost = self._retreat_cost(me, me.active)
        incoming_name = me.card(incoming.card_i).name.lower()
        setup = incoming_name == "oranguru" and not self._colorless_weakness_on(foe)
        colorless_swing = self._colorless_weakness_on(foe) and "Colorless" in (
            me.card(incoming.card_i).types or []
        )
        if ko or cost == 0 or setup or colorless_swing:
            self._swap_to_bench(me, who, idx, allow_paid=True)
            return
        if cost >= 2:
            return
        self._swap_to_bench(me, who, idx, allow_paid=True)

    def _energy_attack_blocked(self, me: Player, who: str) -> bool:
        if not me.active:
            return False
        cap = self.energy_attack_lock.get(who)
        if cap is None:
            return False
        return len(me.active.energy) <= cap

    def _is_shock_chipper(self, card: Card) -> bool:
        return any(atk.damage >= 20 and "paralyze" in (atk.text or "").lower() for atk in card.attacks)

    def _shock_chip_ready(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        attached = self._energy_pool(me, mon)
        return any(
            can_pay_energy(attached, atk.cost) and atk.damage >= 20 and "paralyze" in (atk.text or "").lower()
            for atk in card.attacks
        )

    def _roselia_can_scent(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        if not self._is_roselia(card):
            return False
        atk = next((a for a in card.attacks if "soothing scent" in a.name.lower()), None)
        return atk is not None and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _spinarak_can_sting(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        if not self._is_spinarak(card):
            return False
        atk = next((a for a in card.attacks if "poison sting" in a.name.lower()), None)
        return atk is not None and can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _shock_hand_has_type(self, me: Player, energy_type: str, who: str) -> bool:
        strat = self.strats[who]
        for i in me.hand:
            card = me.card(i)
            if (card.as_energy_type or "") != energy_type:
                continue
            if card.is_energy:
                return True
            if card.is_pokemon and not self._is_protected_from_energy(me, card, strat):
                return True
        return False

    def _shock_energy_target(self, me: Player) -> Pokemon:
        """Pay Thunder Shock, then Walrein's Water, then Poison Sting, then Soothing Scent, then Plusle."""
        assert me.active
        who = "a" if me.name == "A" else "b"
        if self._is_shock_chipper(me.card(me.active.card_i)) and not self._shock_chip_ready(me, me.active):
            pool = self._energy_pool(me, me.active)
            if self._shock_hand_has_type(me, "Lightning", who) or (
                "Lightning" in pool and any(me.card(i).is_energy or me.card(i).is_pokemon for i in me.hand)
            ):
                return me.active
        walreins = [m for m in me.in_play() if self._is_walrein_line(me.card(m.card_i)) and not self._megaton_ready(me, m)]
        if walreins and self._shock_hand_has_type(me, "Water", who):
            return walreins[0]
        if self._is_spinarak(me.card(me.active.card_i)) and not self._spinarak_can_sting(me, me.active):
            return me.active
        if self._is_roselia(me.card(me.active.card_i)) and not self._roselia_can_scent(me, me.active):
            return me.active
        for mon in me.bench:
            if self._is_shock_chipper(me.card(mon.card_i)) and not self._shock_chip_ready(me, mon):
                if self._shock_hand_has_type(me, "Lightning", who):
                    return mon
        bugs = [m for m in me.in_play() if self._is_spinarak(me.card(m.card_i)) and not self._spinarak_can_sting(me, m)]
        if bugs:
            return bugs[0]
        for mon in me.bench:
            if self._is_shock_chipper(me.card(mon.card_i)) and not self._shock_chip_ready(me, mon):
                return mon
        roses = [m for m in me.in_play() if self._is_roselia(me.card(m.card_i)) and not self._roselia_can_scent(me, m)]
        if roses:
            return roses[0]
        if walreins:
            return walreins[0]
        for mon in me.bench:
            if me.card(mon.card_i).name.lower() == "plusle":
                if not can_pay_energy(self._energy_pool(me, mon), ["Colorless", "Colorless"]):
                    return mon
        return me.active

    def _retreat_shock(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        if foe.active:
            foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
            for idx, mon in enumerate(me.bench):
                if self._walrein_can_ko(me, foe, mon):
                    self._do_retreat_into(me, idx)
                    return
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() != "plusle":
                    continue
                for atk in me.card(mon.card_i).attacks:
                    if not can_pay_energy(self._energy_pool(me, mon), atk.cost):
                        continue
                    if self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                        self._do_retreat_into(me, idx)
                        return
        if self._walrein_can_ko(me, foe, me.active):
            return
        if self._shock_chip_ready(me, me.active):
            return
        poisoned = bool(foe.active and foe.active.status & ST_POISONED)
        if self._spinarak_can_sting(me, me.active) and not poisoned:
            for idx, mon in enumerate(me.bench):
                if self._shock_chip_ready(me, mon):
                    self._do_retreat_into(me, idx)
                    return
            return
        if self._roselia_can_scent(me, me.active):
            for idx, mon in enumerate(me.bench):
                if self._shock_chip_ready(me, mon):
                    self._do_retreat_into(me, idx)
                    return
            return
        for idx, mon in enumerate(me.bench):
            if self._shock_chip_ready(me, mon):
                self._do_retreat_into(me, idx)
                return
        for idx, mon in enumerate(me.bench):
            if self._spinarak_can_sting(me, mon) and not poisoned:
                self._do_retreat_into(me, idx)
                return
        for idx, mon in enumerate(me.bench):
            if self._roselia_can_scent(me, mon):
                self._do_retreat_into(me, idx)
                return

    def _orthworm_can_ko(self, me: Player, foe: Player, mon: Pokemon) -> bool:
        if not foe.active:
            return False
        card = me.card(mon.card_i)
        if not self._is_orthworm(card):
            return False
        attached = self._energy_pool(me, mon)
        foe_hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
        for atk in card.attacks:
            if can_pay_energy(attached, atk.cost) and self._effective_damage_for(me, foe, mon, atk) >= foe_hp > 0:
                return True
        return False

    def _retreat_invisible(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        active = me.card(me.active.card_i)
        # Swing with Orthworm only when it KOs; otherwise stay on Mime.
        if self._is_mr_mime(active):
            for idx, mon in enumerate(me.bench):
                if self._orthworm_can_ko(me, foe, mon):
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        self._bump("mime_swing")
                    return
            return
        if self._is_orthworm(active):
            if self._orthworm_can_ko(me, foe, me.active):
                return
            for idx, mon in enumerate(me.bench):
                if self._is_mr_mime(me.card(mon.card_i)):
                    if self._swap_to_bench(me, who, idx, allow_paid=True):
                        self._bump("mime_restore")
                    return
            return
        for idx, mon in enumerate(me.bench):
            if self._is_mr_mime(me.card(mon.card_i)):
                self._swap_to_bench(me, who, idx, allow_paid=True)
                return

    def _retreat_crunch(self, me: Player, who: str) -> None:
        if not me.active or self._is_orthworm(me.card(me.active.card_i)):
            return
        for idx, mon in enumerate(me.bench):
            if self._is_orthworm(me.card(mon.card_i)):
                self._do_retreat_into(me, idx)
                return

    def _aura_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        line = {"riolu", "mega lucario ex", "hariyama", "makuhita"}

        def needs(mon: Pokemon) -> int:
            card = me.card(mon.card_i)
            name = card.name.lower()
            if name not in line and "lucario" not in name:
                return 0
            # Mega Brave is [F][F] and the energy stays on the Mega Evolution.
            # Confront is [F][F]. Wild Press is [F][F][F].
            if name == "hariyama":
                want = 3
            elif name == "makuhita" or name == "riolu" or "mega lucario" in name:
                want = 2
            else:
                want = 1
            return max(0, want - len(mon.energy))

        if needs(me.active):
            return me.active
        hungry = [m for m in me.bench if needs(m)]
        if hungry:
            return min(hungry, key=lambda m: len(m.energy))
        return me.active

    def _aura_attack_score(self, me: Player, foe: Player, mon: Pokemon) -> int:
        best = 0
        for atk in me.card(mon.card_i).attacks:
            if not can_pay_energy(self._energy_pool(me, mon), atk.cost):
                continue
            best = max(best, self._effective_damage_for(me, foe, mon, atk))
        return best

    def _aura_best_bench_idx(self, me: Player, foe: Player) -> int | None:
        if not me.bench:
            return None
        active_score = self._aura_attack_score(me, foe, me.active) if me.active else 0
        best_i = None
        best = active_score
        for idx, mon in enumerate(me.bench):
            score = self._aura_attack_score(me, foe, mon)
            name = me.card(mon.card_i).name.lower()
            if "mega lucario" in name:
                score += 5
            if score > best:
                best = score
                best_i = idx
        return best_i

    def _retreat_aura(self, me: Player, foe: Player) -> None:
        idx = self._aura_best_bench_idx(me, foe)
        if idx is None:
            return
        cost = self._retreat_cost(me, me.active)
        if len(me.active.energy) < cost:
            return
        self._do_retreat_into(me, idx)

    def _aura_bench_wants_energy(self, me: Player) -> bool:
        from app.engine.effects import is_basic_energy

        fuels = [
            i
            for i in me.discard
            if is_basic_energy(me.card(i)) and self._is_type_energy_card(me.card(i), "Fighting")
        ]
        if not fuels:
            return False
        for mon in me.bench:
            name = me.card(mon.card_i).name.lower()
            if name == "hariyama":
                want = 3
            elif name in {"riolu", "makuhita"} or "lucario" in name:
                want = 2
            else:
                continue
            if len(mon.energy) < want:
                return True
        return False

    def _aura_trainer_score(self, me: Player, foe: Player, name: str) -> float:
        have = {me.card(m.card_i).name.lower() for m in me.in_play()}
        have |= {me.card(i).name.lower() for i in me.hand}
        if name == "fighting gong":
            if "riolu" not in have and "mega lucario ex" not in have:
                return 18
            if not any(self._is_type_energy_card(me.card(i), "Fighting") and me.card(i).is_energy for i in me.hand):
                return 14
            if "lunatone" not in have or "solrock" not in have:
                return 12
            return 4
        if name == "premium power pro":
            if any("mega lucario" in me.card(m.card_i).name.lower() for m in me.in_play()):
                return 16
            return -6
        if name == "gravity mountain":
            if self.stadium_name == "Gravity Mountain":
                return -8
            if foe.active and (foe.card(foe.active.card_i).stage or "").lower().replace(" ", "") == "stage2":
                return 14
            if any((foe.card(m.card_i).stage or "").lower().replace(" ", "") == "stage2" for m in foe.in_play()):
                return 10
            return 1
        if name == "wally's compassion":
            for mon in me.in_play():
                if "mega lucario" in me.card(mon.card_i).name.lower() and mon.damage > 0:
                    return 14
            return -8
        if name == "team rocket's petrel":
            return 8 if "boss's orders" not in have else 2
        if name == "air balloon":
            if me.active and self._retreat_cost(me, me.active) >= 2 and me.bench:
                return 11
            return 2
        return 0

    def _attach_typed_energy_from_discard(
        self, me: Player, energy_type: str, count: int, bench_only: bool = True
    ) -> None:
        from app.engine.effects import is_basic_energy

        fuels = [
            i
            for i in me.discard
            if is_basic_energy(me.card(i)) and self._is_type_energy_card(me.card(i), energy_type)
        ][:count]
        targets = list(me.bench if bench_only else me.in_play())
        if not fuels or not targets:
            return

        def rank(mon: Pokemon) -> tuple:
            name = me.card(mon.card_i).name.lower()
            pri = 0 if "lucario" in name or name == "riolu" else 1 if name in {"hariyama", "makuhita"} else 2
            return (pri, len(mon.energy))

        for i in fuels:
            target = min(targets, key=rank)
            me.discard.remove(i)
            target.energy.append(i)
            self._bump("aura_jab_attach")
        self._log(f"{me.name} attaches {len(fuels)} {energy_type} Energy from discard")

    def _search_fighting_basic(self, me: Player, who: str) -> None:
        have = {me.card(m.card_i).name.lower() for m in me.in_play()}
        have |= {me.card(i).name.lower() for i in me.hand}
        if "riolu" not in have:
            found = self._search(me, lambda c: c.is_basic and c.is_pokemon and "Fighting" in (c.types or []) and c.name.lower() == "riolu", prefer=["Riolu"], source="fighting gong")
        elif not any(me.card(i).is_energy and self._is_type_energy_card(me.card(i), "Fighting") for i in me.hand):
            found = self._search(
                me,
                lambda c: c.is_energy and self._is_type_energy_card(c, "Fighting"),
                prefer=["Fighting Energy"],
                source="fighting gong",
            )
        else:
            prefer = [n for n in ("Lunatone", "Solrock", "Makuhita", "Riolu") if n.lower() not in have]
            found = self._search(
                me,
                lambda c: (c.is_energy and self._is_type_energy_card(c, "Fighting"))
                or (c.is_basic and c.is_pokemon and "Fighting" in (c.types or [])),
                prefer=prefer or ["Fighting Energy", "Lunatone", "Solrock", "Makuhita", "Riolu"],
                source="fighting gong",
            )
        if found is not None:
            self._bump("fighting_gong")

    def _mew_arven_score(self, me: Player, foe: Player) -> float:
        """Mew list's Arven score: the base 6 plus the bonuses the picker adds."""
        score = 6.0
        if self._mew_wants_max_potion_tutor(me):
            score += 20
        if self._mew_wants_balloon_tutor(me):
            score += 12
        if self._mew_arven_prevents_ko(me, foe):
            score += 40
        return score

    def _mew_tool_stops_ko(self, me: Player, foe: Player, card: Card) -> bool:
        """This HP tool on the Active Mew ex leaves it short of the next-turn Knock Out."""
        mon = me.active
        if mon is None or mon.tool is not None or not mon.energy:
            return False
        if me.card(mon.card_i).name.lower() != "mew ex":
            return False
        if not self._ko_next_turn(foe, me):
            return False
        bonus = self._printed_hp_bonus(card, True)
        if bonus <= 0:
            return False
        remaining = self._max_hp(me, mon) - mon.damage
        return self._next_turn_damage(foe, me) < remaining + bonus

    def _mew_stadium_score(self, me: Player, card: Card) -> float:
        """The score _pick_trainer gives this Stadium once it is in hand.

        A Bench-raising Stadium is read from its printed sentence. Area Zero Underdepths
        and Battle Cage use the same numbers as those branches. Zero means this list
        has no play for that Stadium.
        """
        if (card.trainer_kind or "").lower() != "stadium":
            return 0.0
        name = card.name.lower()
        if self._bench_raise_effect(parse_ability_effects(card.text or "")) is not None:
            return 30.0 if self._mew_bench_raise_gain(me, card) >= 1 else -20.0
        if name == "area zero underdepths":
            if (self.stadium_name or "").lower() == "area zero underdepths":
                return -20.0
            if self._player_has_tera(me) and self._mew_burst_ready(me, holding=True):
                return 32.0
            return -20.0
        if name == "battle cage":
            if self.stadium_name == "Battle Cage":
                return -6.0
            if self._mew_keep_area_zero(me) or self._mew_keep_bench_raise(me):
                return -30.0
            return 22.0 if self._facing_phantom(me) else 15.0
        return 0.0

    def _mew_bench_basic_waiting(self, me: Player, max_hp: int | None) -> bool:
        """A Basic in the deck that can be benched, and that is within max_hp when one is printed."""
        if len(me.bench) >= self._bench_limit(me):
            return False
        for card_i in me.deck:
            card = me.card(card_i)
            if not card.is_basic or (card.hp or 0) <= 0:
                continue
            if max_hp is not None and (card.hp or 0) > max_hp:
                continue
            if self._bench_room_for(me, card):
                return True
        return False

    def _mew_junk_recovery(self, me: Player) -> tuple[int | None, bool]:
        """Rescue Carrier's printed HP cap, and whether a Night Stretcher is still available.

        Both are read from cards still in the deck, hand, or discard. The cap is the
        number in that Carrier's sentence.
        """
        carrier_hp: int | None = None
        stretcher = False
        for card_i in (*me.hand, *me.deck, *me.discard):
            card = me.card(card_i)
            name = card.name.lower()
            if name == "night stretcher":
                stretcher = True
            if name == "rescue carrier" and carrier_hp is None:
                spec = next(
                    (e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "rescue_carrier"),
                    None,
                )
                if spec is not None:
                    carrier_hp = int(spec.get("max_hp") or 0)
        return carrier_hp, stretcher

    def _mew_junk_fodder(self, me: Player) -> list[int]:
        """Pokémon in hand that Junk Arm can discard and a recovery card can take back.

        Rescue Carrier's printed HP comes first. Any other Pokémon is next, and only
        when a Night Stretcher remains. A Mew ex is last, and only while another
        Mew ex remains in play or in the hand.
        """
        carrier_hp, stretcher = self._mew_junk_recovery(me)
        mews_play = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "mew ex")
        mews_hand = sum(1 for card_i in me.hand if me.card(card_i).name.lower() == "mew ex")
        mew_discards = 0
        ranked: list[tuple[int, int, str, int]] = []
        for card_i in list(me.hand):
            card = me.card(card_i)
            if not card.is_pokemon:
                continue
            hp = card.hp or 0
            if hp <= 0:
                continue
            name = card.name.lower()
            if name == "mew ex":
                if not stretcher or mews_play + mews_hand - mew_discards <= 1:
                    continue
                mew_discards += 1
                ranked.append((2, hp, name, card_i))
                continue
            if carrier_hp is not None and hp <= carrier_hp:
                ranked.append((0, hp, name, card_i))
            elif stretcher:
                ranked.append((1, hp, name, card_i))
        ranked.sort()
        return [card_i for *_rest, card_i in ranked]

    def _mew_junk_plan(self, me: Player, foe: Player) -> tuple[float, str] | None:
        """The Trainer Junk Arm would take, when the hand can pay its printed discard."""
        arm = next((me.card(i) for i in me.hand if me.card(i).name.lower() == "junk arm"), None)
        if arm is None:
            return None
        spec = next((e for e in parse_trainer_effects(arm.text or "") if e.get("kind") == "junk_arm"), None)
        if spec is None:
            return None
        need = int(spec.get("discard") or 0)
        forbid = {"junk arm"} if spec.get("exclude_self") else set()
        collapse = self._mew_petrel_collapse(
            me, foe, source=list(me.discard), from_discard=True, forbid=forbid
        )
        if collapse is None or len(self._mew_junk_fodder(me)) < need:
            return None
        return collapse

    def _mew_junk_arm(self, me: Player, who: str, discard_n: int, exclude_self: bool) -> None:
        """Printed Junk Arm: discard N cards, then a Trainer from discard, never Junk Arm itself."""
        foe = self.players["b" if who == "a" else "a"]
        forbid = {"junk arm"} if exclude_self else set()
        collapse = self._mew_petrel_collapse(
            me, foe, source=list(me.discard), from_discard=True, forbid=forbid, played="junk"
        )
        fodder = self._mew_junk_fodder(me)
        if collapse is None or len(fodder) < discard_n or discard_n <= 0:
            self._bump("junk_arm_fail")
            return
        for card_i in fodder[:discard_n]:
            me.hand.remove(card_i)
            me.discard.append(card_i)
        want = collapse[1]
        found = next(
            (
                card_i
                for card_i in me.discard
                if me.card(card_i).is_trainer
                and me.card(card_i).name.lower() == want
                and not (exclude_self and me.card(card_i).name.lower() == "junk arm")
                and not self._cannot_leave_discard(me.card(card_i))
            ),
            None,
        )
        if found is None:
            self._bump("junk_arm_miss")
            return
        me.discard.remove(found)
        me.hand.append(found)
        found_name = me.card(found).name
        self._bump("junk_arm")
        self._bump(f"junk_arm_into:{found_name}")
        self._log(f"{me.name} Junk Arm takes {found_name}")

    def _junk_arm_discard_count(self, me: Player) -> int:
        """Printed Junk Arm discard, read from the card in hand or discard."""
        for i in (*me.hand, *me.discard):
            card = me.card(i)
            if card.name.lower() != "junk arm":
                continue
            spec = next((e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "junk_arm"), None)
            if spec is not None:
                return int(spec.get("discard") or 0)
        return 0

    def _mew_petrel_collapse(
        self,
        me: Player,
        foe: Player,
        *,
        source: list[int] | None = None,
        from_discard: bool = False,
        forbid: set[str] | None = None,
        played: str | None = None,
    ) -> tuple[float, str] | None:
        """The Trainer Petrel collapses into, and the score for playing Petrel to get it.

        Printed Petrel takes any Trainer from the deck. The same _play_trainers loop
        then plays an Item, a Tool, or a Stadium. A Supporter cannot be played on
        this turn, so it scores below those. A Stadium uses _mew_stadium_score, the
        same number _pick_trainer would give that card once it is in hand. Arven,
        already in hand, keeps an Item or Tool it can fetch, because it takes a
        second card as well. Arven cannot fetch a Stadium, and cannot fetch a card
        that is already in the discard. Boss's Orders, already in hand, keeps the gust.
        """
        hand = {me.card(i).name.lower() for i in me.hand}
        blocked = forbid or set()
        by_name: dict[str, Card] = {}
        for card_i in me.deck if source is None else source:
            card = me.card(card_i)
            name = card.name.lower()
            if name in blocked or not card.is_trainer:
                continue
            by_name.setdefault(name, card)
        if not by_name:
            return None
        arven_score = self._mew_arven_score(me, foe) if "arven" in hand else 0.0
        gust_score = float(self._mew_gust_score(me, foe))
        open_mew = any(
            mon.tool is None and me.card(mon.card_i).name.lower() == "mew ex" for mon in me.in_play()
        )
        order = (
            "counter catcher",
            "max potion",
            "hero's cape",
            "bravery charm",
            "buddy-buddy poffin",
            "buddy buddy poffin",
            "rescue carrier",
            "sky field",
            "area zero underdepths",
            "battle cage",
            "bursting balloon",
            "night stretcher",
            "nest ball",
            "boss's orders",
            "penny",
            "arven",
            "colress",
            "iono",
            "professor's research",
        )
        options: list[tuple[float, int, str]] = []

        def offer(card: Card, raw: float) -> None:
            name = card.name.lower()
            if name in hand:
                return
            score = float(raw)
            if me.item_lock and (card.is_item or self._is_tool_card(card)):
                # Held until the lock ends. A Stadium that can be played now stays above this.
                score = min(score, 9.0)
            if name == "counter catcher" and "boss's orders" in hand:
                score = min(score, gust_score - 1)
            # Arven searches the deck. A Trainer already in the discard is Junk Arm's card.
            if not from_discard and name == "counter catcher" and "arven" in hand and arven_score > score:
                score = min(score, arven_score - 1)
            elif not from_discard and "arven" in hand and name != "counter catcher" and (
                card.is_supporter or card.is_item or self._is_tool_card(card)
            ):
                score = min(score, arven_score - 1)
            if score <= 0:
                return
            options.append((score, order.index(name) if name in order else len(order), name))

        catcher = by_name.get("counter catcher")
        if catcher is not None and len(me.prizes) > len(foe.prizes) and gust_score > 0:
            offer(catcher, gust_score + 2)
        potion = by_name.get("max potion")
        if potion is not None and self._mew_wants_max_potion_tutor(me):
            active_hurt = me.active is not None and me.active in self._damaged_mews(me)
            offer(potion, 30 if active_hurt else 24)
        if open_mew:
            cape = by_name.get("hero's cape")
            if cape is not None:
                offer(cape, 46 if self._mew_tool_stops_ko(me, foe, cape) else 26)
            charm = by_name.get("bravery charm")
            if charm is not None:
                offer(charm, 46 if self._mew_tool_stops_ko(me, foe, charm) else 16)
        for key in ("buddy-buddy poffin", "buddy buddy poffin"):
            poffin = by_name.get(key)
            if poffin is None:
                continue
            text = (poffin.text or "").lower().replace("pokémon", "pokemon")
            cap = re.search(r"(\d+) hp or less", text)
            if cap and self._mew_bench_basic_waiting(me, int(cap.group(1))):
                offer(poffin, 25)
            break
        carrier = by_name.get("rescue carrier")
        if carrier is not None:
            spec = next(
                (e for e in parse_trainer_effects(carrier.text or "") if e.get("kind") == "rescue_carrier"),
                None,
            )
            if spec is not None:
                eligible = self._rescue_carrier_targets(me, int(spec.get("max_hp") or 0))
                need = int(spec.get("count") or 0)
                if len(eligible) >= need >= 2:
                    offer(carrier, 22)
                elif eligible:
                    offer(carrier, 12)
        for card in by_name.values():
            if (card.trainer_kind or "").lower() != "stadium":
                continue
            stadium_score = self._mew_stadium_score(me, card)
            if stadium_score > 0:
                offer(card, stadium_score)
        balloon = by_name.get("bursting balloon")
        if balloon is not None and (
            self._mew_wants_balloon_tutor(me)
            or (from_discard and self._bare_babies(me) and "bursting balloon" not in hand)
        ):
            offer(balloon, 18)
        stretcher = by_name.get("night stretcher")
        if stretcher is not None:
            if any(me.card(i).is_pokemon for i in me.discard):
                offer(stretcher, 18)
            elif any(is_basic_energy(me.card(i)) for i in me.discard):
                offer(stretcher, 6)
        nest = by_name.get("nest ball")
        if nest is not None and self._mew_bench_basic_waiting(me, None):
            in_play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
            missing_ace = any(name not in in_play and name not in hand for name in ("mew ex", "igglybuff"))
            offer(nest, 10 if missing_ace else 3)
        catcher_now = (
            catcher is not None
            and "counter catcher" not in hand
            and len(me.prizes) > len(foe.prizes)
            and gust_score > 0
        )
        boss = by_name.get("boss's orders")
        if boss is not None and gust_score > 0 and "counter catcher" not in hand and not catcher_now:
            offer(boss, 9 if gust_score >= 48 else 8)
        penny = by_name.get("penny")
        if penny is not None and me.active is not None and me.card(me.active.card_i).name.lower() == "manaphy":
            offer(penny, 9)
        arven = by_name.get("arven")
        if arven is not None and "arven" not in hand:
            mew_waiting = any(me.card(i).name.lower() == "mew ex" for i in (*me.hand, *me.deck))
            cape_later = (not open_mew) and mew_waiting and (
                "hero's cape" in by_name or "bravery charm" in by_name
            )
            if cape_later or self._mew_wants_balloon_tutor(me) or self._mew_wants_max_potion_tutor(me):
                offer(arven, 7.5)
        iono = by_name.get("iono")
        # The Supporter waits until next turn and is not shuffled back in.
        # Petrel or Junk Arm leaves with its discard cost. A second Petrel stays.
        # The draw happens only when a card is left after Iono comes out of the deck.
        if from_discard:
            arm_pending = played != "junk" and any(me.card(i).name.lower() == "junk arm" for i in me.hand)
            leaving = self._junk_arm_discard_count(me) + (1 if arm_pending else 0)
            cards_left = len(me.deck)
        else:
            leaving = 1 if played != "petrel" and "team rocket's petrel" in hand else 0
            cards_left = len(me.deck) - 1
        arriving = 1 if cards_left > 0 else 0
        shuffled = max(0, len(me.hand) - leaving + arriving)
        next_deck = max(0, cards_left - arriving)
        # An empty deck ends the turn on the draw, before this Supporter is played.
        # A gust that takes the last Prize stays ahead of the refill, as it does in hand.
        if iono is not None and cards_left > 0 and self._iono_refills_deck(me, hand_after=shuffled, deck=next_deck):
            behind_last_prize = gust_score >= 48 and boss is not None
            offer(iono, 8.9 if behind_last_prize else 9.5)
        elif iono is not None and cards_left > 0 and shuffled <= 3:
            offer(iono, 8.5 if shuffled <= 2 else 7)
        research = by_name.get("professor's research")
        if research is not None and len(me.hand) <= 2:
            offer(research, 6)
        for card in by_name.values():
            spec = next(
                (e for e in parse_trainer_effects(card.text or "") if e.get("kind") == "shuffle_hand_draw_per_bench"),
                None,
            )
            drawn = self._bench_draw_count(me, foe, str(spec.get("whose") or "")) if spec is not None else 0
            if spec is not None and drawn >= self._research_draw_amount(me):
                # Above Iono. A Supporter found by Petrel waits until next turn.
                offer(card, 8.7)
        if not options:
            return None
        options.sort(key=lambda row: (-row[0], row[1], row[2]))
        best_score, _rank, best_name = options[0]
        return best_score, best_name

    def _search_trainer(self, me: Player, who: str) -> None:
        if self.strats[who].name == "doll":
            foe = self.players["b" if who == "a" else "a"]
            doll_ai.play_petrel(self, me, foe)
            return
        if self.strats[who].name == "roast":
            self._roast_petrel(me)
            return
        if self.strats[who].name in {"mew_baby", "baby"}:
            foe = self.players["b" if who == "a" else "a"]
            collapse = self._mew_petrel_collapse(me, foe, played="petrel")
            if collapse is None:
                self._bump("petrel_whiff")
                return
            _score, want = collapse
            found = self._search(
                me,
                lambda c, want=want: c.is_trainer and c.name.lower() == want,
                prefer=[want],
                source="petrel",
            )
            if found is None:
                self._bump("petrel_whiff")
                return
            found_name = me.card(found).name
            self._bump("petrel")
            self._bump(f"petrel_into:{found_name}")
            self._log(f"{me.name} Petrel takes {found_name}")
            return
        # Aura and the other lists: Boss, then the Supporters that list actually plays.
        prefer = ["Boss's Orders", "Lillie's Determination", "Wally's Compassion", "Judge"]
        found = self._search(me, lambda c: c.is_trainer, prefer=prefer, source="petrel")
        if found is not None:
            self._bump("petrel")

    def _heal_mega_return_energy(self, me: Player) -> None:
        megas = [
            mon
            for mon in me.in_play()
            if self._is_mega_ex(me.card(mon.card_i)) and mon.damage > 0
        ]
        if not megas:
            self._bump("wally_fail")
            return
        mon = max(megas, key=lambda m: m.damage)
        mon.damage = 0
        moved = list(mon.energy)
        mon.energy.clear()
        me.hand.extend(moved)
        self._bump("wally_compassion")
        self._log(f"{me.name} Wally's Compassion heals {me.card(mon.card_i).name}")

    def _lunar_cycle(self, me: Player, mon: Pokemon, eff: dict) -> bool:
        if eff.get("once_per_turn") and getattr(self, "lunar_cycle_used", False):
            return False
        need = str(eff.get("require_in_play") or "Solrock").lower()
        if not any(me.card(m.card_i).name.lower() == need for m in me.in_play()):
            return False
        from app.engine.effects import is_basic_energy

        energy_type = str(eff.get("energy_type") or "Fighting")
        fuel = next(
            (
                i
                for i in me.hand
                if is_basic_energy(me.card(i)) and self._is_type_energy_card(me.card(i), energy_type)
            ),
            None,
        )
        if fuel is None:
            return False
        me.hand.remove(fuel)
        me.discard.append(fuel)
        self._draw(me, int(eff.get("draw") or 3))
        self.lunar_cycle_used = True
        self._bump("lunar_cycle")
        self._log(f"{me.card(mon.card_i).name} Lunar Cycle draws {int(eff.get('draw') or 3)}")
        return True

    def _transfer_charge(self, me: Player, count: int = 2) -> None:
        fuels = [i for i in me.discard if self._is_psychic_energy_card(me.card(i))][:count]
        if not fuels:
            return
        target = self._main_mewtwo(me)
        if target is None:
            for mon in me.in_play():
                if self._is_mewtwo(me.card(mon.card_i)):
                    target = mon
                    break
        target = target or me.active
        if target is None:
            return
        for i in fuels:
            me.discard.remove(i)
            target.energy.append(i)
            if me.card(i).is_pokemon:
                self._bump("pokemon_as_energy")
        self._bump("transfer_charge", len(fuels))
        self._log(f"{me.name} Transfer Charge attaches {len(fuels)} Psychic Energy to {me.card(target.card_i).name}")
        if self._is_mewtwo(me.card(target.card_i)):
            psychic = self._count_psychic_energy_in_play(me)
            if psychic >= 7 and self._mewtwo_can_pay_photon(me, target) and self._belt_on(me, target):
                self._bump("fast_line_7p_belt")

    def _is_pokemon_gx(self, card: Card) -> bool:
        name = (card.name or "").lower().rstrip()
        return name.endswith(" gx") or name.endswith("-gx")

    def _scoop_legal(self, card: Card) -> bool:
        name = (card.name or "").lower().rstrip()
        # Printed Scoop Up Net: not a Pokémon V or a Pokémon-GX. VMAX is a Pokémon V.
        if name.endswith(" vmax") or " vmax" in name:
            return False
        return not self._is_pokemon_v(card) and not self._is_pokemon_gx(card)

    def _has_crazy_code(self, me: Player) -> bool:
        for mon in me.in_play():
            if self._abilities_suppressed(me, mon):
                continue
            for abi in me.card(mon.card_i).abilities:
                if any(e.get("kind") == "attach_special_energy_from_hand" for e in self._ability_effects(abi)):
                    return True
        return False

    def _copies_benched_attacks(self, me: Player, mon: Pokemon) -> bool:
        if self._abilities_suppressed(me, mon):
            return False
        for abi in me.card(mon.card_i).abilities:
            if any(e.get("kind") == "copy_benched_attacks" for e in self._ability_effects(abi)):
                return True
        return False

    def _attacks_for(self, me: Player, mon: Pokemon) -> list[Attack]:
        attacks = list(me.card(mon.card_i).attacks)
        if mon.tool is not None:
            tool = me.card(mon.tool)
            tool_text = (tool.text or "").lower().replace("pokémon", "pokemon")
            if "can use the attack on this card" in tool_text:
                attacks.extend(tool.attacks)
        if not self._copies_benched_attacks(me, mon):
            return attacks
        seen = {id(atk) for atk in attacks}
        for bench in me.bench:
            for atk in me.card(bench.card_i).attacks:
                if id(atk) in seen:
                    continue
                attacks.append(atk)
                seen.add(id(atk))
        return attacks

    def _attack_cost(self, me: Player, mon: Pokemon, atk: Attack, foe: Player | None = None) -> list[str]:
        cost = list(atk.cost)
        if not cost:
            return cost
        has_excited_heart = False
        if not self._abilities_suppressed(me, mon):
            for abi in me.card(mon.card_i).abilities:
                if any(e.get("kind") == "cost_less_colorless_per_opponent_prize" for e in self._ability_effects(abi)):
                    has_excited_heart = True
                    break
        if not has_excited_heart and self._copies_benched_attacks(me, mon):
            for bench in me.in_play():
                if not self._abilities_suppressed(me, bench):
                    for abi in me.card(bench.card_i).abilities:
                        if any(e.get("kind") == "cost_less_colorless_per_opponent_prize" for e in self._ability_effects(abi)):
                            has_excited_heart = True
                            break
                if has_excited_heart:
                    break

        if has_excited_heart and foe is not None:
            prizes_taken = foe.prizes_taken
            while prizes_taken > 0 and "Colorless" in cost:
                cost.remove("Colorless")
                prizes_taken -= 1

        # Dimension Valley: attacks of each Psychic Pokémon cost [C] less
        is_psychic = "Psychic" in (me.card(mon.card_i).types or [])
        if is_psychic and "Colorless" in cost:
            has_dim_valley = (
                self.stadium_name == "Dimension Valley"
                or any(e.get("kind") == "stadium_psychic_cost_less_colorless" for e in (self.stadium_effects or []))
            )
            if has_dim_valley:
                cost.remove("Colorless")

        for eff in self.stadium_effects or []:
            if eff.get("kind") != "stadium_attack_cost_less":
                continue
            poke = str(eff.get("pokemon_type") or "")
            energy = str(eff.get("energy_type") or "")
            if poke in (me.card(mon.card_i).types or []) and energy in cost:
                cost.remove(energy)
        if mon.tool is not None and self._prizes_behind(me):
            for eff in parse_trainer_effects(me.card(mon.tool).text or ""):
                if eff.get("kind") == "cost_colorless_less_if_behind" and "Colorless" in cost:
                    cost.remove("Colorless")
                    break

        extra_colorless = self._basic_attack_cost_more(me, mon)
        if extra_colorless:
            cost.extend(["Colorless"] * extra_colorless)
        return cost

    def _celebration_bench_rank(self, name: str) -> int:
        return {
            "buneary": 0,
            "hoppip": 1,
            "porygon": 2,
            "aipom": 3,
            "raikou v": 4,
            "abra": 7,
        }.get(name, 20)

    def _celebration_bounce_host_in_play(self, me: Player) -> bool:
        return any(self._has_return_self_to_hand(me, mon) for mon in me.in_play())

    def _celebration_has_bounce_line(self, me: Player) -> bool:
        if self._celebration_bounce_host_in_play(me):
            return True
        play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        hand = {me.card(i).name.lower() for i in me.hand}
        if "buneary" in play and "lopunny" in hand:
            return True
        if "hoppip" in play and ("skiploom" in hand or "jumpluff" in hand):
            return True
        if "skiploom" in play and "jumpluff" in hand:
            return True
        return False

    def _celebration_needs_ambipom(self, me: Player) -> bool:
        """True while an Aipom in play still needs a Hand Fling evolution from deck/hand.

        First closer: one Ambipom. After that closer is already in play, a second
        Ambipom on a spare Aipom is the 2-for-1 prize-race backup.
        """
        if self._count_named_in_play(me, "Aipom") == 0:
            return False
        play = self._count_named_in_play(me, "Ambipom")
        hand = self._celebration_zone_count(me, "Ambipom", me.hand)
        need = 2 if play else 1
        return play + hand < need

    def _celebration_needs_aipom(self, me: Player) -> bool:
        """Hunt Aipom when the line is empty, or when the first Ambipom needs a spare Basic."""
        play_a = self._count_named_in_play(me, "Aipom")
        play_m = self._count_named_in_play(me, "Ambipom")
        hand_a = self._celebration_zone_count(me, "Aipom", me.hand)
        hand_m = self._celebration_zone_count(me, "Ambipom", me.hand)
        if play_a + play_m + hand_a + hand_m == 0:
            return True
        return play_m >= 1 and play_a + hand_a == 0

    def _celebration_missing_hunt(self, me: Player, in_play: set[str], in_hand: set[str]) -> list[str]:
        missing: list[str] = []
        if not self._celebration_has_bounce_line(me):
            if "buneary" not in in_play and "buneary" not in in_hand and "lopunny" not in in_hand:
                missing.append("buneary")
        if self._celebration_needs_aipom(me):
            missing.append("aipom")
        if "porygon-z" not in in_play and "porygon" not in in_play and "porygon" not in in_hand:
            missing.append("porygon")
        if "raikou v" not in in_play and "raikou v" not in in_hand:
            missing.append("raikou v")
        return missing

    def _celebration_keep_names(self) -> set[str]:
        return {"porygon-z", "ambipom", "raikou v", "lopunny", "jumpluff"}

    def _has_return_self_to_hand(self, me: Player, mon: Pokemon) -> bool:
        if self._abilities_suppressed(me, mon):
            return False
        card = me.card(mon.card_i)
        for abi in card.abilities:
            for eff in self._ability_effects(abi):
                if eff.get("kind") == "return_self_to_hand":
                    return True
        return False

    def _enriching_on_bounce_host(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if not self._has_return_self_to_hand(me, mon):
                continue
            if any(is_enriching_energy(me.card(i)) for i in mon.energy):
                return mon
        return None

    def _named_mon(self, me: Player, name: str) -> Pokemon | None:
        key = name.lower()
        for mon in me.in_play():
            if me.card(mon.card_i).name.lower() == key:
                return mon
        return None

    def _hand_fling_attack(self, me: Player, mon: Pokemon):
        for atk in self._attacks_for(me, mon):
            if any(e.get("kind") == "hand_count_times" for e in atk.effects):
                return atk
        return None

    def _hand_fling_would_ko(self, me: Player, foe: Player, spent: int = 0) -> bool:
        if not foe.active:
            return False
        hp = max(0, self._max_hp(foe, foe.active) - foe.active.damage)
        if hp <= 0:
            return False
        cards = max(0, len(me.hand) - spent)
        for mon in me.in_play():
            atk = self._hand_fling_attack(me, mon)
            if atk is None:
                continue
            attacker = me.card(mon.card_i)
            defender = foe.card(foe.active.card_i)
            if self._stance_prevents(attacker, defender, foe, foe.active):
                continue
            per = 0
            for effect in atk.effects:
                if effect.get("kind") == "hand_count_times":
                    per = int(effect.get("per") or atk.damage or 0)
            if per * cards >= hp:
                return True
        return False

    def _ambipom_can_pay(self, me: Player, mon: Pokemon | None = None) -> bool:
        hosts = [mon] if mon is not None else [
            m for m in me.in_play() if me.card(m.card_i).name.lower() == "ambipom"
        ]
        for host in hosts:
            atk = self._hand_fling_attack(me, host)
            if atk is None:
                continue
            if can_pay_energy(self._energy_pool(me, host), atk.cost):
                return True
        return False

    def _hand_fling_align_spent(self, me: Player) -> int:
        if me.active and me.card(me.active.card_i).name.lower() == "ambipom":
            return 0
        if me.active:
            cost = self._retreat_cost(me, me.active)
            if cost == 0 or len(me.active.energy) >= cost:
                return 0
        if self._first_named(me, "Switch") is not None:
            return 1
        return 0

    def _hand_fling_ready(self, me: Player, foe: Player) -> bool:
        spent = self._hand_fling_align_spent(me)
        return self._hand_fling_would_ko(me, foe, spent=spent) and self._ambipom_can_pay(me)

    def _speed_l_host(self, me: Player) -> Pokemon | None:
        raikou = self._named_mon(me, "Raikou V")
        if raikou is not None:
            return raikou
        for mon in me.in_play():
            if "Lightning" in (me.card(mon.card_i).types or []):
                return mon
        return None

    def _celebration_energy_target(self, me: Player) -> Pokemon | None:
        ambipom = self._named_mon(me, "Ambipom")
        if ambipom is not None and not self._ambipom_can_pay(me, ambipom):
            return ambipom
        if any(is_draw_energy(me.card(i)) for i in me.hand):
            bounce = next((m for m in me.in_play() if self._has_return_self_to_hand(me, m)), None)
            if bounce is not None:
                return bounce
            if ambipom is not None:
                return ambipom
        return ambipom or me.active

    def _celebration_switch_idx(self, me: Player) -> int | None:
        if not me.bench:
            return None
        who = "a" if me.name == "A" else "b"
        foe = self.players["b" if who == "a" else "a"]
        if self._hand_fling_ready(me, foe):
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() == "ambipom" and self._ambipom_can_pay(me, mon):
                    return idx
        return None

    def _celebration_needs_junk_hunt(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        foe = self.players["b" if who == "a" else "a"]
        if self._hand_fling_ready(me, foe):
            return False
        if self._celebration_has_bounce_line(me):
            return False
        if not any(me.card(m.card_i).name.lower() == "sableye" for m in me.in_play()):
            return False
        if not self._celebration_needs_loop_items(me):
            return False
        disc_items = [
            i
            for i in me.discard
            if me.card(i).is_item and me.card(i).name.lower() in {"puzzle of time", "scoop up net"}
        ]
        return len(disc_items) >= 2

    def _celebration_needs_loop_items(self, me: Player) -> bool:
        if self._celebration_has_bounce_line(me) or self._enriching_on_bounce_host(me):
            return False
        puzzles = sum(1 for i in me.hand if me.card(i).name.lower() == "puzzle of time")
        nets = sum(1 for i in me.hand if me.card(i).name.lower() == "scoop up net")
        if puzzles >= 2 and (nets >= 1 or self._enriching_on_scoopable(me)):
            return False
        return True

    def _enriching_on_scoopable(self, me: Player) -> Pokemon | None:
        keep = self._celebration_keep_names()
        for mon in me.in_play():
            if not self._scoop_legal(me.card(mon.card_i)):
                continue
            if me.card(mon.card_i).name.lower() in keep:
                continue
            if any(is_enriching_energy(me.card(i)) for i in mon.energy):
                return mon
        return None

    def _celebration_combo_ready(self, me: Player) -> bool:
        names = {me.card(m.card_i).name.lower() for m in me.in_play()}
        if "porygon-z" not in names:
            return False
        if "ambipom" not in names:
            return False
        if self._celebration_has_bounce_line(me):
            return True
        return bool(names & {"buneary", "hoppip", "abra"})

    def _celebration_wally_helps(self, me: Player) -> bool:
        in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        in_deck = {me.card(i).name.lower() for i in me.deck}
        checks = (
            ("lopunny" in in_deck and "buneary" in in_play and "lopunny" not in in_play)
            or (
                "jumpluff" in in_deck
                and ("hoppip" in in_play or "skiploom" in in_play)
                and "jumpluff" not in in_play
            )
            or ("porygon-z" in in_deck and "porygon2" in in_play)
            or ("ambipom" in in_deck and self._celebration_needs_ambipom(me))
        )
        return bool(checks)

    def _celebration_wants_bench(self, me: Player) -> bool:
        if len(me.bench) >= self._bench_limit(me):
            return False
        who = "a" if me.name == "A" else "b"
        strat = self.strats[who]
        for card in me.cards:
            if card.is_basic and self._wants_in_play(me, card, strat):
                return True
        return False

    def _celebration_zone_count(self, me: Player, name: str, zone: list[int]) -> int:
        key = name.lower()
        return sum(1 for i in zone if me.card(i).name.lower() == key)

    def _celebration_can_loop(self, me: Player) -> bool:
        if not self._has_crazy_code(me):
            return False
        if self._enriching_on_bounce_host(me):
            return True
        enrich_hand = any(is_enriching_energy(me.card(i)) for i in me.hand)
        if enrich_hand and (
            self._celebration_bounce_host_in_play(me)
            or self._named_mon(me, "Buneary") is not None
            or self._named_mon(me, "Hoppip") is not None
        ):
            return True
        if self._enriching_on_scoopable(me) or enrich_hand:
            return True
        puzzles = self._celebration_zone_count(me, "Puzzle of Time", me.hand) + self._celebration_zone_count(
            me, "Puzzle of Time", me.discard
        )
        nets = self._celebration_zone_count(me, "Scoop Up Net", me.hand) + self._celebration_zone_count(
            me, "Scoop Up Net", me.discard
        )
        return puzzles >= 2 and nets >= 1

    def _celebration_trainer_score(self, me: Player, who: str, name: str) -> float:
        if name in {"puzzle of time", "scoop up net"}:
            return -80.0
        score = 0.0
        ready = self._has_crazy_code(me)
        names_in_play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        wants_bench = self._celebration_wants_bench(me)
        looping = self._celebration_can_loop(me)
        if name in {"nest ball", "nesting ball", "buddy-buddy poffin", "buddy buddy poffin"} and not wants_bench:
            return -25.0
        attacker_ready = "ambipom" in names_in_play
        bounce_out = self._celebration_bounce_host_in_play(me)
        needs_backup = self._celebration_needs_ambipom(me) or self._celebration_needs_aipom(me)
        if looping and attacker_ready and bounce_out and name not in {
            "broken time-space",
            "switch",
            "forest seal stone",
        }:
            if not needs_backup:
                return -40.0
        if (
            ready
            and name == "ultra ball"
            and "ambipom" in names_in_play
            and "porygon-z" in names_in_play
            and bounce_out
            and not needs_backup
        ):
            return -25.0
        if ready and name == "wally" and not self._celebration_wally_helps(me):
            return -25.0
        slots = self._bench_limit(me) - len(me.bench)
        if name == "broken time-space":
            score += -8 if self.stadium_name == "Broken Time-Space" else 22
        elif name in {"buddy-buddy poffin", "buddy buddy poffin"}:
            if slots > 0 and not bounce_out:
                score += 24
            else:
                score += 16 if slots > 0 and wants_bench else -10
        elif name in {"nest ball", "nesting ball"}:
            if slots > 0 and not bounce_out and "buneary" not in names_in_play:
                score += 18
            else:
                score += 12 if slots > 0 and wants_bench else -8
        elif name == "ultra ball":
            if not bounce_out and len(me.hand) >= 3:
                score += 14
            else:
                score += 8 if len(me.hand) >= 3 else -12
        elif name == "forest seal stone":
            if any(m.tool is None and self._is_pokemon_v(me.card(m.card_i)) for m in me.in_play()):
                score += 28
            else:
                score -= 12
        elif name == "junk arm":
            score -= 20
        elif name == "switch":
            who = "a" if me.name == "A" else "b"
            foe = self.players["b" if who == "a" else "a"]
            active_name = me.card(me.active.card_i).name.lower() if me.active else ""
            if self._hand_fling_ready(me, foe) and active_name != "ambipom":
                score += 18
            elif active_name == "ambipom" and not self._hand_fling_ready(me, foe):
                score += 6
            else:
                score -= 8
        elif name == "vs seeker":
            if any(me.card(i).name.lower() == "wally" for i in me.discard) and self._celebration_wally_helps(me):
                score += 16
            elif any(me.card(i).is_supporter for i in me.discard):
                score += 10
            else:
                score -= 6
        elif name == "wally":
            if self._celebration_wally_helps(me):
                score += 26
            elif self._stadium_allows_immediate_evolve():
                score -= 4
            elif any(me.card(m.card_i).is_basic for m in me.in_play()):
                score += 12
        elif name == "battle compressor":
            puzzles_hand = self._celebration_zone_count(me, "Puzzle of Time", me.hand)
            puzzles_deck = self._celebration_zone_count(me, "Puzzle of Time", me.deck)
            if puzzles_hand >= 2 and puzzles_deck >= 1 and puzzles_hand < 4:
                score += 20
            else:
                score -= 8
        elif "professor" in name:
            if ready or any(
                me.card(i).name.lower() in {"puzzle of time", "scoop up net", "enriching energy"}
                for i in me.hand
            ):
                score -= 40
            else:
                score += 10 if len(me.hand) <= 4 else -20
        return score

    def _resolve_parsed_trainer(
        self,
        me: Player,
        foe: Player,
        who: str,
        card: Card,
        card_i: int | None,
        eff: dict,
        played_from_hand: bool = True,
    ) -> None:
        kind = eff.get("kind")
        if kind == "puzzle_of_time":
            self._puzzle_of_time(me, who, card, int(eff.get("look") or 0), int(eff.get("pair_count") or 0))
        elif kind == "scoop_non_v_gx_to_hand":
            self._scoop_up_net(me, who)
        elif kind == "night_stretcher":
            self._night_stretcher(me, who)
        elif kind == "junk_arm":
            if self.strats[who].name == "mill":
                self._mill_junk_arm(me, foe, int(eff.get("discard") or 2))
            elif self.strats[who].name in {"mew_baby", "baby"}:
                self._mew_junk_arm(me, who, int(eff.get("discard") or 0), bool(eff.get("exclude_self")))
            else:
                self._junk_arm(me, who, card, int(eff.get("discard") or 2), bool(eff.get("exclude_self")))
        elif kind == "mill_own_deck":
            self._battle_compressor(me, int(eff.get("count") or 0))
        elif kind == "search_if_ko_last_turn":
            self._search_if_ko_last_turn(me, card_i, int(eff.get("count") or 0))
        elif kind == "look_top_pokemon":
            self._look_top_pokemon(me, int(eff.get("look") or 0))
        elif kind == "recycle_supporter_from_discard":
            self._vs_seeker(me)
        elif kind == "wally_evolve":
            self._wally_evolve(me, who, bool(eff.get("first_turn_ok")), bool(eff.get("just_played_ok")))
        elif kind == "evolve_just_played_or_evolved":
            self._play_stadium(me, foe, card)
        elif kind == "return_pokemon_to_hand":
            self._return_in_play_to_hand(me, foe, card, eff)
        elif kind == "fighting_damage_this_turn":
            me.fighting_boost += int(eff.get("amount") or 0)
            self._bump("premium_power_pro")
        elif kind == "search_fighting_basic":
            self._search_fighting_basic(me, who)
        elif kind == "search_trainer":
            self._search_trainer(me, who)
        elif kind == "heal_mega_return_energy":
            self._heal_mega_return_energy(me)
        elif kind == "look_top_take":
            self._look_top_reveal(me, who, int(eff.get("look") or 0), str(eff.get("want") or ""))
        elif kind == "coin_gust":
            self._coin_gust(me, foe)
        elif kind == "gust_and_switch":
            self._gust_and_switch(me, foe, who)
        elif kind == "search_future":
            self._search_future(me, int(eff.get("count") or 0))
        elif kind == "blank_opponent_active_abilities":
            self.blank_active_until = who
            self.blank_active_owner = foe.name
            self._bump("canceling_cologne")
        elif kind == "search_stadium_and_energy":
            self._search_stadium_and_energy(me)
        elif kind == "swap_active_energy_with_hand":
            self._swap_active_energy_with_hand(me, foe)
        elif kind == "lost_vacuum":
            self._lost_vacuum(me, foe)
        elif kind == "wondrous_patch":
            target = self._wondrous_patch_target(me, who)
            if target is not None:
                self._attach_wondrous_patch_energy(me, target, int(eff.get("count") or 1))
        elif kind == "attach_basic_energy_from_discard":
            self._attach_basic_energy_from_discard(me, eff)
        elif kind == "look_top_keep_one":
            self._look_top_keep_one(me, who, int(eff.get("look") or 0))
        elif kind == "rescue_stretcher":
            self._rescue_stretcher(me, who, int(eff.get("shuffle_count") or 0))
        elif kind == "rescue_carrier":
            self._rescue_carrier(me, who, int(eff.get("count") or 0), int(eff.get("max_hp") or 0))
        elif kind == "search_pokemon_max_hp":
            self._level_ball(me, who, int(eff.get("max_hp") or 0))
        elif kind == "hisuian_heavy_ball":
            self._hisuian_heavy_ball(me, who, card_i)
        elif kind == "gladion":
            self._gladion(me, who, card_i, eff, played_from_hand)
        elif kind == "search_basic_stage1_stage2":
            self._dawn(me, who)
        elif kind == "search_evolution_pokemon":
            self._evolution_incense(me, who, int(eff.get("count") or 1))
        elif kind == "search_stage1":
            self._hyper_aroma(me, who, int(eff.get("count") or 0))
        elif kind == "devolve_to_hand":
            self._devolution_spray(me, foe, who, eff)
        elif kind == "look_opp_discard_items":
            self._look_opp_discard_items(me, foe, int(eff.get("look") or 0))
        elif kind == "coin_search_basic_to_hand":
            self._coin_search_basic_to_hand(me, who, eff)
        elif kind == "search_pokemon_except_lvx":
            self._search_pokemon_except_lvx(me, who, eff, card_i)
        elif kind == "coin_mill_top":
            self._coin_mill_top(me, foe, int(eff.get("flips") or 0), int(eff.get("per") or 0))
        elif kind == "shuffle_tools_to_deck":
            self._shuffle_tools_to_deck(me, int(eff.get("count") or 0))
        elif kind == "shuffle_hand_draw_per_bench":
            self._shuffle_hand_draw_per_bench(me, foe, str(eff.get("whose") or ""))
        elif kind == "shuffle_special_energy_to_deck":
            self._shuffle_special_energy_to_deck(me, int(eff.get("count") or 0))
        elif kind == "discard_tools_and_stadiums":
            self._discard_tools_and_stadiums(me, foe, int(eff.get("count") or 0))

    def _attach_basic_energy_from_discard(self, me: Player, eff: dict) -> None:
        energy_type = str(eff.get("energy_type") or "")
        pokemon_type = str(eff.get("pokemon_type") or "")
        count = int(eff.get("count") or 1)
        hosts = me.bench if eff.get("bench_only") else me.in_play()
        moved = 0
        for _ in range(max(0, count)):
            energy_i = next(
                (
                    i
                    for i in me.discard
                    if is_basic_energy(me.card(i))
                    and (
                        (me.card(i).energy_type or "").lower() == energy_type.lower()
                        or energy_type.lower() in me.card(i).name.lower()
                    )
                ),
                None,
            )
            host = next(
                (
                    mon
                    for mon in hosts
                    if pokemon_type.lower() in [t.lower() for t in (me.card(mon.card_i).types or [])]
                ),
                None,
            )
            if energy_i is None or host is None:
                break
            me.discard.remove(energy_i)
            host.energy.append(energy_i)
            moved += 1
            self._log(
                f"{me.name} attaches {me.card(energy_i).name} from the discard to {me.card(host.card_i).name}"
            )
        if moved:
            self._bump("dark_patch", moved)
        else:
            self._bump("dark_patch_miss")

    def _puzzle_of_time(self, me: Player, who: str, card: Card, look: int, pair_count: int) -> None:
        if self.strats[who].name == "doll":
            # A declined pair keeps the second Puzzle and uses the printed look.
            if doll_ai.play_puzzle(self, me, card, pair_count):
                return
        else:
            second = next((i for i in me.hand if me.card(i).name.lower() == card.name.lower()), None)
            if second is not None and pair_count > 0:
                me.hand.remove(second)
                me.discard.append(second)
                self._retrieve_from_discard(
                    me,
                    pair_count,
                    prefer=("enriching energy", "draw energy", "scoop up net", "puzzle of time", "rare candy", "forest seal stone"),
                )
                self._bump("puzzle_pair")
                return
        if look > 0 and me.deck:
            n = min(look, len(me.deck))
            seen = me.deck[:n]
            rest = me.deck[n:]
            prefer = (
                "puzzle of time",
                "scoop up net",
                "enriching energy",
                "draw energy",
                "buneary",
                "lopunny",
                "rare candy",
                "raikou v",
                "porygon-z",
                "ambipom",
                "speed lightning energy",
                "wally",
                "forest seal stone",
            )

            def _look_rank(card_i: int) -> int:
                name = me.card(card_i).name.lower()
                return prefer.index(name) if name in prefer else 40

            seen.sort(key=_look_rank)
            me.deck = seen + rest
            self._bump("puzzle_look", n)
            self._log(f"{me.name} Puzzle of Time looks at {n}")

    def _retrieve_from_discard(self, me: Player, count: int, prefer: tuple[str, ...] = ()) -> None:
        ranked: list[tuple[int, int]] = []
        for i in me.discard:
            name = me.card(i).name.lower()
            rank = prefer.index(name) if name in prefer else 40
            ranked.append((rank, i))
        ranked.sort()
        taken = 0
        for _, card_i in ranked:
            if taken >= count:
                break
            if card_i not in me.discard:
                continue
            if self._cannot_leave_discard(me.card(card_i)):
                continue
            me.discard.remove(card_i)
            me.hand.append(card_i)
            taken += 1
            self._bump("puzzle_retrieve")
            self._log(f"{me.name} Puzzle retrieves {me.card(card_i).name}")

    def _scoop_up_net(self, me: Player, who: str) -> None:
        target = None
        prefer = self._forced_bounce_target
        if (
            prefer is not None
            and prefer in me.in_play()
            and self._scoop_legal(me.card(prefer.card_i))
            and len(me.in_play()) >= 2
        ):
            target = prefer
        if target is None:
            target = self._enriching_on_scoopable(me)
        if target is None:
            for mon in list(me.in_play()):
                card = me.card(mon.card_i)
                if not self._scoop_legal(card):
                    continue
                if card.name.lower() in self._celebration_keep_names():
                    continue
                if len(me.in_play()) < 2:
                    continue
                target = mon
                break
        if target is None or len(me.in_play()) < 2:
            self._bump("scoop_net_fail")
            return
        stack = self._pokemon_stack(target)
        attached = self._detach_cards(target)
        target.underneath.clear()
        me.hand.extend(stack)
        me.discard.extend(attached)
        self._unseat_mon(me, target)
        if me.active is None and self.strats[who].name == "kecleon" and me.bench:
            me.active = me.bench.pop(self._kecleon_net_promote_idx(me))
            self._paint_promoted_active(me)
        else:
            self._promote_if_empty(me)
        self._bump("scoop_net")
        self._log(f"{me.name} Scoop Up Net {me.card(stack[0]).name}")

    def _junk_arm(self, me: Player, who: str, card: Card, discard_n: int, exclude_self: bool) -> None:
        protect = {
            "puzzle of time",
            "scoop up net",
            "enriching energy",
            "speed lightning energy",
            "draw energy",
            "buneary",
            "lopunny",
            "hoppip",
            "jumpluff",
        }
        fodder = []
        extras = []
        for i in list(me.hand):
            c = me.card(i)
            name = c.name.lower()
            if name in protect:
                continue
            if name == "junk arm" or c.is_pokemon:
                extras.append(i)
            else:
                fodder.append(i)
        fodder.extend(extras)
        if len(fodder) < discard_n:
            self._bump("junk_arm_fail")
            return
        for i in fodder[:discard_n]:
            me.hand.remove(i)
            me.discard.append(i)
        trainers = [
            i
            for i in me.discard
            if me.card(i).is_trainer
            and not (exclude_self and me.card(i).name.lower() == "junk arm")
            and not self._cannot_leave_discard(me.card(i))
        ]
        prefer = ["puzzle of time", "scoop up net", "broken time-space", "switch", "wally"]

        def rank(idx: int) -> int:
            name = me.card(idx).name.lower()
            return prefer.index(name) if name in prefer else 20

        if not trainers:
            self._bump("junk_arm_miss")
            return
        pick = min(trainers, key=rank)
        me.discard.remove(pick)
        me.hand.append(pick)
        self._bump("junk_arm")
        self._log(f"{me.name} Junk Arm finds {me.card(pick).name}")

    def _note_bench30_end(self) -> None:
        a = self.players["a"]
        babies = sum(1 for mon in a.bench if (a.card(mon.card_i).hp or 0) == 30)
        self._bump("bench30_end_sum_a", babies)
        self._bump("bench30_end_n_a", 1)
        if (self.stadium_name or "").lower() == "sky field":
            self._bump("sky_field_turns")
            if any(e.get("kind") == "stadium_prevent_bench_counters" for e in (self.stadium_effects or [])):
                self._bump("sky_field_with_cage")

    def _bench_spread_blocked(self, foe: Player, mon: Pokemon | None = None) -> bool:
        """Attack damage onto the bench. Battle Cage does not stop damage."""
        if self._has_bench_shield(foe, "prevent_bench_damage_and_attack_effects"):
            return True
        if self._bench_attack_damage_prevented(foe):
            return True
        if self._has_bench_shield(foe, "prevent_bench_attack_damage_no_rulebox"):
            if mon is None:
                return not any(self._has_rule_box(foe.card(m.card_i)) for m in foe.bench)
            return not self._has_rule_box(foe.card(mon.card_i))
        return False

    def _spread_legal(self, foe: Player) -> list[Pokemon]:
        found: list[Pokemon] = []
        if foe.active:
            found.append(foe.active)
        for mon in foe.bench:
            if not self._bench_spread_blocked(foe, mon):
                found.append(mon)
        return found

    def _hp_left(self, owner: Player, mon: Pokemon, virtual: dict[int, int]) -> int:
        return self._max_hp(owner, mon) - mon.damage - virtual.get(id(mon), 0)

    def _spread_pick(
        self,
        foe: Player,
        candidates: list[Pokemon],
        amount: int,
        virtual: dict[int, int],
    ) -> Pokemon | None:
        alive = [mon for mon in candidates if self._hp_left(foe, mon, virtual) > 0]
        if not alive:
            return None

        def key(mon: Pokemon) -> tuple:
            hp = self._hp_left(foe, mon, virtual)
            printed = foe.card(mon.card_i).hp or 0
            return (hp <= amount, printed == 30, mon is not foe.active, -hp)

        return max(alive, key=key)

    def _spread_hit(self, me: Player, foe: Player, target: Pokemon, amount: int, *, ignore_wr: bool) -> None:
        if amount <= 0:
            return
        dmg = amount
        if target is foe.active and not ignore_wr and me.active:
            attacker = me.card(me.active.card_i)
            defender = foe.card(target.card_i)
            dmg = amount * weakness_multiplier(self._defender_weaknesses(me, foe, defender), attacker.types)
            dmg = max(0, dmg - resistance_reduce(defender.resistances, attacker.types))
        self._add_attack_damage(foe, target, dmg)
        self._bump("damage_dealt", dmg)
        if target is not foe.active:
            self._bump("bench_damage", dmg)

    def _hit_value(self, foe: Player, mon: Pokemon, amount: int, virtual: dict[int, int]) -> float:
        hp = self._hp_left(foe, mon, virtual)
        if hp <= 0 or amount <= 0:
            return 0
        virtual[id(mon)] = virtual.get(id(mon), 0) + amount
        if hp <= amount:
            return 800 + self._prizes_for_ko(foe.card(mon.card_i)) * 100
        return 20

    def _simulate_packets(
        self,
        foe: Player,
        packets: int,
        amount: int,
        virtual: dict[int, int],
    ) -> float:
        total = 0.0
        for _ in range(max(0, packets)):
            pick = self._spread_pick(foe, self._spread_legal(foe), amount, virtual)
            if pick is None:
                break
            total += self._hit_value(foe, pick, amount, virtual)
        return total

    def _spread_value(self, me: Player, foe: Player, mon: Pokemon, atk) -> float:
        score = 0.0
        virtual: dict[int, int] = {}
        for effect in atk.effects:
            kind = effect.get("kind")
            if kind == "discard_typed_energy_damage_per_card":
                packets = len(self._providing_cards(me, mon, str(effect.get("energy_type") or "")))
                score += self._simulate_packets(foe, packets, int(effect.get("per_card") or 0), virtual)
            elif kind == "damage_each_with_counters":
                amount = int(effect.get("amount") or 0)
                for target in self._spread_legal(foe):
                    if target.damage <= 0:
                        continue
                    score += self._hit_value(foe, target, amount, virtual)
            elif kind == "damage_n_opponent_pokemon":
                picked: list[Pokemon] = []
                amount = int(effect.get("amount") or 0)
                for _ in range(int(effect.get("count") or 0)):
                    pool = [m for m in self._spread_legal(foe) if m not in picked]
                    pick = self._spread_pick(foe, pool, amount, virtual)
                    if pick is None:
                        break
                    picked.append(pick)
                    score += self._hit_value(foe, pick, amount, virtual)
        return score

    def _electro_rain(self, me: Player, foe: Player, mon: Pokemon, effect: dict) -> None:
        energy_type = str(effect.get("energy_type") or "")
        per = int(effect.get("per_card") or 0)
        cards = list(self._providing_cards(me, mon, energy_type))
        for card_i in cards:
            if card_i in mon.energy:
                mon.energy.remove(card_i)
                me.discard.append(card_i)
        self._bump("electro_rain_cards", len(cards))
        ignore = bool(effect.get("ignore_wr_all"))
        for _ in range(len(cards)):
            pick = self._spread_pick(foe, self._spread_legal(foe), per, {})
            if pick is None:
                break
            self._spread_hit(me, foe, pick, per, ignore_wr=ignore)

    def _damage_each_with_counters(self, me: Player, foe: Player, effect: dict) -> None:
        amount = int(effect.get("amount") or 0)
        for target in list(self._spread_legal(foe)):
            if target.damage <= 0:
                continue
            ignore = target is not foe.active and bool(effect.get("ignore_wr_bench"))
            self._spread_hit(me, foe, target, amount, ignore_wr=ignore)

    def _damage_n_opponent_pokemon(self, me: Player, foe: Player, effect: dict) -> None:
        amount = int(effect.get("amount") or 0)
        picked: list[Pokemon] = []
        for _ in range(int(effect.get("count") or 0)):
            pool = [m for m in self._spread_legal(foe) if m not in picked]
            pick = self._spread_pick(foe, pool, amount, {})
            if pick is None:
                break
            picked.append(pick)
            ignore = pick is not foe.active and bool(effect.get("ignore_wr_bench"))
            self._spread_hit(me, foe, pick, amount, ignore_wr=ignore)

    def _paralyze_if_extra_energy(self, me: Player, foe: Player, mon: Pokemon, atk, effect: dict) -> None:
        if not foe.active:
            return
        energy_type = str(effect.get("energy_type") or "")
        extra = int(effect.get("extra") or 0)
        units = self._typed_energy_units(me, mon, energy_type)
        # "In addition to this attack's cost" is the cost actually paid, after a
        # stadium or tool sentence removes an Energy symbol.
        spent = sum(1 for cost in self._attack_cost(me, mon, atk, foe) if cost == energy_type)
        if units - spent >= extra:
            self._apply_status(foe.active, "paralyzed")
            self._bump("buzzap_paralyze")

    def _discard_typed_energy(self, me: Player, mon: Pokemon | None, energy_type: str) -> None:
        if mon is None:
            return
        for card_i in list(self._providing_cards(me, mon, energy_type)):
            if card_i in mon.energy:
                mon.energy.remove(card_i)
                me.discard.append(card_i)

    def _discard_all_energy(self, me: Player, mon: Pokemon | None) -> None:
        if mon is None:
            return
        for card_i in list(mon.energy):
            mon.energy.remove(card_i)
            me.discard.append(card_i)

    def _discard_top_attach_energy(self, me: Player, mon: Pokemon | None, count: int) -> None:
        if mon is None or count <= 0:
            return
        n = min(count, len(me.deck))
        top = me.deck[:n]
        me.deck = me.deck[n:]
        for card_i in top:
            if me.card(card_i).is_energy:
                mon.energy.append(card_i)
            else:
                me.discard.append(card_i)
        self._scrap_illegal_energy(me, mon)
        self._bump("celestial_roar")

    def _scrap_illegal_energy(self, me: Player, mon: Pokemon) -> None:
        host = me.card(mon.card_i)
        for card_i in list(mon.energy):
            card = me.card(card_i)
            illegal = any(
                eff.get("kind") == "discard_if_not_dragon" for eff in parse_energy_effects(card.text or "")
            )
            if illegal and not host_is_dragon(host):
                mon.energy.remove(card_i)
                me.discard.append(card_i)
                self._bump("double_dragon_discard")

    def _retreat_zero_from_abilities(self, me: Player, mon: Pokemon) -> bool:
        if not self._abilities_suppressed(me, mon):
            for abi in me.card(mon.card_i).abilities:
                for eff in self._ability_effects(abi):
                    if eff.get("kind") == "retreat_zero_if_no_energy" and not mon.energy:
                        return True
                    if eff.get("kind") == "retreat_zero_if_any_energy" and mon.energy:
                        return True
        for source in me.in_play():
            if self._abilities_suppressed(me, source):
                continue
            for abi in me.card(source.card_i).abilities:
                for eff in self._ability_effects(abi):
                    if eff.get("kind") != "retreat_zero_if_typed_energy":
                        continue
                    if self._providing_cards(me, mon, str(eff.get("energy_type") or "")):
                        return True
        return False

    def _line_rank(self, mon: Pokemon) -> int:
        owner = self._owner_of(mon)
        name = owner.card(mon.card_i).name.lower() if owner is not None else ""
        return {
            "alolan raichu": 0,
            "regidrago vstar": 0,
            "pikachu": 1,
            "regidrago v": 1,
            "kyurem": 2,
            "tapu koko ◇": 3,
            "voltorb": 4,
            "electrode-gx": 5,
            "budew": 6,
        }.get(name, 10)

    def _bomb_target(self, me: Player) -> Pokemon | None:
        legal = [mon for mon in me.in_play() if not host_is_gx_or_hyphen_ex(me.card(mon.card_i))]
        if not legal:
            return None
        return min(legal, key=self._line_rank)

    def _extra_energy_bomb(self, me: Player, foe: Player, who: str, mon: Pokemon, effect: dict) -> bool:
        count = int(effect.get("count") or 0)
        fuels = [i for i in list(me.discard) if me.card(i).is_energy]
        target = self._bomb_target(me)
        if count <= 0 or not fuels or target is None:
            return False
        for card_i in fuels[:count]:
            me.discard.remove(card_i)
            target.energy.append(card_i)
        self._scrap_illegal_energy(me, target)
        self._bump("extra_energy_bomb", min(count, len(fuels)))
        if effect.get("ko_self"):
            mon.damage = max(mon.damage, self._max_hp(me, mon))
            self._check_ko(me, foe, who)
        return True

    def _basic_typed_in_discard(self, me: Player, energy_type: str) -> list[int]:
        found = []
        for card_i in me.discard:
            card = me.card(card_i)
            if card.is_energy and not is_special_energy(card) and (card.energy_type or "") == energy_type:
                found.append(card_i)
        return found

    def _lost_zone_pokemon(self, me: Player, mon: Pokemon) -> None:
        me.discard.extend(self._detach_cards(mon))
        if mon.tool is not None:
            me.discard.append(mon.tool)
            mon.tool = None
        me.lost_zone.append(mon.card_i)
        if me.active is mon:
            me.active = None
        else:
            me.bench = [other for other in me.bench if other is not mon]
        self._enforce_tera_bench(me)

    def _dance_of_the_ancients(self, me: Player, mon: Pokemon, effect: dict) -> bool:
        if effect.get("require_bench") and mon is me.active:
            return False
        if mon not in me.bench:
            return False
        energy_type = str(effect.get("energy_type") or "")
        need = int(effect.get("count") or 0)
        fuels = self._basic_typed_in_discard(me, energy_type)
        others = [other for other in me.bench if other is not mon]
        if need <= 0 or len(fuels) < need or len(others) < need:
            return False
        targets = sorted(others, key=self._line_rank)[:need]
        for target, fuel in zip(targets, fuels):
            me.discard.remove(fuel)
            target.energy.append(fuel)
        self._lost_zone_pokemon(me, mon)
        self._bump("dance_of_the_ancients")
        self._log(f"{me.card(mon.card_i).name} Dance of the Ancients")
        return True

    def _discard_dragon_attacks(self, me: Player):
        options = []
        for card_i in me.discard:
            card = me.card(card_i)
            if not card.is_pokemon or not host_is_dragon(card):
                continue
            for cand in card.attacks:
                if any(e.get("kind") == "copy_discard_dragon_attack" for e in (cand.effects or [])):
                    continue
                options.append(cand)
        return options

    def _resolved_discard_dragon(self, me: Player, foe: Player, atk):
        options = self._discard_dragon_attacks(me)
        if not options or me.active is None:
            return options[0] if options else atk
        return max(
            options,
            key=lambda cand: cand.damage + self._spread_value(me, foe, me.active, cand),
        )

    def _best_spread_mon(self, me: Player, foe: Player) -> Pokemon | None:
        best = None
        best_score = 0.0
        for mon in me.in_play():
            pool = self._energy_pool(me, mon)
            for atk in self._attacks_for(me, mon):
                if (
                    any(e.get("kind") == "once_per_game" and e.get("flag") == "vstar" for e in atk.effects)
                    and me.vstar_used
                ):
                    continue
                if any(e.get("kind") == "copy_discard_dragon_attack" for e in atk.effects):
                    if not self._discard_dragon_attacks(me):
                        continue
                if not can_pay_energy(pool, self._attack_cost(me, mon, atk, foe)):
                    continue
                resolved = self._resolved_attack(me, foe, atk, attacker=mon)
                score = float(self._raw_attack_damage(me, foe, mon, resolved)) + self._spread_value(
                    me, foe, mon, resolved
                )
                if score > best_score:
                    best_score = score
                    best = mon
        return best

    def _align_spread_attacker(self, me: Player, foe: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        best = self._best_spread_mon(me, foe)
        if best is None or best is me.active or best not in me.bench:
            return
        self._swap_to_bench(me, who, me.bench.index(best), allow_paid=True)

    def _electro_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        return min(me.in_play(), key=self._line_rank)

    def _regidrago_energy_target(self, me: Player) -> Pokemon:
        assert me.active
        dragons = [mon for mon in me.in_play() if host_is_dragon(me.card(mon.card_i))]
        return min(dragons or me.in_play(), key=self._line_rank)

    def _electro_energy_card(self, me: Player, target: Pokemon) -> int | None:
        host = me.card(target.card_i)
        gx = host_is_gx_or_hyphen_ex(host)
        behind = self._prizes_behind(me)
        hand = [i for i in me.hand if me.card(i).is_energy]
        if not hand:
            return None

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            if name == "lightning energy":
                return 0
            if not gx and behind and name == "reversal energy":
                return 1
            if not gx and behind and name == "counter energy":
                return 2
            if gx and ("reversal" in name or "counter" in name):
                return 8
            return 4

        return min(hand, key=rank)

    def _regidrago_energy_card(self, me: Player, target: Pokemon) -> int | None:
        host = me.card(target.card_i)
        hand = [i for i in me.hand if me.card(i).is_energy]
        if not hand:
            return None
        if host_is_dragon(host):
            dragons = [i for i in hand if "double dragon" in me.card(i).name.lower()]
            if dragons:
                return dragons[0]
        for want in ("Grass", "Fire"):
            for card_i in hand:
                card = me.card(card_i)
                if not is_special_energy(card) and card.energy_type == want:
                    return card_i
        return hand[0]

    def _electro_search_prefer(self, me: Player) -> list[str]:
        names = {me.card(m.card_i).name.lower() for m in me.in_play()}
        names |= {me.card(i).name.lower() for i in me.hand}
        prefer = []
        if "pikachu" not in names and "alolan raichu" not in names:
            prefer.append("Pikachu")
        if "voltorb" not in names and "electrode-gx" not in names:
            prefer.append("Voltorb")
        if "alolan raichu" not in names:
            prefer.append("Alolan Raichu")
        if "electrode-gx" not in names:
            prefer.append("Electrode-GX")
        prefer.extend(["Alolan Raichu", "Electrode-GX", "Pikachu", "Voltorb", "Tapu Koko ◇", "Zeraora-GX"])
        return list(dict.fromkeys(prefer))

    def _regidrago_search_prefer(self, me: Player) -> list[str]:
        names = {me.card(m.card_i).name.lower() for m in me.in_play()}
        names |= {me.card(i).name.lower() for i in me.hand}
        discarded = {me.card(i).name.lower() for i in me.discard}
        prefer = []
        if "regidrago v" not in names:
            prefer.append("Regidrago V")
        if "kyurem" not in names and "kyurem" not in discarded:
            prefer.append("Kyurem")
        if "regidrago v" in names and "regidrago vstar" not in names:
            prefer.append("Regidrago VSTAR")
        prefer.extend(["Regidrago VSTAR", "Regidrago V", "Kyurem", "Budew"])
        return list(dict.fromkeys(prefer))

    def _electro_trainer_score(self, me: Player, foe: Player, card: Card) -> float:
        name = card.name.lower()
        if name == "battle compressor":
            fuel = sum(1 for i in me.deck if self._electro_compressor_rank(me, i) < 50)
            discard_fuel = sum(1 for i in me.discard if me.card(i).is_energy)
            if discard_fuel >= 5:
                return -5
            return 18 if fuel else -8
        if name == "sky field":
            stadium = (self.stadium_name or "").lower()
            if stadium == "battle cage":
                return 28
            if stadium == "sky field":
                return -10
            return 12
        if "thunder mountain" in name:
            if "thunder mountain" in (self.stadium_name or "").lower():
                return -8
            return 8
        if name == "acro bike":
            return 6
        if name == "rescue stretcher":
            want = {"electrode-gx", "alolan raichu", "pikachu", "voltorb"}
            if any(me.card(i).name.lower() in want for i in me.discard):
                return 16
            return -6
        if name == "special charge":
            return -8
        if name == "field blower":
            if (self.stadium_name or "").lower() == "battle cage" and not self._stadium_item_safe():
                if any(me.card(i).name.lower() == "sky field" for i in me.hand):
                    return -4
                return 20
            return -6
        if name == "guzma":
            return 4 if foe.bench else -8
        if name == "switch":
            return 6 if me.bench else -4
        if name == "ultra ball":
            return 10
        if name == "energy switch":
            return 4
        if name == "counter gain":
            return 8 if self._prizes_behind(me) else 1
        if name == "choice band":
            return 2
        return 0

    def _regidrago_trainer_score(self, me: Player, foe: Player, card: Card) -> float:
        name = card.name.lower()
        if name == "battle compressor":
            if any(me.card(i).name.lower() == "kyurem" for i in me.discard):
                return -6
            if any(me.card(i).name.lower() == "kyurem" for i in me.deck):
                return 24
            return -8
        if name == "path to the peak":
            if (self.stadium_name or "").lower() == "path to the peak":
                return -8
            if any(self._has_rule_box(foe.card(m.card_i)) for m in foe.in_play()):
                return 22
            return 10
        if name == "ultra ball":
            return 12
        if name in {"nest ball", "nesting ball"}:
            return 11
        if name == "rescue stretcher":
            want = {"kyurem", "regidrago v", "regidrago vstar"}
            if any(me.card(i).name.lower() in want for i in me.discard):
                return 14
            return -6
        if name == "switch":
            return 5 if me.bench else -4
        if name in {"guzma", "boss's orders"}:
            return 4 if foe.bench else -6
        return 0

    def _electro_compressor_rank(self, me: Player, card_i: int) -> int:
        name = me.card(card_i).name.lower()
        if name == "lightning energy":
            return 0
        if name == "counter energy":
            return 1
        if name == "reversal energy":
            return 2
        return 50

    def _regidrago_compressor_rank(self, me: Player, card_i: int) -> int:
        if me.card(card_i).name.lower() == "kyurem":
            return 0
        return 50

    def _compressor_ranked(self, me: Player, count: int, rank_fn) -> None:
        ranked = sorted(list(me.deck), key=lambda i: rank_fn(me, i))
        taken = 0
        for card_i in ranked:
            if taken >= count or rank_fn(me, card_i) >= 50:
                break
            if card_i not in me.deck:
                continue
            me.deck.remove(card_i)
            me.discard.append(card_i)
            taken += 1
            self._bump("battle_compressor")
        self.rng.shuffle(me.deck)

    def _look_top_keep_one(self, me: Player, who: str, look: int) -> None:
        n = min(int(look), len(me.deck))
        if n <= 0:
            return
        seen = me.deck[:n]
        me.deck = me.deck[n:]
        prefer = [p.lower() for p in self._pokemon_search_prefer(me, who)]

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            if name in prefer:
                return prefer.index(name)
            if me.card(card_i).is_energy:
                return 20
            return 30

        best = min(seen, key=rank)
        me.hand.append(best)
        for card_i in seen:
            if card_i != best:
                me.discard.append(card_i)
        self._bump("acro_bike")

    def _rescue_stretcher(self, me: Player, who: str, shuffle_count: int) -> None:
        pokemon = [i for i in me.discard if me.card(i).is_pokemon]
        if not pokemon:
            self._bump("rescue_stretcher_miss")
            return
        prefer = [p.lower() for p in self._pokemon_search_prefer(me, who)]

        def rank(card_i: int) -> int:
            name = me.card(card_i).name.lower()
            return prefer.index(name) if name in prefer else 40

        wanted = [card_i for card_i in pokemon if rank(card_i) < 40]
        count = max(0, int(shuffle_count))
        # Printed "or": take one wanted Pokémon to hand. Otherwise shuffle the
        # parsed count from discard into the deck.
        if wanted or len(pokemon) < count or count <= 0:
            pick = min(pokemon, key=rank)
            me.discard.remove(pick)
            me.hand.append(pick)
            self._bump("rescue_stretcher")
            return
        for card_i in pokemon[:count]:
            me.discard.remove(card_i)
            me.deck.append(card_i)
        self.rng.shuffle(me.deck)
        self._bump("rescue_stretcher_shuffle", count)

    def _shuffle_special_energy_to_deck(self, me: Player, count: int) -> None:
        specials = [i for i in list(me.discard) if is_special_energy(me.card(i))]
        take = specials[: max(0, count)]
        for card_i in take:
            me.discard.remove(card_i)
            me.deck.append(card_i)
        if take:
            self.rng.shuffle(me.deck)
            self._bump("special_charge", len(take))

    def _discard_tools_and_stadiums(self, me: Player, foe: Player, count: int) -> None:
        left = max(0, count)
        owner = self.stadium_owner
        if (
            left
            and self.stadium_name
            and owner is not None
            and owner is not me
            and not self._stadium_item_safe()
        ):
            self._clear_stadium()
            self._bump("field_blower")
            left -= 1
        for mon in list(foe.in_play()):
            if left <= 0 or mon.tool is None:
                continue
            foe.discard.append(mon.tool)
            mon.tool = None
            self._bump("field_blower")
            left -= 1

    def _battle_compressor(self, me: Player, count: int) -> None:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "electro_rain":
            self._compressor_ranked(me, count, self._electro_compressor_rank)
            return
        if self.strats[who].name == "regidrago":
            self._compressor_ranked(me, count, self._regidrago_compressor_rank)
            return
        if self.strats[who].name == "kecleon":
            # Up to 3 is the printed maximum. One Teammates is enough for VS Seeker.
            self._compressor_ranked(
                me,
                1,
                lambda player, idx: 0 if player.card(idx).name.lower() == "teammates" else 99,
            )
            return
        prefer = ["puzzle of time", "scoop up net", "junk arm"]
        ranked = []
        for i in me.deck:
            name = me.card(i).name.lower()
            ranked.append((prefer.index(name) if name in prefer else 40, i))
        ranked.sort()
        taken = 0
        for _, card_i in ranked:
            if taken >= count:
                break
            if card_i not in me.deck:
                continue
            me.deck.remove(card_i)
            me.discard.append(card_i)
            taken += 1
            self._bump("battle_compressor")
        self.rng.shuffle(me.deck)

    def _vs_seeker(self, me: Player) -> None:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "doll":
            doll_ai.seeker(self, me)
            return
        supporters = [i for i in me.discard if me.card(i).is_supporter]
        if not supporters:
            self._bump("vs_seeker_miss")
            return
        if self.strats[who].name == "kecleon":
            prefer = ["teammates", "arven", "boss's orders"]
            if not me.supporter_used:
                foe = self.players["b" if who == "a" else "a"]
                plan = self._kecleon_gust_plan(me, foe)
                active_prizes = self._kecleon_prizes_from_mon(foe, foe.active) if foe.active else 1
                need_teammates = me.ko_since_opp_turn and any(
                    me.card(i).name.lower() == "teammates" for i in supporters
                )
                if plan is not None and (plan[3] or (active_prizes == 0 and not need_teammates)):
                    prefer = ["boss's orders", "teammates", "arven"]
        else:
            prefer = ["wally", "professor's research"]

        def rank(idx: int) -> int:
            name = me.card(idx).name.lower()
            return prefer.index(name) if name in prefer else 10

        pick = min(supporters, key=rank)
        me.discard.remove(pick)
        me.hand.append(pick)
        self._bump("vs_seeker")

    def _mill_wally_needs_timing(self, me: Player, who: str, mon: Pokemon) -> bool:
        return mon.played_turn == self.turn or self._is_players_first_turn(who)

    def _mill_wally_wiglett(self, me: Player, who: str) -> Pokemon | None:
        """Wiglett Wally should evolve.

        Wally searches the deck. Once Wugtrio is already in hand, a Wiglett that
        has been out since last turn evolves on its own. A charged Wiglett whose
        evolution is still in the deck is the one that gets the search.
        """
        wigletts = [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == "wiglett"]
        if not wigletts:
            return None
        in_hand = any(me.card(i).name.lower() == "wugtrio" for i in me.hand)
        if in_hand:
            wigletts = [mon for mon in wigletts if self._mill_wally_needs_timing(me, who, mon)]
            if not wigletts:
                return None

        def key(mon: Pokemon) -> tuple[int, int, int]:
            return (
                0 if self._mill_wally_can_pay(me, mon) else 1,
                0 if mon is me.active else 1,
                0 if self._mill_wally_needs_timing(me, who, mon) else 1,
            )

        return sorted(wigletts, key=key)[0]

    def _mill_wally_can_pay(self, me: Player, target: Pokemon) -> bool:
        """Energy on that Wiglett, plus Energy in hand, after it becomes Wugtrio."""
        host = next((me.card(i) for i in list(me.deck) + list(me.hand) if me.card(i).name.lower() == "wugtrio"), None)
        if host is None:
            return False
        atk = self._mill_undersea(host)
        if atk is None:
            return False
        behind = self._prizes_behind(me)
        pool: list[str] = []
        for card_i in list(target.energy) + list(me.hand):
            card = me.card(card_i)
            if card.is_energy:
                pool.extend(energy_provided(card, prizes_behind=behind, host=host))
        return can_pay_energy(pool, list(atk.cost))

    def _mill_wally_score(self, me: Player, who: str) -> float:
        """Wally fetches Wugtrio from the deck onto a Wiglett that can attack.

        Crispin only finds Water Energy, and that Energy was landing on Wiglett.
        This supporter spends the turn the evolution is still in the deck. It
        waits for Colress when the Wiglett cannot pay Undersea yet.
        """
        target = self._mill_wally_wiglett(me, who)
        if target is None:
            return -8
        if not any(me.card(i).name.lower() == "wugtrio" for i in me.deck):
            return -8
        trios = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "wugtrio")
        if not self._mill_wally_can_pay(me, target):
            return 4 if trios == 0 else -4
        return 18 if trios == 0 else 12

    def _mill_hilda_needs_energy(self, me: Player) -> bool:
        """No Wiglett or Wugtrio can pay Undersea with the cards already held."""
        for mon in me.in_play():
            name = me.card(mon.card_i).name.lower()
            if name == "wugtrio" and self._mill_hand_completes(me, mon):
                return False
            if name == "wiglett" and self._mill_wally_can_pay(me, mon):
                return False
        return True

    def _mill_hilda_energy_prefer(self, me: Player) -> list[str]:
        """The Energy Hilda takes. A paid line keeps a card that stays attached."""
        if not self._mill_hilda_needs_energy(me):
            return ["Double Turbo Energy", "Water Energy", "Reversal Energy", "Ignition Energy"]
        if self._prizes_behind(me):
            return ["Reversal Energy", "Ignition Energy", "Double Turbo Energy", "Water Energy"]
        return ["Ignition Energy", "Double Turbo Energy", "Reversal Energy", "Water Energy"]

    def _mill_hilda_score(self, me: Player, who: str) -> float:
        """Hilda takes Wugtrio and the Energy that pays Undersea.

        Wally still evolves a Wiglett that can attack this turn, including one
        played this turn. Level Ball and Poffin stay ahead while Wiglett is
        missing, because this search cannot take a Basic.
        """
        trio_deck = any(me.card(i).name.lower() == "wugtrio" for i in me.deck)
        energy_deck = any(me.card(i).is_energy for i in me.deck)
        if not trio_deck and not energy_deck:
            return -8
        in_play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
        in_hand = {me.card(i).name.lower() for i in me.hand}
        have_wiglett = "wiglett" in in_play or "wiglett" in in_hand
        have_trio = "wugtrio" in in_play or "wugtrio" in in_hand
        if self._mill_wally_score(me, who) >= 12:
            return 6
        needs_energy = self._mill_hilda_needs_energy(me)
        if have_trio and needs_energy and energy_deck:
            return 16
        if have_trio:
            return -6
        if not have_wiglett:
            return 4
        if trio_deck and energy_deck and needs_energy:
            return 26
        if trio_deck:
            return 4
        if needs_energy and energy_deck:
            return 16
        return -6

    def _wally_evolve(self, me: Player, who: str, first_turn_ok: bool, just_played_ok: bool) -> None:
        if self._is_players_first_turn(who) and not first_turn_ok and not self._stadium_allows_immediate_evolve():
            if not just_played_ok:
                self._bump("wally_fail")
                return
        in_play = {me.card(m.card_i).name.lower(): m for m in me.in_play()}
        if self.strats[who].name == "mill":
            chosen = self._mill_wally_wiglett(me, who)
            if chosen is not None:
                in_play["wiglett"] = chosen
        prefer = (
            ["wugtrio"]
            if self.strats[who].name == "mill"
            else ["ambipom", "lopunny", "jumpluff", "porygon-z"]
        )
        scored: list[tuple[int, int, Pokemon]] = []
        for evo_i in me.deck:
            evo = me.card(evo_i)
            parent = (evo.evolves_from or "").lower()
            if not parent or parent not in in_play:
                continue
            target = in_play[parent]
            if target.played_turn != self.turn and not just_played_ok and not self._stadium_allows_immediate_evolve():
                if self.rules.first_turn_no_evolve and self._is_players_first_turn(who) and not first_turn_ok:
                    continue
            rank = prefer.index(evo.name.lower()) if evo.name.lower() in prefer else 20
            scored.append((rank, evo_i, target))
        if not scored:
            self._bump("wally_miss")
            return
        scored.sort(key=lambda row: (row[0], row[1]))
        target, evo_i = scored[0][2], scored[0][1]
        me.deck.remove(evo_i)
        me.hand.append(evo_i)
        self._do_evolve(me, target, evo_i)
        self.rng.shuffle(me.deck)
        self._bump("wally")

    def _recycle_items_from_discard(self, me: Player, count: int) -> None:
        who = "a" if me.name == "A" else "b"
        if self.strats[who].name == "doll":
            doll_ai.recycle_items(self, me, count)
            return
        items = [i for i in me.discard if me.card(i).is_item]
        prefer = ["puzzle of time", "scoop up net", "junk arm", "switch"]

        def rank(idx: int) -> int:
            name = me.card(idx).name.lower()
            return prefer.index(name) if name in prefer else 20

        items.sort(key=rank)
        taken = 0
        for card_i in items:
            if taken >= count:
                break
            me.discard.remove(card_i)
            me.hand.append(card_i)
            taken += 1
            self._bump("junk_hunt")
            self._log(f"{me.name} Junk Hunt takes {me.card(card_i).name}")

    def _crazy_code_attach(self, me: Player, who: str) -> None:
        if not self._has_crazy_code(me):
            return
        # Celebration engine drives Enriching attaches; still allow a single attach
        # if the engine is not running this strat.
        if self.strats[who].name == "celebration":
            return
        specials = [i for i in list(me.hand) if is_special_energy(me.card(i))]
        if not specials or not me.in_play():
            return
        target = me.active or me.in_play()[0]
        card_i = specials[0]
        me.hand.remove(card_i)
        target.energy.append(card_i)
        self._log(f"{me.name} Crazy Code attaches {me.card(card_i).name}")
        self._bump("crazy_code")
        self._resolve_energy_attach_from_hand(me, who, target, card_i)

    def _celebration_attach_enriching(self, me: Player, who: str) -> bool:
        if not self._has_crazy_code(me):
            return False
        enrich = next((i for i in me.hand if is_enriching_energy(me.card(i))), None)
        if enrich is None:
            return False
        hosts = [mon for mon in me.in_play() if self._has_return_self_to_hand(me, mon)]
        hosts.sort(key=lambda mon: 0 if mon is not me.active else 1)
        host = hosts[0] if hosts else None
        if host is None:
            for mon in me.in_play():
                name = me.card(mon.card_i).name.lower()
                if name == "abra" and mon is not me.active and self._scoop_legal(me.card(mon.card_i)):
                    host = mon
                    break
        if host is None:
            for mon in me.in_play():
                name = me.card(mon.card_i).name.lower()
                if name == "abra" and self._scoop_legal(me.card(mon.card_i)):
                    host = mon
                    break
        if host is None:
            for mon in me.in_play():
                if mon is me.active:
                    continue
                if self._scoop_legal(me.card(mon.card_i)) and me.card(mon.card_i).name.lower() not in self._celebration_keep_names():
                    host = mon
                    break
        if host is None:
            return False
        me.hand.remove(enrich)
        host.energy.append(enrich)
        self._bump("crazy_code")
        self._log(f"{me.name} Crazy Code attaches Enriching Energy to {me.card(host.card_i).name}")
        self._resolve_energy_attach_from_hand(me, who, host, enrich)
        return True

    def _speed_l_reserve_for_ambipom(self, me: Player) -> int:
        ambipom = self._named_mon(me, "Ambipom")
        if ambipom is None:
            return 0
        atk = self._hand_fling_attack(me, ambipom)
        if atk is None:
            return 0
        have = len(self._energy_pool(me, ambipom))
        return max(0, len(atk.cost) - have)

    def _celebration_attach_speed_l(self, me: Player, who: str, foe: Player) -> bool:
        if not self._has_crazy_code(me):
            return False
        speed = next((i for i in me.hand if is_speed_lightning_energy(me.card(i))), None)
        if speed is None:
            return False
        ambipom = self._named_mon(me, "Ambipom")
        lightning = self._speed_l_host(me)
        unpaid = ambipom is not None and not self._ambipom_can_pay(me, ambipom)
        speed_left = sum(1 for i in me.hand if is_speed_lightning_energy(me.card(i)))
        reserve = self._speed_l_reserve_for_ambipom(me)
        align = self._hand_fling_align_spent(me)
        buffered = (not unpaid) or self._hand_fling_would_ko(me, foe, spent=reserve + align)
        host = None
        if unpaid and buffered:
            host = ambipom
        elif lightning is not None and speed_left > reserve:
            host = lightning
        if host is None:
            return False
        me.hand.remove(speed)
        host.energy.append(speed)
        self._bump("crazy_code")
        self._log(f"{me.name} Crazy Code attaches Speed Lightning Energy to {me.card(host.card_i).name}")
        self._resolve_energy_attach_from_hand(me, who, host, speed)
        return True

    def _celebration_attach_draw_energy(self, me: Player, who: str) -> bool:
        if not self._has_crazy_code(me):
            return False
        draw = next((i for i in me.hand if is_draw_energy(me.card(i))), None)
        if draw is None:
            return False
        ambipom = self._named_mon(me, "Ambipom")
        hosts = [mon for mon in me.in_play() if self._has_return_self_to_hand(me, mon)]
        unpaid = ambipom is not None and not self._ambipom_can_pay(me, ambipom)
        host = None
        if unpaid:
            host = ambipom
        elif hosts:
            host = hosts[0]
        elif ambipom is not None:
            host = ambipom
        if host is None:
            return False
        me.hand.remove(draw)
        host.energy.append(draw)
        self._bump("crazy_code")
        self._log(f"{me.name} Crazy Code attaches Draw Energy to {me.card(host.card_i).name}")
        self._resolve_energy_attach_from_hand(me, who, host, draw)
        return True

    def _hand_named(self, me: Player, name: str) -> list[int]:
        key = name.lower()
        return [i for i in me.hand if me.card(i).name.lower() == key]

    def _play_named_item(self, me: Player, foe: Player, who: str, name: str) -> bool:
        found = self._first_named(me, name)
        if found is None:
            return False
        card = me.card(found)
        me.hand.remove(found)
        me.discard.append(found)
        self._resolve_trainer(me, foe, card, who=who, card_i=found)
        self._log(f"{me.name} plays {card.name}")
        return True

    def _replay_host(self, me: Player, who: str) -> bool:
        prefer = ("buneary", "hoppip", "abra")
        host = None
        for name in prefer:
            host = next(
                (
                    i
                    for i in me.hand
                    if me.card(i).name.lower() == name and self._is_playable_pokemon(me.card(i))
                ),
                None,
            )
            if host is not None:
                break
        if host is None:
            skip = self._celebration_keep_names()
            host = next(
                (
                    i
                    for i in me.hand
                    if self._is_playable_pokemon(me.card(i)) and me.card(i).name.lower() not in skip
                ),
                None,
            )
        if host is None:
            return False
        if me.active is None:
            me.hand.remove(host)
            me.active = Pokemon(card_i=host, played_turn=self.turn)
            self._log(f"{me.name} promotes {me.card(host).name}")
            return True
        if len(me.bench) >= self._bench_limit(me):
            return False
        me.hand.remove(host)
        me.bench.append(Pokemon(card_i=host, played_turn=self.turn))
        self._log(f"{me.name} benches {me.card(host).name}")
        self._on_benched(me, me.bench[-1], from_hand=True)
        return True

    def _celebration_park(self, me: Player) -> None:
        self._bump("hand_thirty")

    def _celebration_trim(self, me: Player, who: str) -> None:
        foe = self.players["b" if who == "a" else "a"]
        while len(me.hand) > 30:
            extra = next(
                (
                    i
                    for i in me.hand
                    if me.card(i).is_item
                    and me.card(i).name.lower()
                    not in {"puzzle of time", "scoop up net", "junk arm", "ultra ball", "switch"}
                ),
                None,
            )
            if extra is not None:
                card = me.card(extra)
                me.hand.remove(extra)
                me.discard.append(extra)
                self._resolve_trainer(me, foe, card, who=who, card_i=extra)
                continue
            basic = next((i for i in me.hand if self._is_playable_pokemon(me.card(i))), None)
            if basic is None:
                break
            if me.active is None:
                me.hand.remove(basic)
                me.active = Pokemon(card_i=basic, played_turn=self.turn)
            elif len(me.bench) < self._bench_limit(me):
                me.hand.remove(basic)
                me.bench.append(Pokemon(card_i=basic, played_turn=self.turn))
            else:
                break

    def _celebration_can_pay_junk_hunt(self, me: Player) -> bool:
        if not me.active:
            return False
        if me.card(me.active.card_i).name.lower() != "sableye":
            return False
        return can_pay_energy(self._energy_pool(me, me.active), ["Darkness"])

    def _celebration_can_attack(self, me: Player, foe: Player | None = None) -> bool:
        if not me.active:
            return False
        if me.card(me.active.card_i).name.lower() != "ambipom":
            return False
        if not self._ambipom_can_pay(me, me.active):
            return False
        if foe is None:
            who = "a" if me.name == "A" else "b"
            foe = self.players["b" if who == "a" else "a"]
        return self._hand_fling_would_ko(me, foe)

    def _celebration_attacker_idx(self, me: Player) -> int | None:
        if not me.bench:
            return None
        for idx, mon in enumerate(me.bench):
            if me.card(mon.card_i).name.lower() != "ambipom":
                continue
            if self._ambipom_can_pay(me, mon):
                return idx
        return None

    def _celebration_chump_idx(self, me: Player) -> int | None:
        if not me.bench:
            return None
        prefer = ("porygon", "aipom", "abra")

        def ok(mon: Pokemon) -> bool:
            name = me.card(mon.card_i).name.lower()
            if self._has_return_self_to_hand(me, mon):
                return False
            if name in {"buneary", "hoppip", "skiploom", "raikou v", "porygon-z", "ambipom"}:
                return False
            if self._is_pokemon_v(me.card(mon.card_i)):
                return False
            if any(is_enriching_energy(me.card(i)) for i in mon.energy):
                return False
            if any(is_speed_lightning_energy(me.card(i)) for i in mon.energy):
                return False
            return True

        for want in prefer:
            for idx, mon in enumerate(me.bench):
                if me.card(mon.card_i).name.lower() != want:
                    continue
                if not ok(mon):
                    continue
                return idx
        for idx, mon in enumerate(me.bench):
            if ok(mon):
                return idx
        return None

    def _celebration_align_attacker(self, me: Player, who: str) -> None:
        if not me.active or not me.bench:
            return
        foe = self.players["b" if who == "a" else "a"]
        if self._celebration_can_attack(me, foe):
            return
        idx = None
        if self._hand_fling_ready(me, foe):
            idx = self._celebration_attacker_idx(me)
        else:
            active_name = me.card(me.active.card_i).name.lower()
            if active_name == "ambipom":
                idx = self._celebration_chump_idx(me)
            elif active_name == "raikou v":
                idx = None
        if idx is None:
            return
        self._celebration_move_into(me, who, idx)

    def _celebration_move_into(self, me: Player, who: str, idx: int) -> bool:
        foe = self.players["b" if who == "a" else "a"]
        switch_i = self._first_named(me, "Switch")
        if switch_i is not None:
            still_ko = not self._hand_fling_would_ko(me, foe) or self._hand_fling_would_ko(me, foe, spent=1)
            if still_ko:
                me.hand.remove(switch_i)
                me.discard.append(switch_i)
                return self._play_switch(me, who, idx)
        if me.active and any(is_enriching_energy(me.card(i)) for i in me.active.energy):
            return False
        if me.active and any(is_speed_lightning_energy(me.card(i)) for i in me.active.energy):
            return False
        if me.active and any(is_draw_energy(me.card(i)) for i in me.active.energy):
            return False
        return self._do_retreat_into(me, idx)

    def _celebration_discard_named(self, me: Player, name: str) -> int:
        key = name.lower()
        return sum(1 for i in me.discard if me.card(i).name.lower() == key)

    def _celebration_should_bounce(
        self, me: Player, foe: Player, puzzles: list[int], net: int | None, host: Pokemon | None
    ) -> bool:
        if host is None or net is None or len(puzzles) < 2:
            return False
        if self._hand_fling_ready(me, foe):
            return False
        return True

    def _celebration_junk_arm_helps(self, me: Player, puzzles: list[int], net: int | None) -> bool:
        if self._first_named(me, "Junk Arm") is None:
            return False
        return net is None and self._celebration_discard_named(me, "Scoop Up Net") > 0

    def _celebration_engine(self, me: Player, who: str) -> None:
        foe = self.players["b" if who == "a" else "a"]
        for _ in range(32):
            if getattr(self, "winner", None):
                return
            if self._celebration_attach_speed_l(me, who, foe):
                continue
            if self._celebration_attach_enriching(me, who):
                continue
            if self._celebration_attach_draw_energy(me, who):
                continue
            if self._hand_fling_ready(me, foe):
                return
            bounce = self._enriching_on_bounce_host(me)
            if bounce is not None and len(me.in_play()) >= 2:
                name = me.card(bounce.card_i).name.lower()
                event = "big_jump" if name == "lopunny" else "leave_it_to_the_wind" if name == "jumpluff" else "return_self_to_hand"
                bounce_name = me.card(bounce.card_i).name
                if self._return_mon_to_hand(me, bounce, event=event):
                    if event == "big_jump":
                        self._log(f"{bounce_name} Big Jump")
                    elif event == "leave_it_to_the_wind":
                        self._log(f"{bounce_name} Leave It to the Wind")
                    else:
                        self._log(f"{me.name} returns {bounce_name} to hand")
                    self._replay_host(me, who)
                    self._evolve(me, foe, who)
                    continue
            host = self._enriching_on_scoopable(me)
            puzzles = self._hand_named(me, "Puzzle of Time")
            net = self._first_named(me, "Scoop Up Net")
            while self._celebration_junk_arm_helps(me, puzzles, net):
                before = self.events.get("junk_arm", 0)
                if not self._play_named_item(me, foe, who, "Junk Arm"):
                    break
                if self.events.get("junk_arm", 0) == before:
                    break
                puzzles = self._hand_named(me, "Puzzle of Time")
                net = self._first_named(me, "Scoop Up Net")
                host = self._enriching_on_scoopable(me)
            if host is None and not any(is_enriching_energy(me.card(i)) for i in me.hand):
                if len(puzzles) >= 2 and any(is_enriching_energy(me.card(i)) for i in me.discard):
                    if self._play_named_item(me, foe, who, "Puzzle of Time"):
                        if len(self._hand_named(me, "Puzzle of Time")) >= 2:
                            self._play_named_item(me, foe, who, "Puzzle of Time")
                        continue
            if not self._celebration_should_bounce(me, foe, puzzles, net, host):
                break
            if not self._play_named_item(me, foe, who, "Scoop Up Net"):
                break
            if not self._replay_host(me, who):
                break
            if not self._play_named_item(me, foe, who, "Puzzle of Time"):
                break

    def _roast_main(self, me: Player, foe: Player, who: str) -> None:
        # Evolution Incense takes Chandelure once a Lampent is in hand or in play.
        # Lampent is only the fallback while a Litwick still has no Stage 1.
        # Hyper Aroma takes Lampent, and stops once four Lampent are in hand or in play.
        # Broken Time-Space then lets a Litwick played this turn evolve into both.
        # Celebi ◇ devolves a benched Chandelure the same turn it can pay.
        self._roast_bench(me, who)
        self._roast_trainers(me, foe, who)
        self._roast_bench(me, who)
        self._use_grand_tree(me, who)
        self._roast_evolve_lampent(me, who)
        if self._roast_chandelure_hand(me):
            self._roast_park_line(me, who)
        self._roast_evolve_chandelure(me, who)
        self._roast_play_celebi(me)
        self._roast_attach(me)
        self._roast_scarf(me, who)
        # Devolution Spray is only for a Chandelure Time Distortion will not reach.
        # The printed sentence stops that Pokémon from evolving this turn.
        self._roast_sprays(me, foe, who)
        self._note_roast_mill(who)
        flicker = self._roast_flicker_target(me, foe)
        if flicker is not None and self._roast_flicker_ready(me, flicker):
            if self._roast_bring(me, who, lambda mon, held=flicker: mon is held, pay=True):
                return
        if self._roast_benched_chandelure(me) and self._roast_can_pay_time(me):
            if self._roast_bring(
                me,
                who,
                lambda mon: "celebi" in me.card(mon.card_i).name.lower() and self._roast_can_devolve(me, mon),
            ):
                return
        self._roast_align_sleep(me, who)

    def _roast_commit(self, me: Player, who: str) -> None:
        self._roast_play_celebi(me)
        self._roast_attach(me)
        self._roast_scarf(me, who)
        if not self._roast_bring(
            me,
            who,
            lambda mon: "celebi" in me.card(mon.card_i).name.lower() and self._roast_can_devolve(me, mon),
        ):
            return
        if self._roast_legal_lampent(me, who) >= 3 and self._roast_chandelure_hand(me) >= 3:
            self._roast_evolve_chandelure(me, who)
            self._note_roast_mill(who)

    def _roast_can_attack_turn(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        return not (self.turn == 1 and who == self.first and self.rules.first_player_no_attack)

    def _roast_active_stuck(self, me: Player) -> bool:
        if me.active is None:
            return False
        if me.active.status & (ST_PARALYZED | ST_ASLEEP):
            return True
        if me.retreated or me.active.retreat_locked:
            return True
        if self._proxy_cant_retreat(me.card(me.active.card_i)):
            return True
        return len(me.active.energy) < self._retreat_cost(me, me.active)

    def _roast_pichu_here(self, me: Player) -> bool:
        return any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
            self._prints_playground(me.card(i)) for i in me.hand
        )

    def _roast_awake_pichu(self, me: Player, mon: Pokemon) -> bool:
        return self._prints_playground(me.card(mon.card_i)) and not (mon.status & (ST_PARALYZED | ST_ASLEEP))

    def _roast_pichu_reachable(self, me: Player) -> bool:
        if me.active is not None and self._roast_awake_pichu(me, me.active):
            return True
        benched = any(self._roast_awake_pichu(me, mon) for mon in me.bench)
        in_hand = any(self._prints_playground(me.card(i)) for i in me.hand)
        if not benched and not in_hand:
            return False
        if in_hand and not benched and me.active is not None and len(me.bench) >= self._bench_limit(me):
            return False
        if me.active is None:
            return True
        if not self._roast_active_stuck(me):
            return True
        return self._first_named(me, "Switch") is not None and not me.item_lock

    def _roast_is_wall_card(self, card: Card) -> bool:
        return self._prints_eeeeeeek(card) or self._prints_playground(card)

    def _roast_wall_in_play(self, me: Player) -> bool:
        return any(self._roast_is_wall_card(me.card(mon.card_i)) for mon in me.in_play())

    def _roast_wall_present(self, me: Player) -> bool:
        return self._roast_wall_in_play(me) or any(self._roast_is_wall_card(me.card(i)) for i in me.hand)

    def _roast_reserve_slot(self, me: Player) -> int:
        """Celebi ◇ needs one Bench spot on the turn it comes up."""
        if self._roast_celebi(me) is not None:
            return 0
        return 1

    def _roast_open_slots(self, me: Player) -> int:
        return max(0, self._bench_limit(me) - len(me.bench) - self._roast_reserve_slot(me))

    def _roast_chandelure_hand(self, me: Player) -> int:
        return sum(1 for i in me.hand if me.card(i).name.lower() == "chandelure")

    def _roast_benched_chandelure(self, me: Player) -> bool:
        return any(me.card(mon.card_i).name.lower() == "chandelure" for mon in me.bench)

    def _roast_legal_lampent(self, me: Player, who: str) -> int:
        return sum(
            1
            for mon in me.bench
            if me.card(mon.card_i).name.lower() == "lampent" and self._can_evolve_now(me, who, mon)
        )

    def _roast_celebi_in_hand(self, me: Player) -> bool:
        return any("celebi" in me.card(i).name.lower() for i in me.hand)

    def _roast_celebi_reachable(self, me: Player) -> bool:
        if self._roast_celebi(me) is not None:
            return True
        if not self._roast_celebi_in_hand(me):
            return False
        if me.active is None:
            return True
        return len(me.bench) < self._bench_limit(me)

    def _roast_can_pay_time(self, me: Player) -> bool:
        mon = self._roast_celebi(me)
        if mon is not None and self._roast_can_devolve(me, mon):
            return True
        if me.energy_attached:
            return False
        return any(is_basic_energy(me.card(i)) for i in me.hand)

    def _roast_can_bring_celebi(self, me: Player) -> bool:
        mon = self._roast_celebi(me)
        if mon is None and not self._roast_celebi_in_hand(me):
            return False
        if mon is None and me.active is not None and len(me.bench) >= self._bench_limit(me):
            return False
        if me.active is None or mon is me.active:
            return True
        if not self._roast_active_stuck(me) and self._retreat_cost(me, me.active) == 0:
            return True
        return self._first_named(me, "Switch") is not None and not me.item_lock

    def _roast_pieces_ready(self, me: Player, who: str) -> bool:
        return (
            self._roast_can_attack_turn(me)
            and self._roast_legal_lampent(me, who) >= 3
            and self._roast_chandelure_hand(me) >= 3
            and self._roast_celebi_reachable(me)
            and self._roast_can_pay_time(me)
        )

    def _roast_nine_ready(self, me: Player, who: str) -> bool:
        return self._roast_pieces_ready(me, who) and self._roast_can_bring_celebi(me)

    def _roast_should_mill(self, me: Player, who: str) -> bool:
        if not self._roast_can_attack_turn(me) or not self._roast_can_pay_time(me):
            return False
        if not self._roast_can_bring_celebi(me):
            return False
        if self._roast_benched_chandelure(me):
            return True
        return self._roast_nine_ready(me, who)

    def _roast_close(self, me: Player, who: str) -> bool:
        """Celebi ◇, the scarf, and a Fire Energy are worth holding."""
        if self._roast_benched_chandelure(me):
            return True
        return self._roast_legal_lampent(me, who) >= 3 and self._roast_chandelure_hand(me) >= 1

    def _roast_lampent_after_this_turn(self, me: Player, who: str) -> int:
        """Lampent already out, plus Litwick this turn can still evolve."""
        have = 0
        ready = 0
        for mon in me.in_play():
            name = me.card(mon.card_i).name.lower()
            if name in {"lampent", "chandelure"}:
                have += 1
            elif name == "litwick" and self._can_evolve_now(me, who, mon):
                ready += 1
        lamp_hand = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        return have + min(ready, lamp_hand)

    def _roast_need_bodies(self, me: Player) -> bool:
        """A wall or another Litwick still fits, and the line is short of three."""
        if self._roast_open_slots(me) <= 0:
            return False
        if not self._roast_wall_present(me):
            return True
        return self._roast_lines(me) < 3

    def _roast_wants_energy(self, me: Player, who: str) -> bool:
        if self._roast_can_pay_time(me):
            return False
        return self._roast_close(me, who)

    def _roast_playground_pick(self, player: Player) -> int | None:
        """Litwick, then Celebi ◇. The printed attack has no count.

        Extra Pichu stays in the deck. Basics played this way cannot evolve this turn.
        """
        if len(player.bench) >= self._bench_limit(player):
            return None
        if self._roast_lines(player) < 4:
            for card_i in player.deck:
                card = player.card(card_i)
                if card.is_basic and card.is_pokemon and card.name.lower() == "litwick":
                    return card_i
        if self._roast_celebi(player) is None:
            for card_i in player.deck:
                if "celebi" in player.card(card_i).name.lower():
                    return card_i
        return None

    def _roast_wants_playground(self, me: Player, who: str) -> bool:
        if not self._roast_can_attack_turn(me) or self._roast_playground_pick(me) is None:
            return False
        if (
            self._roast_benched_chandelure(me)
            and self._roast_can_pay_time(me)
            and self._roast_can_bring_celebi(me)
        ):
            return False
        return self._roast_pichu_reachable(me)

    def _roast_named(self, me: Player, zone: list[int], name: str) -> bool:
        want = name.lower()
        return any(me.card(i).name.lower() == want for i in zone)

    def _roast_lines(self, me: Player) -> int:
        names = {"litwick", "lampent", "chandelure"}
        return sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() in names)

    def _roast_celebi(self, me: Player) -> Pokemon | None:
        for mon in me.in_play():
            if "celebi" in me.card(mon.card_i).name.lower():
                return mon
        return None

    def _roast_celebi_bare(self, me: Player) -> bool:
        mon = self._roast_celebi(me)
        return mon is not None and mon.tool is None

    def _roast_can_devolve(self, me: Player, mon: Pokemon) -> bool:
        card = me.card(mon.card_i)
        atk = next((a for a in card.attacks if any(e.get("kind") == "devolve_benched" for e in a.effects)), None)
        if atk is None:
            return False
        return can_pay_energy(self._energy_pool(me, mon), atk.cost)

    def _roast_awake_cleffa(self, me: Player, mon: Pokemon) -> bool:
        return self._prints_eeeeeeek(me.card(mon.card_i)) and not (mon.status & (ST_PARALYZED | ST_ASLEEP))

    def _roast_cleffa_can_attack(self, me: Player) -> bool:
        if me.active is not None and self._roast_awake_cleffa(me, me.active):
            return True
        benched = any(self._roast_awake_cleffa(me, mon) for mon in me.bench)
        in_hand = any(self._prints_eeeeeeek(me.card(i)) for i in me.hand)
        if not benched and not in_hand:
            return False
        if in_hand and not benched and me.active is not None and len(me.bench) >= self._bench_limit(me):
            return False
        if me.active is None:
            return True
        if not self._roast_active_stuck(me) and self._retreat_cost(me, me.active) == 0:
            return True
        if self._roast_active_stuck(me):
            return self._first_named(me, "Switch") is not None and not me.item_lock
        return self._retreat_cost(me, me.active) == 0

    def _roast_level_helps(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        deck = {me.card(i).name.lower() for i in me.deck}
        if self._roast_wants_playground(me, who):
            return "lampent" in deck
        pichu_ready = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
            self._prints_playground(me.card(i)) for i in me.hand
        )
        if not pichu_ready and "pichu" in deck:
            return True
        if not self._roast_wall_present(me) and self._roast_open_slots(me) > 0 and ({"cleffa", "pichu"} & deck):
            return True
        if self._roast_lines(me) < 4 and "litwick" in deck and self._roast_open_slots(me) > 0:
            return True
        unevolved = any(me.card(mon.card_i).name.lower() == "litwick" for mon in me.in_play())
        lamp = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        lamp += sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "lampent")
        return bool(unevolved and lamp < 4 and "lampent" in deck)

    def _roast_poffin_helps(self, me: Player) -> bool:
        if self._roast_open_slots(me) <= 0:
            return False
        deck = {me.card(i).name.lower() for i in me.deck}
        if self._roast_lines(me) < 4 and "litwick" in deck:
            return True
        pichu_ready = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
            self._prints_playground(me.card(i)) for i in me.hand
        )
        if not pichu_ready and "pichu" in deck:
            return True
        if (
            self._roast_lines(me) >= 3
            and "igglybuff" in deck
            and not any(self._sleepy_voice_card(me.card(mon.card_i)) for mon in me.in_play())
            and not any(self._sleepy_voice_card(me.card(i)) for i in me.hand)
        ):
            return True
        return not self._roast_wall_present(me) and bool({"cleffa", "pichu"} & deck)

    def _roast_keeps(self, me: Player, who: str, card: Card) -> bool:
        """A card Eeeeeeek would shuffle away before the nine-card turn is ready.

        Chandelure in hand is fuel for the shuffle until this turn leaves three
        Lampent. Celebi ◇ stays in the deck or the hand and is not a reason to
        stop sleeping.
        """
        name = card.name.lower()
        if name == "chandelure":
            return True
        if name == "dawn" or name == "evolution incense":
            return True
        if name == "hyper aroma":
            return self._roast_lampent_short(me) > 0
        if name == "jacq":
            return bool(self._roast_jacq_picks(me, who))
        if name == "hop":
            return self._roast_hop_safe(me, card)
        if name == "devolution spray":
            return self._roast_wants_spray(me, who)
        if name == "hisuian heavy ball":
            return self._roast_heavy_best(me) is not None
        if name == "broken time-space" and (self.stadium_name or "").lower() != "broken time-space":
            return True
        if name == "grand tree":
            return (self.stadium_name or "").lower() != "grand tree"
        if self._prints_playground(card) and not any(
            self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()
        ):
            return True
        if name == "lampent":
            return any(
                me.card(mon.card_i).name.lower() == "litwick" and not self._can_evolve_now(me, who, mon)
                for mon in me.in_play()
            )
        if "celebi" in name or name == "rescue scarf":
            if name == "rescue scarf" and self._roast_celebi(me) is not None and not self._roast_celebi_bare(me):
                return False
            return self._roast_close(me, who)
        if is_basic_energy(card):
            if not self._roast_close(me, who):
                return False
            mon = self._roast_celebi(me)
            return mon is None or not self._roast_can_devolve(me, mon)
        return False

    def _roast_plan_attack(self, me: Player, foe: Player, who: str) -> bool:
        """Time Distortion, Flickering Flames, a wanted Playground, and a wanted Eeeeeeek.

        Leech Seed is not the mill. Mountain Roasting already happened when
        Chandelure was played from the hand, before this check.
        """
        if not me.active or not self._roast_can_attack_turn(me):
            return False
        if me.active.status & (ST_ASLEEP | ST_PARALYZED):
            return False
        card = me.card(me.active.card_i)
        if (
            "celebi" in card.name.lower()
            and self._roast_benched_chandelure(me)
            and self._roast_can_devolve(me, me.active)
        ):
            return True
        if self._prints_playground(card) and self._roast_wants_playground(me, who):
            return True
        if self._prints_eeeeeeek(card) and self._roast_wants_eeek(me, who):
            return True
        if (
            foe.active is not None
            and not (foe.active.status & ST_ASLEEP)
            and self._roast_flicker_ready(me, me.active)
            and not self._roast_wants_playground(me, who)
        ):
            return True
        return self._payable_attack(me, me.active, foe, "mill_opponent")

    def _roast_wants_sleepy_voice(self, me: Player, foe: Player, who: str) -> bool:
        return doll_ai.benefit_sleepy_voice(self, me, foe, self._roast_plan_attack(me, foe, who))

    def _roast_wants_eeek(self, me: Player, who: str) -> bool:
        if not self._roast_can_attack_turn(me) or not me.deck or not self._roast_cleffa_can_attack(me):
            return False
        if self._roast_should_mill(me, who) or self._roast_benched_chandelure(me):
            return False
        return not any(self._roast_keeps(me, who, me.card(i)) for i in me.hand)

    def _roast_play_basic(self, me: Player, card_i: int) -> bool:
        if card_i not in me.hand:
            return False
        if me.active is None:
            me.hand.remove(card_i)
            me.active = Pokemon(card_i=card_i, played_turn=self.turn)
            self._bump(f"saw_play:{me.card(card_i).name}")
            self._log(f"{me.name} promotes {me.card(card_i).name}")
            return True
        if len(me.bench) >= self._bench_limit(me):
            return False
        me.hand.remove(card_i)
        me.bench.append(Pokemon(card_i=card_i, played_turn=self.turn))
        self._bump(f"saw_play:{me.card(card_i).name}")
        self._log(f"{me.name} benches {me.card(card_i).name}")
        self._on_benched(me, me.bench[-1], from_hand=True)
        return True

    def _roast_take(self, me: Player, pred) -> int | None:
        for card_i in me.hand:
            if pred(me.card(card_i)):
                return card_i
        return None

    def _roast_bench(self, me: Player, who: str) -> None:
        if me.active is None:
            for pred in (
                self._prints_playground,
                self._prints_eeeeeeek,
                lambda c: c.name.lower() == "litwick",
                lambda c: c.is_pokemon and "celebi" in c.name.lower(),
                self._sleepy_voice_card,
            ):
                card_i = self._roast_take(me, pred)
                if card_i is not None and self._roast_play_basic(me, card_i):
                    break
        if not self._roast_wall_in_play(me) and self._roast_open_slots(me) > 0:
            for pred in (self._prints_eeeeeeek, self._prints_playground):
                card_i = self._roast_take(me, pred)
                if card_i is not None and self._roast_play_basic(me, card_i):
                    break
        while self._roast_lines(me) < 3 and self._roast_open_slots(me) > 0:
            litwick = self._roast_take(me, lambda c: c.name.lower() == "litwick")
            if litwick is None or not self._roast_play_basic(me, litwick):
                break
        # The fourth line waits. One sleeper takes that slot once three lines are out,
        # or once no Litwick remains in hand. Celebi ◇ still has its reserved spot.
        litwick_left = self._roast_take(me, lambda c: c.name.lower() == "litwick") is not None
        if (
            not any(self._sleepy_voice_card(me.card(mon.card_i)) for mon in me.in_play())
            and self._roast_open_slots(me) > 0
            and (self._roast_lines(me) >= 3 or not litwick_left)
        ):
            sleeper = self._roast_take(me, self._sleepy_voice_card)
            if sleeper is not None:
                self._roast_play_basic(me, sleeper)
        while self._roast_lines(me) < 4 and self._roast_open_slots(me) > 0:
            litwick = self._roast_take(me, lambda c: c.name.lower() == "litwick")
            if litwick is None or not self._roast_play_basic(me, litwick):
                break
        self._roast_play_celebi(me)

    def _roast_play_celebi(self, me: Player) -> None:
        if self._roast_celebi(me) is not None:
            return
        celebi = self._roast_take(me, lambda c: c.is_pokemon and "celebi" in c.name.lower())
        if celebi is not None:
            self._roast_play_basic(me, celebi)

    def _roast_needs_switch(self, me: Player) -> bool:
        if not me.active or not self._roast_active_stuck(me):
            return False
        who = "a" if me.name == "A" else "b"
        if self._roast_benched_chandelure(me) or self._roast_pieces_ready(me, who):
            return self._roast_celebi(me) is not None or self._roast_celebi_in_hand(me)
        active = me.card(me.active.card_i)
        if self._roast_is_wall_card(active):
            return False
        return any(self._roast_is_wall_card(me.card(mon.card_i)) for mon in me.bench)

    def _roast_attack_sleeps_opponent(self, atk) -> bool:
        return any(
            effect.get("kind") == "status"
            and effect.get("status") == "asleep"
            and effect.get("target") != "self"
            for effect in atk.effects
        )

    def _roast_flicker_attack(self, card: Card):
        for atk in card.attacks:
            if self._roast_attack_sleeps_opponent(atk):
                return atk
        return None

    def _roast_fire_in_hand(self, me: Player) -> int | None:
        for card_i in me.hand:
            card = me.card(card_i)
            if is_basic_energy(card) and (card.energy_type or "") == "Fire":
                return card_i
        return None

    def _roast_flicker_ready(self, me: Player, mon: Pokemon) -> bool:
        if mon.status & (ST_ASLEEP | ST_PARALYZED):
            return False
        atk = self._roast_flicker_attack(me.card(mon.card_i))
        if atk is None:
            return False
        foe = self.players["b" if me.name == "A" else "a"]
        return can_pay_energy(self._energy_pool(me, mon), self._attack_cost(me, mon, atk, foe))

    def _roast_could_pay_flicker(self, me: Player, mon: Pokemon) -> bool:
        if self._roast_flicker_ready(me, mon):
            return True
        if me.energy_attached or mon.status & (ST_ASLEEP | ST_PARALYZED):
            return False
        atk = self._roast_flicker_attack(me.card(mon.card_i))
        if atk is None or self._roast_fire_in_hand(me) is None:
            return False
        foe = self.players["b" if me.name == "A" else "a"]
        pool = list(self._energy_pool(me, mon))
        return can_pay_energy(pool + ["Fire"], self._attack_cost(me, mon, atk, foe))

    def _roast_can_reach(self, me: Player, mon: Pokemon, *, pay: bool) -> bool:
        if mon is me.active:
            return not (mon.status & (ST_ASLEEP | ST_PARALYZED))
        if mon not in me.bench:
            return False
        if me.active is None:
            return True
        if self._roast_active_stuck(me):
            return self._first_named(me, "Switch") is not None and not me.item_lock
        cost = self._retreat_cost(me, me.active)
        if cost == 0:
            return True
        return pay and len(me.active.energy) >= cost

    def _roast_flicker_target(self, me: Player, foe: Player) -> Pokemon | None:
        """One Litwick that can put the opponent's Active to sleep this turn.

        Playground still takes the attack while the bench needs Basics.
        The Litwick stays unevolved so Flickering Flames can be used.
        """
        who = "a" if me.name == "A" else "b"
        if not self._roast_can_attack_turn(me) or foe.active is None:
            return None
        if foe.active.status & ST_ASLEEP or self._roast_wants_playground(me, who):
            return None
        ranked: list[tuple[int, int, Pokemon]] = []
        for mon in me.in_play():
            if not self._roast_could_pay_flicker(me, mon):
                continue
            if not self._roast_can_reach(me, mon, pay=True):
                continue
            paid = 0 if self._roast_flicker_ready(me, mon) else 1
            spot = 1 if mon is me.active else 0
            ranked.append((paid, spot, mon))
        if not ranked:
            return None
        ranked.sort(key=lambda row: (row[0], row[1]))
        return ranked[0][2]

    def _roast_bts_needed(self, me: Player, who: str) -> bool:
        """A Pokémon played this turn still has its next stage in hand.

        The Litwick held for Flickering Flames is not that body. A Litwick
        still in hand counts when this turn can put it into play and Lampent
        is already in hand.
        """
        foe = self.players["b" if me.name == "A" else "a"]
        reserved = self._roast_flicker_target(me, foe)
        for mon in me.in_play():
            if mon is reserved or mon.played_turn != self.turn:
                continue
            name = me.card(mon.card_i).name.lower()
            if any((me.card(i).evolves_from or "").lower() == name for i in me.hand):
                return True
        if self._roast_lines(me) >= 4:
            return False
        if not self._roast_named(me, me.hand, "Litwick") or not self._roast_named(me, me.hand, "Lampent"):
            return False
        if me.active is None:
            return True
        return len(me.bench) < self._bench_limit(me)

    def _roast_wants_bts(self, me: Player, who: str) -> bool:
        """Play Broken Time-Space only when this turn still needs that stadium."""
        if (self.stadium_name or "").lower() == "broken time-space":
            return False
        return self._roast_bts_needed(me, who)

    def _roast_bts_stays(self, me: Player, who: str) -> bool:
        if not self._roast_bts_needed(me, who):
            return False
        if (self.stadium_name or "").lower() == "broken time-space":
            return True
        return self._roast_named(me, me.hand, "Broken Time-Space")

    def _roast_incense_choice(self, me: Player) -> str | None:
        """The next Evolution Pokémon Evolution Incense should take.

        Chandelure comes first once a Lampent is in hand or in play. Lampent is
        only the fallback while a Litwick still has no Stage 1. With neither
        piece out, leave the Item so a Chandelure does not sit in hand.
        """
        def count(zone: list[int], name: str) -> int:
            return sum(1 for i in zone if me.card(i).name.lower() == name)

        play = [mon.card_i for mon in me.in_play()]
        room = max(0, self._bench_limit(me) - len(me.bench))
        litwick = count(play, "litwick") + min(count(me.hand, "litwick"), room)
        lampent = count(play, "lampent") + count(me.hand, "lampent")
        deck_lamp = count(me.deck, "lampent")
        deck_chand = count(me.deck, "chandelure")
        if deck_chand and lampent > 0:
            return "Chandelure"
        if litwick > lampent and deck_lamp:
            return "Lampent"
        return None

    def _roast_lampent_short(self, me: Player) -> int:
        """Lampent still short of the four lines, and still sitting in the deck.

        Hyper Aroma's printed "up to N" is the search_stage1 count on the card.
        Four is the candle line, the same bound the other Lampent searches use.
        """
        have = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        have += sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "lampent")
        deck = sum(1 for i in me.deck if me.card(i).name.lower() == "lampent")
        return min(deck, max(0, 4 - have))

    def _roast_aroma_take(self, me: Player, card: Card | None = None) -> int:
        """How many Lampent this Hyper Aroma would take. The cap is the printed count."""
        short = self._roast_lampent_short(me)
        if short <= 0:
            return 0
        source = card if card is not None and card.name.lower() == "hyper aroma" else None
        if source is None:
            for card_i in (*me.hand, *me.deck):
                found = me.card(card_i)
                if found.name.lower() == "hyper aroma":
                    source = found
                    break
        if source is None:
            return 0
        printed = 0
        for eff in parse_trainer_effects(source.text or ""):
            if eff.get("kind") == "search_stage1":
                printed = int(eff.get("count") or 0)
                break
        if printed <= 0:
            return 0
        return min(printed, short)

    def _roast_jacq_choice(self, me: Player, who: str, taken: dict[str, int]) -> str | None:
        """Next Evolution Pokémon for one of Jacq's two picks.

        Litwick that Playground will bench still need a Lampent. Chandelure waits
        until a Lampent is in hand or in play, including one this Jacq already took.
        """

        def count(zone: list[int], name: str) -> int:
            return sum(1 for i in zone if me.card(i).name.lower() == name)

        play = [mon.card_i for mon in me.in_play()]
        room = max(0, self._bench_limit(me) - len(me.bench))
        incoming = 0
        if self._roast_wants_playground(me, who):
            incoming = min(count(me.deck, "litwick"), max(0, 4 - self._roast_lines(me)))
        litwick = count(play, "litwick") + min(count(me.hand, "litwick"), room) + incoming
        lampent = count(play, "lampent") + count(me.hand, "lampent") + taken.get("Lampent", 0)
        deck_lamp = count(me.deck, "lampent") - taken.get("Lampent", 0)
        deck_chand = count(me.deck, "chandelure") - taken.get("Chandelure", 0)
        if litwick > lampent and deck_lamp > 0:
            return "Lampent"
        if deck_chand > 0 and lampent > 0:
            return "Chandelure"
        return None

    def _roast_hop_amount(self, card: Card) -> int:
        for eff in parse_trainer_effects(card.text or ""):
            if eff.get("kind") == "draw":
                return int(eff.get("amount") or 0)
        return 0

    def _roast_hop_safe(self, me: Player, card: Card) -> bool:
        """Draw only while five cards would remain for later turns."""
        amount = self._roast_hop_amount(card)
        return amount > 0 and len(me.deck) >= amount + 5

    def _roast_line_uncovered(self, me: Player, who: str) -> bool:
        """A Lampent can evolve with no Chandelure in hand, or a Litwick still needs Lampent."""
        if self._roast_legal_lampent(me, who) > self._roast_chandelure_hand(me):
            return True
        open_litwick = sum(
            1
            for mon in me.in_play()
            if me.card(mon.card_i).name.lower() == "litwick" and self._can_evolve_now(me, who, mon)
        )
        lamp_hand = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        return open_litwick > lamp_hand

    def _roast_jacq_picks(self, me: Player, who: str) -> list[str]:
        taken: dict[str, int] = {}
        picks: list[str] = []
        for _ in range(2):
            choice = self._roast_jacq_choice(me, who, taken)
            if not choice:
                break
            picks.append(choice)
            taken[choice] = taken.get(choice, 0) + 1
        return picks

    def _roast_jacq_before_dawn(self, me: Player, who: str) -> bool:
        picks = self._roast_jacq_picks(me, who)
        if not picks:
            return False
        if len(picks) >= 2 or self._roast_wants_playground(me, who):
            return True
        return not self._roast_dawn_helps(me)

    def _roast_dawn_helps(self, me: Player) -> bool:
        names = {me.card(i).name.lower() for i in me.deck}
        if "chandelure" in names or "lampent" in names:
            return True
        if "litwick" in names and self._roast_lines(me) < 4:
            return True
        pichu_ready = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
            self._prints_playground(me.card(i)) for i in me.hand
        )
        if "pichu" in names and not pichu_ready:
            return True
        if any("celebi" in name for name in names) and self._roast_celebi(me) is None and not self._roast_celebi_in_hand(me):
            return True
        return False

    def _roast_heavy_best(self, me: Player) -> tuple[int, int] | None:
        """Greedy face-down prize: Celebi ◇, then a missing Litwick, then a stuck Pichu or Cleffa.

        The score is what one copy is worth against leaving an Item in the prizes.
        100 Celebi ◇ still in the prizes. Litwick is 90, 75, 60, or 45 as more of
        the line is already outside the prizes, and 0 once four are outside.
        Pichu is 70 only when none remain in the deck. Cleffa is 40 when no wall
        is in hand or play and none remain in the deck. Anything under 40 stays.
        """
        lines = self._roast_lines(me)
        litwick_out = (
            lines
            + sum(1 for i in me.hand if me.card(i).name.lower() == "litwick")
            + sum(1 for i in me.deck if me.card(i).name.lower() == "litwick")
        )
        litwick_score = 90 - 15 * litwick_out if litwick_out < 4 else 0
        celebi_missing = self._roast_celebi(me) is None and not self._roast_celebi_in_hand(me)
        pichu_stuck = not any(
            self._prints_playground(me.card(i)) for i in (*[m.card_i for m in me.in_play()], *me.hand, *me.deck)
        )
        cleffa_stuck = not self._roast_wall_present(me) and not any(
            self._prints_eeeeeeek(me.card(i)) for i in me.deck
        )
        best: tuple[int, int] | None = None
        for card_i in me.prizes:
            card = me.card(card_i)
            if not card.is_basic:
                continue
            name = card.name.lower()
            score = 0
            if "celebi" in name and celebi_missing:
                score = 100
            elif name == "litwick":
                score = litwick_score
            elif self._prints_playground(card) and pichu_stuck:
                score = 70
            elif self._prints_eeeeeeek(card) and cleffa_stuck:
                score = 40
            if score >= 40 and (best is None or score > best[1]):
                best = (card_i, score)
        return best

    def _roast_heavy_score(self, me: Player) -> int:
        best = self._roast_heavy_best(me)
        return best[1] if best else 0

    def _roast_heavy_deck_only(self, me: Player) -> bool:
        return (
            self._roast_heavy_best(me) is not None
            and not self._roast_named(me, me.hand, "Hisuian Heavy Ball")
            and self._roast_named(me, me.deck, "Hisuian Heavy Ball")
        )

    def _roast_wants_scarf_search(self, me: Player, who: str) -> bool:
        if self._roast_named(me, me.hand, "Rescue Scarf"):
            return False
        mon = self._roast_celebi(me)
        if mon is not None and mon.tool is not None:
            return False
        if mon is not None:
            return True
        return self._roast_close(me, who)

    def _roast_petrel_want(self, me: Player, who: str) -> str | None:
        forest_out = (self.stadium_name or "").lower() == "slumbering forest"
        if (
            self._roast_needs_switch(me)
            and not self._roast_named(me, me.hand, "Switch")
            and self._roast_named(me, me.deck, "Switch")
        ):
            return "Switch"
        if self._roast_heavy_deck_only(me) and self._roast_heavy_score(me) >= 70:
            return "Hisuian Heavy Ball"
        if (
            self._roast_wants_bts(me, who)
            and not self._roast_named(me, me.hand, "Broken Time-Space")
            and self._roast_named(me, me.deck, "Broken Time-Space")
        ):
            return "Broken Time-Space"
        if self._roast_spray_fetch(me, who) and self._roast_spray_target(me, who) is not None:
            return "Devolution Spray"
        if (
            self._roast_aroma_take(me) >= 2
            and not self._roast_named(me, me.hand, "Hyper Aroma")
            and self._roast_named(me, me.deck, "Hyper Aroma")
        ):
            return "Hyper Aroma"
        if (
            self._roast_incense_choice(me) is not None
            and not self._roast_named(me, me.hand, "Evolution Incense")
            and self._roast_named(me, me.deck, "Evolution Incense")
        ):
            return "Evolution Incense"
        if (
            self._roast_jacq_before_dawn(me, who)
            and not self._roast_named(me, me.hand, "Jacq")
            and self._roast_named(me, me.deck, "Jacq")
            and not (self._roast_dawn_helps(me) and self._roast_named(me, me.hand, "Dawn"))
        ):
            return "Jacq"
        if (
            self._roast_dawn_helps(me)
            and not self._roast_named(me, me.hand, "Dawn")
            and self._roast_named(me, me.deck, "Dawn")
        ):
            return "Dawn"
        if self._roast_spray_fetch(me, who):
            return "Devolution Spray"
        if (
            self._roast_line_uncovered(me, who)
            and not self._roast_named(me, me.hand, "Hop")
            and self._roast_named(me, me.deck, "Hop")
        ):
            hop = next(me.card(i) for i in me.deck if me.card(i).name.lower() == "hop")
            if self._roast_hop_safe(me, hop):
                return "Hop"
        if self._roast_heavy_deck_only(me):
            return "Hisuian Heavy Ball"
        if (
            not forest_out
            and not self._roast_bts_stays(me, who)
            and not self._roast_named(me, me.hand, "Slumbering Forest")
            and self._roast_named(me, me.deck, "Slumbering Forest")
        ):
            return "Slumbering Forest"
        if (
            self._roast_chandelure_hand(me) < 3
            and self._roast_lampent_after_this_turn(me, who) >= 3
            and not self._roast_named(me, me.hand, "Ultra Ball")
            and self._roast_named(me, me.deck, "Ultra Ball")
        ):
            return "Ultra Ball"
        if (
            self._roast_need_bodies(me)
            and self._roast_poffin_helps(me)
            and not self._roast_wants_playground(me, who)
            and not self._roast_named(me, me.hand, "Buddy-Buddy Poffin")
            and self._roast_named(me, me.deck, "Buddy-Buddy Poffin")
        ):
            return "Buddy-Buddy Poffin"
        if self._roast_level_helps(me) and not self._roast_named(me, me.hand, "Level Ball") and self._roast_named(me, me.deck, "Level Ball"):
            return "Level Ball"
        if self._roast_wants_scarf_search(me, who) and self._roast_named(me, me.deck, "Rescue Scarf"):
            return "Rescue Scarf"
        if (
            self._roast_wants_energy(me, who)
            and any(is_basic_energy(me.card(i)) for i in me.discard)
            and not self._roast_named(me, me.hand, "Energy Retrieval")
            and self._roast_named(me, me.deck, "Energy Retrieval")
        ):
            return "Energy Retrieval"
        if (
            self._roast_wants_energy(me, who)
            and any(is_basic_energy(me.card(i)) for i in me.deck)
            and not self._roast_named(me, me.hand, "Energy Search")
            and self._roast_named(me, me.deck, "Energy Search")
        ):
            return "Energy Search"
        if self._roast_wants_ultra(me) and not self._roast_named(me, me.hand, "Ultra Ball") and self._roast_named(me, me.deck, "Ultra Ball"):
            return "Ultra Ball"
        if (
            self._roast_poffin_helps(me)
            and not self._roast_wants_playground(me, who)
            and not self._roast_named(me, me.hand, "Buddy-Buddy Poffin")
            and self._roast_named(me, me.deck, "Buddy-Buddy Poffin")
        ):
            return "Buddy-Buddy Poffin"
        if (
            not forest_out
            and not self._roast_bts_stays(me, who)
            and not self._roast_named(me, me.hand, "Slumbering Forest")
            and not self._roast_named(me, me.hand, "Colress's Tenacity")
            and self._roast_named(me, me.deck, "Colress's Tenacity")
        ):
            return "Colress's Tenacity"
        return None

    def _roast_wants_ultra(self, me: Player) -> bool:
        who = "a" if me.name == "A" else "b"
        deck = {me.card(i).name.lower() for i in me.deck}
        play = {me.card(m.card_i).name.lower() for m in me.in_play()}
        if (
            self._roast_chandelure_hand(me) < 3
            and self._roast_lampent_after_this_turn(me, who) >= 3
            and "chandelure" in deck
        ):
            return True
        lamp = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        lamp += sum(1 for m in me.in_play() if me.card(m.card_i).name.lower() == "lampent")
        if "litwick" in play and lamp < 4 and "lampent" in deck:
            return True
        return self._roast_lines(me) < 4 and "litwick" in deck and self._roast_open_slots(me) > 0

    def _roast_ultra_safe(self, me: Player) -> bool:
        protect = {
            "celebi ◇",
            "chandelure",
            "lampent",
            "litwick",
            "cleffa",
            "pichu",
            "slumbering forest",
            "broken time-space",
            "evolution incense",
            "hyper aroma",
            "dawn",
            "jacq",
            "hop",
            "hisuian heavy ball",
            "devolution spray",
            "level ball",
            "rescue scarf",
            "switch",
        }
        fires = [i for i in me.hand if is_basic_energy(me.card(i))]
        safe = 0
        for card_i in me.hand:
            card = me.card(card_i)
            if card.name.lower() == "ultra ball" or card.name.lower() in protect:
                continue
            if card_i in fires and len(fires) == 1:
                continue
            safe += 1
        return safe >= 2

    def _roast_trainer_score(self, me: Player, who: str, card: Card) -> float:
        name = card.name.lower()
        if (card.is_item or self._is_tool_card(card)) and me.item_lock:
            return -1
        if card.is_supporter and (me.supporter_used or not self._can_play_supporter(who)):
            return -1
        forest_out = (self.stadium_name or "").lower() == "slumbering forest"
        if name == "hyper aroma":
            taken = self._roast_aroma_take(me, card)
            if taken >= 3:
                return 230
            if taken == 2:
                return 210
            if taken == 1:
                return 170
            return -1
        if name == "evolution incense":
            return 205 if self._roast_incense_choice(me) else -1
        if name == "jacq":
            picks = self._roast_jacq_picks(me, who)
            if not picks:
                return -1
            if len(picks) >= 2 or self._roast_wants_playground(me, who):
                return 225
            return 175
        if name == "hop":
            if not self._roast_hop_safe(me, card):
                return -1
            if self._roast_line_uncovered(me, who):
                return 165
            return 100
        if name == "dawn":
            if self._roast_needs_switch(me) and not self._roast_named(me, me.hand, "Switch"):
                return 100
            if not self._roast_dawn_helps(me):
                return -1
            if self._roast_heavy_deck_only(me) and self._roast_heavy_score(me) >= 70:
                return 100
            return 210
        if name == "hisuian heavy ball":
            score = self._roast_heavy_score(me)
            if score >= 100:
                return 230
            if score >= 70:
                return 195
            if score >= 40:
                return 155
            return -1
        if name == "broken time-space":
            if (self.stadium_name or "").lower() == "broken time-space":
                return -1
            return 190 if self._roast_wants_bts(me, who) else -1
        if name == "slumbering forest":
            if forest_out or self._roast_bts_stays(me, who):
                return -1
            return 70
        if name == "level ball":
            return 165 if self._roast_level_helps(me) else -1
        if name in {"buddy-buddy poffin", "buddy buddy poffin"}:
            if self._roast_wants_playground(me, who):
                return -1
            if self._roast_poffin_helps(me) and self._roast_need_bodies(me):
                return 175
            return 150 if self._roast_poffin_helps(me) else -1
        if name == "rescue scarf":
            return 160 if self._roast_celebi_bare(me) else -1
        if name == "energy retrieval":
            discard_energy = any(is_basic_energy(me.card(i)) for i in me.discard)
            return 128 if self._roast_wants_energy(me, who) and discard_energy else -1
        if name == "energy search":
            deck_energy = any(is_basic_energy(me.card(i)) for i in me.deck)
            return 125 if self._roast_wants_energy(me, who) and deck_energy else -1
        if name == "ultra ball":
            return 80 if self._roast_wants_ultra(me) and self._roast_ultra_safe(me) else -1
        if name == "colress's tenacity":
            if not forest_out and not self._roast_named(me, me.hand, "Slumbering Forest"):
                return 140
            return 90 if self._roast_wants_energy(me, who) else -1
        if name == "team rocket's petrel":
            want = self._roast_petrel_want(me, who)
            if want == "Switch":
                return 175
            if want == "Hisuian Heavy Ball":
                return 205 if self._roast_heavy_score(me) >= 70 else 150
            if want == "Hyper Aroma":
                return 220
            if want == "Evolution Incense":
                return 200
            if want == "Jacq":
                return 215
            if want == "Dawn":
                return 200
            if want == "Hop":
                return 165
            if want == "Devolution Spray":
                return 208
            if want == "Broken Time-Space":
                return 185
            if want == "Slumbering Forest":
                return 170
            return 110 if want else -1
        if name == "arven":
            if self._roast_heavy_deck_only(me) and self._roast_heavy_score(me) >= 70:
                return 230
            if (
                self._roast_spray_target(me, who) is not None
                and not self._roast_named(me, me.hand, "Devolution Spray")
                and self._roast_named(me, me.deck, "Devolution Spray")
            ):
                return 192
            if self._roast_aroma_take(me) >= 1 and self._roast_named(me, me.deck, "Hyper Aroma"):
                return 190
            if self._roast_incense_choice(me) and self._roast_named(me, me.deck, "Evolution Incense"):
                return 180
            if self._roast_celebi_bare(me) and self._roast_named(me, me.deck, "Rescue Scarf"):
                return 155
            if self._roast_level_helps(me) and self._roast_named(me, me.deck, "Level Ball"):
                return 100
            if self._roast_wants_energy(me, who):
                return 105
            return -1
        if name == "switch":
            # Held for the pivot. Playing it here would discard it before Celebi is benched.
            return -1
        return -1

    def _roast_play(self, me: Player, foe: Player, who: str, card_i: int) -> bool:
        if card_i not in me.hand:
            return False
        card = me.card(card_i)
        me.hand.remove(card_i)
        if card.is_supporter:
            me.supporter_used = True
        proxy = self._proxy_effect(card)
        if proxy and not proxy.get("setup_only"):
            if not self._put_proxy_in_play(me, card_i):
                me.hand.append(card_i)
                if card.is_supporter:
                    me.supporter_used = False
                return False
            self._bump("proxy_play")
            self._bump(f"saw_play:{card.name}")
            self._log(f"{me.name} plays {card.name}")
            benched = next((mon for mon in me.bench if mon.card_i == card_i), None)
            if benched is not None:
                self._on_benched(me, benched, from_hand=True)
            return True
        if self._is_tool_card(card):
            if not self._attach_tool(me, who, card_i):
                me.hand.append(card_i)
                return False
            self._log(f"{me.name} attaches {card.name}")
            return True
        if card.name.lower() != "ultra ball":
            me.discard.append(card_i)
        self._resolve_trainer(me, foe, card, who=who, card_i=card_i)
        if card.name.lower() == "broken time-space":
            self._bump("roast_bts")
            self._bump(f"roast_bts_{who}")
        self._log(f"{me.name} plays {card.name}")
        if card.name.lower() == "ultra ball" and card_i in me.hand:
            return False
        return True

    def _roast_trainers(self, me: Player, foe: Player, who: str) -> None:
        skipped: set[int] = set()
        for _ in range(12):
            best_i = None
            best_s = 0.0
            for card_i in list(me.hand):
                if card_i in skipped:
                    continue
                score = self._roast_trainer_score(me, who, me.card(card_i))
                if score > best_s:
                    best_s = score
                    best_i = card_i
            if best_i is None:
                break
            if not self._roast_play(me, foe, who, best_i):
                skipped.add(best_i)

    def _roast_attach(self, me: Player) -> None:
        if me.energy_attached:
            return
        foe = self.players["b" if me.name == "A" else "a"]
        flicker = self._roast_flicker_target(me, foe)
        if flicker is not None and not self._roast_flicker_ready(me, flicker):
            fuel = self._roast_fire_in_hand(me)
            if fuel is not None:
                me.hand.remove(fuel)
                flicker.energy.append(fuel)
                me.energy_attached = True
                self._log(f"{me.name} attaches {me.card(fuel).name} to {me.card(flicker.card_i).name}")
                return
        celebi = self._roast_celebi(me)
        if celebi is None or self._roast_can_devolve(me, celebi):
            return
        fuel = next((i for i in me.hand if is_basic_energy(me.card(i)) and (me.card(i).energy_type or "") == "Fire"), None)
        if fuel is None:
            fuel = next((i for i in me.hand if is_basic_energy(me.card(i))), None)
        if fuel is None:
            return
        me.hand.remove(fuel)
        celebi.energy.append(fuel)
        me.energy_attached = True
        self._log(f"{me.name} attaches {me.card(fuel).name} to {me.card(celebi.card_i).name}")

    def _roast_scarf(self, me: Player, who: str) -> None:
        if not self._roast_celebi_bare(me):
            return
        scarf = self._roast_take(me, lambda c: c.name.lower() == "rescue scarf")
        if scarf is None:
            return
        me.hand.remove(scarf)
        if not self._attach_tool(me, who, scarf):
            me.hand.append(scarf)

    def _roast_bring(self, me: Player, who: str, pred, *, pay: bool = False) -> bool:
        if me.active is not None and pred(me.active):
            return True
        idx = next((i for i, mon in enumerate(me.bench) if pred(mon)), None)
        if idx is None:
            return False
        if me.active is None:
            me.active = me.bench.pop(idx)
            return True
        if not self._roast_active_stuck(me):
            cost = self._retreat_cost(me, me.active)
            if cost == 0 or (pay and len(me.active.energy) >= cost):
                return self._do_retreat_into(me, idx)
        return self._spend_switch_to(me, who, idx)

    def _roast_hide_behind(self, me: Player, who: str, mon: Pokemon) -> bool:
        """The wall takes the Active once it is Asleep, or on the turn it attacks."""
        if not self._roast_is_wall_card(me.card(mon.card_i)):
            return False
        if mon.status & ST_ASLEEP:
            return True
        if not self._roast_can_attack_turn(me):
            return False
        card = me.card(mon.card_i)
        if self._prints_playground(card) and self._roast_wants_playground(me, who):
            return True
        return self._prints_eeeeeeek(card) and self._roast_wants_eeek(me, who)

    def _roast_park_line(self, me: Player, who: str) -> None:
        """The Litwick line steps behind a wall that is sleeping or about to."""
        if me.active is None:
            return
        name = me.card(me.active.card_i).name.lower()
        if name not in {"litwick", "lampent", "chandelure"} and "celebi" not in name:
            return
        if self._roast_bring(
            me,
            who,
            lambda mon: self._prints_playground(me.card(mon.card_i)) and self._roast_hide_behind(me, who, mon),
        ):
            return
        self._roast_bring(me, who, lambda mon: self._roast_hide_behind(me, who, mon))

    def _roast_align_sleep(self, me: Player, who: str) -> None:
        if self._roast_wants_playground(me, who):
            if self._roast_bring(me, who, lambda mon: self._roast_awake_pichu(me, mon)):
                return
        if self._roast_wants_eeek(me, who):
            if self._roast_bring(me, who, lambda mon: self._roast_awake_cleffa(me, mon)):
                return
        if me.active is not None and self._roast_is_wall_card(me.card(me.active.card_i)):
            return
        self._roast_bring(me, who, lambda mon: self._roast_is_wall_card(me.card(mon.card_i)))

    def _roast_search_bonus(self, me: Player, card: Card) -> float:
        """Keep the next copy ahead of the in-hand penalty inside _search."""
        name = card.name.lower()
        who = "a" if me.name == "A" else "b"
        hand = sum(1 for i in me.hand if me.card(i).name.lower() == name)
        pichu_ready = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play()) or any(
            self._prints_playground(me.card(i)) for i in me.hand
        )
        if self._prints_playground(card) and not pichu_ready:
            return 50.0
        if "celebi" in name and self._roast_celebi(me) is None and hand == 0:
            return 22.0
        if (
            not self._roast_wall_present(me)
            and self._roast_open_slots(me) > 0
            and self._prints_eeeeeeek(card)
        ):
            return 40.0
        if (
            not self._roast_wall_present(me)
            and self._roast_open_slots(me) > 0
            and self._prints_playground(card)
        ):
            return 28.0
        unevolved = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "litwick")
        if name == "lampent":
            have = hand + sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "lampent")
            if unevolved and have < unevolved:
                return 30.0
            if unevolved and have < 4:
                return 18.0
        if (
            name == "litwick"
            and self._roast_lines(me) < 4
            and self._roast_open_slots(me) > 0
            and (self._roast_lines(me) < 3 or unevolved == 0)
        ):
            return 24.0
        if (
            name == "chandelure"
            and hand < 3
            and self._roast_lampent_after_this_turn(me, who) >= 3
        ):
            return 36.0
        return 0.0

    def _roast_bench_search_score(self, me: Player, card: Card) -> float:
        name = card.name.lower()
        if "celebi" in name or self._roast_open_slots(me) <= 0:
            return -1.0
        pichu_out = any(self._prints_playground(me.card(mon.card_i)) for mon in me.in_play())
        if self._prints_playground(card):
            return -1.0 if pichu_out else 90.0
        if not self._roast_wall_present(me) and self._prints_eeeeeeek(card):
            return 80.0
        if name == "litwick" and self._roast_lines(me) < 4:
            return 60.0
        if self._sleepy_voice_card(card):
            # Once three lines are out, the sleeper comes ahead of a fourth Litwick.
            have = any(self._sleepy_voice_card(me.card(mon.card_i)) for mon in me.in_play()) or any(
                self._sleepy_voice_card(me.card(i)) for i in me.hand
            )
            if have or self._roast_lines(me) < 3:
                return -1.0
            return 70.0
        return -1.0

    def _roast_switch_idx(self, me: Player) -> int | None:
        who = "a" if me.name == "A" else "b"
        foe = self.players["b" if me.name == "A" else "a"]
        if self._roast_wants_playground(me, who):
            for i, mon in enumerate(me.bench):
                if self._roast_awake_pichu(me, mon):
                    return i
        elif foe.active is not None and not (foe.active.status & ST_ASLEEP):
            for i, mon in enumerate(me.bench):
                if self._roast_flicker_ready(me, mon):
                    return i
        milling = self._roast_nine_ready(me, who) or (
            self._roast_benched_chandelure(me) and self._roast_can_pay_time(me)
        )
        if milling:
            for i, mon in enumerate(me.bench):
                if "celebi" in me.card(mon.card_i).name.lower():
                    return i
        if self._roast_wants_eeek(me, who):
            for i, mon in enumerate(me.bench):
                if self._roast_awake_cleffa(me, mon):
                    return i
        for i, mon in enumerate(me.bench):
            if self._roast_is_wall_card(me.card(mon.card_i)) and mon.status & ST_ASLEEP:
                return i
        for i, mon in enumerate(me.bench):
            if self._roast_is_wall_card(me.card(mon.card_i)):
                return i
        return None

    def _note_roast_mill(self, who: str) -> None:
        n = self._roast_mill_this_turn.get(who, 0)
        if n:
            self._bump(f"roast_mill_wave:{n}")
            self._bump("roast_mill_turns")

    def _roast_pokemon_prefer(self, me: Player) -> list[str]:
        who = "a" if me.name == "A" else "b"
        hand = {me.card(i).name.lower() for i in me.hand}
        prefer: list[str] = []
        if not self._roast_wall_present(me) and self._roast_open_slots(me) > 0:
            prefer.extend(["Cleffa", "Pichu"])
        unevolved = sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "litwick")
        lamp = sum(1 for i in me.hand if me.card(i).name.lower() == "lampent")
        lamp += sum(1 for mon in me.in_play() if me.card(mon.card_i).name.lower() == "lampent")
        if unevolved and lamp < 4:
            prefer.append("Lampent")
        if self._roast_lines(me) < 4 and self._roast_open_slots(me) > 0:
            prefer.append("Litwick")
        if self._roast_chandelure_hand(me) < 3 and self._roast_lampent_after_this_turn(me, who) >= 3:
            prefer.append("Chandelure")
        celebi_out = any("celebi" in me.card(mon.card_i).name.lower() for mon in me.in_play())
        if self._roast_lampent_after_this_turn(me, who) >= 3 and "celebi ◇" not in hand and not celebi_out:
            prefer.append("Celebi ◇")
        prefer.extend(["Cleffa", "Pichu", "Litwick", "Lampent", "Chandelure"])
        if "igglybuff" not in hand and not any(
            self._sleepy_voice_card(me.card(mon.card_i)) for mon in me.in_play()
        ):
            prefer.append("Igglybuff")
        return list(dict.fromkeys(prefer))

    def _roast_arven(self, me: Player) -> None:
        who = "a" if me.name == "A" else "b"
        found_tool = None
        if self._roast_wants_scarf_search(me, who) or self._roast_celebi_bare(me):
            found_tool = self._search(
                me,
                lambda c: c.name.lower() == "rescue scarf",
                prefer=["Rescue Scarf"],
                source="arven",
            )
        prefer = []
        if self._roast_heavy_best(me) is not None and self._roast_named(me, me.deck, "Hisuian Heavy Ball"):
            prefer.append("Hisuian Heavy Ball")
        if (
            self._roast_spray_target(me, who) is not None
            and not self._roast_named(me, me.hand, "Devolution Spray")
            and self._roast_named(me, me.deck, "Devolution Spray")
        ):
            prefer.append("Devolution Spray")
        if self._roast_aroma_take(me) >= 1 and self._roast_named(me, me.deck, "Hyper Aroma"):
            prefer.append("Hyper Aroma")
        if self._roast_incense_choice(me):
            prefer.append("Evolution Incense")
        if self._roast_wants_energy(me, who) and any(is_basic_energy(me.card(i)) for i in me.discard):
            prefer.append("Energy Retrieval")
        if self._roast_wants_energy(me, who):
            prefer.append("Energy Search")
        if self._roast_spray_fetch(me, who) and self._roast_spray_target(me, who) is None:
            prefer.append("Devolution Spray")
        if self._roast_need_bodies(me):
            prefer.extend(["Buddy-Buddy Poffin", "Level Ball"])
        else:
            prefer.extend(["Level Ball", "Buddy-Buddy Poffin"])
        prefer.extend(["Ultra Ball", "Switch"])
        found_item = self._search(
            me,
            lambda c: c.is_item and not self._is_tool_card(c),
            prefer=prefer,
            source="arven",
        )
        if found_tool or found_item:
            self._bump("arven")

    def _roast_petrel(self, me: Player) -> None:
        who = "a" if me.name == "A" else "b"
        want = self._roast_petrel_want(me, who)
        if not want:
            self._bump("petrel_whiff")
            return
        found = self._search(
            me,
            lambda c, want=want: c.is_trainer and c.name.lower() == want.lower(),
            prefer=[want],
            source="petrel",
        )
        if found is None:
            self._bump("petrel_whiff")
            return
        found_name = me.card(found).name
        self._bump("petrel")
        self._bump(f"petrel_into:{found_name}")
        self._log(f"{me.name} Petrel takes {found_name}")

    def _stage_token(self, stage: str) -> str:
        return (stage or "").lower().replace(" ", "")

    def _deck_evolution(self, me: Player, from_name: str, stage: str) -> int | None:
        want = (from_name or "").lower()
        token = self._stage_token(stage)
        for card_i in me.deck:
            card = me.card(card_i)
            if (card.evolves_from or "").lower() != want:
                continue
            if self._stage_token(card.stage) != token:
                continue
            return card_i
        return None

    def _grand_tree_target(self, me: Player, who: str) -> Pokemon | None:
        if self._is_players_first_turn(who):
            return None
        roast = self.strats[who].name == "roast"
        reserved = None
        if roast:
            foe = self.players["b" if me.name == "A" else "a"]
            reserved = self._roast_flicker_target(me, foe)
        best: Pokemon | None = None
        best_score = -1
        for mon in me.in_play():
            card = me.card(mon.card_i)
            if not card.is_basic or mon.played_turn == self.turn:
                continue
            if roast and self._roast_is_wall_card(card):
                continue
            if reserved is not None and mon is reserved:
                continue
            stage1 = self._deck_evolution(me, card.name, "stage1")
            if stage1 is None:
                continue
            stage2 = self._deck_evolution(me, me.card(stage1).name, "stage2")
            if stage2 is None and not roast:
                continue
            score = card.hp or 0
            if stage2 is not None:
                score += 100
            if card.name.lower() == "litwick":
                score += 50
            if score > best_score:
                best = mon
                best_score = score
        return best

    def _use_grand_tree(self, me: Player, who: str) -> None:
        if who in self._grand_tree_used:
            return
        if not any(e.get("kind") == "grand_tree" for e in (self.stadium_effects or [])):
            return
        target = self._grand_tree_target(me, who)
        if target is None:
            return
        basic_name = me.card(target.card_i).name
        stage1 = self._deck_evolution(me, basic_name, "stage1")
        if stage1 is None:
            return
        self._grand_tree_used.add(who)
        self._do_evolve(me, target, stage1, from_hand=False)
        stage2 = self._deck_evolution(me, me.card(target.card_i).name, "stage2")
        if stage2 is not None:
            self._do_evolve(me, target, stage2, from_hand=False)
        self.rng.shuffle(me.deck)
        self._bump("grand_tree")
        self._log(f"{me.name} Grand Tree evolves {basic_name} into {me.card(target.card_i).name}")

    def _roast_evolve_target(self, me: Player, who: str, evo: Card, include_active: bool) -> Pokemon | None:
        want = (evo.evolves_from or "").lower()
        foe = self.players["b" if me.name == "A" else "a"]
        reserved = self._roast_flicker_target(me, foe)
        candidates = list(me.bench)
        if include_active and me.active is not None:
            candidates.append(me.active)
        for mon in candidates:
            if mon is reserved:
                continue
            if me.card(mon.card_i).name.lower() != want:
                continue
            if self._can_evolve_now(me, who, mon, evo):
                return mon
        return None

    def _roast_evolve_named(self, me: Player, who: str, name: str, *, include_active: bool = False) -> None:
        while True:
            evo_i = next((i for i in me.hand if me.card(i).name.lower() == name), None)
            if evo_i is None:
                break
            target = self._roast_evolve_target(me, who, me.card(evo_i), include_active)
            if target is None:
                break
            self._do_evolve(me, target, evo_i, from_hand=True)

    def _roast_evolve_lampent(self, me: Player, who: str) -> None:
        # The Active Litwick is a target too. One Litwick that can pay
        # Flickering Flames stays a Basic while the opponent is awake.
        # Chandelure stays on the Bench, because Time Distortion only devolves
        # Benched Pokémon.
        self._roast_evolve_named(me, who, "lampent", include_active=True)

    def _roast_evolve_chandelure(self, me: Player, who: str) -> None:
        self._roast_evolve_named(me, who, "chandelure")

    def _roast_hand_evolve(self, me: Player, who: str) -> None:
        """Lampent first. Chandelure then mills on every Lampent that was already legal."""
        self._roast_evolve_lampent(me, who)
        self._roast_evolve_chandelure(me, who)

    def _devolve_times(self, me: Player, mon: Pokemon, times: int) -> list[int]:
        returned: list[int] = []
        for _ in range(max(0, times)):
            if not mon.underneath:
                break
            current = mon.card_i
            mon.card_i = mon.underneath.pop()
            me.hand.append(current)
            returned.append(current)
            self._bump("devolve")
            self._log(f"{me.name} devolves to {me.card(mon.card_i).name}")
        return returned

    def _time_distortion(self, me: Player, who: str) -> None:
        """Devolve any number of times. Roast takes one step off each benched Chandelure."""
        roast = self.strats[who].name == "roast"
        devolved = 0
        for mon in list(me.bench):
            if not mon.underneath:
                continue
            if roast and me.card(mon.card_i).name.lower() != "chandelure":
                continue
            self._devolve_times(me, mon, 1)
            devolved += 1
        if devolved:
            self._bump("time_distortion", devolved)

    def _devolution_spray(self, me: Player, foe: Player, who: str, eff: dict) -> None:
        """Highest Stage Evolution card into the hand, once per printed Pokémon."""
        count = int(eff.get("count") or 0)
        lock = bool(eff.get("cannot_evolve_this_turn"))
        for _ in range(max(0, count)):
            mon = self._devolution_spray_target(me, who)
            if mon is None or not mon.underneath:
                self._bump("devolution_spray_miss")
                return
            self._devolve_times(me, mon, 1)
            if lock:
                mon.cannot_evolve_turn = self.turn
            self._bump("devolution_spray")
            self._log(f"{me.name} devolves {me.card(mon.card_i).name} with Devolution Spray")
            if self._check_ko(me, foe, who):
                return

    def _devolution_spray_target(self, me: Player, who: str) -> Pokemon | None:
        if self.strats[who].name == "roast":
            return self._roast_spray_target(me, who)
        if me.active is not None and me.active.underneath:
            return me.active
        for mon in me.bench:
            if mon.underneath:
                return mon
        return None

    def _roast_celebi_can_attack(self, me: Player, who: str) -> bool:
        if not self._roast_can_attack_turn(me):
            return False
        mon = self._roast_celebi(me)
        if mon is not None and (mon.status & (ST_PARALYZED | ST_ASLEEP)):
            return False
        cap = self.energy_attack_lock.get(who)
        if cap is None:
            return True
        energy_n = len(mon.energy) if mon is not None else 0
        if not me.energy_attached and any(is_basic_energy(me.card(i)) for i in me.hand):
            energy_n += 1
        return energy_n > cap

    def _roast_td_pending(self, me: Player, who: str) -> bool:
        """Celebi ◇ will devolve every benched Chandelure when it attacks."""
        return bool(
            self._roast_celebi_can_attack(me, who)
            and self._roast_benched_chandelure(me)
            and self._roast_can_pay_time(me)
            and self._roast_can_bring_celebi(me)
        )

    def _roast_spray_ko(self, me: Player, mon: Pokemon) -> bool:
        if not mon.underneath:
            return True
        return mon.damage >= (me.card(mon.underneath[-1]).hp or 0)

    def _roast_spray_target(self, me: Player, who: str) -> Pokemon | None:
        """A Chandelure Time Distortion will leave in play. Active is never devolved by that attack."""
        if me.item_lock:
            return None
        td = self._roast_td_pending(me, who)
        if (
            me.active is not None
            and me.card(me.active.card_i).name.lower() == "chandelure"
            and me.active.underneath
            and not self._roast_spray_ko(me, me.active)
        ):
            return me.active
        if td:
            return None
        for mon in me.bench:
            if me.card(mon.card_i).name.lower() != "chandelure" or not mon.underneath:
                continue
            if self._roast_spray_ko(me, mon):
                continue
            return mon
        return None

    def _roast_spray_fetch(self, me: Player, who: str) -> bool:
        if not self._roast_wants_spray(me, who):
            return False
        if self._roast_named(me, me.hand, "Devolution Spray"):
            return False
        return self._roast_named(me, me.deck, "Devolution Spray")

    def _roast_wants_spray(self, me: Player, who: str) -> bool:
        if me.item_lock:
            return False
        if self._roast_spray_target(me, who) is not None:
            return True
        if self._roast_td_pending(me, who):
            return False
        return self._roast_chandelure_hand(me) >= 1 and self._roast_legal_lampent(me, who) >= 1

    def _roast_sprays(self, me: Player, foe: Player, who: str) -> None:
        if me.item_lock:
            return
        for _ in range(4):
            if self._roast_spray_target(me, who) is None:
                return
            card_i = self._first_named(me, "Devolution Spray")
            if card_i is None:
                return
            before = self.events.get("devolution_spray", 0)
            if not self._roast_play(me, foe, who, card_i):
                return
            if self.events.get("devolution_spray", 0) == before:
                return
            if self._roast_chandelure_hand(me):
                self._roast_park_line(me, who)
            self._roast_evolve_chandelure(me, who)

    def _roast_promote_idx(self, me: Player) -> int:
        who = "a" if me.name == "A" else "b"

        def rank(i: int) -> tuple[int, int]:
            mon = me.bench[i]
            card = me.card(mon.card_i)
            name = card.name.lower()
            foe = self.players["b" if me.name == "A" else "a"]
            if (
                foe.active is not None
                and not (foe.active.status & ST_ASLEEP)
                and not self._roast_wants_playground(me, who)
                and self._roast_flicker_ready(me, mon)
            ):
                return (-1, i)
            if "celebi" in name and self._roast_benched_chandelure(me) and self._roast_can_devolve(me, mon):
                return (0, i)
            if "celebi" in name and self._roast_pieces_ready(me, who):
                return (0, i)
            if self._roast_is_wall_card(card) and mon.status & ST_ASLEEP:
                return (1, i)
            if self._roast_awake_cleffa(me, mon):
                return (2, i)
            if self._roast_awake_pichu(me, mon):
                return (3, i)
            if self._roast_is_wall_card(card):
                return (4, i)
            if name == "lampent":
                return (5, i)
            if name == "litwick":
                return (6, i)
            if "celebi" in name:
                return (8, i)
            return (7, i)

        return min(range(len(me.bench)), key=rank)


def _capture_opening(player: Player) -> None:
    # Snapshot the 7-card setup (hand + Active + bench) before mulligan bonus draws.
    if getattr(player, "_opening_names", None) is not None:
        return
    names = [player.card(i).name for i in player.hand]
    if player.active:
        names.append(player.card(player.active.card_i).name)
    names.extend(player.card(p.card_i).name for p in player.bench)
    player._opening_names = names  # type: ignore[attr-defined]


def play_game(
    cards_a: list[Card],
    cards_b: list[Card],
    rules: FamilyRules,
    strat_a: StrategySpec,
    strat_b: StrategySpec,
    rng: random.Random,
    trace: bool = False,
    first: str | None = None,
) -> GameResult:
    game = Game(cards_a, cards_b, rules, strat_a, strat_b, rng, trace=trace, first=first)
    _capture_opening(game.players["a"])
    _capture_opening(game.players["b"])
    return game.play()
