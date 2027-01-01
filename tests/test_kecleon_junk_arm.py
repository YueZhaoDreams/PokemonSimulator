from random import Random

import pytest

from app.engine.effects import parse_trainer_effects
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named


def _board(hand, discard, *, deck=(), active="Kecleon", bench=(), energy=(), recoil=None, foe_active="Mega Starmie ex"):
    own = [active, *bench, *energy, *hand, *discard, *deck]
    opponent = [foe_active, "Igglybuff", "Elekid", "Cleffa", "Water Energy"]
    if recoil is not None:
        opponent.append(recoil)
    game = Game(
        build_fallback_deck(own + ["Psychic Energy"] * (60 - len(own))),
        build_fallback_deck(opponent + ["Psychic Energy"] * (60 - len(opponent))),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("mew_baby"),
        Random(4),
        first="b",
    )
    me, foe = game.players["a"], game.players["b"]
    bench_end = 1 + len(bench)
    energy_end = bench_end + len(energy)
    hand_end = energy_end + len(hand)
    discard_end = hand_end + len(discard)
    me.active = Pokemon(0, energy=list(range(bench_end, energy_end)))
    me.bench = [Pokemon(i) for i in range(1, bench_end)]
    me.hand, me.discard = list(range(energy_end, hand_end)), list(range(hand_end, discard_end))
    me.deck, me.prizes = list(range(discard_end, len(own))), list(range(54, 60))
    foe.active = Pokemon(0, energy=[4])
    foe.bench = [Pokemon(i) for i in range(1, 4)]
    foe.hand, foe.discard = [], []
    foe.deck, foe.prizes = list(range(len(opponent), 54)), list(range(54, 60))
    if recoil == "Spiky Energy":
        foe.active.energy.append(5)
    elif recoil is not None:
        foe.active.tool = 5
    game.turn, game.current = 4, "a"
    game.stadium_name = "Parallel City"
    return game, me, foe


def _names(me, zone):
    return [me.card(i).name for i in zone]


def test_junk_arm_reads_the_printed_cost_and_self_exclusion():
    printed = (
        "Discard 2 cards from your hand. Search your discard pile for a Trainer card, "
        "show it to your opponent, and put it into your hand. You can't choose Junk Arm with the effect of this card."
    )
    assert parse_trainer_effects(printed) == [{"kind": "junk_arm", "discard": 2, "exclude_self": True}]


def test_junk_arm_recovers_brace_for_a_powered_whip_and_keeps_the_damage():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City", "M Steelix-EX", "Rescue Scarf"],
        ["Survival Brace"], energy=["Twin Energy"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Survival Brace"] == 1
    assert _names(me, me.discard) == ["Junk Arm", "Parallel City", "Parallel City"]
    assert "M Steelix-EX" in _names(me, me.hand)
    game._kecleon_finish_tools(me, foe, "a")
    assert me.card(me.active.tool).name == "Survival Brace"
    game.turn, game.current = 5, "b"
    game._attack(foe, me, "b")
    assert game.events["kecleon_brace_save_a"] == 1
    assert _names(me, me.active.energy) == ["Twin Energy"]


@pytest.mark.parametrize("recoil", ["Spiky Energy", "Bursting Balloon"])
def test_junk_arm_holds_for_a_brace_target_that_will_stay_at_full_hp(recoil):
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City", "M Steelix-EX"],
        ["Survival Brace"], energy=["Twin Energy"], recoil=recoil,
    )
    game._play_trainers(me, foe, "a")
    assert "Junk Arm" in _names(me, me.hand)
    assert _names(me, me.discard) == ["Survival Brace"]


def test_junk_arm_brace_can_buy_a_turn_with_a_blocker():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Survival Brace"],
        active="Jirachi-EX", bench=["Kecleon"],
    )
    game._play_trainers(me, foe, "a")
    game._kecleon_finish_tools(me, foe, "a")
    assert me.card(me.active.tool).name == "Survival Brace"
    assert me.bench[0].tool is None


def test_junk_arm_saves_its_cost_when_whip_removes_the_only_lethal_attacker():
    hand = ["Junk Arm", "Parallel City", "Parallel City", "M Steelix-EX"]
    game, me, foe = _board(hand, ["Survival Brace"], energy=["Twin Energy"], foe_active="Igglybuff")
    foe.hand.append(foe.deck.pop())
    game._play_trainers(me, foe, "a")
    assert _names(me, me.hand) == hand
    assert game.events.get("junk_arm", 0) == 0
    game._attack(me, foe, "a")
    game._check_ko(foe, me, "b")
    assert me.prizes_taken == 1


def test_junk_arm_recovers_scoop_up_net_to_replay_hoopa():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Scoop Up Net"],
        bench=["Hoopa-EX"], deck=["M Steelix-EX", "M Gardevoir-EX"], energy=["Twin Energy"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Scoop Up Net"] == 1
    assert _names(me, me.hand) == ["Hoopa-EX"]
    game._play_basics(me)
    assert set(_names(me, me.hand)) == {"M Steelix-EX", "M Gardevoir-EX"}
    assert _names(me, me.active.energy) == ["Twin Energy"]


@pytest.mark.parametrize("copies_in_discard", [1, 2])
def test_junk_arm_can_replay_luxury_ball_only_when_the_discard_clears(copies_in_discard):
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Luxury Ball"] * copies_in_discard,
        active="Latias ex", deck=["Kecleon", "Psychic Energy"],
    )
    game._play_trainers(me, foe, "a")
    if copies_in_discard == 1:
        assert game.events["kecleon_junk_arm_a:Luxury Ball"] == 1
        assert game.events["luxury_ball_a"] == 1
        assert _names(me, me.hand) == ["Kecleon"]
    else:
        assert "Junk Arm" in _names(me, me.hand)
        assert game.events.get("luxury_ball_a", 0) == 0


@pytest.mark.parametrize("supporter_used", [False, True])
def test_junk_arm_recovers_hilda_for_an_unpaid_whip_only_with_supporter_open(supporter_used):
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Hilda"],
        deck=["Twin Energy", "M Steelix-EX"],
    )
    me.supporter_used = supporter_used
    game._play_trainers(me, foe, "a")
    if supporter_used:
        assert "Junk Arm" in _names(me, me.hand)
    else:
        assert game.events["kecleon_junk_arm_a:Hilda"] == 1
        assert set(_names(me, me.hand)) == {"Twin Energy", "M Steelix-EX"}
        assert me.supporter_used


@pytest.mark.parametrize("supporter", ["Arven", "Teammates"])
def test_kecleon_can_tutor_junk_arm_for_a_live_brace_line(supporter):
    game, me, foe = _board(
        [supporter, "Parallel City", "Parallel City", "M Steelix-EX"], ["Survival Brace"],
        deck=["Junk Arm", "Psychic Energy", "Rescue Scarf"], energy=["Twin Energy"],
    )
    me.ko_since_opp_turn = supporter == "Teammates"
    game._play_trainers(me, foe, "a")
    assert game.events[f"tutor_a:Junk Arm:{supporter.lower()}"] == 1
    assert game.events["kecleon_junk_arm_a:Survival Brace"] == 1


def test_junk_arm_keeps_the_only_attachment_that_pays_whip():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Twin Energy", "Prism Energy", "Psychic Energy", "M Steelix-EX"],
        ["Survival Brace"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Survival Brace"] == 1
    assert set(_names(me, me.hand)) == {"Twin Energy", "Prism Energy", "M Steelix-EX", "Survival Brace"}


def test_junk_arm_holds_for_jirachis_colress_when_arven_cannot_enable_whip():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City", "Jirachi-EX"], ["Arven"],
        deck=["Colress's Tenacity", "Twin Energy", "Luxury Ball", "M Steelix-EX"],
    )
    assert game._pick_trainer(me) is None
    game._play_basics(me)
    game._play_trainers(me, foe, "a")
    assert "Twin Energy" in _names(me, me.hand)
    assert "Junk Arm" in _names(me, me.hand)


def test_junk_arm_prefers_hildas_two_part_line_ahead_of_waiting_for_colress():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City", "Jirachi-EX"], ["Hilda"],
        deck=["Colress's Tenacity", "Twin Energy", "M Steelix-EX"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Hilda"] == 1
    assert set(_names(me, me.hand)) == {"Jirachi-EX", "Twin Energy", "M Steelix-EX"}


def test_junk_arm_recovers_boss_to_take_the_final_prizes_before_hilda():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City", "M Steelix-EX", "Hilda"],
        ["Boss's Orders"], deck=["M Gardevoir-EX"], energy=["Twin Energy"],
    )
    me.prizes_taken = 4
    me.prizes = me.prizes[-2:]
    target = foe.bench[0]
    foe.cards[target.card_i] = fallback_named("Fezandipiti ex")
    target.damage = 160
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Boss's Orders"] == 1
    assert foe.active is target
    assert "Hilda" in _names(me, me.hand)


def test_junk_arm_does_not_count_a_luxury_ball_arven_would_skip():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Arven"],
        active="Latias ex", deck=["Luxury Ball", "Poké Radar", "Kecleon", *["Psychic Energy"] * 16],
    )
    assert game._pick_trainer(me) is None


def test_arven_tutor_forecast_excludes_the_supporter_spent_to_find_arm():
    game, me, foe = _board(
        ["Arven", "Arven", "Parallel City", "Hilda", "M Steelix-EX"], ["Survival Brace"],
        active="Jirachi-EX", bench=["Kecleon"], deck=["Twin Energy", "Junk Arm"],
    )
    me.bench[0].energy.append(me.prizes.pop())
    me.bench[0].energy.append(me.prizes.pop())
    assert me.card(game._pick_trainer(me)).name == "Hilda"


def test_junk_arm_recovers_teammates_with_one_energy_left_in_deck():
    game, me, foe = _board(
        ["Junk Arm", "Parallel City", "Parallel City"], ["Teammates"], deck=["Twin Energy"],
    )
    me.ko_since_opp_turn = True
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Teammates"] == 1
    assert _names(me, me.hand) == ["Twin Energy"]


def test_junk_arm_holds_when_teammates_can_only_find_a_dead_junk_arm():
    hand = ["Junk Arm", "Parallel City", "Parallel City"]
    game, me, foe = _board(hand, ["Teammates"], deck=["Junk Arm"])
    me.ko_since_opp_turn = True
    game._play_trainers(me, foe, "a")
    assert _names(me, me.hand) == hand
    assert _names(me, me.discard) == ["Teammates"]


def test_junk_arm_can_pay_with_other_copies_of_junk_arm():
    game, me, foe = _board(
        ["Junk Arm", "Junk Arm", "Junk Arm", "M Steelix-EX"], ["Survival Brace"], energy=["Twin Energy"],
    )
    game._play_trainers(me, foe, "a")
    assert game.events["kecleon_junk_arm_a:Survival Brace"] == 1
    assert _names(me, me.discard) == ["Junk Arm"] * 3


@pytest.mark.parametrize("blocked", ["payment", "item lock", "only another Arm"])
def test_junk_arm_holds_when_the_recovery_cannot_be_played(blocked):
    hand = ["Junk Arm", "Parallel City", "Parallel City", "M Steelix-EX"]
    discard = ["Junk Arm"] if blocked == "only another Arm" else ["Survival Brace"]
    if blocked == "payment":
        hand.remove("Parallel City")
    game, me, foe = _board(hand, discard, energy=["Twin Energy"])
    me.item_lock = blocked == "item lock"
    game._play_trainers(me, foe, "a")
    assert _names(me, me.hand) == hand
    assert _names(me, me.discard) == discard
