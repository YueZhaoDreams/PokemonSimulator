from random import Random

import pytest

from app.engine.effects import parse_ability_effects
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named


def _board(a, b, *, other="balanced"):
    game = Game(
        build_fallback_deck(a + ["Psychic Energy"] * (60 - len(a))),
        build_fallback_deck(b + ["Psychic Energy"] * (60 - len(b))),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict(other),
        Random(1),
        first="b",
    )
    for player, names in zip(game.players.values(), (a, b), strict=True):
        player.active, player.bench = Pokemon(0), []
        player.deck, player.hand, player.discard = list(range(1, len(names))), [], []
        player.prizes = list(range(54, 60))
    game.turn, game.current = 2, "a"
    return game, game.players["a"], game.players["b"]


def test_lively_stadium_uses_current_max_hp_and_does_not_heal_damage():
    game, me, foe = _board(
        ["Kecleon", "Survival Brace"], ["Igglybuff", "Igglybuff", "Cleffa", "Elekid", "Sky Field"],
        other="mew_baby",
    )
    lively = fallback_named("Lively Stadium")
    assert parse_ability_effects(lively.text) == [{"kind": "stadium_basic_hp", "amount": 30}]
    foe.bench = [Pokemon(i, damage=10) for i in (1, 2, 3)]
    attack = foe.card(0).attacks[0]
    assert game._raw_attack_damage(foe, me, foe.active, attack) == 90
    game._play_stadium(me, foe, lively)
    assert game._max_hp(me, me.active) == 120
    assert game._raw_attack_damage(foe, me, foe.active, attack) == 0
    assert [mon.damage for mon in foe.bench] == [10, 10, 10]

    me.active.damage, me.active.tool = 100, 1
    game.turn, game.current = 3, "b"
    game._play_stadium(foe, me, foe.card(4))
    assert game.winner == "b"
    assert 1 in me.discard and "survival_brace" not in game.events


def test_lively_stadium_also_boosts_an_in_play_basic_doll():
    game, me, foe = _board(["Kecleon"], ["Lillie's Poké Doll"], other="doll")
    assert game._max_hp(foe, foe.active) == 30
    game._play_stadium(me, foe, fallback_named("Lively Stadium"))
    assert game._max_hp(foe, foe.active) == 60


def test_parallel_city_restricts_only_the_facing_bench():
    game, me, foe = _board(
        ["Kecleon", "Latias ex", "Hoopa-EX", "Jirachi-EX", "Fezandipiti ex"],
        ["Igglybuff", "Igglybuff", "Cleffa", "Elekid", "Mime Jr."], other="mew_baby",
    )
    for player in (me, foe):
        player.bench = [Pokemon(i) for i in range(1, 5)]
    parallel = fallback_named("Parallel City")
    game._play_stadium(me, foe, parallel)
    assert game._bench_limit(me) == 5 and game._bench_limit(foe) == 3
    assert len(me.bench) == 4 and len(foe.bench) == 3
    assert game._stadium_attack_damage(me, fallback_named("Mega Starmie ex"), 120) == 100
    assert game._stadium_attack_damage(me, me.card(0), 120) == 120


def test_parallel_city_can_face_our_bench_to_reduce_a_lethal_water_attack():
    game, me, foe = _board(["Druddigon"], ["Mega Starmie ex", "Water Energy"], other="starmie")
    foe.active.energy = [foe.deck.pop()]
    game._play_stadium(me, foe, fallback_named("Parallel City"))
    assert game._bench_limit(me) == 3 and game._bench_limit(foe) == 5
    assert game._raw_attack_damage(foe, me, foe.active, foe.card(0).attacks[0]) == 100


def test_town_store_lets_both_players_search_only_once_on_their_turn():
    game, me, foe = _board(
        ["Kecleon", "Survival Brace", "Rescue Scarf"], ["Mew ex", "Hero's Cape", "Bravery Charm"],
        other="mew_baby",
    )
    town = fallback_named("Town Store")
    assert parse_ability_effects(town.text) == [{"kind": "stadium_search_tool"}]
    game._play_stadium(me, foe, town)
    game._town_store(me, "a")
    assert me.hand == [1] and me.deck == [2]
    assert foe.hand == []
    game.turn, game.current = 3, "b"
    game._town_store(foe, "b")
    game._town_store(foe, "b")
    assert foe.hand == [1] and foe.deck == [2]
    assert game.events["town_store_a"] == game.events["town_store_b"] == 1


def test_roast_can_use_the_opponents_town_store_for_a_live_scarf():
    game, me, foe = _board(["Kecleon"], ["Celebi ◇", "Rescue Scarf"], other="roast")
    game._play_stadium(me, foe, fallback_named("Town Store"))
    game.turn, game.current = 3, "b"
    game._roast_trainers(foe, me, "b")
    assert game.events["tutor_b:Rescue Scarf:town store"] == 1
    assert foe.active.tool == 1


@pytest.mark.parametrize("stadium", ["Lively Stadium", "Parallel City", "Town Store"])
def test_colress_finds_stadium_and_whip_energy(stadium):
    game, me, foe = _board(
        ["Kecleon", "Colress's Tenacity", stadium, "Twin Energy", "Survival Brace", "M Steelix-EX"],
        ["Igglybuff", "Igglybuff", "Cleffa", "Elekid", "Mime Jr."], other="mew_baby",
    )
    me.hand = [1, 5]
    me.deck = [2, 3, 4]
    foe.bench = [Pokemon(i) for i in range(1, 5)]
    game._play_trainers(me, foe, "a")
    assert game.events[f"tutor_a:{stadium}:colress"] == 1
    assert game.events["tutor_a:Twin Energy:colress"] == 1
    assert game.stadium_name == stadium
    if stadium == "Town Store":
        assert game.events["tutor_a:Survival Brace:town store"] == 1
        game._attach_energy(me, "a")
        game._kecleon_finish_tools(me, foe, "a")
        assert me.active.tool == 4
