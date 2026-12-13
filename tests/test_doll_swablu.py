"""Swablu Sing on Doll.

Platinum 97. Retreat zero. Sing is one Colorless and puts the Defending
Pokémon to sleep. Against a list whose attacks mill, damage the Bench, or
ignore effects on the Active, or that plays Boss's Orders, Sing is the
attack. A Trainer mill does not turn the line on. The setup searches go to
Swablu, Slumbering Forest, and the Energy for Sing first.
"""

from random import Random

from app.engine.doll import (
    _petrel_want,
    _sing_line,
    choose_attack,
    play_arven,
    energy_card,
    energy_target,
    level_ball_name,
    promote_rank,
    retreat,
    switch_idx,
    trainer_score,
    wants_pokemon,
    wants_sleepy_voice,
)
from app.engine.effects import parse_effects
from app.engine.game import ST_ASLEEP, ST_CONFUSED, Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

SING = "The Defending Pokémon is now Asleep."
RUN_AROUND = "You may switch Swablu with 1 of your Benched Pokémon."


def _pad(cards: list) -> list:
    while len(cards) < 60:
        cards.append(fallback_named("Darkness Energy"))
    return cards


def _game(strat_b: str = "phantom") -> Game:
    ours = _pad(
        [
            fallback_named("Swablu"),
            fallback_named("mime jr. col"),
            fallback_named("Slumbering Forest"),
            fallback_named("Battle Cage"),
            fallback_named("Level Ball"),
            fallback_named("Darkness Energy"),
            fallback_named("Igglybuff"),
        ]
    )
    theirs = _pad([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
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


def _seat(game: Game, who: str, *, active: str, hand: list[str], deck: list[str], bench: list[str] | None = None):
    used: set[int] = set()
    player = game.players[who]
    player.active = Pokemon(card_i=_take(player, active, used))
    player.bench = [Pokemon(card_i=_take(player, name, used)) for name in (bench or [])]
    player.hand = [_take(player, name, used) for name in hand]
    player.deck = [_take(player, name, used) for name in deck]
    player.discard = []
    player.prizes = []
    return player


def test_printed_sing_sleeps_the_opponents_active():
    card = fallback_named("Swablu")
    assert card.catalog_id == "pl1-97"
    assert card.retreat == 0
    assert card.hp == 40
    assert card.attacks[0].name == "Sing"
    assert card.attacks[0].text == SING
    assert card.attacks[0].cost == ["Colorless"]
    assert card.attacks[1].name == "Run Around"
    assert card.attacks[1].text == RUN_AROUND
    effects = parse_effects(SING)
    asleep = [eff for eff in effects if eff.get("kind") == "status" and eff.get("status") == "asleep"]
    assert len(asleep) == 1
    assert asleep[0].get("target") != "self"
    assert not asleep[0].get("coin")


def test_sing_resolves_on_the_opponents_active():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr."],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    me.active.energy.append(me.hand.pop())
    assert choose_attack(game, me, foe).name == "Sing"
    game._attack(me, foe, "a")
    assert foe.active.status & ST_ASLEEP
    assert game.events.get("attack:Swablu:Sing") == 1


def test_awake_foe_goes_to_swablu_and_a_sleeping_foe_goes_to_mime():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Swablu"],
    )
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    swablu = me.bench[0]
    swablu.energy.append(me.hand[0])
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Swablu"

    foe = game.players["b"]
    foe.active.status |= ST_ASLEEP
    assert switch_idx(game, me) is None

    me.active, me.bench[0] = me.bench[0], me.active
    assert me.card(me.active.card_i).name == "Swablu"
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Mime Jr."


def test_forest_stays_ahead_of_battle_cage_on_the_sing_line():
    game = _game("phantom")
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Slumbering Forest", "Battle Cage", "Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr."],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    assert trainer_score(game, me, foe, me.card(me.hand[0])) > trainer_score(game, me, foe, me.card(me.hand[1]))


def test_dragapult_keeps_battle_cage_until_swablu_controls():
    game = _game("phantom")
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Slumbering Forest", "Battle Cage"],
        deck=["Swablu", "Darkness Energy"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    forest = next(me.card(i) for i in me.hand if me.card(i).name == "Slumbering Forest")
    cage = next(me.card(i) for i in me.hand if me.card(i).name == "Battle Cage")
    assert _sing_line(game, me)
    assert trainer_score(game, me, foe, cage) > trainer_score(game, me, foe, forest)

    swablu = me.deck.pop(0)
    me.bench.append(Pokemon(card_i=swablu))
    me.bench[0].energy.append(me.deck.pop(0))
    assert trainer_score(game, me, foe, forest) > trainer_score(game, me, foe, cage)


def test_cage_stays_ahead_when_swablu_is_not_in_the_list():
    game = _game("phantom")
    me = game.players["a"]
    swablu = next(i for i, card in enumerate(me.cards) if card.name == "Swablu")
    me.cards[swablu] = fallback_named("Darkness Energy")
    game._sing_pressure = None
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Slumbering Forest", "Battle Cage"],
        deck=["Level Ball"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    forest = next(me.card(i) for i in me.hand if me.card(i).name == "Slumbering Forest")
    cage = next(me.card(i) for i in me.hand if me.card(i).name == "Battle Cage")
    assert trainer_score(game, me, foe, cage) > trainer_score(game, me, foe, forest)


def test_darkness_pays_sing_before_junk_hunt():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr."],
    )
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    assert energy_target(game, me) is me.active
    picked = energy_card(game, me, me.active)
    assert me.card(picked).name == "Darkness Energy"


def test_level_ball_takes_swablu_on_the_sing_line():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Level Ball"],
        deck=["Swablu", "Igglybuff"],
    )
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    assert level_ball_name(game, me) == "Swablu"


def test_asleep_foe_stays_on_swablu_without_a_mime_or_doll():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Igglybuff"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    foe.active.status |= ST_ASLEEP
    assert switch_idx(game, me) is None


def test_switch_wakes_the_pokemon_that_goes_to_the_bench():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(game, "a", active="Mime Jr.", hand=[], deck=["Level Ball"], bench=["Swablu"])
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    mime = me.active
    mime.status |= ST_ASLEEP
    assert game._play_switch(me, "a", 0)
    assert me.card(me.active.card_i).name == "Swablu"
    assert mime in me.bench and not mime.status & ST_ASLEEP


def test_retreat_wakes_the_pokemon_that_goes_to_the_bench():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(game, "a", active="Mime Jr.", hand=[], deck=["Level Ball"], bench=["Swablu"])
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    mime = me.active
    mime.status |= ST_CONFUSED
    mime.energy = list(me.deck[: game._retreat_cost(me, mime)])
    assert game._do_retreat_into(me, 0)
    assert mime in me.bench and mime.status == 0


def test_boss_orders_wakes_the_opponents_pokemon_that_goes_to_the_bench():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa"), fallback_named("Cleffa")])
    me = _seat(game, "a", active="Mime Jr.", hand=[], deck=["Level Ball"])
    foe = _seat(game, "b", active="Cleffa", hand=[], deck=["Darkness Energy"], bench=["Cleffa"])
    asleep = foe.active
    asleep.status |= ST_ASLEEP
    game._boss_orders(me, foe)
    assert asleep in foe.bench and not asleep.status & ST_ASLEEP


def test_asleep_foe_promotes_an_awake_mime_ahead_of_swablu():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Igglybuff",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr.", "Swablu"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    foe.active.status |= ST_ASLEEP
    mime = next(i for i, mon in enumerate(me.bench) if me.card(mon.card_i).name == "Mime Jr.")
    swablu = next(i for i, mon in enumerate(me.bench) if me.card(mon.card_i).name == "Swablu")
    assert promote_rank(game, me, mime) < promote_rank(game, me, swablu)


def test_swablu_retreats_free_to_mime_and_keeps_its_energy():
    game = _game()
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr."],
    )
    me.active.energy.append(me.hand.pop())
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    foe.active.status |= ST_ASLEEP
    retreat(game, me)
    assert me.card(me.active.card_i).name == "Mime Jr."
    swablu = next(mon for mon in me.bench if me.card(mon.card_i).name == "Swablu")
    assert len(swablu.energy) == 1


def _setup_game(theirs: list) -> Game:
    ours = _pad(
        [
            fallback_named("Swablu"),
            fallback_named("mime jr. col"),
            fallback_named("Slumbering Forest"),
            fallback_named("Buddy-Buddy Poffin"),
            fallback_named("Level Ball"),
            fallback_named("Switch"),
            fallback_named("Sableye"),
            fallback_named("Energy Search"),
            fallback_named("Team Rocket's Petrel"),
            fallback_named("Arven"),
            fallback_named("Lillie's Poké Doll"),
            fallback_named("Lillie's Poké Doll"),
            fallback_named("Igglybuff"),
        ]
    )
    return Game(
        ours,
        _pad(list(theirs)),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )


def test_a_trainer_mill_does_not_turn_the_sing_line_on():
    game = _setup_game([fallback_named("Team Rocket's Handiwork"), fallback_named("Cleffa")])
    me = _seat(game, "a", active="Mime Jr.", hand=[], deck=["Swablu", "Buddy-Buddy Poffin"])
    _seat(game, "b", active="Cleffa", hand=["Team Rocket's Handiwork"], deck=["Darkness Energy"])
    assert not _sing_line(game, me)


def test_petrel_takes_swablu_then_forest_then_energy_search():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Team Rocket's Petrel"],
        deck=["Swablu", "Buddy-Buddy Poffin", "Level Ball", "Slumbering Forest", "Energy Search",
              "Darkness Energy", "Lillie's Poké Doll"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    assert _petrel_want(game, me, foe) == "Level Ball"

    swablu = me.deck.pop(0)
    me.bench.append(Pokemon(card_i=swablu))
    assert _petrel_want(game, me, foe) == "Slumbering Forest"

    forest = next(i for i in me.deck if me.card(i).name == "Slumbering Forest")
    me.deck.remove(forest)
    game.stadium_name = "Slumbering Forest"
    assert _petrel_want(game, me, foe) == "Energy Search"


def test_arven_takes_the_ball_for_swablu_ahead_of_a_doll():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Arven"],
        deck=["Swablu", "Buddy-Buddy Poffin", "Level Ball", "Lillie's Poké Doll", "Lillie's Poké Doll"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    play_arven(game, me, foe)
    assert any(me.card(i).name == "Level Ball" for i in me.hand)
    assert not any(me.card(i).name == "Lillie's Poké Doll" for i in me.hand)


def test_swablu_waits_in_hand_until_the_turn_it_sings():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Swablu", "Darkness Energy"],
        deck=["Level Ball"],
        bench=["Sableye", "Lillie's Poké Doll", "Lillie's Poké Doll"],
    )
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    swablu = next(me.card(i) for i in me.hand if me.card(i).name == "Swablu")
    me.active.status |= ST_ASLEEP
    assert not wants_pokemon(game, me, swablu)
    me.bench.clear()
    assert not wants_pokemon(game, me, swablu)

    me.hand.append(_take(me, "Switch", set(me.hand) | {me.active.card_i}))
    assert wants_pokemon(game, me, swablu)

    foe.active.status |= ST_ASLEEP
    assert not wants_pokemon(game, me, swablu)

    foe.active.status &= ~ST_ASLEEP
    me.energy_attached = True
    assert not wants_pokemon(game, me, swablu)


def test_the_last_darkness_waits_for_a_held_swablu():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Swablu", "Darkness Energy"],
        deck=["Level Ball"],
        bench=["Sableye"],
    )
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    assert energy_card(game, me, me.bench[0]) is None


def test_sleepy_voice_sings_when_mime_is_asleep_and_no_switch():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Swablu", "Igglybuff"],
    )
    me.bench[0].energy.append(me.hand.pop())
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    me.active.status |= ST_ASLEEP
    assert wants_sleepy_voice(game, me, foe)

    me.active, me.bench[0] = me.bench[0], me.active
    assert not wants_sleepy_voice(game, me, foe)

    foe.active.status |= ST_ASLEEP
    assert not wants_sleepy_voice(game, me, foe)


def test_switch_takes_swablu_up_when_mime_is_asleep():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Mime Jr.",
        hand=["Switch", "Darkness Energy"],
        deck=["Level Ball"],
        bench=["Swablu", "Igglybuff"],
    )
    me.bench[0].energy.append(me.hand.pop())
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    me.active.status |= ST_ASLEEP
    switch = next(me.card(i) for i in me.hand if me.card(i).name == "Switch")
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Swablu"
    assert trainer_score(game, me, foe, switch) > 30


def test_sleeping_foe_sends_swablu_back_behind_lillies_doll():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Igglybuff", "Lillie's Poké Doll"],
    )
    me.active.energy.append(me.hand.pop())
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    foe.active.status |= ST_ASLEEP
    assert me.card(me.bench[switch_idx(game, me)].card_i).name == "Lillie's Poké Doll"
    retreat(game, me)
    assert me.card(me.active.card_i).name == "Lillie's Poké Doll"


def test_waking_foe_tucks_lillies_doll_and_swablu_sings():
    game = _setup_game([fallback_named("Boss's Orders"), fallback_named("Cleffa")])
    me = _seat(
        game,
        "a",
        active="Lillie's Poké Doll",
        hand=["Darkness Energy"],
        deck=["Level Ball"],
        bench=["Igglybuff", "Swablu"],
    )
    doll = me.active.card_i
    me.bench[1].energy.append(me.hand.pop())
    _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    retreat(game, me)
    assert me.card(me.active.card_i).name == "Swablu"
    assert me.deck[0] == doll


def test_switch_lands_after_forest_and_ahead_of_a_doll():
    game = _game()
    owner = game.players["a"]
    replaced = False
    for i, card in enumerate(owner.cards):
        if card.name == "Darkness Energy" and not replaced:
            owner.cards[i] = fallback_named("Switch")
            replaced = True
            break
    me = _seat(
        game,
        "a",
        active="Swablu",
        hand=["Switch", "Slumbering Forest", "Darkness Energy"],
        deck=["Level Ball"],
        bench=["Mime Jr."],
    )
    me.active.energy.append(me.hand[-1])
    foe = _seat(game, "b", active="Cleffa", hand=["Boss's Orders"], deck=["Darkness Energy"])
    foe.active.status |= ST_ASLEEP
    forest = next(me.card(i) for i in me.hand if me.card(i).name == "Slumbering Forest")
    switch = next(me.card(i) for i in me.hand if me.card(i).name == "Switch")
    assert trainer_score(game, me, foe, forest) > trainer_score(game, me, foe, switch) > 30
