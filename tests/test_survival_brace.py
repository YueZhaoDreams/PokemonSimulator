"""Survival Brace follows the printed sentence: full HP, lethal attack damage, left at 10, then discard."""

from random import Random

import pytest

from app.engine.game import Game, Pokemon
from app.engine.legality import copy_limit_for
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named

SURVIVAL_BRACE_TEXT = (
    "You can't have more than 1 ACE SPEC card in your deck.\n\n"
    "If the Pokémon this card is attached to has full HP and would be Knocked Out by damage "
    "from an attack from your opponent's Pokémon, it is not Knocked Out, and its remaining HP "
    "becomes 10. Then, discard this card."
)


def _game(names: list[str], foe: list[str] | None = None) -> Game:
    return Game(
        build_fallback_deck(names),
        build_fallback_deck(foe or ["Dondozo"] * 60),
        standard_60_rules(),
        StrategySpec.from_dict("mew_baby"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )


def test_survival_brace_printed_text():
    card = fallback_named("Survival Brace")
    assert card.text == SURVIVAL_BRACE_TEXT
    assert card.catalog_id == "sv06-164"
    assert "ace spec" in card.traits
    assert copy_limit_for(card, standard_60_rules()) == 1


def test_kecleon_attaches_survival_brace_to_a_full_kecleon():
    game = Game(
        build_fallback_deck(["Kecleon", "Kecleon", "Rescue Scarf", "Survival Brace"] + ["Hop"] * 56),
        build_fallback_deck(["Dondozo"] * 60),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = game.players["a"]
    kecleons = [i for i, c in enumerate(me.cards) if c.name == "Kecleon"]
    scarf_i = next(i for i, c in enumerate(me.cards) if c.name == "Rescue Scarf")
    brace_i = next(i for i, c in enumerate(me.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=kecleons[0])
    me.bench = [Pokemon(card_i=kecleons[1])]
    me.hand = [scarf_i, brace_i]
    me.deck = []
    me.discard = []
    me.prizes = []
    game._kecleon_finish_tools(me, game.players["b"], "a")
    assert me.active.tool == brace_i
    assert me.bench[0].tool == scarf_i
    assert game.events["tool:Survival Brace:Kecleon"] == 1


def test_damaged_kecleon_does_not_take_survival_brace():
    game = Game(
        build_fallback_deck(["Kecleon", "Survival Brace"] + ["Hop"] * 58),
        build_fallback_deck(["Dondozo"] * 60),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = game.players["a"]
    kecleon_i = next(i for i, c in enumerate(me.cards) if c.name == "Kecleon")
    brace_i = next(i for i, c in enumerate(me.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=kecleon_i, damage=30)
    me.hand = [brace_i]
    me.deck = []
    me.discard = []
    me.prizes = []
    game._kecleon_finish_tools(me, game.players["b"], "a")
    assert me.active.tool is None
    assert brace_i in me.hand


def test_arven_finds_survival_brace():
    game = Game(
        build_fallback_deck(["Kecleon", "Survival Brace", "Nest Ball"] + ["Hop"] * 57),
        build_fallback_deck(["Dondozo"] * 60),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = game.players["a"]
    brace_i = next(i for i, c in enumerate(me.cards) if c.name == "Survival Brace")
    nest_i = next(i for i, c in enumerate(me.cards) if c.name == "Nest Ball")
    me.hand = []
    me.deck = [brace_i, nest_i]
    me.discard = []
    me.prizes = []
    game._arven(me, "a")
    assert brace_i in me.hand


def _kecleon_board(
    *, active="Kecleon", bench=(), hand=(), deck=(),
    foe_active="Igglybuff", foe_bench=("Cleffa", "Elekid", "Igglybuff"), foe_attached=(),
):
    own_pokemon = [active, *bench]
    own = [*own_pokemon, *hand, *deck, "Psychic Energy"]
    opposing_pokemon = [foe_active, *foe_bench]
    opposing = [*opposing_pokemon, *foe_attached]
    game = Game(
        build_fallback_deck(own + ["Psychic Energy"] * (60 - len(own))),
        build_fallback_deck(opposing + ["Psychic Energy"] * (60 - len(opposing))),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("mew_baby"),
        Random(2),
        first="b",
    )
    game.turn, game.current = 2, "a"
    me, foe = game.players["a"], game.players["b"]
    me.active = Pokemon(0)
    me.bench = [Pokemon(i) for i in range(1, len(own_pokemon))]
    me.hand = list(range(len(own_pokemon), len(own_pokemon) + len(hand)))
    me.deck = list(range(len(own_pokemon) + len(hand), len(own)))
    me.prizes, me.discard = list(range(54, 60)), []
    foe.active = Pokemon(0)
    foe.bench = [Pokemon(i) for i in range(1, len(opposing_pokemon))]
    foe.hand, foe.discard = [], []
    foe.deck, foe.prizes = list(range(len(opposing), 54)), list(range(54, 60))
    for i in range(len(opposing_pokemon), len(opposing)):
        if foe.card(i).is_energy:
            foe.active.energy.append(i)
        else:
            foe.active.tool = i
    return game, me, foe


def _power_whip(me, mon):
    energy = next(i for i in me.hand if me.card(i).name == "Twin Energy")
    me.hand.remove(energy)
    mon.energy.append(energy)
    return energy


def test_arven_finds_brace_and_nest_ball_then_brace_follows_the_attacker():
    game, me, foe = _kecleon_board(
        active="Latias ex", hand=["Arven", "Twin Energy", "M Steelix-EX", "Rescue Scarf"],
        deck=["Survival Brace", "Rescue Scarf", "Nest Ball", "Poké Radar", "Kecleon"],
    )
    game._take_turn("a")
    assert me.card(me.active.card_i).name == "Kecleon"
    assert me.card(me.active.tool).name == "Survival Brace"
    assert [me.card(i).name for i in me.active.energy] == ["Twin Energy"]
    assert game.events["tutor_a:Survival Brace:arven"] == 1
    assert game.events["tutor:Nest Ball:arven"] == 1
    assert me.prizes_taken == 1


@pytest.mark.parametrize("missing_energy", [False, True])
def test_jirachi_finds_arven_for_the_live_save_or_hilda_to_enable_the_attack(missing_energy):
    game, me, foe = _kecleon_board(
        hand=["Twin Energy", "M Steelix-EX"],
        deck=["Arven", "Hilda", "Survival Brace", "Rescue Scarf", "Twin Energy", "M Gardevoir-EX"],
    )
    energy = me.hand.pop(0)
    if not missing_energy:
        me.active.energy.append(energy)
    state, events = game.rng.getstate(), game.events.copy()
    want = "Hilda" if missing_energy else "Arven"
    assert game._jirachi_supporter_prefer(me, foe)[0] == want
    assert game.rng.getstate() == state and game.events == events


@pytest.mark.parametrize(
    ("already_paid", "have_types", "expected"),
    [
        (False, True, {"Twin Energy", "Survival Brace"}),
        (False, False, {"Twin Energy", "M Steelix-EX"}),
        (True, False, {"M Steelix-EX", "Survival Brace"}),
    ],
)
def test_teammates_pays_for_whip_and_uses_a_slot_on_brace_when_whip_has_damage(
    already_paid, have_types, expected,
):
    hand = ["Teammates"]
    if already_paid:
        hand.append("Twin Energy")
    if have_types:
        hand.append("M Sceptile-EX")
    game, me, foe = _kecleon_board(
        hand=hand, deck=["Twin Energy", "Survival Brace", "M Steelix-EX", "Rescue Scarf"],
    )
    if already_paid:
        _power_whip(me, me.active)
    me.ko_since_opp_turn = True
    before = set(me.hand)
    game._play_trainers(me, foe, "a")
    assert {me.card(i).name for i in me.hand if i not in before} == expected


@pytest.mark.parametrize(("recoil", "counters"), [("Spiky Energy", 20), ("Bursting Balloon", 60)])
def test_own_whip_into_recoil_leaves_brace_attached_and_prevents_a_later_save(recoil, counters):
    game, me, foe = _kecleon_board(
        hand=["Survival Brace", "Twin Energy", "M Steelix-EX"],
        foe_active="Mew ex", foe_attached=[recoil],
    )
    # The Tool was attached on an earlier turn, before the defender acquired recoil.
    me.active.tool = me.hand.pop(0)
    game._take_turn("a")
    assert me.card(me.active.tool).name == "Survival Brace"
    assert me.active.damage == counters
    game._add_attack_damage(me, me.active, 90)
    assert me.active.damage == counters + 90
    assert me.card(me.active.tool).name == "Survival Brace"
    assert "survival_brace" not in game.events


@pytest.mark.parametrize("recoil", ["Spiky Energy", "Bursting Balloon"])
@pytest.mark.parametrize("has_backup", [False, True])
def test_brace_goes_to_a_safe_backup_or_stays_in_hand_when_whip_triggers_recoil(recoil, has_backup):
    game, me, foe = _kecleon_board(
        bench=["Kecleon"] if has_backup else [],
        hand=["Survival Brace", "Rescue Scarf", "Twin Energy", "M Steelix-EX"],
        foe_attached=[recoil],
    )
    game._take_turn("a")
    assert me.prizes_taken == 1  # Even Knocking Out the defending Baby sets off its recoil.
    assert me.active.damage > 0 and me.card(me.active.tool).name == "Rescue Scarf"
    if has_backup:
        assert me.card(me.bench[0].tool).name == "Survival Brace"
    else:
        assert any(me.card(i).name == "Survival Brace" for i in me.hand)


@pytest.mark.parametrize("recoil_is_benched", [False, True])
def test_whip_without_recoil_can_keep_brace_on_the_attacker(recoil_is_benched):
    game, me, foe = _kecleon_board(
        hand=["Survival Brace", "Twin Energy", "M Steelix-EX"],
        foe_attached=["Spiky Energy"],
    )
    if recoil_is_benched:
        foe.bench[0].energy.append(foe.active.energy.pop())
    else:
        foe.active.prevent_attack_damage = True
    game._take_turn("a")
    assert me.card(me.active.tool).name == "Survival Brace"
    assert me.active.damage == 0


def test_arven_searches_scarf_when_whip_will_remove_braces_protection():
    game, me, foe = _kecleon_board(
        hand=["Arven", "Twin Energy", "M Steelix-EX"],
        deck=["Survival Brace", "Rescue Scarf", "Poké Radar"],
        foe_attached=["Spiky Energy"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["tutor_a:Rescue Scarf:arven"] == 1
    assert "tutor_a:Survival Brace:arven" not in game.events


def test_teammates_rechecks_recoil_after_finding_the_types_for_whip():
    game, me, foe = _kecleon_board(
        hand=["Teammates", "Twin Energy"],
        deck=["Survival Brace", "M Steelix-EX", "Rescue Scarf"],
        foe_attached=["Bursting Balloon"],
    )
    _power_whip(me, me.active)
    me.ko_since_opp_turn = True
    game._play_trainers(me, foe, "a")
    assert game.events["tutor_a:M Steelix-EX:teammates"] == 1
    assert "tutor_a:Survival Brace:teammates" not in game.events


def test_brace_waits_if_a_powered_blocker_would_trigger_recoil_itself():
    game, me, foe = _kecleon_board(
        active="Jirachi-EX", hand=["Survival Brace", "Prism Energy", "Twin Energy"],
        foe_attached=["Spiky Energy"],
    )
    me.active.energy = me.hand[1:]
    del me.hand[1:]
    game._take_turn("a")
    assert me.active.damage == 20
    assert me.active.tool is None
    assert me.card(me.hand[0]).name == "Survival Brace"


def test_brace_saves_energy_and_kecleon_knocks_out_the_baby_next_turn():
    game, me, foe = _kecleon_board(
        bench=["Latias ex"], hand=["Survival Brace", "Twin Energy", "M Steelix-EX", "Penny"],
    )
    attacker = me.active
    energy = _power_whip(me, attacker)
    game._kecleon_finish_tools(me, foe, "a")
    game.turn, game.current = 3, "b"
    game._attack(foe, me, "b")  # Bouncy Circle hits for 30 × three Benched babies.
    assert attacker.damage == 80
    assert attacker.tool is None
    assert game.events["kecleon_brace_save_a"] == 1
    assert not game._check_ko(me, foe, "a")
    assert not me.ko_since_opp_turn and foe.prizes_taken == 0

    game.turn, game.current = 4, "a"
    game._take_turn("a")
    assert me.active is attacker and attacker.energy == [energy]
    assert me.prizes_taken == 1
    assert game.events["kecleon_brace_whip_a"] == 1
    assert game.events["kecleon_brace_whip_ko_a"] == 1


def test_brace_on_a_blocker_buys_a_turn_for_hilda_and_a_fresh_whip():
    game, me, foe = _kecleon_board(
        active="Jirachi-EX", bench=["Latias ex", "Kecleon"], hand=["Survival Brace"],
        deck=["Twin Energy", "M Steelix-EX", "Hilda"],
        foe_attached=["Spiky Energy"],
    )
    blocker, kecleon = me.active, me.bench[1]
    # Jirachi has free retreat, but the first draw is a single Psychic Energy.
    # Hilda is the following draw and can put Whip online then.
    game._take_turn("a")
    assert me.active is blocker and me.card(blocker.tool).name == "Survival Brace"
    assert kecleon.tool is None

    game.turn, game.current = 3, "b"
    game._attack(foe, me, "b")
    assert blocker.damage == game._max_hp(me, blocker) - 10
    assert blocker.tool is None
    assert game.events["kecleon_brace_blocker_save_a"] == 1
    assert not game._check_ko(me, foe, "a")
    assert foe.prizes_taken == 0

    game.turn, game.current = 4, "a"
    game._take_turn("a")
    assert me.active is kecleon
    assert me.prizes_taken == 1
    assert game.events["colorful_whip_with_hilda_a"] == 1
    assert game.events["kecleon_brace_blocker_whip_ko_a"] == 1


def test_teammates_can_build_a_replacement_kecleon_and_protect_the_blocker():
    game, me, foe = _kecleon_board(
        active="Jirachi-EX", hand=["Teammates"],
        deck=["Survival Brace", "Twin Energy", "M Steelix-EX", "Kecleon"],
    )
    me.ko_since_opp_turn = True
    blocker = me.active
    game._take_turn("a")
    assert me.active is blocker and me.card(blocker.tool).name == "Survival Brace"
    assert any(me.card(mon.card_i).name == "Kecleon" for mon in me.bench)
    assert game.events["tutor_a:Kecleon:teammates"] == 1
    assert game.events["tutor_a:Survival Brace:teammates"] == 1


def test_phantom_dive_leaves_a_full_mew_at_10_and_discards_the_brace():
    game = _game(
        ["Dragapult ex", "Fire Energy", "Psychic Energy"] + ["Hop"] * 57,
        ["Mew ex", "Survival Brace"] + ["Hop"] * 58,
    )
    me, foe = game.players["a"], game.players["b"]
    drag = next(i for i, c in enumerate(me.cards) if c.name == "Dragapult ex")
    fire = next(i for i, c in enumerate(me.cards) if c.name == "Fire Energy")
    psychic = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    mew_i = next(i for i, c in enumerate(foe.cards) if c.name == "Mew ex")
    brace_i = next(i for i, c in enumerate(foe.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=drag, energy=[fire, psychic])
    foe.active = Pokemon(card_i=mew_i, tool=brace_i)
    game._attack(me, foe, "a")
    assert foe.active is not None
    assert game._max_hp(foe, foe.active) - foe.active.damage == 10
    assert foe.active.tool is None
    assert brace_i in foe.discard
    assert game.events["survival_brace"] == 1


def test_dive_bench_counters_do_not_trigger_survival_brace():
    game = _game(
        ["Dragapult ex", "Fire Energy", "Psychic Energy"] + ["Hop"] * 57,
        ["Mew ex", "Igglybuff", "Survival Brace"] + ["Hop"] * 57,
    )
    me, foe = game.players["a"], game.players["b"]
    drag = next(i for i, c in enumerate(me.cards) if c.name == "Dragapult ex")
    fire = next(i for i, c in enumerate(me.cards) if c.name == "Fire Energy")
    psychic = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    mew_i = next(i for i, c in enumerate(foe.cards) if c.name == "Mew ex")
    baby_i = next(i for i, c in enumerate(foe.cards) if c.name == "Igglybuff")
    brace_i = next(i for i, c in enumerate(foe.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=drag, energy=[fire, psychic])
    foe.active = Pokemon(card_i=mew_i)
    foe.bench = [Pokemon(card_i=baby_i, tool=brace_i)]
    game._attack(me, foe, "a")
    assert foe.bench[0].damage == 60
    assert foe.bench[0].tool == brace_i
    assert "survival_brace" not in game.events


def test_brace_does_not_save_a_mew_that_was_already_damaged():
    game = _game(
        ["Dragapult ex", "Fire Energy", "Psychic Energy"] + ["Hop"] * 57,
        ["Mew ex", "Survival Brace"] + ["Hop"] * 58,
    )
    me, foe = game.players["a"], game.players["b"]
    drag = next(i for i, c in enumerate(me.cards) if c.name == "Dragapult ex")
    fire = next(i for i, c in enumerate(me.cards) if c.name == "Fire Energy")
    psychic = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    mew_i = next(i for i, c in enumerate(foe.cards) if c.name == "Mew ex")
    brace_i = next(i for i, c in enumerate(foe.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=drag, energy=[fire, psychic])
    foe.active = Pokemon(card_i=mew_i, tool=brace_i, damage=10)
    game._attack(me, foe, "a")
    assert foe.active.damage == 210
    assert foe.active.tool == brace_i
    assert "survival_brace" not in game.events


def test_demolish_ignores_survival_brace():
    game = Game(
        build_fallback_deck(["Cornerstone Mask Ogerpon ex"] + ["Fighting Energy"] * 3 + ["Hop"] * 56),
        build_fallback_deck(["Igglybuff", "Survival Brace"] + ["Hop"] * 58),
        standard_60_rules(),
        StrategySpec.from_dict("demolish"),
        StrategySpec.from_dict("mew_baby"),
        Random(1),
    )
    me, foe = game.players["a"], game.players["b"]
    oger = next(i for i, c in enumerate(me.cards) if "Ogerpon" in c.name)
    fuels = [i for i, c in enumerate(me.cards) if c.name == "Fighting Energy"][:3]
    baby_i = next(i for i, c in enumerate(foe.cards) if c.name == "Igglybuff")
    brace_i = next(i for i, c in enumerate(foe.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=oger, energy=fuels)
    foe.active = Pokemon(card_i=baby_i, tool=brace_i)
    game._attack(me, foe, "a")
    assert foe.active.damage == 140
    assert foe.active.tool == brace_i
    assert "survival_brace" not in game.events


def test_charm_takes_the_active_mew_and_brace_the_next_one():
    game = _game(["Mew ex", "Mew ex", "Bravery Charm", "Survival Brace"] + ["Hop"] * 56)
    me = game.players["a"]
    mews = [i for i, c in enumerate(me.cards) if c.name == "Mew ex"]
    charm_i = next(i for i, c in enumerate(me.cards) if c.name == "Bravery Charm")
    brace_i = next(i for i, c in enumerate(me.cards) if c.name == "Survival Brace")
    me.active = Pokemon(card_i=mews[0])
    me.bench = [Pokemon(card_i=mews[1])]
    me.hand = [brace_i, charm_i]
    me.deck = []
    me.discard = []
    me.prizes = []
    game._play_trainers(me, game.players["b"], "a")
    assert me.active.tool == charm_i
    assert me.bench[0].tool == brace_i


def test_arven_takes_bravery_charm_ahead_of_survival_brace():
    game = _game(["Mew ex", "Bravery Charm", "Survival Brace", "Nest Ball"] + ["Hop"] * 56)
    me = game.players["a"]
    charm_i = next(i for i, c in enumerate(me.cards) if c.name == "Bravery Charm")
    brace_i = next(i for i, c in enumerate(me.cards) if c.name == "Survival Brace")
    nest_i = next(i for i, c in enumerate(me.cards) if c.name == "Nest Ball")
    me.hand = []
    me.deck = [brace_i, charm_i, nest_i]
    me.discard = []
    me.prizes = []
    game._arven(me, "a")
    assert charm_i in me.hand
    assert brace_i in me.deck
