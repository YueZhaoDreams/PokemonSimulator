"""Altaria Midnight Eyes and Swablu Sing on Doll.

Platinum 97 Swablu, Sing: The Defending Pokémon is now Asleep.
Triumphant 2 Altaria, Midnight Eyes: The Defending Pokémon is now Asleep.
Neither sentence flips a coin. Retreat on both prints is 0.
"""

from random import Random

from app.engine.doll import choose_attack, energy_card, energy_target, level_ball_name
from app.engine.effects import parse_effects
from app.engine.game import ST_ASLEEP, Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

_SING = "The Defending Pokémon is now Asleep."
_EYES = "The Defending Pokémon is now Asleep."


def test_printed_sentences_sleep_the_defender_without_a_coin():
    sing = next(eff for eff in parse_effects(_SING) if eff.get("kind") == "status")
    eyes = next(eff for eff in parse_effects(_EYES) if eff.get("kind") == "status")
    assert sing == {"kind": "status", "status": "asleep", "coin": False}
    assert eyes == sing
    swablu = fallback_named("Swablu")
    altaria = fallback_named("Altaria")
    assert swablu.catalog_id == "pl1-97"
    assert swablu.retreat == 0
    assert swablu.hp == 40
    assert swablu.attacks[0].name == "Sing"
    assert swablu.attacks[0].text == _SING
    assert swablu.attacks[0].cost == ["Colorless"]
    assert altaria.catalog_id == "hgss4-2"
    assert altaria.evolves_from == "Swablu"
    assert altaria.retreat == 0
    assert altaria.hp == 90
    assert altaria.attacks[0].name == "Midnight Eyes"
    assert altaria.attacks[0].text == _EYES
    assert altaria.attacks[0].damage == 20
    assert altaria.attacks[0].cost == ["Colorless"]


def _pile(*names: str) -> list:
    out = [fallback_named(name) for name in names]
    while len(out) < 60:
        out.append(fallback_named("Psychic Energy"))
    return out


def _game(foe_names: list[str]) -> Game:
    return Game(
        _pile("Swablu", "Altaria", "Sableye", "Cleffa", "Darkness Energy"),
        _pile(*foe_names),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )


def _take(game: Game, who: str, name: str, used: set[int]) -> int:
    player = game.players[who]
    for i, card in enumerate(player.cards):
        if i in used or card.name != name:
            continue
        used.add(i)
        return i
    raise AssertionError(name)


def _seat(game: Game, who: str, *, active: str, hand: list[str], bench: list[str] | None = None):
    used: set[int] = set()
    player = game.players[who]
    player.active = Pokemon(card_i=_take(game, who, active, used), played_turn=0)
    player.bench = [Pokemon(card_i=_take(game, who, name, used), played_turn=0) for name in (bench or [])]
    player.hand = [_take(game, who, name, used) for name in hand]
    player.deck = [i for i in range(len(player.cards)) if i not in used and i not in player.hand]
    player.discard = []
    player.prizes = []
    return player


def test_midnight_eyes_sleeps_a_demolish_attacker():
    game = _game(["Cornerstone Mask Ogerpon ex"])
    me = _seat(game, "a", active="Altaria", hand=["Darkness Energy"], bench=["Swablu"])
    foe = _seat(game, "b", active="Cornerstone Mask Ogerpon ex", hand=[])
    dark = me.hand[0]
    me.hand.remove(dark)
    me.active.energy = [dark]
    atk = choose_attack(game, me, foe)
    assert atk is not None and atk.name == "Midnight Eyes"
    game._attack(me, foe, "a")
    assert foe.active.status & ST_ASLEEP
    assert game.events.get("attack:Altaria:Midnight Eyes") == 1


def test_sing_is_used_when_twenty_would_knock_out():
    game = _game(["Cornerstone Mask Ogerpon ex"])
    me = _seat(game, "a", active="Swablu", hand=[], bench=["Altaria"])
    foe = _seat(game, "b", active="Cornerstone Mask Ogerpon ex", hand=[])
    dark = next(i for i in me.deck if me.card(i).name == "Darkness Energy")
    me.deck.remove(dark)
    me.active.energy = [dark]
    foe.active.damage = game._max_hp(foe, foe.active) - 10
    atk = choose_attack(game, me, foe)
    assert atk is not None and atk.name == "Sing"
    game._attack(me, foe, "a")
    assert foe.active.status & ST_ASLEEP
    assert foe.active.damage == game._max_hp(foe, foe.active) - 10


def test_midnight_eyes_is_held_when_it_would_knock_out():
    game = _game(["Cornerstone Mask Ogerpon ex"])
    me = _seat(game, "a", active="Altaria", hand=[])
    foe = _seat(game, "b", active="Cornerstone Mask Ogerpon ex", hand=[])
    dark = next(i for i in me.deck if me.card(i).name == "Darkness Energy")
    me.deck.remove(dark)
    me.active.energy = [dark]
    foe.active.damage = game._max_hp(foe, foe.active) - 20
    assert choose_attack(game, me, foe) is None
    assert game.events.get("midnight_hold_ko") == 1


def test_darkness_attaches_to_the_line_instead_of_sableye():
    game = _game(["Team Rocket's Handiwork", "Cleffa"])
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Darkness Energy"],
        bench=["Altaria"],
    )
    _seat(game, "b", active="Cleffa", hand=[])
    assert me.card(energy_target(game, me).card_i).name == "Altaria"
    assert me.card(energy_card(game, me, me.bench[0])).name == "Darkness Energy"
    assert game.events.get("darkness_on_line") == 1


def test_sableye_still_gets_the_energy_when_the_line_is_absent():
    game = Game(
        _pile("Sableye", "Cleffa", "Darkness Energy"),
        _pile("Team Rocket's Handiwork", "Cleffa"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = _seat(game, "a", active="Sableye", hand=["Darkness Energy"])
    _seat(game, "b", active="Cleffa", hand=[])
    assert me.card(energy_target(game, me).card_i).name == "Sableye"
    assert me.card(energy_card(game, me, me.active)).name == "Darkness Energy"
    assert game.events.get("darkness_on_line", 0) == 0


def test_darkness_stays_for_sableye_when_the_foe_does_not_break_the_wall():
    game = _game(["Cleffa"])
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        bench=["Sableye"],
    )
    _seat(game, "b", active="Cleffa", hand=[])
    assert me.card(energy_target(game, me).card_i).name == "Sableye"
    assert energy_card(game, me, me.active) is None
    assert me.card(energy_card(game, me, me.bench[0])).name == "Darkness Energy"
    assert game.events.get("darkness_on_line", 0) == 0
    assert game.events.get("darkness_on_sableye") == 1


def test_a_plain_attacker_does_not_get_midnight_eyes():
    game = _game(["Cleffa"])
    me = _seat(game, "a", active="Altaria", hand=[])
    foe = _seat(game, "b", active="Cleffa", hand=[])
    dark = next(i for i in me.deck if me.card(i).name == "Darkness Energy")
    me.deck.remove(dark)
    me.active.energy = [dark]
    assert choose_attack(game, me, foe) is None


def test_level_ball_takes_swablu_before_altaria():
    game = _game(["Team Rocket's Handiwork"])
    me = game.players["a"]
    me.active = None
    me.bench = []
    me.hand = []
    me.prizes = []
    me.deck = list(range(len(me.cards)))
    me.discard = []
    assert level_ball_name(game, me) == "Swablu"
