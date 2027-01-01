from dataclasses import replace
from random import Random

import pytest

from app import seed
from app.catalog import PREFERRED_IDS
from app.engine.effects import (
    can_pay_energy, energy_provided, is_special_energy, parse_energy_effects, parse_trainer_effects,
)
from app.engine.game import Game, Pokemon
from app.engine.legality import copy_violations
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named


PRINTED = (
    "As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, "
    "it provides ColorlessColorless Energy. "
    "If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead."
)


def test_twin_energy_uses_both_printed_sentences():
    twin = fallback_named("Twin Energy")
    assert twin.catalog_id == PREFERRED_IDS["Twin Energy"] == "swsh2-174"
    assert twin.text == PRINTED
    expected = [{"kind": "provides_colorless_unless_v_or_gx", "eligible_count": 2, "other_count": 1}]
    assert parse_energy_effects(PRINTED) == expected
    assert parse_energy_effects(PRINTED.replace("Colorless", "{C}")) == expected
    assert energy_provided(replace(twin, text=""), host=fallback_named("Kecleon")) == ["Colorless"]
    assert is_special_energy(twin)
    assert not copy_violations([twin] * 4, standard_60_rules())
    assert copy_violations([twin] * 5, standard_60_rules()) == [{"name": "Twin Energy", "count": 5, "max": 4}]


@pytest.mark.parametrize(
    ("name", "count"),
    [
        ("Kecleon", 2),
        ("Latias ex", 2),
        ("Hoopa-EX", 2),
        ("Rotom V", 1),
        ("Mew VMAX", 1),
        ("Regidrago VSTAR", 1),
        ("Pikachu V-UNION", 1),
        ("Electrode-GX", 1),
        ("Zoroark GX", 1),
    ],
)
def test_twin_energy_matches_the_attached_host_not_the_prize_gap(name, count):
    twin = fallback_named("Twin Energy")
    host = replace(fallback_named("Kecleon"), name=name)
    for behind in (False, True):
        units = energy_provided(twin, prizes_behind=behind, host=host)
        assert units == ["Colorless"] * count
        assert can_pay_energy(units, ["Colorless", "Colorless"]) == (count == 2)
        assert not can_pay_energy(units, ["Psychic"])
    assert energy_provided(twin) == ["Colorless"]


def _board():
    cards = build_fallback_deck(
        [
            "Kecleon", "Prism Energy", "Counter Energy", "Twin Energy",
            "Volcanion-EX", "Neutralization Zone", "Colress's Tenacity", "Teammates",
        ] + ["Psychic Energy"] * 52
    )
    game = Game(
        cards,
        build_fallback_deck(["Starly"] * 4 + ["Psychic Energy"] * 56),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me, foe = game.players["a"], game.players["b"]
    game.turn = 3
    me.active, foe.active = Pokemon(card_i=0), Pokemon(card_i=0)
    me.bench = foe.bench = []
    me.hand, me.deck, me.discard = [], [], []
    me.prizes, foe.prizes = list(range(54, 60)), list(range(54, 60))
    return game, me, foe


def test_kecleon_attaches_twin_and_attacks_without_being_behind():
    game, me, foe = _board()
    me.hand = [1, 2, 3, 4]
    game._attach_energy(me, "a")
    assert me.active.energy == [3]
    game._attack(me, foe, "a")
    assert game.events["colorful_whip"] == 1


@pytest.mark.parametrize("supporter", ["Colress's Tenacity", "Teammates"])
def test_kecleon_searches_twin_over_counter_for_an_unpaid_whip(supporter):
    game, me, _ = _board()
    me.deck = [1, 2, 3, 5]
    if supporter == "Colress's Tenacity":
        game._search_stadium_and_energy(me)
        assert 5 in me.hand
    else:
        me.ko_since_opp_turn = True
        game._search_if_ko_last_turn(me, None, 2)
    assert 3 in me.hand
    assert 2 not in me.hand


def test_energy_loto_prefers_twin_over_counter():
    game, me, _ = _board()
    me.deck = [1, 2, 3]
    effect = next(e for e in parse_trainer_effects(fallback_named("Energy Loto").text) if e["kind"] == "look_top_take")
    game._look_top_reveal(me, "a", effect["look"], effect["want"])
    assert me.hand == [3]
    assert set(me.deck) == {1, 2}


def test_twin_completes_cruel_arrow_before_the_pilot_falls_back_to_hand_order():
    game, me, _ = _board()
    me.cards[0] = fallback_named("Fezandipiti ex")
    me.active.energy = [52]
    me.hand = [53, 3]
    game._attach_energy(me, "a")
    assert me.active.energy == [52, 3]
    arrow = next(attack for attack in me.cards[0].attacks if attack.name == "Cruel Arrow")
    assert can_pay_energy(game._energy_pool(me, me.active), arrow.cost)


def test_damage_forecast_does_not_conflate_twin_and_counter_at_equal_prizes():
    game, attacker, defender = _board()
    attacker.hand = [2, 3, 4]
    assert game._compute_next_turn_damage(attacker, defender) == 60
    assert attacker.active.energy == []


def test_next_turn_forecast_distinguishes_twin_from_double_turbo_damage():
    game, attacker, defender = _board()
    attacker.cards[0] = fallback_named("Tornadus")
    attacker.cards[1] = fallback_named("Double Turbo Energy")
    attacker.hand = [1, 3]
    assert game._compute_next_turn_damage(attacker, defender) == 50


def test_twin_pays_the_stadium_adjusted_cost_with_one_attachment():
    game, me, foe = _board()
    game._set_stadium(fallback_named("Pokémon League Headquarters"), owner=foe)
    me.cards[0] = fallback_named("Druddigon")
    me.cards[1] = fallback_named("Fire Energy")
    me.hand = [1, 3]
    game._attach_energy(me, "a")
    assert me.active.energy == [3]
    shred = next(attack for attack in me.cards[0].attacks if attack.name == "Shred")
    assert game._attack_cost(me, me.active, shred) == ["Colorless", "Colorless"]


def test_prankish_still_leaves_demolish_paid_on_an_eligible_ex():
    game, me, _ = _board()
    me.cards[0] = fallback_named("Cornerstone Mask Ogerpon ex")
    me.cards[52] = fallback_named("Fighting Energy")
    me.cards[53] = fallback_named("Fighting Energy")
    me.active.energy = [52, 53, 3]
    assert game._prankish_pick(me) in {52, 53}
    assert not game._prankish_stops_demolish(me)


def test_twin_pays_the_discounted_attack_after_excited_heart():
    game, me, foe = _board()
    foe.prizes_taken = 1
    me.cards[0] = fallback_named("Radiant Charizard")
    me.cards[1] = me.cards[52] = fallback_named("Fire Energy")
    me.active.energy = [52]
    me.hand = [1, 3]
    blast = me.cards[0].attacks[0]
    assert game._attack_cost(me, me.active, blast, foe) == ["Fire", "Colorless", "Colorless"]
    game._attach_energy(me, "a")
    assert me.active.energy == [52, 3]


@pytest.mark.parametrize("energy", ["Twin Energy", "Double Colorless Energy"])
def test_one_double_colorless_attachment_pays_retreat_and_is_discarded_once(energy):
    game, me, _ = _board()
    me.cards[1] = fallback_named("Kecleon")
    me.cards[2] = me.cards[3] = fallback_named(energy)
    outgoing = me.active
    outgoing.damage, outgoing.energy = 60, [3]
    incoming = Pokemon(card_i=1, energy=[2])
    me.bench = [incoming]
    assert game._retreat_cost(me, outgoing) == 2
    assert game._kecleon_can_retreat(me)
    game._retreat_kecleon(me)
    assert me.active is incoming
    assert me.discard == [3]
    assert not outgoing.energy


def test_kecleon_retreats_hoopa_with_twin_even_when_psychic_is_also_in_hand():
    game, me, _ = _board()
    me.cards[0] = fallback_named("Hoopa-EX")
    me.cards[1] = fallback_named("Kecleon")
    me.cards[2] = fallback_named("Double Colorless Energy")
    me.bench = [Pokemon(card_i=1, energy=[2])]
    me.hand = [3, 52]  # Twin pays Hoopa-EX's retreat; Psychic would not.
    assert me.card(3).name == "Twin Energy"
    assert me.card(52).name == "Psychic Energy"
    assert game._choose_energy_card(me, me.active, game.strats["a"]) == 3
    assert game._kecleon_retreat_payable(me)
    me.hand = [52]
    assert not game._kecleon_retreat_payable(me)
    me.hand = [3]
    assert game._kecleon_retreat_payable(me)


def test_kecleon_does_not_budget_one_twin_for_both_a_retreat_and_a_bench_attack():
    game, me, foe = _board()
    game._set_stadium(fallback_named("Pokémon League Headquarters"), owner=foe)
    me.cards[1] = fallback_named("Kecleon")
    me.active.damage = 60
    me.bench = [Pokemon(card_i=1, energy=[52])]
    me.hand = [3]
    assert game._kecleon_whip_this_turn(me, me.bench[0])
    assert not game._kecleon_whip_this_turn(me, me.active)
    assert game._kecleon_low_hp_bench_slot(me) is None


def test_seeker_can_park_an_active_using_one_twin_energy():
    game, me, _ = _board()
    me.cards[0] = fallback_named("Clefable ex")
    me.bench = [Pokemon(card_i=4)]
    me.hand = [3]
    assert game._retreat_cost(me, me.active) == 2
    assert not game._seeker_park_retreat_available(me, peek_attach=False)
    assert game._seeker_park_retreat_available(me, peek_attach=True)
    assert not me.active.energy
    me.active.energy = [3]
    me.hand = []
    assert game._seeker_park_retreat_available(me, peek_attach=False)


def test_read_only_seed_registry_does_not_repair_a_lock(monkeypatch, tmp_path):
    stored = '{"kecleon":{"id":"older-lock","archived":true,"cards":[]}}'
    path = tmp_path / "seed_decks.json"
    path.write_text(stored)
    monkeypatch.setattr(seed, "SEED_PATH", path)
    assert seed.load_seed_payload(repair=False)["kecleon"]["id"] == "older-lock"
    assert path.read_text() == stored
