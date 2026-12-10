"""Energy Search on Doll, when Junk Hunt is unpaid.

Printed Energy Search: search the deck for a Basic Energy card, reveal it,
put it into the hand, and shuffle the deck. Arven and Petrel can take that
Item. VS Seeker takes Arven or Petrel from the discard so the same line can
find a Darkness Energy for Sableye.
"""

from random import Random

from app.engine.doll import choose_attack, seeker, trainer_score
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

ENERGY_SEARCH = (
    "Search your deck for a Basic Energy card, reveal it, and put it into your hand. "
    "Then, shuffle your deck."
)


def _cards(*names: str):
    out = [fallback_named(name) for name in names]
    while len(out) < 60:
        out.append(fallback_named("Darkness Energy"))
    return out


def _game(strat_b: str = "phantom") -> Game:
    pile = _cards(
        "Sableye",
        "Lillie's Poké Doll",
        "Energy Search",
        "Darkness Energy",
        "Battle Cage",
        "Team Rocket's Handiwork",
        "Arven",
        "Team Rocket's Petrel",
        "VS Seeker",
        "Puzzle of Time",
        "Puzzle of Time",
    )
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


def _seat(game: Game, who: str, *, active: str, hand: list[str], deck: list[str], bench: list[str] | None = None):
    used: set[int] = set()
    player = game.players[who]
    player.active = Pokemon(card_i=_take(game, who, active, used))
    player.bench = [Pokemon(card_i=_take(game, who, name, used)) for name in (bench or [])]
    player.hand = [_take(game, who, name, used) for name in hand]
    player.deck = [_take(game, who, name, used) for name in deck]
    player.discard = []
    player.prizes = []
    return player


def _names(game: Game, who: str, idxs) -> list[str]:
    player = game.players[who]
    return [player.card(i).name for i in idxs]


def test_printed_energy_search_finds_a_basic_darkness_energy():
    card = fallback_named("Energy Search")
    assert card.text == ENERGY_SEARCH
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Energy Search", "Lillie's Poké Doll"],
        deck=["Darkness Energy", "Battle Cage", "Puzzle of Time"],
    )
    before = list(me.deck)
    game._play_trainers(me, game.players["b"], "a")
    assert "Darkness Energy" in _names(game, "a", me.hand)
    assert "Darkness Energy" not in _names(game, "a", me.deck)
    assert game.events.get("energy_search_hit") == 1
    assert len(me.deck) == len(before) - 1


def test_arven_takes_energy_search_when_junk_hunt_is_unpaid():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Arven", "Lillie's Poké Doll"],
        deck=["Energy Search", "Darkness Energy", "Puzzle of Time"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("arven_energy_search") == 1
    assert game.events.get("energy_search_hit") == 1
    assert "Darkness Energy" in _names(game, "a", me.hand)


def test_petrel_takes_energy_search_ahead_of_battle_cage():
    game = _game("phantom")
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Team Rocket's Petrel", "Lillie's Poké Doll"],
        deck=["Energy Search", "Battle Cage", "Darkness Energy"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("petrel_energy_search") == 1
    assert game.events.get("petrel_into:Energy Search") == 1
    assert "Battle Cage" in _names(game, "a", me.deck)
    assert "Darkness Energy" in _names(game, "a", me.hand)


def test_petrel_still_takes_battle_cage_when_darkness_is_already_in_hand():
    game = _game("phantom")
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Team Rocket's Petrel", "Lillie's Poké Doll", "Darkness Energy"],
        deck=["Energy Search", "Battle Cage"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("petrel_into:Battle Cage") == 1
    assert game.events.get("petrel_energy_search", 0) == 0


def test_vs_seeker_takes_arven_ahead_of_handiwork_and_finds_darkness():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["VS Seeker", "Lillie's Poké Doll"],
        deck=["Energy Search", "Darkness Energy", "Puzzle of Time"],
    )
    me.discard = [
        _take(game, "a", "Arven", set()),
        _take(game, "a", "Team Rocket's Handiwork", set()),
    ]
    foe = game.players["b"]
    seeker_card = next(me.card(i) for i in me.hand if me.card(i).name == "VS Seeker")
    handiwork = next(me.card(i) for i in me.discard if me.card(i).name == "Team Rocket's Handiwork")
    assert trainer_score(game, me, foe, seeker_card) > trainer_score(game, me, foe, handiwork)
    game._play_trainers(me, foe, "a")
    assert game.events.get("vs_seeker_arven") == 1
    assert game.events.get("arven_energy_search") == 1
    assert game.events.get("energy_search_hit") == 1
    assert "Darkness Energy" in _names(game, "a", me.hand)
    assert "Team Rocket's Handiwork" in _names(game, "a", me.discard)


def test_vs_seeker_leaves_the_mill_when_arven_would_take_a_doll():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["VS Seeker", "Team Rocket's Handiwork"],
        deck=["Energy Search", "Darkness Energy", "Lillie's Poké Doll"],
    )
    me.discard = [_take(game, "a", "Arven", set())]
    foe = game.players["b"]
    seeker_card = next(me.card(i) for i in me.hand if me.card(i).name == "VS Seeker")
    handiwork = next(me.card(i) for i in me.hand if me.card(i).name == "Team Rocket's Handiwork")
    assert trainer_score(game, me, foe, seeker_card) < trainer_score(game, me, foe, handiwork)
    game._play_trainers(me, foe, "a")
    assert game.events.get("handiwork", 0) or game.events.get("handiwork_tails", 0)
    assert game.events.get("vs_seeker_arven", 0) == 0
    assert game.events.get("arven_energy_search", 0) == 0
    assert "Arven" in _names(game, "a", me.discard)
    assert "Energy Search" in _names(game, "a", me.deck)


def test_seeker_keeps_handiwork_when_arven_would_take_a_doll():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["VS Seeker"],
        deck=["Energy Search", "Darkness Energy", "Lillie's Poké Doll"],
    )
    me.discard = [
        _take(game, "a", "Arven", set()),
        _take(game, "a", "Team Rocket's Handiwork", set()),
    ]
    seeker(game, me)
    assert "Team Rocket's Handiwork" in _names(game, "a", me.hand)
    assert "Arven" in _names(game, "a", me.discard)


def test_vs_seeker_still_takes_handiwork_when_energy_search_is_not_in_the_deck():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["VS Seeker"],
        deck=["Darkness Energy", "Puzzle of Time"],
    )
    me.discard = [
        _take(game, "a", "Arven", set()),
        _take(game, "a", "Team Rocket's Handiwork", set()),
    ]
    seeker(game, me)
    assert game.events.get("vs_seeker_arven", 0) == 0
    assert "Team Rocket's Handiwork" in _names(game, "a", me.hand)


def test_vs_seeker_still_takes_handiwork_when_junk_hunt_can_be_paid():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["VS Seeker"],
        deck=["Energy Search", "Puzzle of Time"],
    )
    me.active.energy = [_take(game, "a", "Darkness Energy", set())]
    arven = _take(game, "a", "Arven", set())
    handiwork = _take(game, "a", "Team Rocket's Handiwork", set())
    me.discard = [arven, handiwork]
    seeker(game, me)
    assert game.events.get("vs_seeker") == 1
    assert game.events.get("vs_seeker_arven", 0) == 0
    assert "Team Rocket's Handiwork" in _names(game, "a", me.hand)
    assert "Arven" in _names(game, "a", me.discard)


def _supply_game() -> Game:
    pile = _cards(
        "Sableye",
        "Sableye",
        "Nincada",
        "Lillie's Poké Doll",
        "Lillie's Poké Doll",
        "Energy Search",
        "Energy Search",
        "Darkness Energy",
        "Darkness Energy",
        "Lillie's Determination",
        "Life Dew",
    )
    return Game(
        pile,
        _cards("Sableye"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )


def test_energy_search_stays_in_hand_when_junk_hunt_is_paid():
    game = _supply_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Energy Search"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
    )
    me.active.energy = [_take(game, "a", "Darkness Energy", set())]
    game._play_trainers(me, game.players["b"], "a")
    assert "Energy Search" in _names(game, "a", me.hand)
    assert game.events.get("energy_search_hit", 0) == 0


def test_determination_does_not_shuffle_away_the_darkness_that_pays_junk_hunt():
    game = _supply_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Lillie's Determination", "Darkness Energy"],
        deck=["Lillie's Poké Doll"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert "Darkness Energy" in _names(game, "a", me.hand)
    assert "Lillie's Determination" in _names(game, "a", me.hand)


def test_determination_does_not_shuffle_away_the_darkness_that_pays_dig():
    game = _supply_game()
    me = _seat(
        game,
        "a",
        active="Nincada",
        hand=["Lillie's Determination", "Darkness Energy"],
        deck=["Lillie's Poké Doll"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert "Darkness Energy" in _names(game, "a", me.hand)
    assert "Lillie's Determination" in _names(game, "a", me.hand)


def test_found_darkness_stays_when_determination_is_also_in_hand():
    game = _supply_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Energy Search", "Lillie's Determination"],
        deck=["Darkness Energy", "Lillie's Poké Doll"],
    )
    game._play_trainers(me, game.players["b"], "a")
    assert game.events.get("energy_search_hit") == 1
    assert "Darkness Energy" in _names(game, "a", me.hand)
    assert "Lillie's Determination" in _names(game, "a", me.hand)


def test_junk_hunt_leaves_energy_search_when_darkness_is_already_in_hand():
    game = _supply_game()
    me = _seat(
        game,
        "a",
        active="Sableye",
        hand=["Darkness Energy"],
        deck=["Lillie's Poké Doll"],
    )
    me.discard = [
        _take(game, "a", "Energy Search", set()),
        _take(game, "a", "Lillie's Poké Doll", set()),
    ]
    game._recycle_items_from_discard(me, 1)
    assert _names(game, "a", me.hand)[-1] == "Lillie's Poké Doll"
    assert "Energy Search" in _names(game, "a", me.discard)


def test_paid_sableye_hunts_energy_search_for_the_unpaid_one():
    game = _supply_game()
    paid = _take(game, "a", "Darkness Energy", set())
    me = _seat(
        game,
        "a",
        active="Sableye",
        bench=["Sableye"],
        hand=[],
        deck=["Darkness Energy"],
    )
    me.active.energy = [paid]
    me.discard = [
        _take(game, "a", "Energy Search", set()),
        _take(game, "a", "Energy Search", set()),
    ]
    atk = choose_attack(game, me, game.players["b"])
    assert atk is not None and atk.name == "Junk Hunt"
    game._recycle_items_from_discard(me, 1)
    assert _names(game, "a", me.hand) == ["Energy Search"]
