"""Doll lock pilot. Printed sentences stay in the parsers; this file only chooses.

The 1000-game holdout (seed 20261025) played the Nest Ball list. Item dolls are
Trainers, so a Pokémon search does not find them. They are played from hand.
Level Ball uses its printed HP line, which includes Shedinja once Nincada is out.
Sweet Sleeping Face, Energy Antics, Sleepy Lost, Junk Hunt, Puzzle of Time,
Handiwork, Dark Patch, Cursed Shovel, Life Dew, and Vessel of Life resolve from
their own text. One Supporter is played each turn. Arven finds an Item and a
Pokémon Tool. Petrel finds one Trainer. The other Supporter stays in hand.
Eeeeeeek stays a shuffle-and-draw. When the doll supply is about to run out,
Cleffa is sent Active to use it, and Life Dew goes on that Cleffa.
Lillie's Determination shuffles the hand and draws 6, or 8 when exactly 6
Prize cards remain. It is played when the doll supply is about to run out.
When Sableye cannot pay Junk Hunt and Darkness Energy is still in the deck,
Arven and Petrel take Energy Search. VS Seeker takes Arven or Petrel from
the discard ahead of Handiwork only when that Supporter would take Energy
Search, and the Energy Search is played from hand.
Petrel's one Trainer search finishes the recycle loop first: Puzzle of Time
until two are in hand, then VS Seeker. A Stadium that is already in the
discard waits there once that loop can take it. Puzzle of Time then takes
the Stadium this position would play. Against a deck that needs Battle Cage
to stop bench damage or Demolish, that Stadium is Battle Cage. Against every
other deck, Slumbering Forest scores high when a sleep attack or a sleep
ability is about to be used, and it stays the Stadium while a Sweet Sleeping
Face is in play. When the opponent's Stadium covers Forest, or no Stadium is
up, a Puzzle of Time pair takes Forest back from the discard first.
Items, Stadiums, Arven, and Petrel outrank it. Handiwork yields on that turn.
Igglybuff's Sleepy Voice flips one coin from the Bench or the Active Spot.
Heads puts the opponent's Active Pokémon to sleep, and that use ends the turn.
The coin replaces an attack only when that attack cannot stop the hit, as with
Demolish. Against every other deck, Eeeeeeek, Energy Antics, Sleepy Lost, and
Junk Hunt stay. A turn with no attack still flips when their hit would land.
Swablu is Platinum 97: retreat zero, and Sing is one Colorless that puts the
Defending Pokémon to sleep. Sleep stops attacks only, so the line is on when
the opponent's attacks mill, damage the Bench, or ignore effects on the
Active, or when the list plays Boss's Orders. A Trainer mill such as
Handiwork does not turn it on. The setup is one Swablu, one Darkness Energy
on it, and Slumbering Forest in play. Searches go to those three first.
Swablu waits in hand and is benched only on the turn it can come Active and
sing, so Level Ball is its ball and the last Darkness Energy waits for it.
When the opponent is awake, Swablu sings. If Mime Jr. is Asleep in front,
Switch brings Swablu up, or Igglybuff's Sleepy Voice flips instead.
While the opponent is Asleep, an awake Mime Jr. uses Sleepy Lost; with no
awake Mime Jr., Swablu retreats for free behind a doll, Lillie's Poké Doll
first. When the opponent wakes, the doll leaves by its own sentence and
Swablu comes back up. Slumbering Forest stays ahead of Battle Cage on that line.
Against Bench damage or Demolish, Forest takes the slot only while Swablu can
sing: one in play can pay Sing, or a Darkness Energy in hand can pay it.
Otherwise Battle Cage stays.
Gladion looks at the face-down Prize cards and puts one of them into the hand,
then Gladion is shuffled into the prizes that remain. The look is the score.
Life Dew comes first: it is the one copy, and it attaches on the same turn
when a Pokémon can hold it. Next is a Pokémon whose every copy is in the
prizes, which is benched by the usual play. Then Slumbering Forest, when that
stadium is not already reachable and this matchup wants it. After those, a
key card that is also missing everywhere else and can be used now: Darkness
Energy for an unpaid attack, a replayable doll, Battle Cage, Energy Search,
Cursed Shovel, a Puzzle of Time that completes a pair, Switch, or Handiwork.
A copy that is already in the hand, the deck, the discard, or play stays put.
The card that comes to hand is not given a second plan. The same turn plays it.
Pichu is HeartGold & SoulSilver Playground. It is used while the deck still
holds two or more Basics this list wants and the Bench has room for them.
Pichu starts ahead of the walls and does not count toward the Sweet Sleeping
Face cap. That cap is two against every deck but Demolish, so two Mime Jr. can
take turns. While no Mime Jr. is in play or in hand and one is in the discard,
Rescue Carrier takes it first, Arven and Petrel find Rescue Carrier, and a
Puzzle of Time pair takes it first.
With three or fewer Pokémon in play, every Basic Pokémon in hand is benched.
Losing the board ends the game, so the copy caps and the Demolish holds wait.
The check runs again after each one is benched, so the caps return once four
are in play. Swablu still waits for the turn it sings.
"""

from __future__ import annotations

import re

from app.engine.effects import can_pay_energy, parse_ability_effects, parse_effects, parse_trainer_effects

SPREAD = {"phantom", "starmie", "nuzzle"}
# Attack effects that sleep stops: mill, Bench damage, ignoring effects on the
# Active. Read from the opponent's printed attacks, not a strategy name.
_PRESSURE = {
    "mill_opponent",
    "coin_mill_opponent",
    "coin_mill_top",
    "ignore_active_effects",
    "bench_damage_counters",
}
_SING_PASS = object()
KEEPERS = {
    "puzzle of time",
    "team rocket's handiwork",
    "vs seeker",
    "switch",
    "level ball",
    "buddy-buddy poffin",
    "crushing hammer",
    "dark patch",
    "cursed shovel",
    "life dew",
    "slumbering forest",
    "battle cage",
    "rescue carrier",
    "field blower",
    "darkness energy",
    "energy search",
    "black market",
    "arven",
    "team rocket's petrel",
}


def _asleep(mon) -> bool:
    from app.engine.game import ST_ASLEEP

    return bool(mon.status & ST_ASLEEP)


def _hard(game, player) -> bool:
    return game._foe_strat_name(player) == "demolish"


def _spread(game, player) -> bool:
    return game._foe_strat_name(player) in SPREAD


def _face_cap(game, player) -> int:
    if _hard(game, player):
        return 0
    return 2


def _playground(card) -> bool:
    """Playground, read from the printed attack sentence."""
    return any(
        eff.get("kind") == "playground"
        for atk in card.attacks
        for eff in list(atk.effects or []) + list(parse_effects(atk.text or ""))
    )


def _counts_as_face(game, card) -> bool:
    """A Sweet Sleeping Face wall. Pichu is the Playground setup, not a wall."""
    return game._sweet_face(card) and not _playground(card)


def _face_count(game, player, extra_hand: bool = True) -> int:
    total = sum(1 for mon in player.in_play() if _counts_as_face(game, player.card(mon.card_i)))
    if extra_hand:
        total += sum(1 for i in player.hand if _counts_as_face(game, player.card(i)))
    return total


def _runs_playground(game, me) -> bool:
    cache = game.__dict__.setdefault("_doll_playground_list", {})
    key = id(me)
    if key not in cache:
        cache[key] = any(_playground(card) for card in me.cards)
    return cache[key]


def _playground_gain(game, me) -> int:
    """How many Basics Playground would bench for this list now."""
    if not _runs_playground(game, me):
        return 0
    room = _bench_room(game, me)
    if room <= 0:
        return 0
    faces_left = max(0, _face_cap(game, me) - _face_count(game, me, extra_hand=False))
    seen: set[str] = set()
    gain = 0
    for i in me.deck:
        card = me.card(i)
        if not (card.is_pokemon and card.is_basic) or _playground(card):
            continue
        name = card.name.lower()
        face = _counts_as_face(game, card)
        if face:
            if faces_left <= 0:
                continue
        elif name in seen:
            continue
        if not wants_pokemon(game, me, card):
            continue
        seen.add(name)
        if face:
            faces_left -= 1
        gain += 1
    return min(gain, room)


def _playground_worth(game, me) -> bool:
    """Playground benches two or more Basics this list still wants."""
    return _playground_gain(game, me) >= 2


def _bench_playground_idx(game, me) -> int | None:
    for idx, mon in enumerate(me.bench):
        if _playground(me.card(mon.card_i)) and not _asleep(mon):
            return idx
    return None


def _mime_missing(game, me) -> bool:
    """No Mime Jr. in play or in hand, and one is in the discard pile."""
    if any(me.card(mon.card_i).name.lower() == "mime jr." for mon in me.in_play()):
        return False
    if any(me.card(i).name.lower() == "mime jr." for i in me.hand):
        return False
    return any(me.card(i).name.lower() == "mime jr." for i in me.discard)


def carrier_first(game, me) -> str | None:
    """Rescue Carrier takes Mime Jr. first while no Mime Jr. is in play or in hand."""
    return "mime jr." if _mime_missing(game, me) else None


def _bench_room(game, player) -> int:
    return game._bench_limit(player) - len(player.bench)


def _dolls_in_play(game, player) -> int:
    return sum(1 for mon in player.in_play() if game._no_prize_proxy(player.card(mon.card_i)))


def _replayable_doll(game, card) -> bool:
    eff = game._proxy_effect(card) or {}
    return bool(eff.get("no_prize") and not eff.get("setup_only"))


def _replayable_in_play(game, player) -> int:
    return sum(1 for mon in player.in_play() if _replayable_doll(game, player.card(mon.card_i)))


def _replayable_in_deck(game, player) -> int:
    return sum(1 for i in player.deck if _replayable_doll(game, player.card(i)))


def _dolls_in_hand(game, me) -> int:
    return sum(1 for i in me.hand if _replayable_doll(game, me.card(i)))


def _dolls_running_out(game, player) -> bool:
    """The next Knock Out would leave too few dolls, and the deck still has one.

    Two dolls in hand can replace what leaves play. Three replayable dolls
    already in play keep the strict Eeeeeeek. A thinner board sends Cleffa up.
    """
    if _replayable_in_deck(game, player) < 1:
        return False
    if _dolls_in_hand(game, player) >= 2:
        return False
    return _replayable_in_play(game, player) <= 2


def _can_pay(game, me, mon, attack_name: str) -> bool:
    card = me.card(mon.card_i)
    atk = next((a for a in card.attacks if a.name.lower() == attack_name.lower()), None)
    if atk is None:
        return False
    return can_pay_energy(game._energy_pool(me, mon), game._attack_cost(me, mon, atk))


def _discard_items(game, me) -> int:
    return sum(1 for i in me.discard if me.card(i).is_item and not (game._proxy_effect(me.card(i)) or {}).get("setup_only"))


def _hunt_worth(game, me) -> bool:
    puzzles_hand = sum(1 for i in me.hand if me.card(i).name.lower() == "puzzle of time")
    puzzles_disc = sum(1 for i in me.discard if me.card(i).name.lower() == "puzzle of time")
    if puzzles_hand < 2 and puzzles_disc:
        return True
    if _bench_room(game, me) > 0 and any(_replayable_doll(game, me.card(i)) for i in me.discard):
        return True
    if _wants_energy_search(game, me) and any(
        me.card(i).name.lower() == "energy search" for i in me.discard
    ):
        return True
    useful = {
        "team rocket's handiwork",
        "vs seeker",
        "level ball",
        "buddy-buddy poffin",
        "rescue carrier",
        "switch",
        "crushing hammer",
        "dark patch",
        "field blower",
    }
    return any(me.card(i).name.lower() in useful for i in me.discard)


def _hand_has_keepers(game, me) -> bool:
    for i in me.hand:
        card = me.card(i)
        if card.name.lower() in KEEPERS or _replayable_doll(game, card):
            return True
        if card.is_pokemon and card.name != "Cleffa":
            return True
    return len(me.hand) > 1


def _sleepy_voice(card) -> bool:
    return any(
        eff.get("kind") == "sleepy_voice"
        for abi in card.abilities
        for eff in parse_ability_effects(abi.text or "")
    )


def _payable_attacks(game, me, foe):
    if not foe.active:
        return []
    pool = game._energy_pool(foe, foe.active)
    legal = []
    for atk in foe.card(foe.active.card_i).attacks:
        if can_pay_energy(pool, game._attack_cost(foe, foe.active, atk, me)):
            legal.append(atk)
    return legal


def _ignores_face(atk) -> bool:
    return any(eff.get("kind") == "ignore_active_effects" for eff in (atk.effects or []))


def _face_blocks_damage(game, me) -> bool:
    if not me.active or not _asleep(me.active):
        return False
    return bool(game._sweet_face(me.card(me.active.card_i)))


def _active_hit(game, me, foe, atk) -> int:
    """Damage and counters that would land on our Active."""
    if not me.active:
        return 0
    damage = int(game._raw_attack_damage(foe, me, foe.active, atk) or 0)
    if _face_blocks_damage(game, me) and not _ignores_face(atk):
        damage = 0
    counters = sum(
        int(eff.get("counters") or 0)
        for eff in (atk.effects or [])
        if eff.get("kind") == "active_damage_counters"
    )
    return damage + 10 * counters


def _bench_hit_open(game, me, atk) -> bool:
    if not me.bench:
        return False
    kinds = {eff.get("kind") for eff in (atk.effects or [])}
    if "bench_damage_counters" in kinds:
        if game._stadium_blocks_bench_counters():
            return False
        if game._has_bench_shield(me, "prevent_bench_damage_and_attack_effects"):
            return False
        return True
    if not kinds & {"damage_each_with_counters", "damage_n_opponent_pokemon", "damage_one_pokemon"}:
        return False
    for kind in (
        "prevent_bench_damage_and_attack_effects",
        "prevent_bench_attack_damage",
        "prevent_bench_attack_damage_no_rulebox",
    ):
        if game._has_bench_shield(me, kind):
            return False
    return True


def _hit_lands(game, me, foe, attacks) -> bool:
    for atk in attacks:
        if _active_hit(game, me, foe, atk) > 0 or _bench_hit_open(game, me, atk):
            return True
    return False


def _ignore_face_ko(game, me, foe, attacks) -> bool:
    """Demolish: the printed sentence ignores effects on the opponent's Active."""
    if not me.active:
        return False
    remain = game._max_hp(me, me.active) - me.active.damage
    if remain <= 0:
        return False
    for atk in attacks:
        if not _ignores_face(atk):
            continue
        raw = int(game._raw_attack_damage(foe, me, foe.active, atk) or 0)
        if raw >= remain:
            return True
    return False


def benefit_sleepy_voice(game, me, foe, plan_attack: bool) -> bool:
    """The printed may. Flip when the sleep is worth ending the turn.

    An attack that ignores effects on the Active, as Demolish does, spends
    this turn on the coin. A plan attack stays ahead of the coin against
    every other deck. A turn with no plan attack still flips when their hit
    would land.
    """
    if not foe.active or _asleep(foe.active):
        return False
    legal = _payable_attacks(game, me, foe)
    if not legal:
        return False
    if _ignore_face_ko(game, me, foe, legal):
        return True
    if plan_attack:
        return False
    return _hit_lands(game, me, foe, legal)


def wants_sleepy_voice(game, me, foe) -> bool:
    """Doll spends the coin on Demolish. Eeeeeeek, Energy Antics, Sleepy Lost, and Junk Hunt stay ahead.

    On the Sing line the coin is used while the opponent is awake and the Active
    Pokémon has no attack this turn, as when Mime Jr. is still Asleep in front.
    """
    attack = choose_attack(game, me, foe)
    if _sing_line(game, me) and foe.active and not _asleep(foe.active) and not _active_sings(game, me):
        if me.active is None or _asleep(me.active) or attack is None:
            return True
    if _sing_actor(game, me) is not None:
        return False
    return benefit_sleepy_voice(game, me, foe, attack is not None)


LAST_STAND = 3


def _last_stand(game, player) -> bool:
    """So few Pokémon are in play that losing the board outweighs a Prize card."""
    return len(player.in_play()) <= LAST_STAND


def wants_pokemon(game, player, card) -> bool:
    name = card.name.lower()
    copies = game._count_named_in_play(player, card.name)
    # Swablu waits for the turn it sings, even while the board is thin.
    if name == "swablu":
        return _drop_swablu_now(game, player)
    if card.is_pokemon and card.is_basic and _last_stand(game, player):
        return True
    if _sleepy_voice(card):
        return copies < 1
    if _playground(card):
        return copies < 1 and _playground_worth(game, player)
    if name == "manaphy":
        if _hard(game, player):
            return False
        return copies < 1
    if game._sweet_face(card):
        under_cap = _face_count(game, player, extra_hand=False) < _face_cap(game, player)
        if name == "cleffa" and copies < 1 and _dolls_running_out(game, player):
            return True
        return under_cap
    if name == "sableye":
        return copies < 1
    if name == "nincada":
        if _hard(game, player):
            return False
        shed = any(player.card(mon.card_i).name.lower() == "shedinja" for mon in player.in_play())
        return copies < 1 and not shed and _dolls_in_play(game, player) >= 2
    return False


def starter_score(game, card) -> float:
    if _playground(card):
        return 65
    if game._sweet_face(card):
        return {"mime jr.": 60, "smoochum": 50, "cleffa": 40}.get(card.name.lower(), 35)
    if card.name.lower() == "sableye":
        return 30
    if card.name.lower() == "nincada":
        return 20
    if card.name.lower() == "manaphy":
        return 10
    if _sleepy_voice(card):
        return 15
    return 0


def bench_prio(game, player, card) -> tuple:
    name = card.name.lower()
    if name == "swablu" and _sing_line(game, player):
        return (0, -1)
    if name == "manaphy":
        return (0, 0)
    if _sleepy_voice(card):
        return (0, 1)
    if game._sweet_face(card):
        return (1, 0)
    if name == "sableye":
        return (2, 0)
    if name == "nincada":
        return (3, 0)
    return (4, 0)


def search_prefer(game, me) -> list[str]:
    names = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
    names |= {me.card(i).name.lower() for i in me.hand}
    prefer = []
    pichu = next((me.card(i).name for i in me.deck if _playground(me.card(i))), None)
    if pichu and pichu.lower() not in names and _playground_worth(game, me):
        prefer.append(pichu)
    if _dolls_running_out(game, me) and "cleffa" not in names:
        prefer.append("Cleffa")
    if "igglybuff" not in names:
        prefer.append("Igglybuff")
    if not _hard(game, me) and "manaphy" not in names:
        prefer.append("Manaphy")
    # A ball that benches Swablu is only aimed at it on the turn it sings.
    if _drop_swablu_now(game, me, from_deck=True) and "swablu" not in names:
        if prefer[:1] == ["Cleffa"]:
            prefer.insert(1, "Swablu")
        else:
            prefer.insert(0, "Swablu")
    if _face_count(game, me) < _face_cap(game, me):
        for face in ("Mime Jr.", "Smoochum", "Cleffa"):
            if face not in prefer:
                prefer.append(face)
    if "sableye" not in names:
        prefer.append("Sableye")
    if (
        not _hard(game, me)
        and "nincada" not in names
        and "shedinja" not in names
        and _dolls_in_play(game, me) >= 2
    ):
        prefer.append("Nincada")
    return prefer


def level_ball_name(game, me) -> str | None:
    """Shedinja is the Pokémon Nest Ball cannot find. Take it once Nincada is already in play.

    Sleepy Voice Igglybuff comes first, including against Demolish, where the
    Shedinja line stays down.
    """
    in_play = {me.card(mon.card_i).name.lower() for mon in me.in_play()}
    in_hand = {me.card(i).name.lower() for i in me.hand}
    if _sing_line(game, me) and "swablu" not in in_play and "swablu" not in in_hand:
        cap = None
        for i in (*me.hand, *me.deck):
            ball = me.card(i)
            if ball.name.lower() != "level ball":
                continue
            for eff in parse_trainer_effects(ball.text or ""):
                if eff.get("kind") == "search_pokemon_max_hp":
                    cap = int(eff["max_hp"])
        swablu = next((me.card(i) for i in me.deck if me.card(i).name.lower() == "swablu"), None)
        if swablu is not None and cap is not None and (swablu.hp or 0) <= cap:
            return "Swablu"
    if "igglybuff" not in in_play and "igglybuff" not in in_hand:
        if any(me.card(i).name.lower() == "igglybuff" for i in me.deck):
            return "Igglybuff"
    if _hard(game, me):
        return None
    if "nincada" not in in_play or "shedinja" in in_play or "shedinja" in in_hand:
        return None
    if any(me.card(i).name.lower() == "shedinja" for i in me.deck):
        return "Shedinja"
    return None


def energy_target(game, me):
    # Sing is one Colorless. Darkness pays that. Pay it before Junk Hunt on this line.
    if _sing_line(game, me):
        unpaid = [
            mon
            for mon in me.in_play()
            if me.card(mon.card_i).name.lower() == "swablu" and not _can_pay(game, me, mon, "Sing")
        ]
        if unpaid:
            active = next((mon for mon in unpaid if mon is me.active), None)
            return active or unpaid[0]
    # Dig is the attack while Nincada is stuck Active. Pay it before a Benched Sableye.
    if (
        me.active
        and me.card(me.active.card_i).name.lower() == "nincada"
        and not _can_pay(game, me, me.active, "Dig")
    ):
        return me.active
    for mon in me.in_play():
        if me.card(mon.card_i).name.lower() == "sableye" and not _can_pay(game, me, mon, "Junk Hunt"):
            return mon
    return me.active


def energy_card(game, me, target):
    name = me.card(target.card_i).name.lower()
    if name == "swablu":
        if _can_pay(game, me, target, "Sing"):
            return None
        for i in me.hand:
            if me.card(i).name.lower() == "darkness energy":
                game._bump("darkness_on_swablu")
                game._bump(f"darkness_on_swablu_{me.name.lower()}")
                return i
        return None
    # Swablu waits in hand for the turn it sings. Keep the last Darkness Energy for it.
    darkness = sum(1 for i in me.hand if me.card(i).name.lower() == "darkness energy")
    if darkness <= 1 and _swablu_held(game, me):
        return None
    if name == "nincada":
        if _can_pay(game, me, target, "Dig"):
            return None
        for i in me.hand:
            if me.card(i).name.lower() == "darkness energy":
                game._bump("darkness_on_nincada")
                game._bump(f"darkness_on_nincada_{me.name.lower()}")
                return i
        return None
    if name != "sableye":
        return None
    if _can_pay(game, me, target, "Junk Hunt"):
        return None
    for i in me.hand:
        if me.card(i).name.lower() == "darkness energy":
            game._bump("darkness_on_sableye")
            game._bump(f"darkness_on_sableye_{me.name.lower()}")
            return i
    return None


def _awake_face_idx(game, me):
    best = None
    for idx, mon in enumerate(me.bench):
        card = me.card(mon.card_i)
        if not game._sweet_face(card) or _asleep(mon):
            continue
        if _playground(card) and not _playground_worth(game, me):
            continue
        name = card.name.lower()
        rank = {"mime jr.": 0, "smoochum": 1, "cleffa": 2}.get(name, 4)
        if name == "cleffa" and _hand_has_keepers(game, me):
            rank = 8
        if best is None or rank < best[0]:
            best = (rank, idx)
    return None if best is None else best[1]


def _asleep_face_idx(game, me):
    for idx, mon in enumerate(me.bench):
        if game._sweet_face(me.card(mon.card_i)) and _asleep(mon):
            return idx
    return None


def _doll_bench_idx(game, me):
    best = None
    for idx, mon in enumerate(me.bench):
        card = me.card(mon.card_i)
        if not game._no_prize_proxy(card):
            continue
        rank = 0 if (game._proxy_effect(card) or {}).get("setup_only") else 1
        if best is None or rank < best[0]:
            best = (rank, idx)
    return None if best is None else best[1]


def switch_idx(game, me):
    if not me.active or not me.bench:
        return None
    planned = _sing_switch(game, me)
    if planned is not _SING_PASS:
        return planned
    card = me.card(me.active.card_i)
    name = card.name.lower()
    asleep = _asleep(me.active)
    face = game._sweet_face(card)
    if (
        name == "sableye"
        and _can_pay(game, me, me.active, "Junk Hunt")
        and _discard_items(game, me) >= 2
        and _hunt_worth(game, me)
    ):
        return None
    for idx, mon in enumerate(me.bench):
        if (
            me.card(mon.card_i).name.lower() == "sableye"
            and _can_pay(game, me, mon, "Junk Hunt")
            and _discard_items(game, me) >= 2
            and _hunt_worth(game, me)
        ):
            return idx
    if _dolls_running_out(game, me):
        if name == "cleffa" and not asleep:
            return None
        cleffa = _awake_cleffa_idx(game, me)
        if cleffa is not None:
            return cleffa
    # Playground fills the Bench before the walls settle in.
    if _playground_worth(game, me):
        if _playground(card) and not asleep:
            return None
        pichu = _bench_playground_idx(game, me)
        if pichu is not None:
            return pichu
    if _playground(card) and not asleep:
        return _awake_face_idx(game, me)
    if _hard(game, me):
        if game._no_prize_proxy(card):
            return None
        return _doll_bench_idx(game, me)
    if face and not asleep:
        if name == "cleffa" and _hand_has_keepers(game, me):
            return _awake_face_idx(game, me)
        return None
    if face and asleep:
        return _awake_face_idx(game, me)
    awake = _awake_face_idx(game, me)
    if awake is not None:
        return awake
    return _asleep_face_idx(game, me)


def _awake_cleffa_idx(game, me):
    for idx, mon in enumerate(me.bench):
        if me.card(mon.card_i).name.lower() == "cleffa" and not _asleep(mon):
            return idx
    return None


def retreat(game, me) -> None:
    if any(me.card(i).name.lower() == "switch" for i in me.hand):
        return
    idx = switch_idx(game, me)
    if idx is None or not me.active:
        return
    active = me.card(me.active.card_i)
    # On the Sing line a paid retreat is still worth it to reach Swablu or Mime Jr.
    if _sing_line(game, me) and game._do_retreat_into(me, idx):
        return
    # A doll in front leaves by its own sentence: Lillie's goes to the bottom of
    # the deck, the others are discarded. The promotion then picks the singer.
    if _sing_line(game, me) and game._no_prize_proxy(active) and _proxy_leaves(game, me):
        game._remove_proxy(me, me.active)
        return
    if game._retreat_cost(me, me.active) == 0 and not game._proxy_cant_retreat(active):
        if game._do_retreat_into(me, idx):
            return
    # Printed item dolls can't retreat. Lillie's own sentence puts it on the
    # bottom of the deck; Robo Substitute and Snorlax Doll discard themselves.
    # Another Pokémon has to stay benched so the Eeeeeeek hand is still playable.
    if me.card(me.bench[idx].card_i).name.lower() != "cleffa":
        return
    if len(me.bench) < 2 or not game._no_prize_proxy(active):
        return
    game._remove_proxy(me, me.active)


def _in_deck(me, name: str) -> bool:
    want = name.lower()
    return any(me.card(i).name.lower() == want for i in me.deck)


def _sableye_unpaid(game, me) -> bool:
    return any(
        me.card(mon.card_i).name.lower() == "sableye" and not _can_pay(game, me, mon, "Junk Hunt")
        for mon in me.in_play()
    )


def _wants_energy_search(game, me) -> bool:
    """Sing or Junk Hunt is unpaid, the hand has no Darkness Energy to attach, and one is still in the deck."""
    if _swablu_unpaid(game, me):
        return _in_deck(me, "darkness energy")
    if not _sableye_unpaid(game, me):
        return False
    if any(me.card(i).name.lower() == "darkness energy" for i in me.hand):
        return False
    return _in_deck(me, "darkness energy")


def _holding_tool(me, name: str) -> bool:
    want = name.lower()
    if any(me.card(i).name.lower() == want for i in me.hand):
        return True
    return any(mon.tool is not None and me.card(mon.tool).name.lower() == want for mon in me.in_play())


def _need_doll(game, me) -> bool:
    """One doll leaves play on a typical turn. The hand keeps the replacement."""
    return _dolls_in_hand(game, me) < 1


def _energy_search_from_supporter(game, me) -> bool:
    """Arven or Petrel would take Energy Search. A doll in the deck uses that search instead."""
    if not _wants_energy_search(game, me) or not _in_deck(me, "energy search"):
        return False
    if _need_doll(game, me) and any(_replayable_doll(game, me.card(i)) for i in me.deck):
        return False
    return True


def _tool_name(game, me) -> str | None:
    """One tool. Shovel mills the doll that gets Knocked Out. Life Dew is the other."""
    if not _holding_tool(me, "cursed shovel") and _in_deck(me, "cursed shovel"):
        return "Cursed Shovel"
    if not _holding_tool(me, "life dew") and _in_deck(me, "life dew"):
        return "Life Dew"
    return None


def _face_asleep(game, me) -> bool:
    return bool(me.active and _asleep(me.active) and game._sweet_face(me.card(me.active.card_i)))


def _face_in_play(game, me) -> bool:
    return any(game._sweet_face(me.card(mon.card_i)) for mon in me.in_play())


def _in_discard(me, name: str) -> bool:
    want = name.lower()
    return any(me.card(i).name.lower() == want for i in me.discard)


def _puzzle_copies(me, zone) -> int:
    return sum(1 for i in zone if me.card(i).name.lower() == "puzzle of time")


def _junk_hunt_payable(game, me) -> bool:
    return any(
        me.card(mon.card_i).name.lower() == "sableye" and _can_pay(game, me, mon, "Junk Hunt")
        for mon in me.in_play()
    )


def _recycle_ready(game, me) -> bool:
    """The loop can take a Stadium from the discard without another deck search.

    Two Puzzle of Time in hand play their printed pair. Junk Hunt can pick the
    pair out of the discard when a Sableye can pay and at least one copy is there.
    """
    hand = _puzzle_copies(me, me.hand)
    disc = _puzzle_copies(me, me.discard)
    if hand >= 2:
        return True
    return _junk_hunt_payable(game, me) and disc >= 1 and hand + disc >= 2


def _engine_held(me) -> bool:
    """A tutor or the mill is already in hand, so the next retrieve can be the Stadium."""
    names = {me.card(i).name.lower() for i in me.hand}
    return bool(names & {"vs seeker", "team rocket's handiwork", "arven", "team rocket's petrel"})


def _engine_tutor(me) -> str | None:
    """Printed Petrel finds one Trainer. The recycle loop comes before another Stadium."""
    if _puzzle_copies(me, me.hand) < 2 and _in_deck(me, "puzzle of time"):
        return "Puzzle of Time"
    if "vs seeker" not in {me.card(i).name.lower() for i in me.hand} and _in_deck(me, "vs seeker"):
        return "VS Seeker"
    return None


def _cage_matchup(game, me) -> bool:
    """Bench damage and Demolish are the decks Battle Cage is there to stop."""
    return _spread(game, me) or _hard(game, me)


def _cage_available(game, me) -> bool:
    stadium = (game.stadium_name or "").lower()
    if stadium == "battle cage":
        return True
    if any(me.card(i).name.lower() == "battle cage" for i in me.hand):
        return True
    return _in_deck(me, "battle cage")


def _opponent(game, me):
    players = getattr(game, "players", None)
    if not players or not me.name:
        return None
    return players.get("b" if me.name == "A" else "a")


def _applies_asleep(atk) -> bool:
    return any(
        eff.get("kind") == "status" and eff.get("status") == "asleep"
        for eff in (atk.effects or [])
    )


def _attack_kinds(card) -> set[str]:
    kinds: set[str] = set()
    for atk in card.attacks:
        for eff in list(atk.effects or []) + list(parse_effects(atk.text or "")):
            kind = eff.get("kind")
            if kind:
                kinds.add(kind)
    return kinds


def _pressures(card) -> bool:
    """An attack that mills, hits the Bench, or ignores the Active, or Boss's Orders.

    Asleep stops attacks. A Trainer or an Ability still resolves, so those do not count.
    """
    if card.name.lower() == "boss's orders":
        return True
    return bool(_attack_kinds(card) & _PRESSURE)


def _foe_pressured(game, me) -> bool:
    foe = _opponent(game, me)
    if foe is None:
        return False
    cached = getattr(game, "_sing_pressure", None)
    if cached is not None and cached[0] is foe:
        return cached[1]
    hit = any(_pressures(card) for card in foe.cards)
    game._sing_pressure = (foe, hit)
    return hit


def _have_swablu(game, me) -> bool:
    idxs = list(me.hand) + list(me.deck) + list(me.discard)
    idxs.extend(mon.card_i for mon in me.in_play())
    return any(me.card(i).name.lower() == "swablu" for i in idxs)


def _sing_line(game, me) -> bool:
    """Swablu is in this list, and this foe is one Sing is there to stop."""
    return _have_swablu(game, me) and _foe_pressured(game, me)


def _named_in(me, zone, name: str) -> bool:
    want = name.lower()
    return any(me.card(i).name.lower() == want for i in zone)


def _swablu_missing(game, me) -> bool:
    """On the Sing line, with no Swablu in play or in hand."""
    if not _sing_line(game, me):
        return False
    if any(me.card(mon.card_i).name.lower() == "swablu" for mon in me.in_play()):
        return False
    return not _named_in(me, me.hand, "swablu")


def _swablu_unpaid(game, me) -> bool:
    """Swablu is in play or held, none in play can pay Sing, and the hand has no Darkness Energy."""
    if not _sing_line(game, me):
        return False
    swablus = [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == "swablu"]
    if any(_can_pay(game, me, mon, "Sing") for mon in swablus):
        return False
    if not swablus and not _named_in(me, me.hand, "swablu"):
        return False
    return not _named_in(me, me.hand, "darkness energy")


def _swablu_held(game, me) -> bool:
    """On the Sing line, Swablu is in hand and none is in play."""
    if not _sing_line(game, me):
        return False
    if any(me.card(mon.card_i).name.lower() == "swablu" for mon in me.in_play()):
        return False
    return _named_in(me, me.hand, "swablu")


def _proxy_can_leave(game, me) -> bool:
    """The doll in front has a sentence that takes it out of play this turn."""
    if not me.active:
        return False
    eff = game._proxy_effect(me.card(me.active.card_i)) or {}
    return bool(eff.get("tuck_bottom") or eff.get("may_discard"))


def _proxy_leaves(game, me) -> bool:
    """The doll in front can leave this turn, and a Benched Pokémon takes its place."""
    return bool(me.bench) and _proxy_can_leave(game, me)


def _active_leaves(game, me) -> bool:
    """The Active Pokémon can make room for Swablu this turn: Switch, a free or paid retreat, or a doll leaving."""
    from app.engine.game import ST_PARALYZED

    if not me.active:
        return True
    if _named_in(me, me.hand, "switch") and not me.item_lock:
        return True
    if game._no_prize_proxy(me.card(me.active.card_i)):
        return _proxy_can_leave(game, me)
    if _asleep(me.active) or me.active.status & ST_PARALYZED:
        return False
    if me.retreated or me.active.retreat_locked:
        return False
    return len(me.active.energy) >= game._retreat_cost(me, me.active)


def _drop_swablu_now(game, me, from_deck: bool = False) -> bool:
    """Swablu leaves the hand only on the turn it sings.

    The opponent is awake, a Bench spot is open, a Darkness Energy in hand can
    still be attached this turn, and the Active Pokémon can make room.
    """
    if not _sing_line(game, me):
        return False
    if any(me.card(mon.card_i).name.lower() == "swablu" for mon in me.in_play()):
        return False
    if not from_deck and not _named_in(me, me.hand, "swablu"):
        return False
    if _foe_asleep(game, me) or _bench_room(game, me) <= 0:
        return False
    if me.energy_attached or not _named_in(me, me.hand, "darkness energy"):
        return False
    return _active_leaves(game, me)


def _active_sings(game, me) -> bool:
    """The Active Pokémon is an awake Swablu that can pay Sing."""
    if not me.active or _asleep(me.active):
        return False
    if me.card(me.active.card_i).name.lower() != "swablu":
        return False
    return _can_pay(game, me, me.active, "Sing")


def _forest_missing(game, me) -> bool:
    """On the Sing line, Slumbering Forest is neither the Stadium nor in hand."""
    if not _sing_line(game, me):
        return False
    if (game.stadium_name or "").lower() == "slumbering forest":
        return False
    return not _named_in(me, me.hand, "slumbering forest")


def _swablu_ball(me) -> str | None:
    """Level Ball, when its printed HP line finds the Swablu in the deck.

    Level Ball puts it into the hand, where Swablu waits for the turn it sings.
    Poffin would put it straight onto the Bench.
    """
    swablu = next((me.card(i) for i in me.deck if me.card(i).name.lower() == "swablu"), None)
    if swablu is None:
        return None
    ball = next((me.card(i) for i in me.deck if me.card(i).name.lower() == "level ball"), None)
    if ball is None:
        return None
    cap = re.search(r"(\d+) HP or less", ball.text or "")
    if cap and (swablu.hp or 0) <= int(cap.group(1)):
        return "Level Ball"
    return None


def _ball_in_hand(me) -> bool:
    return _named_in(me, me.hand, "level ball")


def _forest_available(game, me) -> bool:
    if (game.stadium_name or "").lower() == "slumbering forest":
        return True
    for zone in (me.hand, me.deck, me.discard):
        if any(me.card(i).name.lower() == "slumbering forest" for i in zone):
            return True
    return False


def _swablu_controls(game, me) -> bool:
    """Swablu can keep the opponent Asleep: one in play can pay Sing, or one in play or hand has a Darkness Energy in hand."""
    if not _sing_line(game, me):
        return False
    swablus = [mon for mon in me.in_play() if me.card(mon.card_i).name.lower() == "swablu"]
    if any(_can_pay(game, me, mon, "Sing") for mon in swablus):
        return True
    if not swablus and not _named_in(me, me.hand, "swablu"):
        return False
    return _named_in(me, me.hand, "darkness energy")


def _forest_over_cage(game, me) -> bool:
    """On the Sing line Slumbering Forest takes the Stadium slot while a copy can still be played.

    Against Bench damage or Demolish, Forest takes it only while Swablu controls;
    otherwise Battle Cage keeps the slot.
    """
    if not _sing_line(game, me) or not _forest_available(game, me):
        return False
    if _cage_matchup(game, me) and _cage_available(game, me):
        return _swablu_controls(game, me)
    return True


def _foe_asleep(game, me) -> bool:
    foe = _opponent(game, me)
    return bool(foe and foe.active and _asleep(foe.active))


def _awake_named(game, me, name: str):
    want = name.lower()
    found = []
    for mon in me.in_play():
        if me.card(mon.card_i).name.lower() != want or _asleep(mon):
            continue
        found.append(mon)
    return found


def _sing_actor(game, me):
    """The Pokémon that attacks on this line. None when that attacker is not awake."""
    if not _sing_line(game, me):
        return None
    if _foe_asleep(game, me):
        found = _awake_named(game, me, "mime jr.")
    else:
        found = _awake_named(game, me, "swablu")
    return found[0] if found else None


def _bench_named(game, me, name: str, attack: str | None = None) -> int | None:
    want = name.lower()
    for idx, mon in enumerate(me.bench):
        if me.card(mon.card_i).name.lower() != want or _asleep(mon):
            continue
        if attack is not None and not _can_pay(game, me, mon, attack):
            continue
        return idx
    return None


def _bench_doll(game, me) -> int | None:
    """A Benched doll that can later leave by its own sentence. A deck-bottom doll before a discard doll."""
    best = None
    for idx, mon in enumerate(me.bench):
        eff = game._proxy_effect(me.card(mon.card_i)) or {}
        if eff.get("tuck_bottom"):
            return idx
        if best is None and eff.get("may_discard"):
            best = idx
    return best


def _sing_switch(game, me):
    """Bench index to take, None to stay, or _SING_PASS when this line has no move."""
    if not _sing_line(game, me) or not me.active or not me.bench:
        return _SING_PASS
    active = me.card(me.active.card_i).name.lower()
    if not _foe_asleep(game, me):
        if active == "swablu":
            return None
        paid = _bench_named(game, me, "swablu", "Sing")
        if paid is not None:
            return paid
        awake = _bench_named(game, me, "swablu")
        if awake is not None:
            return awake
        return _SING_PASS
    if active == "mime jr." and not _asleep(me.active):
        return None
    mime = _bench_named(game, me, "mime jr.")
    if mime is not None:
        return mime
    # Mime cannot mill this turn. A doll takes the hit while the opponent sleeps.
    # Lillie's goes first: its sentence puts it on the bottom of the deck later.
    if game._no_prize_proxy(me.card(me.active.card_i)):
        return None
    doll = _bench_doll(game, me)
    if doll is not None:
        return doll
    # Falling through would retreat into a face and give up the lock.
    if active == "swablu":
        return None
    back = _bench_named(game, me, "swablu")
    if back is not None:
        return back
    return None


def _chosen_attack(game, me, foe, mon):
    if mon is None or _asleep(mon):
        return None
    card = me.card(mon.card_i)
    legal = []
    locked = mon.disabled_attack or getattr(mon, "disabled_self", None)
    attached = game._energy_pool(me, mon)
    for atk in card.attacks:
        if atk.name == locked:
            continue
        if can_pay_energy(attached, game._attack_cost(me, mon, atk, foe)):
            legal.append(atk)
    by_name = {atk.name.lower(): atk for atk in legal}
    name = card.name.lower()
    if _playground(card):
        # Pichu falls Asleep from its own sentence, so Sweet Sleeping Face covers it.
        for atk in legal:
            if any(eff.get("kind") == "playground" for eff in list(atk.effects or []) + list(parse_effects(atk.text or ""))):
                return atk
    if name == "mime jr." and "sleepy lost" in by_name:
        return by_name["sleepy lost"]
    if name == "smoochum" and "energy antics" in by_name:
        return by_name["energy antics"]
    if name == "cleffa" and "eeeeeeek" in by_name:
        panic = not _hand_has_keepers(game, me)
        # An empty Bench would end the game before the new six cards are played.
        sacrifice = _dolls_running_out(game, me) and bool(me.bench)
        if panic or sacrifice:
            return by_name["eeeeeeek"]
    if name == "sableye" and "junk hunt" in by_name and _discard_items(game, me) >= 2 and _hunt_worth(game, me):
        return by_name["junk hunt"]
    if name == "nincada" and "dig" in by_name:
        return by_name["dig"]
    if name == "swablu" and "sing" in by_name:
        return by_name["sing"]
    return None


def _incoming_attacker(game, me):
    """The Pokémon that will attack after trainers. Retreat happens after them."""
    if not me.active:
        return None
    idx = switch_idx(game, me)
    if idx is None:
        return me.active
    incoming = me.bench[idx]
    active = me.card(me.active.card_i)
    if game._retreat_cost(me, me.active) == 0 and not game._proxy_cant_retreat(active):
        return incoming
    if (
        me.card(incoming.card_i).name.lower() == "cleffa"
        and len(me.bench) >= 2
        and game._no_prize_proxy(active)
    ):
        return incoming
    return me.active


def _sleep_move_pending(game, me, foe) -> bool:
    """A sleep attack or Sleepy Voice is the move this turn, so Forest has to be down first."""
    if foe is None:
        return False
    atk = _chosen_attack(game, me, foe, _incoming_attacker(game, me))
    if atk is not None and _applies_asleep(atk):
        return True
    return wants_sleepy_voice(game, me, foe)


def _stadium_options(game, me) -> list[str]:
    """Stadiums this position would play, first choice first. The copy may be in the deck or the discard."""
    stadium = (game.stadium_name or "").lower()
    hand = {me.card(i).name.lower() for i in me.hand}
    spread = _spread(game, me)
    cage_match = _cage_matchup(game, me)
    foe = _opponent(game, me)
    sleep_pending = _sleep_move_pending(game, me, foe)
    sing = _forest_over_cage(game, me)
    options = []
    if (
        cage_match
        and not sing
        and "battle cage" not in hand
        and stadium != "battle cage"
        and _in_deck(me, "battle cage")
    ):
        options.append("Battle Cage")
    forest_blocked = cage_match and _cage_available(game, me) and not sing
    if (
        not forest_blocked
        and "slumbering forest" not in hand
        and stadium != "slumbering forest"
        and (sleep_pending or _face_asleep(game, me) or _face_in_play(game, me) or sing)
    ):
        options.append("Slumbering Forest")
    cage_blocks_market = (spread or _hard(game, me)) and stadium == "battle cage"
    forest_blocks_market = stadium == "slumbering forest" and _face_asleep(game, me)
    if (
        _sableye_market_ready(game, me)
        and not cage_blocks_market
        and not (spread and "battle cage" in hand)
        and not forest_blocks_market
        and "black market" not in hand
        and stadium != "black market"
    ):
        options.append("Black Market")
    return options


def _stadium_name(game, me) -> str | None:
    """The Stadium this position would play, when that card is still in the deck."""
    for name in _stadium_options(game, me):
        if _in_deck(me, name):
            return name
    return None


def _petrel_stadium(game, me) -> str | None:
    """A deck Stadium. Leave it in the discard once the recycle loop can take that same card."""
    name = _stadium_name(game, me)
    if name and _recycle_ready(game, me) and _in_discard(me, name):
        return None
    return name


def _carrier_for_mime(me) -> bool:
    """Mime Jr. is only in the discard pile, and Rescue Carrier is in the deck, not the hand."""
    if any(me.card(mon.card_i).name.lower() == "mime jr." for mon in me.in_play()):
        return False
    hand = {me.card(i).name.lower() for i in me.hand}
    if "mime jr." in hand or "rescue carrier" in hand:
        return False
    if not any(me.card(i).name.lower() == "mime jr." for i in me.discard):
        return False
    return _in_deck(me, "rescue carrier")


def _spare_items(game, me, foe) -> list[str]:
    """Item half of Arven once a doll is already in hand."""
    prefer = []
    ball = _swablu_ball(me) if _swablu_missing(game, me) and not _ball_in_hand(me) else None
    if ball:
        prefer.append(ball)
    if _carrier_for_mime(me):
        prefer.append("Rescue Carrier")
    if _wants_energy_search(game, me):
        prefer.append("Energy Search")
    if level_ball_name(game, me):
        prefer.append("Level Ball")
    if _sableye_unpaid(game, me):
        prefer.append("Dark Patch")
    puzzles = sum(1 for i in me.hand if me.card(i).name.lower() == "puzzle of time")
    if puzzles < 2:
        prefer.append("Puzzle of Time")
    if _bench_room(game, me) > 0:
        prefer.append("Buddy-Buddy Poffin")
    if switch_idx(game, me) is not None:
        prefer.append("Switch")
    if foe.active and foe.active.energy:
        prefer.append("Crushing Hammer")
    if game.stadium_owner is foe or any(mon.tool is not None for mon in foe.in_play()):
        prefer.append("Field Blower")
    return [name for name in prefer if _in_deck(me, name)]


def _petrel_want(game, me, foe) -> str | None:
    """One Trainer. The hand keeps whichever Supporter was not played."""
    hand = {me.card(i).name.lower() for i in me.hand}
    # Sing setup first: Swablu, then Slumbering Forest, then the Energy for Sing.
    if _swablu_missing(game, me) and not _ball_in_hand(me):
        ball = _swablu_ball(me)
        if ball:
            return ball
    if _forest_missing(game, me) and _in_deck(me, "slumbering forest"):
        return "Slumbering Forest"
    if _swablu_unpaid(game, me) and "energy search" not in hand and _in_deck(me, "energy search"):
        return "Energy Search"
    if _need_doll(game, me) and any(_replayable_doll(game, me.card(i)) for i in me.deck):
        return "doll"
    if _carrier_for_mime(me):
        return "Rescue Carrier"
    if (
        _wants_energy_search(game, me)
        and "energy search" not in hand
        and _in_deck(me, "energy search")
    ):
        return "Energy Search"
    piece = _engine_tutor(me)
    if piece:
        return piece
    stadium = _petrel_stadium(game, me)
    if stadium:
        return stadium
    if foe.deck and "team rocket's handiwork" not in hand and _in_deck(me, "team rocket's handiwork"):
        return "Team Rocket's Handiwork"
    if "arven" not in hand:
        tool = _tool_name(game, me)
        if tool:
            return tool
    if (
        "arven" not in hand
        and _in_deck(me, "arven")
        and (_need_doll(game, me) or _tool_name(game, me))
    ):
        return "Arven"
    if (
        "vs seeker" not in hand
        and any(me.card(i).name.lower() == "team rocket's handiwork" for i in me.discard)
        and _in_deck(me, "vs seeker")
    ):
        return "VS Seeker"
    return None


def _arven_score(game, me, foe) -> float:
    """Added to the generic Supporter score. A doll in the hand outranks the mill.

    On the Sing line a ball for Swablu outranks the doll.
    """
    doll = _need_doll(game, me) and any(_replayable_doll(game, me.card(i)) for i in me.deck)
    tool = _tool_name(game, me)
    spare = _spare_items(game, me, foe)
    if _swablu_missing(game, me) and not _ball_in_hand(me) and _swablu_ball(me):
        return 24
    if _swablu_unpaid(game, me) and _in_deck(me, "energy search"):
        return 23
    if doll:
        return 22
    if _wants_energy_search(game, me) and _in_deck(me, "energy search"):
        return 22
    if _carrier_for_mime(me):
        return 21
    if tool:
        return 12
    if spare:
        return 4
    return -14


def _determination_score(game, me) -> float:
    """Added to the generic +9 (a hand of 5 or fewer) or +5.

    The printed sentence shuffles the hand into the deck and draws 6, or 8
    when exactly 6 Prize cards remain. The summed score is 11 while the supply
    is about to run out: below Life Dew and Cursed Shovel, above a Handiwork
    that yields for this turn, and below Arven or Petrel finding a doll.
    A Darkness Energy already in hand for an unpaid Dig or Junk Hunt keeps the
    summed score negative, so the shuffle does not put that payment back in
    the deck.
    """
    generic = 9 if len(me.hand) <= 5 else 5
    if not _dolls_running_out(game, me):
        return -30
    # Trainers resolve before the Energy attach. energy_target pays Dig on an
    # Active Nincada before Junk Hunt on a Benched Sableye.
    target = energy_target(game, me)
    if target is not None and any(me.card(i).name.lower() == "darkness energy" for i in me.hand):
        attack = "Dig" if me.card(target.card_i).name.lower() == "nincada" else "Junk Hunt"
        if me.card(target.card_i).name.lower() in {"nincada", "sableye"} and not _can_pay(game, me, target, attack):
            return -30
    return 11 - generic


def _petrel_score(game, me, foe) -> float:
    want = _petrel_want(game, me, foe)
    if want in {"Buddy-Buddy Poffin", "Level Ball"}:
        return 28
    if want == "Slumbering Forest" and _forest_missing(game, me):
        return 30
    if want == "doll":
        return 24
    if want == "Rescue Carrier":
        return 22
    if want == "Energy Search":
        return 20
    if want == "Puzzle of Time":
        return 26
    if want == "VS Seeker":
        return 20
    if want == "Battle Cage":
        return 32
    if want == "Slumbering Forest":
        return 22
    if want == "Team Rocket's Handiwork":
        return 18
    if want in {"Cursed Shovel", "Life Dew"}:
        return 16
    if want == "Black Market":
        return 20
    if want == "Arven":
        return 10
    return -12


def play_arven(game, me, foe) -> None:
    """Printed Arven: one Item and one Pokémon Tool, then one shuffle per search."""
    tool = _tool_name(game, me)
    found = False
    if tool:
        got = game._search(me, lambda c, tool=tool: c.name.lower() == tool.lower(), prefer=[tool], source="arven")
        found = got is not None or found
    setup = _swablu_missing(game, me) and not _ball_in_hand(me) and _swablu_ball(me)
    setup = setup or (_swablu_unpaid(game, me) and _in_deck(me, "energy search"))
    if not setup and _need_doll(game, me) and any(_replayable_doll(game, me.card(i)) for i in me.deck):
        got = game._search(
            me,
            lambda c: _replayable_doll(game, c),
            prefer=["Lillie's Poké Doll", "Robo Substitute Team Flare Gear"],
            source="arven",
        )
        found = got is not None or found
    else:
        spare = _spare_items(game, me, foe)
        if spare:
            wanted = {name.lower() for name in spare}
            got = game._search(
                me,
                lambda c, wanted=wanted: c.is_item and not _replayable_doll(game, c) and c.name.lower() in wanted,
                prefer=spare,
                source="arven",
            )
            if got is not None and me.card(got).name.lower() == "energy search":
                game._bump("arven_energy_search")
                game._bump(f"arven_energy_search_{me.name.lower()}")
            found = got is not None or found
    if found:
        game._bump("arven")
        game._bump("doll_arven")


def play_petrel(game, me, foe) -> None:
    """Printed Petrel: one Trainer. A doll, the Stadium, or the mill, in that order."""
    want = _petrel_want(game, me, foe)
    if want is None:
        game._bump("petrel_whiff")
        return
    if want == "doll":
        found = game._search(
            me,
            lambda c: _replayable_doll(game, c),
            prefer=["Lillie's Poké Doll", "Robo Substitute Team Flare Gear"],
            source="petrel",
        )
    else:
        found = game._search(
            me,
            lambda c, want=want: c.is_trainer and c.name.lower() == want.lower(),
            prefer=[want],
            source="petrel",
        )
    if found is None:
        game._bump("petrel_whiff")
        return
    found_name = me.card(found).name
    game._bump("petrel")
    game._bump(f"petrel_{me.name.lower()}")
    game._bump("doll_petrel")
    game._bump(f"petrel_into:{found_name}")
    if found_name.lower() == "energy search":
        game._bump("petrel_energy_search")
        game._bump(f"petrel_energy_search_{me.name.lower()}")
    game._log(f"{me.name} Petrel takes {found_name}")


# Gladion plays when the best prize is at least this. Lower bands are duplicates.
GLADION_PLAY = 30
GLADION_LIFE_DEW = 44
GLADION_STUCK_POKEMON = 40
GLADION_FOREST = 36
GLADION_KEY = 32


def _reachable(game, me, name: str) -> bool:
    """A copy in the hand, the deck, the discard, play, an attachment, or the Stadium."""
    want = name.lower()
    if any(me.card(i).name.lower() == want for i in (*me.hand, *me.deck, *me.discard)):
        return True
    for mon in me.in_play():
        if me.card(mon.card_i).name.lower() == want:
            return True
        if mon.tool is not None and me.card(mon.tool).name.lower() == want:
            return True
        if any(me.card(i).name.lower() == want for i in mon.energy):
            return True
    return (game.stadium_name or "").lower() == want


def _forest_wanted(game, me) -> bool:
    """True when this copy, once in hand, is a Forest the turn would play.

    The play score is negative unless a sleep attack is pending, a Sweet
    Sleeping Face is in play, or the Sing line is keeping Forest. A cage
    matchup keeps Battle Cage unless Swablu can pay Sing.
    """
    stadium = (game.stadium_name or "").lower()
    if stadium == "slumbering forest":
        return False
    foe = _opponent(game, me)
    # A Battle Cage that is only in the prizes is the copy this choice can take.
    # It keeps the slot unless Swablu can pay Sing.
    cage_ready = _cage_available(game, me) or _named_in(me, me.prizes, "battle cage")
    would_over = False
    if _sing_line(game, me):
        if _cage_matchup(game, me) and cage_ready:
            would_over = _swablu_controls(game, me)
        else:
            would_over = True
    if would_over:
        return True
    if _cage_matchup(game, me) and cage_ready:
        return False
    if foe is not None and _sleep_move_pending(game, me, foe):
        return True
    if me.active and _asleep(me.active) and game._sweet_face(me.card(me.active.card_i)):
        return True
    return any(game._sweet_face(me.card(mon.card_i)) for mon in me.in_play())


def _unpaid_darkness(game, me) -> bool:
    if _sableye_unpaid(game, me) or _swablu_unpaid(game, me):
        return True
    return bool(
        me.active
        and me.card(me.active.card_i).name.lower() == "nincada"
        and not _can_pay(game, me, me.active, "Dig")
    )


def _key_now(game, me, foe, card) -> int:
    """Rank inside the key band. Zero means this prize is not that band.

    These are cards the same turn can use, or the only Handiwork, and no copy
    is reachable. The caller already checked that.
    """
    name = card.name.lower()
    if name == "darkness energy" and _unpaid_darkness(game, me):
        return 8
    if _replayable_doll(game, card):
        if _dolls_in_hand(game, me) >= 1 or _replayable_in_deck(game, me) >= 1:
            return 0
        if any(_replayable_doll(game, me.card(i)) for i in me.discard):
            return 0
        if _bench_room(game, me) <= 0 and me.active is not None:
            return 0
        return 7
    if name == "battle cage" and _cage_matchup(game, me) and (game.stadium_name or "").lower() != name:
        if _forest_over_cage(game, me):
            return 0
        return 6
    if name == "energy search" and _wants_energy_search(game, me):
        return 5
    if name == "cursed shovel" and tool_host(game, me, card) is not None:
        return 4
    if name == "puzzle of time" and _puzzle_targets(game, me) and _puzzle_copies(me, me.hand) == 1:
        # The other copy is already in hand, so this prize completes a pair.
        # One prized copy by itself cannot be played.
        return 3
    if name == "switch" and switch_idx(game, me) is not None:
        return 2
    if name == "team rocket's handiwork" and foe.deck:
        return 1
    return 0


def _uses_prize_now(game, me, card) -> bool:
    """True when the same turn benches this Basic or evolves this card."""
    if not card.is_pokemon:
        return False
    who = "a" if me.name == "A" else "b"
    if game._is_playable_pokemon(card):
        strat = game.strats[who]
        if not game._wants_in_play(me, card, strat):
            return False
        if me.active is None:
            return True
        return bool(game._bench_room_for(me, card))
    if card.evolves_from:
        return game._legal_evolve_target(me, who, card) is not None
    return False


def _prize_need(game, me, foe, card, index: int) -> tuple:
    """Higher is taken first. The index breaks a remaining tie toward the earlier prize."""
    name = card.name.lower()
    # One Puzzle is already in hand. The prized copy is the other half of the pair,
    # so "reachable" does not mean this prize can stay where it is.
    if (
        name == "puzzle of time"
        and _puzzle_copies(me, me.hand) == 1
        and _puzzle_copies(me, me.deck) == 0
        and _puzzle_copies(me, me.discard) == 0
        and _puzzle_targets(game, me)
    ):
        return (GLADION_KEY, 3, -index)
    if name == "gladion" or _reachable(game, me, name):
        return (0, 0, -index)
    if name == "life dew":
        host = 1 if tool_host(game, me, card) is not None else 0
        return (GLADION_LIFE_DEW, host, -index)
    if card.is_pokemon and _uses_prize_now(game, me, card):
        return (GLADION_STUCK_POKEMON, int(starter_score(game, card)), -index)
    if name == "slumbering forest" and _forest_wanted(game, me):
        return (GLADION_FOREST, 0, -index)
    rank = _key_now(game, me, foe, card)
    if rank:
        return (GLADION_KEY, rank, -index)
    return (0, 0, -index)


def gladion_prize(game, me, foe, pool: list[int] | None = None) -> int | None:
    """The prize to put into the hand. None when that pool is empty."""
    prizes = list(me.prizes if pool is None else pool)
    if not prizes:
        return None
    return max(prizes, key=lambda i: _prize_need(game, me, foe, me.card(i), i))


def gladion_score(game, me, foe) -> float:
    """Play Gladion when the best prize is a key card. A duplicate is not.

    A key prize sits just under Petrel's Battle Cage search. Life Dew, a
    Pokémon this turn will play, and Slumbering Forest stay above that search.
    """
    if not me.prizes:
        return -30.0
    best = max(_prize_need(game, me, foe, me.card(i), i)[0] for i in me.prizes)
    if best < GLADION_PLAY:
        return -16.0
    if best == GLADION_KEY:
        return float(GLADION_KEY - 1)
    return float(best)


def trainer_score(game, me, foe, card) -> float:
    name = card.name.lower()
    if name == "gladion":
        return gladion_score(game, me, foe)
    if game._proxy_effect(card):
        eff = game._proxy_effect(card) or {}
        if eff.get("setup_only") or not eff.get("no_prize"):
            return -20
        if _bench_room(game, me) <= 0 and me.active is not None:
            return -8
        return 30
    if name == "arven":
        return _arven_score(game, me, foe)
    if name == "team rocket's petrel":
        return _petrel_score(game, me, foe)
    if name == "lillie's determination":
        return _determination_score(game, me)
    spread = _spread(game, me)
    stadium = (game.stadium_name or "").lower()
    face_asleep = bool(me.active and _asleep(me.active) and game._sweet_face(me.card(me.active.card_i)))
    face_out = any(game._sweet_face(me.card(mon.card_i)) for mon in me.in_play())
    if name == "slumbering forest":
        if stadium == name:
            return -8
        # On the Sing line an Asleep attacker does not reach the damage, so Forest
        # stays ahead of Battle Cage while a copy can still be played.
        if _forest_over_cage(game, me):
            if _sing_actor(game, me) is not None or _sleep_move_pending(game, me, foe):
                return 36
            return 28
        # Battle Cage keeps the slot against bench damage and Demolish.
        if _cage_matchup(game, me) and _cage_available(game, me):
            if stadium == "battle cage":
                return -20
            if any(me.card(i).name.lower() == "battle cage" for i in me.hand):
                return -12
            return -8
        if _sleep_move_pending(game, me, foe):
            return 36
        if face_asleep:
            return 24
        if face_out:
            return 18
        return -8
    if name == "battle cage":
        if stadium == "battle cage":
            return -8
        if _forest_over_cage(game, me):
            return -12
        if spread or _hard(game, me):
            return 32
        if face_asleep:
            return -8
        return -4
    if name == "black market":
        # Prize line needs a Darkness Pokémon with Darkness Energy. Sableye is that Pokémon.
        # Battle Cage stays against spread. Slumbering Forest stays while a face is Asleep.
        if stadium == "black market":
            return -8
        if not _sableye_market_ready(game, me):
            return -6
        if (spread or _hard(game, me)) and stadium == "battle cage":
            return -20
        if spread and any(me.card(i).name.lower() == "battle cage" for i in me.hand):
            return -12
        if stadium == "slumbering forest" and face_asleep:
            return -10
        return 18
    if name in {"nest ball", "nesting ball"}:
        return 20 if _bench_room(game, me) > 0 else -8
    if name == "level ball":
        if level_ball_name(game, me):
            return 24
        deck = {me.card(i).name.lower() for i in me.deck}
        if _bench_room(game, me) > 0 and any(want.lower() in deck for want in search_prefer(game, me)):
            return 18
        return -8
    if name in {"buddy-buddy poffin", "buddy buddy poffin"}:
        return 26 if _bench_room(game, me) > 0 else -8
    if name == "rescue carrier":
        return 16 if game._rescue_carrier_targets(me, 90) else -8
    if name == "crushing hammer":
        if foe.active and foe.active.energy:
            return 12
        if any(mon.energy for mon in foe.in_play()):
            return 8
        return -6
    if name == "team rocket's handiwork":
        # One Supporter. While the dolls are running out, the redraw looks for
        # the next doll and this mill waits in the deck.
        if _dolls_running_out(game, me) and any(
            me.card(i).name.lower() == "lillie's determination" for i in me.hand
        ):
            return -4
        return 16 if foe.deck else -4
    if name == "puzzle of time":
        puzzles = sum(1 for i in me.hand if me.card(i).name.lower() == name)
        if puzzles >= 2 and _puzzle_targets(game, me):
            return 15
        return -4
    if name == "energy search":
        # Above Arven's spare search once the card is already in hand, so the
        # printed deck search happens before another Supporter is spent.
        # The generic picker still adds 4 while Cleffa or Smoochum is missing
        # from protect, so a 0 here would play the only copy on a quiet turn.
        return 28 if _wants_energy_search(game, me) else -20
    if name == "vs seeker":
        discard = {me.card(i).name.lower() for i in me.discard}
        if _energy_search_from_supporter(game, me) and ({"arven", "team rocket's petrel"} & discard):
            return 18
        have = "team rocket's handiwork" in discard
        return 13 if have else -6
    if name == "switch":
        # Forest is 36 on this line. A doll play is 30. Switch has to land between
        # them so the asleep attacker becomes Mime Jr. before another doll does.
        if _sing_line(game, me) and switch_idx(game, me) is not None:
            return 34
        return 26 if switch_idx(game, me) is not None else -20
    if name == "dark patch":
        energy = any(me.card(i).name.lower() == "darkness energy" for i in me.discard)
        bare = any(
            me.card(mon.card_i).name.lower() == "sableye" and not _can_pay(game, me, mon, "Junk Hunt")
            for mon in me.bench
        )
        return 22 if energy and bare else -6
    if name == "field blower":
        if game.stadium_name and game.stadium_owner is foe:
            return 22 if spread else 10
        if any(mon.tool is not None for mon in foe.in_play()):
            return 6
        return -8
    if name == "cursed shovel":
        return 14 if tool_host(game, me, card) is not None else -8
    if name == "life dew":
        return 12 if tool_host(game, me, card) is not None else -8
    return 0


def choose_attack(game, me, foe):
    return _chosen_attack(game, me, foe, me.active)


def promote_rank(game, player, index: int) -> tuple:
    mon = player.bench[index]
    card = player.card(mon.card_i)
    if _sing_line(game, player):
        foe_asleep = _foe_asleep(game, player)
        awake = not _asleep(mon)
        if foe_asleep and card.name.lower() == "mime jr." and awake:
            return (-3, 0)
        if card.name.lower() == "swablu" and awake:
            return (-2, 0) if foe_asleep else (-3, 0)
    if (
        card.name.lower() == "sableye"
        and _can_pay(game, player, mon, "Junk Hunt")
        and _discard_items(game, player) >= 2
        and _hunt_worth(game, player)
    ):
        return (-2, 0)
    if _dolls_running_out(game, player) and card.name.lower() == "cleffa" and not _asleep(mon):
        return (-1, 0)
    hard = _hard(game, player)
    asleep_face = game._sweet_face(card) and _asleep(mon)
    if game._no_prize_proxy(card) and hard:
        return (0, 0)
    if asleep_face:
        return (5, 0) if hard else (0, 0)
    if game._sweet_face(card):
        return (5, 0) if hard else (1, 0)
    if game._no_prize_proxy(card):
        return (1, 0) if hard else (2, 0)
    if card.name.lower() == "sableye":
        return (2, 0) if hard else (4, 0)
    if card.name.lower() == "manaphy":
        return (8, 0)
    return (6, 0)


PUZZLE_PREFER = (
    "team rocket's handiwork",
    "arven",
    "team rocket's petrel",
    "vs seeker",
    "dark patch",
    "robo substitute team flare gear",
    "lillie's poké doll",
    "cursed shovel",
    "switch",
    "level ball",
    "buddy-buddy poffin",
    "crushing hammer",
    "darkness energy",
    "sableye",
    "slumbering forest",
    "battle cage",
    "rescue carrier",
    "cleffa",
    "smoochum",
    "mime jr.",
    "manaphy",
    "nincada",
    "swablu",
)


def _puzzle_targets(game, me) -> list[int]:
    ranked = []
    forest_back = False
    mime_back = False
    for i in me.discard:
        card_i = me.card(i)
        name = card_i.name.lower()
        if name == "puzzle of time":
            continue
        if (game._proxy_effect(card_i) or {}).get("setup_only"):
            continue
        rank = PUZZLE_PREFER.index(name) if name in PUZZLE_PREFER else 40
        if name == "energy search" and _wants_energy_search(game, me):
            rank = -1
        if name == "mime jr." and not mime_back and _mime_missing(game, me):
            # One Mime Jr. comes back first. The pair's other card keeps its place.
            rank = -3
            mime_back = True
        recoverable = next((option for option in _stadium_options(game, me) if _in_discard(me, option)), None)
        if recoverable and name == recoverable.lower():
            if name == "slumbering forest" and (
                game.stadium_owner is not me
                or (_forest_over_cage(game, me) and (game.stadium_name or "").lower() != name)
            ):
                # One Forest comes back ahead of the loop. The other copy keeps its place in the pair.
                # On the Sing line it also comes back over our own Battle Cage.
                if not forest_back:
                    rank = -2
                    forest_back = True
            elif _engine_held(me):
                rank = -0.5
        ranked.append((rank, i))
    ranked.sort()
    return [i for _, i in ranked]


def play_puzzle(game, me, card, pair_count: int) -> bool:
    second = next((i for i in me.hand if me.card(i).name.lower() == card.name.lower()), None)
    if second is None or pair_count <= 0:
        return False
    ranked = _puzzle_targets(game, me)
    if not ranked:
        return False
    me.hand.remove(second)
    me.discard.append(second)
    taken = 0
    for card_i in ranked:
        if taken >= pair_count or card_i not in me.discard:
            continue
        me.discard.remove(card_i)
        me.hand.append(card_i)
        taken += 1
        game._bump("puzzle_retrieve")
        game._bump(f"puzzle_retrieve_{me.name.lower()}")
    if taken == 0:
        me.discard.remove(second)
        me.hand.append(second)
        return False
    game._bump("puzzle_pair")
    game._bump(f"puzzle_pair_{me.name.lower()}")
    return True


def seeker(game, me) -> None:
    supporters = [i for i in me.discard if me.card(i).is_supporter]
    if not supporters:
        game._bump("vs_seeker_miss")
        return
    if _energy_search_from_supporter(game, me):
        prefer = ["arven", "team rocket's petrel", "team rocket's handiwork"]
    else:
        prefer = ["team rocket's handiwork", "arven", "team rocket's petrel"]

    def rank(idx: int) -> int:
        name = me.card(idx).name.lower()
        return prefer.index(name) if name in prefer else 10

    pick = min(supporters, key=rank)
    me.discard.remove(pick)
    me.hand.append(pick)
    game._bump("vs_seeker")
    game._bump(f"vs_seeker_{me.name.lower()}")
    picked = me.card(pick).name.lower()
    if picked == "arven":
        game._bump("vs_seeker_arven")
        game._bump(f"vs_seeker_arven_{me.name.lower()}")
    elif picked == "team rocket's petrel":
        game._bump("vs_seeker_petrel")
        game._bump(f"vs_seeker_petrel_{me.name.lower()}")


def recycle_items(game, me, count: int) -> None:
    pool = [
        i
        for i in me.discard
        if me.card(i).is_item and not (game._proxy_effect(me.card(i)) or {}).get("setup_only")
    ]
    puzzles_hand = sum(1 for i in me.hand if me.card(i).name.lower() == "puzzle of time")
    need_pair = puzzles_hand < 2
    need_bodies = _bench_room(game, me) > 0 or _dolls_in_play(game, me) < 3
    thin = _dolls_in_play(game, me) < 2
    unpaid = any(
        me.card(mon.card_i).name.lower() == "sableye" and not _can_pay(game, me, mon, "Junk Hunt")
        for mon in me.in_play()
    )
    business = [
        "dark patch",
        "vs seeker",
        "level ball",
        "buddy-buddy poffin",
        "rescue carrier",
        "switch",
        "crushing hammer",
        "field blower",
    ]

    def rank(idx: int) -> tuple:
        card = me.card(idx)
        name = card.name.lower()
        if unpaid and name == "dark patch":
            return (0, 0)
        if name == "energy search" and _wants_energy_search(game, me):
            return (0, 1)
        if thin and _replayable_doll(game, card):
            return (1, 0)
        if name == "puzzle of time":
            return (2 if need_pair else 5, 0)
        if _replayable_doll(game, card) and need_bodies:
            return (3, 0)
        if name in business:
            return (4, business.index(name))
        if _replayable_doll(game, card):
            return (6, 0)
        return (7, 0)

    pool.sort(key=rank)
    taken = 0
    for card_i in pool:
        if taken >= count:
            break
        if card_i not in me.discard:
            continue
        me.discard.remove(card_i)
        me.hand.append(card_i)
        taken += 1
        game._bump("junk_hunt")
        game._bump(f"junk_hunt_{me.name.lower()}")
        game._log(f"{me.name} Junk Hunt takes {me.card(card_i).name}")


def _sableye_market_ready(game, me) -> bool:
    """Sableye is in play and can have Darkness Energy on it this turn.

    Trainers resolve before the Energy attach, so a Darkness Energy still in hand counts.
    Dark Patch can put one from the discard onto a Benched Sableye during this same window.
    """
    darkness_hand = any(me.card(i).name.lower() == "darkness energy" for i in me.hand)
    patch = any(me.card(i).name.lower() == "dark patch" for i in me.hand)
    darkness_discard = any(me.card(i).name.lower() == "darkness energy" for i in me.discard)
    for mon in me.in_play():
        if me.card(mon.card_i).name.lower() != "sableye":
            continue
        if _can_pay(game, me, mon, "Junk Hunt") or darkness_hand:
            return True
        if mon is not me.active and patch and darkness_discard:
            return True
    return False


def _market_for_sableye(game, me) -> bool:
    if (game.stadium_name or "").lower() == "black market":
        return True
    return any(me.card(i).name.lower() == "black market" for i in me.hand)


def tool_host(game, me, card):
    name = card.name.lower()
    open_mons = [mon for mon in me.in_play() if mon.tool is None]
    if not open_mons:
        return None
    if name == "cursed shovel":
        dolls = [mon for mon in open_mons if game._no_prize_proxy(me.card(mon.card_i))]
        if not dolls:
            return None
        if me.active in dolls:
            return me.active
        return dolls[0]
    if name == "life dew":
        # The sacrificed Cleffa is the Knock Out. Life Dew makes that Prize cheaper.
        if _dolls_running_out(game, me):
            for mon in open_mons:
                if me.card(mon.card_i).name.lower() == "cleffa":
                    return mon
        # Black Market already cuts the Prize on an energized Sableye, so the tool
        # stays off that body and can go on a Pokémon that still gives a Prize.
        skip_sableye = _market_for_sableye(game, me)
        for mon in open_mons:
            if me.card(mon.card_i).name.lower() == "sableye" and not skip_sableye:
                return mon
        for mon in open_mons:
            if game._sweet_face(me.card(mon.card_i)):
                return mon
        return None
    return None


def claims_tool(card) -> bool:
    return card.name.lower() in {"cursed shovel", "life dew"}


def vessel_host(game, me, shed):
    hosts = []
    for mon in me.in_play():
        if mon is shed or mon.tool is not None:
            continue
        card = me.card(mon.card_i)
        if game._no_prize_proxy(card):
            continue
        rank = {"sableye": 0, "cleffa": 1, "smoochum": 1, "mime jr.": 1, "manaphy": 3, "nincada": 4}.get(
            card.name.lower(), 5
        )
        hosts.append((rank, mon))
    if not hosts:
        return None
    hosts.sort(key=lambda row: row[0])
    return hosts[0][1]
