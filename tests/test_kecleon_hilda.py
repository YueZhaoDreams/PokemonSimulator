from random import Random

import pytest

from app.engine.effects import parse_trainer_effects
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named


HILDA = (
    "Search your deck for an Evolution Pokémon and an Energy card, reveal them, "
    "and put them into your hand. Then, shuffle your deck."
)


def _board(*, seat="a", hand, deck, active="Kecleon", bench=()):
    own_names = [active, *bench, *hand, *deck]
    own = build_fallback_deck(own_names + ["Psychic Energy"] * (60 - len(own_names)))
    opponent = build_fallback_deck(["Mew ex"] + ["Psychic Energy"] * 59)
    kecleon, balanced = map(StrategySpec.from_dict, ("kecleon", "balanced"))
    other = "b" if seat == "a" else "a"
    cards = (own, opponent) if seat == "a" else (opponent, own)
    pilots = (kecleon, balanced) if seat == "a" else (balanced, kecleon)
    game = Game(*cards, standard_60_rules(), *pilots, Random(1), first=other)
    game.turn = 2
    me, foe = game.players[seat], game.players[other]
    me.active = Pokemon(0)
    me.bench = [Pokemon(i) for i in range(1, len(bench) + 1)]
    start = len(bench) + 1
    me.hand = list(range(start, start + len(hand)))
    me.deck = list(range(start + len(hand), len(own_names)))
    me.prizes, me.discard = list(range(54, 60)), []
    foe.active, foe.bench, foe.hand = Pokemon(0), [], []
    return game, me, foe


def _names(me, indexes):
    return [me.card(i).name for i in indexes]


@pytest.mark.parametrize(("seat", "energy"), [("a", "Double Colorless Energy"), ("b", "Twin Energy")])
def test_printed_hilda_can_supply_a_60_damage_whip_in_one_turn(seat, energy, monkeypatch):
    assert fallback_named("Hilda").text == HILDA
    assert parse_trainer_effects(HILDA) == [{"kind": "search_evolution_and_energy"}]
    game, me, foe = _board(
        seat=seat, hand=["Hilda"], deck=["Volcanion-EX", "M Steelix-EX", energy, "Prism Energy", "Psychic Energy"],
    )
    shuffles = []
    original_shuffle = game.rng.shuffle

    def shuffle(cards):
        shuffles.append(_names(me, cards))
        original_shuffle(cards)

    monkeypatch.setattr(game.rng, "shuffle", shuffle)
    game._take_turn(seat)

    assert _names(me, me.hand) == ["Psychic Energy", "M Steelix-EX"]
    assert _names(me, me.active.energy) == [energy]
    assert shuffles == [["Volcanion-EX", "Prism Energy"]]
    assert foe.active.damage == 60
    assert me.supporter_used and me.energy_attached
    assert game.events[f"hilda_{seat}"] == 1
    assert game.events[f"tutor_{seat}:{energy}:hilda"] == 1
    assert game.events[f"colorful_whip_with_hilda_{seat}"] == 1
    assert game.events[f"colorful_whip_with_hilda_damage_{seat}"] == 60


def test_hilda_selects_new_types_not_a_duplicate_type_pair():
    game, me, foe = _board(
        hand=["Hilda", "M Gardevoir-EX"],
        deck=["M Gardevoir-EX", "M Sceptile-EX", "M Steelix-EX", "Twin Energy", "Double Colorless Energy"],
    )
    game._play_trainers(me, foe, "a")
    assert _names(me, me.hand) == ["M Gardevoir-EX", "M Steelix-EX", "Double Colorless Energy"]


def test_hilda_can_take_just_the_energy_but_never_volcanion_ex_as_an_evolution():
    game, me, foe = _board(hand=["Hilda"], deck=["Volcanion-EX", "Twin Energy"])
    assert game._commit_trainer(me, foe, "a", me.hand[0])
    assert _names(me, me.hand) == ["Twin Energy"]
    assert _names(me, me.deck) == ["Volcanion-EX"]
    assert game.events["energy_from_hilda_a"] == 1
    assert "evo_from_hilda_a" not in game.events


def test_hilda_can_enable_the_benched_whip_with_skyliner():
    game, me, foe = _board(
        active="Latias ex", bench=["Kecleon"], hand=["Hilda"],
        deck=["Twin Energy", "M Gardevoir-EX", "Psychic Energy"],
    )
    game._take_turn("a")
    assert me.card(me.active.card_i).name == "Kecleon"
    assert _names(me, me.active.energy) == ["Twin Energy"]
    assert game.events["colorful_whip_with_hilda_a"] == 1
    assert foe.active.damage == 60


def test_hilda_retreat_still_uses_fetched_energy_after_night_stretcher_recovers_psychic():
    game, me, foe = _board(
        active="Hoopa-EX", bench=["Kecleon"], hand=["Hilda", "Night Stretcher", "Twin Energy"],
        deck=["Double Colorless Energy", "M Steelix-EX", "Prism Energy", "Psychic Energy"],
    )
    me.bench[0].energy.append(me.hand.pop())
    psychic = next(i for i in me.deck if me.card(i).name == "Psychic Energy")
    me.deck.remove(psychic)
    me.discard = [psychic]
    game._take_turn("a")
    assert me.card(me.active.card_i).name == "Kecleon"
    assert _names(me, me.active.energy) == ["Twin Energy"]
    assert "Double Colorless Energy" in _names(me, me.discard)
    assert "Psychic Energy" in _names(me, me.hand)
    assert game.events["tutor_a:Double Colorless Energy:hilda"] == 1
    assert game.events["night_stretcher_a"] == 1
    assert foe.active.damage == 60


def test_hilda_retreat_attaches_to_hoopa_after_night_stretcher_recovers_a_kecleon():
    game, me, foe = _board(
        active="Hoopa-EX", bench=["Kecleon"], hand=["Hilda", "Night Stretcher", "Twin Energy"],
        deck=["Double Colorless Energy", "M Steelix-EX", "Kecleon"],
    )
    me.bench[0].energy.append(me.hand.pop())
    recovered = next(i for i in me.deck if me.card(i).name == "Kecleon")
    me.deck.remove(recovered)
    me.discard = [recovered]
    game._take_turn("a")
    assert me.card(me.active.card_i).name == "Kecleon"
    assert _names(me, me.active.energy) == ["Twin Energy"]
    assert "Double Colorless Energy" in _names(me, me.discard)
    assert foe.active.damage == 60


def test_hilda_can_pay_hoopas_retreat_into_a_charged_kecleon():
    game, me, foe = _board(
        active="Hoopa-EX", bench=["Kecleon"], hand=["Hilda", "Twin Energy"],
        deck=["Prism Energy", "M Steelix-EX", "Double Colorless Energy", "Arven"],
    )
    me.bench[0].energy.append(me.hand.pop())
    game._take_turn("a")
    assert me.card(me.active.card_i).name == "Kecleon"
    assert _names(me, me.active.energy) == ["Twin Energy"]
    assert "Double Colorless Energy" in _names(me, me.discard)
    assert game.events["tutor_a:Double Colorless Energy:hilda"] == 1
    assert foe.active.damage == 60


def test_hilda_beats_arven_when_whip_is_paid_and_the_hand_has_no_types():
    game, me, foe = _board(
        hand=["Hilda", "Arven", "Twin Energy"],
        deck=["M Steelix-EX", "Rescue Scarf", "Scoop Up Net", "Psychic Energy"],
    )
    me.active.energy.append(me.hand.pop())
    assert me.card(game._pick_trainer(me)).name == "Hilda"
    game._take_turn("a")
    assert "M Steelix-EX" in _names(me, me.hand)
    assert game.events["hilda_a"] == 1
    assert foe.active.damage == 60


def test_hilda_does_not_get_same_turn_priority_through_frigid_fangs():
    game, me, _ = _board(hand=["Hilda", "Arven"], deck=["Twin Energy", "M Steelix-EX", "Rescue Scarf"])
    game.energy_attack_lock["a"] = 2
    assert me.card(game._pick_trainer(me)).name == "Arven"


def test_stellar_guidance_prefers_hilda_for_the_two_part_line():
    game, me, foe = _board(
        hand=["Jirachi-EX"],
        deck=["Hilda", "Twin Energy", "M Steelix-EX", "Colress's Tenacity", "Neutralization Zone", "Psychic Energy"],
    )
    game._take_turn("a")
    assert game.events["tutor_a:Hilda:bench supporter search"] == 1
    assert game.events["colorful_whip_with_hilda_a"] == 1
    assert foe.active.damage == 60


def test_hilda_does_not_replace_a_live_teammates():
    game, me, _ = _board(hand=["Hilda", "Teammates"], deck=["Twin Energy", "M Steelix-EX"])
    me.ko_since_opp_turn = True
    assert me.card(game._pick_trainer(me)).name == "Teammates"


def test_hilda_waits_for_vs_seeker_to_recover_a_live_teammates():
    game, me, foe = _board(
        hand=["Hilda", "VS Seeker", "Teammates"], deck=["Twin Energy", "M Steelix-EX"],
    )
    teammates = me.hand.pop()
    me.discard = [teammates]
    me.ko_since_opp_turn = True
    assert me.card(game._pick_trainer(me)).name == "VS Seeker"
    game._play_trainers(me, foe, "a")
    assert game.events["teammates"] == 1
    assert "hilda_a" not in game.events
