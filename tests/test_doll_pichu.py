"""Pichu Playground and the Mime Jr. comeback on Doll.

Pichu is HeartGold & SoulSilver 28. Playground benches Basics from each
player's deck, user first, then Pichu falls Asleep. Doll uses it while the
deck still holds two or more Basics it wants. Pichu is not one of the
Sweet Sleeping Face walls the cap counts. While no Mime Jr. is in play or in
hand and one is in the discard, Rescue Carrier, Arven, Petrel, and a Puzzle
of Time pair go to it first.
"""

from random import Random

from app.engine.doll import (
    _face_count,
    _petrel_want,
    _puzzle_targets,
    _spare_items,
    choose_attack,
    starter_score,
    switch_idx,
    wants_pokemon,
)
from app.engine.effects import parse_effects
from app.engine.game import ST_ASLEEP, Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

PLAYGROUND = (
    "Each player may search his or her deck for as many Basic Pokémon as he or she likes, "
    "put them onto his or her Bench, and shuffle his or her deck afterward. "
    "(You put your Pokémon on the Bench first.) Pichu is now Asleep."
)
CARRIER = "Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand."


def _pad(cards: list) -> list:
    while len(cards) < 60:
        cards.append(fallback_named("Darkness Energy"))
    return cards


def _game(strat_b: str = "g") -> Game:
    ours = _pad(
        [
            fallback_named("Pichu"),
            fallback_named("mime jr. col"),
            fallback_named("mime jr. col"),
            fallback_named("igglybuff sleepy"),
            fallback_named("igglybuff sleepy"),
            fallback_named("Sableye"),
            fallback_named("Rescue Carrier"),
            fallback_named("Puzzle of Time"),
            fallback_named("Puzzle of Time"),
            fallback_named("Team Rocket's Handiwork"),
            fallback_named("Team Rocket's Petrel"),
            fallback_named("Arven"),
            fallback_named("Lillie's Poké Doll"),
        ]
    )
    theirs = _pad([fallback_named("Cleffa"), fallback_named("Cleffa")])
    return Game(
        ours,
        theirs,
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict(strat_b),
        Random(1),
    )


def _take(player, name: str, used: set[int]) -> int:
    for i, card in enumerate(player.cards):
        if i in used or card.name != name:
            continue
        used.add(i)
        return i
    raise AssertionError(name)


def _seat(game, who, *, active, hand, deck, bench=None, discard=None):
    used: set[int] = set()
    player = game.players[who]
    player.active = Pokemon(card_i=_take(player, active, used))
    player.bench = [Pokemon(card_i=_take(player, name, used)) for name in (bench or [])]
    player.hand = [_take(player, name, used) for name in hand]
    player.deck = [_take(player, name, used) for name in deck]
    player.discard = [_take(player, name, used) for name in (discard or [])]
    player.prizes = []
    return player


def test_playground_is_the_printed_sentence():
    card = fallback_named("Pichu")
    assert card.catalog_id == "hgss1-28"
    assert card.attacks[0].text == PLAYGROUND
    assert {"kind": "playground", "user_first": True} in parse_effects(PLAYGROUND)
    assert fallback_named("Rescue Carrier").text == CARRIER


def test_pichu_uses_playground_while_the_deck_holds_two_wanted_basics():
    game = _game()
    me = _seat(game, "a", active="Pichu", hand=[], deck=["Mime Jr.", "Igglybuff", "Sableye"])
    foe = _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    assert choose_attack(game, me, foe).name == "Playground"


def test_awake_pichu_in_front_still_falls_asleep_when_playground_benches_one():
    game = _game()
    me = _seat(game, "a", active="Pichu", hand=[], deck=["Sableye"], bench=["Mime Jr.", "Mime Jr.", "Igglybuff"])
    foe = _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    assert choose_attack(game, me, foe).name == "Playground"
    pichu = next(me.card(i) for i in range(len(me.cards)) if me.card(i).name == "Pichu")
    assert not wants_pokemon(game, me, pichu)


def test_pichu_starts_ahead_of_mime_and_is_not_a_wall():
    game = _game()
    me = _seat(game, "a", active="Pichu", hand=["Mime Jr."], deck=["Igglybuff", "Sableye"])
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    assert starter_score(game, fallback_named("Pichu")) > starter_score(game, fallback_named("mime jr. col"))
    assert _face_count(game, me) == 1


def test_two_mime_fit_against_spread():
    game = _game("phantom")
    me = _seat(game, "a", active="Pichu", hand=["Mime Jr."], deck=["Igglybuff"], bench=["Mime Jr."])
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    mime = next(me.card(i) for i in me.hand if me.card(i).name == "Mime Jr.")
    assert wants_pokemon(game, me, mime)


def test_a_thin_board_benches_what_the_caps_would_hold():
    game = _game("demolish")
    me = _seat(
        game,
        "a",
        active="Lillie's Poké Doll",
        hand=["Mime Jr.", "Igglybuff"],
        deck=[],
        bench=["Igglybuff", "Sableye"],
    )
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    mime = next(me.card(i) for i in me.hand if me.card(i).name == "Mime Jr.")
    second_igglybuff = next(me.card(i) for i in me.hand if me.card(i).name == "Igglybuff")
    assert wants_pokemon(game, me, mime)
    assert wants_pokemon(game, me, second_igglybuff)
    me.bench.append(Pokemon(card_i=next(i for i, c in enumerate(me.cards) if c.name == "Pichu")))
    assert not wants_pokemon(game, me, mime)
    assert not wants_pokemon(game, me, second_igglybuff)


def test_a_benched_pichu_comes_up_for_playground():
    game = _game()
    me = _seat(game, "a", active="Mime Jr.", hand=[], deck=["Mime Jr.", "Igglybuff", "Sableye"], bench=["Pichu"])
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Pichu"


def test_asleep_pichu_hands_off_to_an_awake_mime():
    game = _game()
    me = _seat(game, "a", active="Pichu", hand=[], deck=["Sableye"], bench=["Igglybuff", "Mime Jr."])
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    me.active.status |= ST_ASLEEP
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Mime Jr."


def test_rescue_carrier_takes_mime_first_when_none_is_left():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Pichu",
        hand=["Rescue Carrier"],
        deck=["Sableye"],
        discard=["Igglybuff", "Mime Jr."],
    )
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    game._rescue_carrier(me, "a", 1, 90)
    assert [me.card(i).name for i in me.hand if me.card(i).is_pokemon] == ["Mime Jr."]


def test_rescue_carrier_keeps_igglybuff_first_while_mime_is_in_play():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Rescue Carrier"],
        deck=["Sableye"],
        discard=["Igglybuff", "Mime Jr."],
    )
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    game._rescue_carrier(me, "a", 1, 90)
    assert [me.card(i).name for i in me.hand if me.card(i).is_pokemon] == ["Igglybuff"]


def test_petrel_and_arven_find_rescue_carrier_for_mime():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Pichu",
        hand=["Team Rocket's Petrel"],
        deck=["Rescue Carrier", "Sableye"],
        discard=["Mime Jr.", "Mime Jr."],
    )
    foe = _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    assert _petrel_want(game, me, foe) == "Rescue Carrier"
    assert _spare_items(game, me, foe)[:1] == ["Rescue Carrier"]


def test_puzzle_pair_takes_mime_first_when_none_is_left():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Pichu",
        hand=["Puzzle of Time", "Puzzle of Time"],
        deck=["Sableye"],
        discard=["Team Rocket's Handiwork", "Mime Jr.", "Mime Jr."],
    )
    _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"])
    picks = [me.card(i).name for i in _puzzle_targets(game, me)]
    assert picks[:2] == ["Mime Jr.", "Team Rocket's Handiwork"]
