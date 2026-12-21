from random import Random

from app.engine.effects import can_pay_energy, parse_trainer_effects
from app.engine.game import ST_PARALYZED, ST_POISONED, Game, Pokemon, play_game
from app.engine.models import default_family_rules
from app.engine.montecarlo import run_simulation
from app.engine.strategies import StrategySpec
from app.seed_data import build_fallback_deck, fallback_named


def test_pokemon_pays_as_matching_energy():
    water = fallback_named("Sobble")
    assert water.as_energy_type == "Water"
    assert can_pay_energy(["Water", "Water", "Colorless", "Colorless"], ["Water", "Water", "Colorless", "Colorless"])
    assert not can_pay_energy(["Fire", "Fire"], ["Water", "Water"])


def test_family_rules_defaults():
    rules = default_family_rules()
    assert rules.deck_size == 30
    assert rules.prize_count == 3
    assert rules.pokemon_as_energy is True
    assert rules.any_stage_playable is False
    assert rules.extra_prize_for_ex is True
    assert rules.max_copies_except_basic_energy == 4
    assert rules.opening_hand == 7
    assert rules.mulligan_bonus_draws is True


def test_one_game_completes():
    a = build_fallback_deck(["Dondozo", "Sobble", "Marill", "Pikachu"] + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 16)
    b = build_fallback_deck(["Pikachu", "Electrike", "Wailmer"] + ["Shauna"] * 4 + ["Grass Energy"] * 4 + ["Cubone"] * 17)
    result = play_game(a, b, default_family_rules(), StrategySpec.from_dict("balanced"), StrategySpec.from_dict("control"), Random(1), trace=True)
    assert result.winner in {"a", "b", "tie"}
    assert result.turns >= 1
    assert len(result.opening_a) == 7
    assert len(result.prized_a) == 3
    assert result.frames
    assert result.frames[0]["a"]["active"]["name"]
    assert "deck_count" in result.frames[0]["a"]
    assert result.frames[-1]["log"]
    setup = next(frame for frame in result.frames if frame["log"] == "Setup complete")
    assert setup["log_index"] == -1
    draws = [frame for frame in result.frames if frame["log"] in {"A draws", "B draws"}]
    assert draws
    assert all(frame["log_index"] == -1 for frame in draws)
    for index, frame in enumerate(result.frames):
        if frame["log"] not in {"A draws", "B draws"}:
            continue
        who = "a" if frame["log"].startswith("A") else "b"
        previous = result.frames[index - 1]
        assert frame[who]["hand_count"] == previous[who]["hand_count"] + 1
        assert frame[who]["deck_count"] == previous[who]["deck_count"] - 1
    for frame in result.frames:
        idx = frame["log_index"]
        if idx >= 0:
            assert result.trace[idx] == frame["log"]


def test_paralysis_blocks_attack_flag():
    assert ST_PARALYZED == 1


def test_small_monte_carlo():
    a = build_fallback_deck(["Dondozo"] + ["Sobble"] * 10 + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 9)
    b = build_fallback_deck(["Pikachu"] + ["Electrike"] * 10 + ["Shauna"] * 4 + ["Grass Energy"] * 4 + ["Cubone"] * 9)
    record = run_simulation(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        games=40,
        seed=3,
        question="Can Pikachu paralyze Dondozo?",
    )
    assert record["results"]["wins_a"] + record["results"]["wins_b"] + record["results"]["ties"] == 40
    assert "insights" in record["learning"]
    assert record["method"]["games"] == 40
    assert "frames" not in (record["sample_games"][0] or {})


def test_watch_one_game_keeps_board_frames():
    a = build_fallback_deck(["Dondozo"] + ["Sobble"] * 10 + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 9)
    b = build_fallback_deck(["Pikachu"] + ["Electrike"] * 10 + ["Shauna"] * 4 + ["Grass Energy"] * 4 + ["Cubone"] * 9)
    record = run_simulation(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        games=1,
        seed=3,
        question="Watch one game",
    )
    sample = record["sample_games"][0]
    assert sample["frames"]
    assert sample["frames"][0]["a"]["active"]["name"]
    assert sample["frames"][0]["b"]["prizes_left"] >= 0
    assert sample["log"]
    assert len(sample["frames"]) >= len(sample["log"])
    setup = next(frame for frame in sample["frames"] if frame["log"] == "Setup complete")
    assert setup["log_index"] == -1


def test_watch_frames_keep_status_and_promotion_on_the_action_board():
    a = build_fallback_deck(["Dondozo"] + ["Sobble"] * 10 + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 9)
    b = build_fallback_deck(["Pikachu"] + ["Electrike"] * 10 + ["Shauna"] * 4 + ["Lightning Energy"] * 4 + ["Cubone"] * 9)
    saw_status = False
    saw_ko = False
    for seed in range(1, 36):
        result = play_game(
            a,
            b,
            default_family_rules(),
            StrategySpec.from_dict("balanced"),
            StrategySpec.from_dict("control"),
            Random(seed),
            trace=True,
        )
        for i, frame in enumerate(result.frames):
            log = frame.get("log") or ""
            if "used Thunder Shock" in log:
                defender = frame["a"]["active"] or {}
                if "Paralyzed" in (defender.get("status") or []):
                    saw_status = True
            if "was Knocked Out" in log and i < len(result.frames) - 1:
                saw_ko = True
                assert frame["a"]["active"], log
                assert frame["b"]["active"], log
        if saw_status and saw_ko:
            break
    assert saw_status
    assert saw_ko


def test_watch_records_checkup_when_poison_changes_the_board():
    a = build_fallback_deck(["Dondozo", "Sobble", "Marill", "Pikachu"] + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 16)
    b = build_fallback_deck(["Pikachu", "Electrike", "Wailmer"] + ["Shauna"] * 4 + ["Grass Energy"] * 4 + ["Cubone"] * 17)
    game = Game(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        Random(1),
        trace=True,
    )
    me = game.players["a"]
    assert me.active
    me.active.status |= ST_POISONED
    before = me.active.damage
    game._between_turns(me)
    assert me.active.damage == before + 10
    checkup = next(frame for frame in game.frames if frame["log"] == "Pokémon Checkup")
    assert checkup["log_index"] == -1
    assert checkup["a"]["active"]["remaining"] == game._max_hp(me, me.active) - me.active.damage


def test_watch_records_end_of_turn_when_paralysis_wears_off():
    a = build_fallback_deck(["Dondozo", "Sobble", "Marill", "Pikachu"] + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Litten"] * 16)
    b = build_fallback_deck(["Pikachu", "Electrike", "Wailmer"] + ["Shauna"] * 4 + ["Grass Energy"] * 4 + ["Cubone"] * 17)
    game = Game(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        Random(1),
        trace=True,
    )
    me = game.players["a"]
    assert me.active
    me.active.status |= ST_PARALYZED
    game.frames.clear()
    before = game._board_sides()
    me.active.status &= ~ST_PARALYZED
    game._expire_turn_markers("a")
    game._record_if_board_changed("End of turn", before)
    end = next(frame for frame in game.frames if frame["log"] == "End of turn")
    assert end["log_index"] == -1
    assert "Paralyzed" not in end["a"]["active"]["status"]


def test_watch_keeps_each_knockout_on_its_own_board():
    a = build_fallback_deck(["Dondozo", "Sobble", "Marill"] + ["Psychic Energy"] * 8 + ["Hop"] * 4)
    b = build_fallback_deck(["Pikachu", "Electrike"] + ["Lightning Energy"] * 8 + ["Shauna"] * 4)
    game = Game(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        Random(1),
        trace=True,
    )
    victim = game.players["a"]
    slayer = game.players["b"]
    dondozo = next(i for i, card in enumerate(victim.cards) if card.name == "Dondozo")
    sobble = next(i for i, card in enumerate(victim.cards) if card.name == "Sobble")
    marill = next(i for i, card in enumerate(victim.cards) if card.name == "Marill")
    victim.active = Pokemon(card_i=dondozo)
    victim.bench = [Pokemon(card_i=sobble), Pokemon(card_i=marill)]
    first = victim.bench[0]
    second = victim.bench[1]
    first.damage = game._max_hp(victim, first)
    second.damage = game._max_hp(victim, second)
    game.frames.clear()
    assert game._check_ko(victim, slayer, "a") is False
    ko_frames = [frame for frame in game.frames if "was Knocked Out" in (frame.get("log") or "")]
    assert len(ko_frames) == 2
    first_ko, second_ko = ko_frames
    first_bench = [mon["card_i"] for mon in first_ko["a"]["bench"] if mon]
    second_bench = [mon["card_i"] for mon in second_ko["a"]["bench"] if mon]
    assert second.card_i in first_bench
    assert second.card_i not in second_bench
    assert first.card_i not in first_bench
    assert first_ko["b"]["prizes_taken"] + 1 == second_ko["b"]["prizes_taken"]
    assert first_ko["a"]["active"]["name"] == "Dondozo"
    assert second_ko["a"]["active"]["name"] == "Dondozo"


def _look_game() -> Game:
    a = build_fallback_deck(
        ["Pikachu"] * 8 + ["Hop"] * 2 + ["Pokégear 3.0", "Energy Loto"] + ["Lightning Energy"] * 18
    )
    b = build_fallback_deck(["Cubone"] * 20 + ["Shauna"] * 4 + ["Grass Energy"] * 6)
    return Game(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        Random(1),
        trace=True,
    )


def _clear_player(player) -> None:
    for zone in (player.hand, player.discard, player.prizes):
        player.deck.extend(zone)
        zone.clear()
    for mon in player.in_play():
        player.deck.append(mon.card_i)
        player.deck.extend(mon.energy)
        if mon.tool is not None:
            player.deck.append(mon.tool)
    player.active = None
    player.bench = []
    player.deck = list(dict.fromkeys(player.deck))


def test_watch_pokegear_take_frame_returns_the_rest_to_the_deck():
    game = _look_game()
    me = game.players["a"]
    _clear_player(me)
    hop = next(i for i, card in enumerate(me.cards) if card.name == "Hop")
    energies = [i for i, card in enumerate(me.cards) if card.name == "Lightning Energy"][:6]
    looked = [hop, *energies]
    me.deck = [i for i in range(len(me.cards)) if i not in looked] + looked
    me.hand = []
    look = next(
        int(effect["look"])
        for effect in parse_trainer_effects(fallback_named("Pokégear 3.0").text)
        if effect.get("kind") == "look_top_take"
    )
    game.frames.clear()
    game._look_top_reveal(me, "a", look, "supporter")
    take = next(frame for frame in game.frames if "looks and takes Hop" in frame["log"])
    assert take["a"]["deck_count"] == len(me.deck)
    assert any(card["name"] == "Hop" for card in take["a"]["hand"])
    assert take["a"]["deck_count"] == len(me.cards) - 1


def test_watch_energy_loto_take_frame_returns_the_rest_to_the_deck():
    game = _look_game()
    me = game.players["a"]
    _clear_player(me)
    hop = next(i for i, card in enumerate(me.cards) if card.name == "Hop")
    energies = [i for i, card in enumerate(me.cards) if card.name == "Lightning Energy"][:6]
    looked = [hop, *energies]
    me.deck = [i for i in range(len(me.cards)) if i not in looked] + looked
    me.hand = []
    look = next(
        int(effect["look"])
        for effect in parse_trainer_effects(fallback_named("Energy Loto").text)
        if effect.get("kind") == "look_top_take"
    )
    game.frames.clear()
    game._look_top_reveal(me, "a", look, "energy")
    take = next(frame for frame in game.frames if "looks and takes Lightning Energy" in frame["log"])
    assert take["a"]["deck_count"] == len(me.deck)
    assert any(card["name"] == "Lightning Energy" for card in take["a"]["hand"])
    assert take["a"]["deck_count"] == len(me.cards) - 1


def test_watch_drayton_find_frames_return_the_rest_to_the_deck():
    a = build_fallback_deck(["Drayton", "Pikachu", "Hop"] + ["Lightning Energy"] * 27)
    b = build_fallback_deck(["Cubone"] * 20 + ["Shauna"] * 4 + ["Grass Energy"] * 6)
    game = Game(
        a,
        b,
        default_family_rules(),
        StrategySpec.from_dict("balanced"),
        StrategySpec.from_dict("control"),
        Random(1),
        trace=True,
    )
    me = game.players["a"]
    _clear_player(me)
    pikachu = next(i for i, card in enumerate(me.cards) if card.name == "Pikachu")
    hop = next(i for i, card in enumerate(me.cards) if card.name == "Hop")
    energies = [i for i, card in enumerate(me.cards) if card.name == "Lightning Energy"][:5]
    looked = [pikachu, hop, *energies]
    me.deck = looked + [i for i in range(len(me.cards)) if i not in looked]
    me.hand = []
    game.frames.clear()
    game._drayton(me, "a")
    find_frames = [frame for frame in game.frames if "Drayton finds" in (frame.get("log") or "")]
    assert find_frames
    for frame in find_frames:
        assert frame["a"]["deck_count"] == len(me.deck)
        assert any(card["name"] == "Pikachu" for card in frame["a"]["hand"])
