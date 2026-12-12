"""Iono keeps the deck from running out.

Printed Iono: each player shuffles their hand into their deck, then each player draws
one card per remaining Prize card. With 5 or fewer cards left in the deck and a hand
larger than that draw, Iono leaves the deck thicker, so it is the Supporter played.
"""

from __future__ import annotations

from random import Random

from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named

IONO = (
    "Each player shuffles their hand into their deck. Then, you draw a card for each of your "
    "remaining Prize cards, and your opponent does the same."
)

POOL = (
    ["Mew ex", "Igglybuff", "Mime Jr.", "Budew", "Manaphy"] * 4
    + ["Colress", "Professor's Research", "Iono", "Team Rocket's Petrel", "Nest Ball"] * 4
    + ["Night Stretcher", "Crushing Hammer"]
    + ["Nest Ball"] * 20
)


def _game() -> Game:
    return Game(
        build_fallback_deck(list(POOL)),
        build_fallback_deck(list(POOL)),
        standard_60_rules(),
        StrategySpec.from_dict("mew_baby"),
        StrategySpec.from_dict("mew_baby"),
        Random(1),
    )


def _take(player, name: str) -> int:
    for card_i in list(player.deck):
        if player.card(card_i).name == name:
            player.deck.remove(card_i)
            return card_i
    raise AssertionError(name)


def _board(game: Game, hand: list[str], prizes: int, deck: int):
    me = game.players["a"]
    foe = game.players["b"]
    for player in (me, foe):
        player.deck = list(range(len(player.cards)))
        player.hand, player.discard, player.prizes = [], [], []
        player.active = Pokemon(card_i=_take(player, "Mew ex"), played_turn=0)
        player.bench = [Pokemon(card_i=_take(player, "Igglybuff"), played_turn=0)]
        player.supporter_used = False
    me.hand = [_take(me, name) for name in hand]
    me.prizes = [_take(me, "Nest Ball") for _ in range(prizes)]
    me.deck = me.deck[:deck]
    return me, foe


def test_printed_sentence():
    assert fallback_named("Iono").text == IONO


def test_iono_refills_a_thin_deck_when_the_hand_is_larger_than_the_draw():
    hand = ["Iono", "Professor's Research", "Night Stretcher", "Crushing Hammer", "Mime Jr."]
    game = _game()
    me, foe = _board(game, hand, prizes=2, deck=5)
    picked = game._pick_trainer(me)
    assert me.card(picked).name == "Iono"
    game._play_trainers(me, foe, "a")
    assert game.events.get("iono") == 1
    assert len(me.deck) > 5


def test_iono_waits_while_the_deck_is_thick_or_the_draw_is_larger():
    hand = ["Iono", "Professor's Research", "Night Stretcher", "Crushing Hammer", "Mime Jr."]
    game = _game()
    me, _ = _board(game, hand, prizes=2, deck=20)
    assert me.card(game._pick_trainer(me)).name != "Iono"

    game = _game()
    me, _ = _board(game, hand, prizes=6, deck=5)
    assert me.card(game._pick_trainer(me)).name != "Iono"


def _petrel_board(game: Game, pokemon_in_deck: int):
    hand = ["Team Rocket's Petrel", "Night Stretcher", "Crushing Hammer", "Mime Jr.", "Budew"]
    me, foe = _board(game, hand, prizes=2, deck=60)
    rest = [i for i in me.deck if me.card(i).is_pokemon]
    me.deck = [_take(me, "Iono")] + rest[:pokemon_in_deck]
    return me, foe


def test_iono_score_stays_the_same_after_petrel_leaves():
    game = _game()
    me, foe = _board(
        game,
        ["Team Rocket's Petrel", "Night Stretcher", "Crushing Hammer"],
        prizes=2,
        deck=60,
    )
    iono = _take(me, "Iono")
    me.deck = [iono] + [i for i in me.deck if me.card(i).is_pokemon][:12]
    before = game._mew_petrel_collapse(me, foe)
    petrel = next(i for i in me.hand if me.card(i).name == "Team Rocket's Petrel")
    me.hand.remove(petrel)
    me.discard.append(petrel)
    after = game._mew_petrel_collapse(me, foe, played="petrel")
    assert before == after == (7, "iono")


def test_iono_is_not_a_refill_when_it_is_the_last_card():
    game = _game()
    me, foe = _board(
        game,
        ["Team Rocket's Petrel", "Night Stretcher", "Crushing Hammer"],
        prizes=2,
        deck=60,
    )
    iono = _take(me, "Iono")
    me.deck = [iono]
    assert game._mew_petrel_collapse(me, foe) is None


def test_a_last_prize_gust_beats_the_deck_out_iono():
    game = _game()
    me, foe = _petrel_board(game, pokemon_in_deck=4)
    game._mew_gust_score = lambda _me, _foe: 48
    me.cards.append(fallback_named("Boss's Orders"))
    me.deck.append(len(me.cards) - 1)
    assert game._mew_petrel_collapse(me, foe)[1] == "boss's orders"


def test_a_second_petrel_stays_in_the_hand_that_iono_shuffles():
    game = _game()
    me, foe = _board(
        game,
        ["Team Rocket's Petrel", "Team Rocket's Petrel", "Night Stretcher"],
        prizes=2,
        deck=60,
    )
    rest = [i for i in me.deck if me.card(i).is_pokemon]
    me.deck = [_take(me, "Iono")] + rest[:4]
    assert game._mew_petrel_collapse(me, foe)[1] == "iono"
    petrel = next(i for i in me.hand if me.card(i).name == "Team Rocket's Petrel")
    me.hand.remove(petrel)
    me.discard.append(petrel)
    assert game._mew_petrel_collapse(me, foe, played="petrel")[1] == "iono"


def test_junk_arm_does_not_take_iono_when_the_discard_cost_uses_up_the_refill():
    game = _game()
    me, foe = _board(
        game,
        ["Night Stretcher", "Crushing Hammer", "Mime Jr.", "Budew"],
        prizes=3,
        deck=60,
    )
    iono = _take(me, "Iono")
    me.cards.append(fallback_named("Junk Arm"))
    me.discard = [len(me.cards) - 1, iono]
    me.deck = [i for i in me.deck if me.card(i).is_pokemon][:4]
    taken = game._mew_petrel_collapse(
        me, foe, source=[iono], from_discard=True, played="junk"
    )
    assert taken != (9.5, "iono")


def test_petrel_still_takes_iono_after_it_leaves_the_hand():
    game = _game()
    me, foe = _board(
        game,
        ["Team Rocket's Petrel", "Night Stretcher", "Crushing Hammer"],
        prizes=2,
        deck=60,
    )
    rest = [i for i in me.deck if me.card(i).is_pokemon]
    me.deck = [_take(me, "Iono")] + rest[:4]
    assert game._mew_petrel_collapse(me, foe)[1] == "iono"
    petrel = next(i for i in me.hand if me.card(i).name == "Team Rocket's Petrel")
    me.hand.remove(petrel)
    me.discard.append(petrel)
    assert game._mew_petrel_collapse(me, foe)[1] == "iono"


def test_petrel_takes_iono_for_next_turn_when_the_deck_is_about_to_run_out():
    game = _game()
    me, foe = _petrel_board(game, pokemon_in_deck=4)
    assert game._mew_petrel_collapse(me, foe)[1] == "iono"

    game = _game()
    me, foe = _petrel_board(game, pokemon_in_deck=12)
    collapse = game._mew_petrel_collapse(me, foe)
    assert collapse is None or collapse[1] != "iono"
