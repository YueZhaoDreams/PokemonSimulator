"""Gladion on Doll. Crimson Invasion 95.

The printed sentence looks at the face-down Prize cards, puts 1 into the hand,
shuffles Gladion into the prizes that remain, and does nothing when Gladion
was not played from the hand. Doll takes Life Dew first, then a Pokémon whose
copies are all in the prizes, then Slumbering Forest. The same turn plays the
card that came to hand.
"""

from random import Random

from app.engine.doll import gladion_prize, gladion_score
from app.engine.effects import parse_trainer_effects
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

GLADION = (
    "Look at your face-down Prize cards and put 1 of them into your hand. "
    "Then, shuffle this Gladion into your remaining Prize cards and put them back face down. "
    "If you didn't play this Gladion from your hand, it does nothing."
)


class _Rng:
    def __init__(self) -> None:
        self.shuffles = 0
        self._rng = Random(1)

    def random(self) -> float:
        return self._rng.random()

    def shuffle(self, seq) -> None:
        self.shuffles += 1
        self._rng.shuffle(seq)

    def randint(self, a: int, b: int) -> int:
        return self._rng.randint(a, b)


def _cards(*names: str):
    out = [fallback_named(name) for name in names]
    while len(out) < 60:
        out.append(fallback_named("Darkness Energy"))
    return out


def _game(strat_b: str = "mill") -> Game:
    pile = _cards(
        "Sableye",
        "Gladion",
        "Life Dew",
        "Mime Jr.",
        "Slumbering Forest",
        "Lillie's Poké Doll",
        "Lillie's Poké Doll",
        "Team Rocket's Handiwork",
        "Puzzle of Time",
        "Darkness Energy",
    )
    # The padded Darkness Energy names collide with the one named above.
    # Swap the Call of Legends Mime Jr. in so Sweet Sleeping Face is the print.
    for i, card in enumerate(pile):
        if card.name == "Mime Jr.":
            pile[i] = fallback_named("mime jr. col")
            break
    return Game(
        pile,
        _cards("Sableye"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict(strat_b),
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


def _seat(game: Game, who: str, *, active: str, hand: list[str], deck: list[str], prizes: list[str]):
    used: set[int] = set()
    player = game.players[who]
    player.active = Pokemon(card_i=_take(game, who, active, used))
    player.bench = []
    player.hand = [_take(game, who, name, used) for name in hand]
    player.deck = [_take(game, who, name, used) for name in deck]
    player.discard = []
    player.prizes = [_take(game, who, name, used) for name in prizes]
    player.supporter_used = False
    return player


def _names(game: Game, who: str, idxs) -> list[str]:
    player = game.players[who]
    return [player.card(i).name for i in idxs]


def test_printed_sentence_parses_the_count_and_the_hand_clause():
    card = fallback_named("Gladion")
    assert card.text == GLADION
    assert card.is_supporter
    assert parse_trainer_effects(card.text) == [
        {"kind": "gladion", "count": 1, "from_hand_only": True}
    ]


def test_life_dew_comes_out_of_prizes_and_attaches():
    game = _game()
    game.rng = _Rng()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
        prizes=["Life Dew", "Puzzle of Time", "Darkness Energy"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert me.active.tool is not None
    assert me.card(me.active.tool).name == "Life Dew"
    assert "Life Dew" not in _names(game, "a", me.prizes)
    assert "Gladion" in _names(game, "a", me.prizes)
    assert len(me.prizes) == 3
    assert game.events.get("gladion") == 1
    assert game.events.get("gladion_into_a:Life Dew") == 1
    assert game.rng.shuffles == 1


def test_life_dew_outranks_a_pokemon_that_is_entirely_in_the_prizes():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
        prizes=["Life Dew", "Mime Jr.", "Puzzle of Time"],
    )
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[0]
    game._play_trainers(me, game.players["b"], "a")
    assert me.card(me.active.tool).name == "Life Dew"
    assert "Mime Jr." in _names(game, "a", me.prizes)


def test_a_fully_prized_pokemon_is_benched_ahead_of_forest():
    game = _game("mill")
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
        prizes=["Slumbering Forest", "Mime Jr.", "Puzzle of Time"],
    )
    game._play_trainers(me, game.players["b"], "a")
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Mime Jr." for mon in me.in_play())
    assert "Slumbering Forest" in _names(game, "a", me.prizes)
    assert game.events.get("gladion_into_a:Mime Jr.") == 1


def test_prized_forest_comes_out_over_battle_cage_when_swablu_can_sing():
    pile = _cards(
        "Swablu",
        "Gladion",
        "Battle Cage",
        "Slumbering Forest",
        "Team Rocket's Handiwork",
        "Darkness Energy",
    )
    game = Game(
        pile,
        _cards("Boss's Orders"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("nuzzle"),
        Random(1),
    )
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Gladion", "Battle Cage"],
        deck=["Darkness Energy"],
        prizes=["Slumbering Forest", "Team Rocket's Handiwork", "Darkness Energy"],
    )
    me.active.energy.append(me.deck.pop())
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[0]


def test_prized_forest_stays_when_battle_cage_is_up_and_swablu_cannot_sing():
    pile = _cards(
        "Swablu",
        "Gladion",
        "Battle Cage",
        "Slumbering Forest",
        "Team Rocket's Handiwork",
    )
    game = Game(
        pile,
        _cards("Boss's Orders"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("nuzzle"),
        Random(1),
    )
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Gladion", "Battle Cage"],
        deck=["Darkness Energy"],
        prizes=["Slumbering Forest", "Team Rocket's Handiwork", "Darkness Energy"],
    )
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[1]


def test_a_lone_prized_puzzle_does_not_beat_handiwork():
    pile = _cards("Sableye", "Gladion", "Puzzle of Time", "Team Rocket's Handiwork", "Lillie's Poké Doll")
    game = _game()
    game.players["a"].cards = pile
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion"],
        deck=["Lillie's Poké Doll"],
        prizes=["Puzzle of Time", "Team Rocket's Handiwork"],
    )
    me.discard.append(me.deck.pop())
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[1]


def test_gladion_in_the_discard_is_not_a_puzzle_target():
    pile = _cards(
        "Sableye",
        "Gladion",
        "Puzzle of Time",
        "Puzzle of Time",
        "Team Rocket's Handiwork",
    )
    game = _game()
    game.players["a"].cards = pile
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion", "Puzzle of Time"],
        deck=["Darkness Energy"],
        prizes=["Team Rocket's Handiwork", "Puzzle of Time"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("gladion_into_a:Team Rocket's Handiwork") == 1
    assert "Puzzle of Time" in _names(game, "a", me.prizes)


def test_a_prized_puzzle_completes_the_pair():
    pile = _cards(
        "Gladion",
        "Puzzle of Time",
        "Puzzle of Time",
        "Team Rocket's Handiwork",
        "Lillie's Poké Doll",
        "Sableye",
    )
    game = _game()
    game.players["a"].cards = pile
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion", "Puzzle of Time"],
        deck=["Lillie's Poké Doll"],
        prizes=["Team Rocket's Handiwork", "Puzzle of Time"],
    )
    me.discard.append(me.deck.pop())
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[1]


def test_a_prized_basic_is_benched_before_a_later_doll_takes_the_spot():
    pile = _cards(
        "Sableye",
        "Gladion",
        "Mime Jr.",
        "Slumbering Forest",
        "Lillie's Poké Doll",
        "Manaphy",
        "Igglybuff",
        "Nincada",
        "Shedinja",
    )
    game = _game("mill")
    game.players["a"].cards = pile
    for i, card in enumerate(game.players["a"].cards):
        if card.name == "Mime Jr.":
            game.players["a"].cards[i] = fallback_named("mime jr. col")
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion", "Lillie's Poké Doll"],
        deck=["Darkness Energy"],
        prizes=["Mime Jr.", "Slumbering Forest"],
    )
    used = {me.active.card_i, *me.hand, *me.deck, *me.prizes}
    for name in ("Manaphy", "Igglybuff", "Nincada", "Shedinja"):
        me.bench.append(Pokemon(card_i=_take(game, "a", name, used), played_turn=0))
    game._play_trainers(me, game.players["b"], "a")
    assert any(me.card(mon.card_i).name == "Mime Jr." for mon in me.bench)
    assert "Lillie's Poké Doll" in _names(game, "a", me.hand)


def test_a_prized_swablu_stays_when_this_turn_will_not_bench_it():
    pile = _cards("Swablu", "Gladion", "Slumbering Forest", "Mime Jr.", "Sableye")
    game = _game("mill")
    game.players["a"].cards = pile
    for i, card in enumerate(game.players["a"].cards):
        if card.name == "Mime Jr.":
            game.players["a"].cards[i] = fallback_named("mime jr. col")
            break
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Gladion"],
        deck=["Darkness Energy", "Sableye"],
        prizes=["Swablu", "Slumbering Forest"],
    )
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[1]


def test_a_prized_battle_cage_comes_out_ahead_of_forest():
    pile = _cards("Mime Jr.", "Gladion", "Slumbering Forest", "Battle Cage", "Sableye")
    game = Game(
        pile,
        _cards("Boss's Orders"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )
    for i, card in enumerate(game.players["a"].cards):
        if card.name == "Mime Jr.":
            game.players["a"].cards[i] = fallback_named("mime jr. col")
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Gladion"],
        deck=["Darkness Energy"],
        prizes=["Slumbering Forest", "Battle Cage"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.stadium_name == "Battle Cage"
    assert "Slumbering Forest" in _names(game, "a", me.prizes)


def test_a_quiet_board_leaves_forest_and_takes_handiwork():
    game = _game("mill")
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
        prizes=["Slumbering Forest", "Team Rocket's Handiwork"],
    )
    assert gladion_prize(game, me, game.players["b"]) == me.prizes[1]


def test_forest_is_played_the_same_turn_when_it_is_the_prize():
    game = _game("mill")
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Gladion"],
        deck=["Darkness Energy", "Lillie's Poké Doll", "Sableye"],
        prizes=["Slumbering Forest", "Puzzle of Time", "Darkness Energy"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.stadium_name == "Slumbering Forest"
    assert "Gladion" in _names(game, "a", me.prizes)
    assert game.events.get("gladion_into_a:Slumbering Forest") == 1


def _cage_game() -> Game:
    pile = _cards(
        "Sableye",
        "Team Rocket's Petrel",
        "Lillie's Poké Doll",
        "Battle Cage",
        "Team Rocket's Handiwork",
        "Life Dew",
        "Puzzle of Time",
        "Gladion",
    )
    return Game(
        pile,
        _cards("Boss's Orders"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )


def test_petrel_takes_battle_cage_when_gladion_only_finds_a_key_card():
    game = _cage_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Team Rocket's Petrel", "Lillie's Poké Doll", "Gladion"],
        deck=["Battle Cage"],
        prizes=["Team Rocket's Handiwork", "Darkness Energy"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("petrel_into:Battle Cage") == 1
    assert game.stadium_name == "Battle Cage"
    assert "Gladion" in _names(game, "a", me.hand)


def test_gladion_still_takes_life_dew_ahead_of_petrels_battle_cage():
    game = _cage_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Team Rocket's Petrel", "Lillie's Poké Doll", "Gladion"],
        deck=["Battle Cage"],
        prizes=["Life Dew", "Team Rocket's Handiwork"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert me.active.tool is not None
    assert me.card(me.active.tool).name == "Life Dew"
    assert "Team Rocket's Petrel" in _names(game, "a", me.hand)
    assert game.stadium_name != "Battle Cage"


def test_gladion_still_plays_a_key_card_when_it_is_the_only_supporter():
    game = _cage_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion", "Lillie's Poké Doll"],
        deck=["Battle Cage"],
        prizes=["Team Rocket's Handiwork", "Puzzle of Time"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("gladion_into_a:Team Rocket's Handiwork") == 1
    assert "Team Rocket's Handiwork" in _names(game, "a", me.hand)


def test_a_duplicate_prize_does_not_spend_the_supporter():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Gladion", "Team Rocket's Handiwork"],
        deck=["Darkness Energy", "Lillie's Poké Doll", "Life Dew"],
        prizes=["Darkness Energy", "Lillie's Poké Doll", "Puzzle of Time"],
    )
    assert gladion_score(game, me, game.players["b"]) < 0
    game._play_trainers(me, game.players["b"], "a")
    assert "Gladion" in _names(game, "a", me.hand)
    assert "Team Rocket's Handiwork" not in _names(game, "a", me.hand)
    assert game.events.get("gladion", 0) == 0


def test_not_from_hand_does_nothing():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Lillie's Poké Doll"],
        deck=["Darkness Energy"],
        prizes=["Life Dew", "Mime Jr.", "Puzzle of Time"],
    )
    used = set(me.hand) | set(me.deck) | set(me.prizes) | {me.active.card_i}
    gladion = next(i for i, card in enumerate(me.cards) if card.name == "Gladion" and i not in used)
    me.discard = [gladion]
    before = list(me.prizes)
    eff = parse_trainer_effects(GLADION)[0]
    game._resolve_parsed_trainer(
        me, game.players["b"], "a", me.card(gladion), gladion, eff, played_from_hand=False
    )
    assert me.prizes == before
    assert me.discard == [gladion]
    assert game.events.get("gladion_not_from_hand") == 1
    assert game.events.get("gladion", 0) == 0


def test_the_count_comes_from_the_effect_not_a_hardcoded_one():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=[],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
        prizes=["Life Dew", "Mime Jr.", "Puzzle of Time"],
    )
    used = set(me.deck) | set(me.prizes) | {me.active.card_i}
    gladion = next(i for i, card in enumerate(me.cards) if card.name == "Gladion" and i not in used)
    me.discard = [gladion]
    game._gladion(
        me,
        "a",
        gladion,
        {"kind": "gladion", "count": 2, "from_hand_only": True},
        True,
    )
    assert set(_names(game, "a", me.hand)) == {"Life Dew"}
    assert any(me.card(mon.card_i).name == "Mime Jr." for mon in me.bench)
    assert "Gladion" in _names(game, "a", me.prizes)
    assert len(me.prizes) == 2
    assert game.events.get("gladion") == 1
