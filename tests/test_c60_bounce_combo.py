"""Penny / Turo / Briney / Seeker lines on the printed sentences.

Leaving play removes damage counters, so the replay is a new Pokémon at full HP.
Cheren's Care is Colorless-only and does not pick up Clefairy.
"""

from random import Random

from app.engine.effects import parse_trainer_effects
from app.engine.game import ST_PARALYZED, Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import SET_C60_NAMES, build_fallback_deck, fallback_named

PENNY = "Put 1 of your Basic Pokémon and all attached cards into your hand."
TURO = "Put 1 of your Pokémon into your hand. (Discard all attached cards.)"
AZ = "Put 1 of your Pokémon into your hand. (Discard all cards attached to that Pokémon.)"
CHEREN = (
    "Put 1 of your Colorless Pokémon that has any damage counters on it "
    "and all attached cards into your hand."
)
BRINEY = (
    "Choose 1 of your Pokémon in play (excluding Pokémon-ex). "
    "Return that Pokémon and all cards attached to it to your hand."
)
SEEKER = (
    "Each player returns 1 of his or her Benched Pokémon and all cards attached to it "
    "to his or her hand. (You return your Pokémon first.)"
)


def _script_names() -> list[str]:
    """Cage lock plus the four supporters these lines script.

    The win-rate matrix left those supporters out of SET_C60_NAMES.
    """
    names = list(SET_C60_NAMES)
    if (
        names.count("Penny") >= 1
        and "Professor Turo's Scenario" in names
        and "Mr. Briney's Compassion" in names
        and "Seeker" in names
    ):
        return names
    swaps = [
        ("Hop", "Penny"),
        ("Lillie", "Penny"),
        ("Lillie's Determination", "Professor Turo's Scenario"),
        ("Iono", "Mr. Briney's Compassion"),
    ]
    if "Seeker" not in names:
        swaps.append(("Energy Switch", "Seeker"))
    for cut, add in swaps:
        names.remove(cut)
        names.append(add)
    return names


def _game() -> Game:
    foe = ["Dreepy", "Drakloak", "Dragapult ex", "Fire Energy", "Fire Energy"]
    return Game(
        build_fallback_deck(_script_names()),
        build_fallback_deck(foe * 12),
        standard_60_rules(),
        StrategySpec.from_dict("party"),
        StrategySpec.from_dict("phantom"),
        Random(1),
    )


def _add(game: Game, name: str) -> int:
    me = game.players["a"]
    me.cards.append(fallback_named(name))
    return len(me.cards) - 1


def _card(game: Game, name: str) -> int:
    me = game.players["a"]
    for i, card in enumerate(me.cards):
        if card.name == name:
            return i
    return _add(game, name)


def _prankish(game: Game) -> int:
    """Rebel Clash Prankish. The locked 60 cut this copy for Mega Clefable ex."""
    me = game.players["a"]
    for i, card in enumerate(me.cards):
        if card.name == "Clefable" and any(a.name == "Prankish" for a in card.abilities):
            return i
    return _add(game, "Clefable")


def test_printed_bounce_sentences():
    penny = parse_trainer_effects(PENNY)[0]
    assert penny["basic_only"] is True and penny["attachments"] == "hand"
    turo = parse_trainer_effects(TURO)[0]
    az = parse_trainer_effects(AZ)[0]
    assert turo["attachments"] == "discard" and az["attachments"] == "discard"
    assert "basic_only" not in turo and "basic_only" not in az
    cheren = parse_trainer_effects(CHEREN)[0]
    assert cheren["colorless_only"] is True and cheren["require_damage"] is True
    briney = parse_trainer_effects(BRINEY)[0]
    assert briney["exclude_ex"] is True and briney["attachments"] == "hand"
    seeker = parse_trainer_effects(SEEKER)[0]
    assert seeker["bench_only"] is True and seeker["both_players"] is True
    assert parse_trainer_effects(fallback_named("Penny").text)[0]["kind"] == "return_pokemon_to_hand"
    assert parse_trainer_effects(fallback_named("Professor Turo's Scenario").text)[0]["attachments"] == "discard"


def test_penny_telepathic_then_second_party_replays_at_full_hp():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    tele = next(i for i, c in enumerate(me.cards) if c.name == "Telepathic Psychic Energy")
    penny = next(i for i, c in enumerate(me.cards) if c.name == "Penny")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    me.active = Pokemon(card_i=fairies[0], played_turn=0, damage=40)
    me.bench = []
    me.hand = [tele, penny]
    me.deck = fairies[1:3] + energies[:6]
    me.energy_attached = False
    me.supporter_used = False
    game._maybe_attach_telepathic_before_party(me, "a")
    assert [me.card(m.card_i).name for m in me.bench].count("Clefairy") == 2
    game._moon_watching_party(me, me.active)
    assert me.active.ability_used
    assert game.events.get("party_energy") == 2
    game._party_bounce_combo(me, game.players["b"], "a")
    assert game.events.get("bounce:Penny") == 1
    assert game.events.get("bounce_a:Penny") == 1
    assert game.events.get("bounce_b:Penny") is None
    assert penny in me.discard
    assert tele in me.hand
    assert fairies[0] in me.hand or any(m.card_i == fairies[0] for m in me.in_play())
    replayed = next(m for m in me.in_play() if m.card_i == fairies[0])
    assert replayed.damage == 0
    assert replayed.played_turn == 3
    assert game.events.get("bounce_heal") == 1
    assert game.events.get("party_energy", 0) >= 3
    assert me.card(me.active.card_i).name == "Clefairy"
    assert not any(m.card_i == fairies[0] and m.damage for m in me.in_play())


def test_watch_penny_replay_keeps_the_previous_board():
    game = Game(
        build_fallback_deck(_script_names()),
        build_fallback_deck(["Dreepy", "Drakloak", "Dragapult ex", "Fire Energy", "Fire Energy"] * 12),
        standard_60_rules(),
        StrategySpec.from_dict("party"),
        StrategySpec.from_dict("phantom"),
        Random(1),
        trace=True,
    )
    game.turn = 3
    me = game.players["a"]
    tele = next(i for i, c in enumerate(me.cards) if c.name == "Telepathic Psychic Energy")
    penny = next(i for i, c in enumerate(me.cards) if c.name == "Penny")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    me.active = Pokemon(card_i=fairies[0], played_turn=0, damage=40)
    me.bench = []
    me.hand = [tele, penny]
    me.deck = fairies[1:3] + energies[:6]
    me.energy_attached = False
    me.supporter_used = False
    game._maybe_attach_telepathic_before_party(me, "a")
    game._moon_watching_party(me, me.active)
    game._party_bounce_combo(me, game.players["b"], "a")
    play_at = next(i for i, frame in enumerate(game.frames) if frame["log"] == "A plays Penny")
    play = game.frames[play_at]
    bench = next(frame for frame in game.frames[play_at:] if frame["log"] == "A benches Clefairy")
    assert all(mon["card_i"] != fairies[0] for mon in play["a"]["bench"])
    assert any(card["name"] == "Clefairy" for card in play["a"]["hand"])
    assert any(mon["card_i"] == fairies[0] for mon in bench["a"]["bench"])
    assert [card["name"] for card in bench["a"]["hand"]].count("Clefairy") < [
        card["name"] for card in play["a"]["hand"]
    ].count("Clefairy")


def test_double_prankish_with_briney_keeps_energy_and_full_hp():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    clefable = _prankish(game)
    briney = next(i for i, c in enumerate(me.cards) if c.name == "Mr. Briney's Compassion")
    nrg = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    fires = [i for i, c in enumerate(foe.cards) if c.name == "Fire Energy"]
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=fairies[0], played_turn=0, damage=30, energy=[nrg], ability_used=True)
    me.bench = [Pokemon(card_i=fairies[1], played_turn=0)]
    me.hand = [clefable, briney]
    me.deck = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy" and i != nrg][:3]
    me.supporter_used = False
    foe.active = Pokemon(card_i=dreepy, played_turn=0, energy=fires[:2])
    foe.bench = []
    game._party_bounce_combo(me, foe, "a")
    assert game.events.get("prankish") == 2
    assert briney in me.discard
    assert nrg in me.hand
    replayed = next(m for m in me.in_play() if m.card_i == fairies[0])
    assert replayed.damage == 0
    assert replayed.played_turn == 4
    assert any(me.card(m.card_i).name == "Clefable" for m in me.in_play())
    assert not any(m.card_i == fairies[0] and me.card(m.card_i).name == "Clefable" for m in me.in_play())
    assert foe.card(foe.deck[0]).name == "Fire Energy"
    assert foe.card(foe.deck[1]).name == "Fire Energy"
    assert drak not in foe.hand


def test_seeker_returns_both_benches_and_pranks_twice():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    clefable = _prankish(game)
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    switch = next(i for i, c in enumerate(me.cards) if c.name == "Switch")
    fires = [i for i, c in enumerate(foe.cards) if c.name == "Fire Energy"]
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=fairies[0], played_turn=0, ability_used=True)
    me.bench = [Pokemon(card_i=fairies[1], played_turn=0)]
    me.hand = [clefable, seeker, switch]
    for briney in [i for i, c in enumerate(me.cards) if c.name == "Mr. Briney's Compassion"]:
        if briney in me.hand:
            me.hand.remove(briney)
    me.deck = []
    me.supporter_used = False
    foe.active = Pokemon(card_i=dreepy, played_turn=0, energy=fires[:2])
    foe.bench = [Pokemon(card_i=drak, played_turn=0, damage=20)]
    foe.hand = []
    game._party_bounce_combo(me, foe, "a")
    assert game.events.get("prankish") == 2
    assert game.events.get("seeker_double_prankish") == 1
    assert seeker in me.discard
    assert switch in me.hand
    assert drak in foe.hand
    assert not any(m.card_i == drak for m in foe.in_play())
    replayed = [m for m in foe.in_play() if m.card_i == drak]
    assert replayed == []
    assert game.events.get("bounce:Seeker") == 2


def test_turo_discards_attachments_and_replay_is_full_hp():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    nrg = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    turo = next(i for i, c in enumerate(me.cards) if c.name == "Professor Turo's Scenario")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, damage=200, energy=[nrg])
    me.bench = [Pokemon(card_i=fairy, played_turn=0)]
    me.hand = [turo]
    me.supporter_used = False
    foe.active = Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy"), played_turn=0)
    foe.bench = []
    game._party_bounce_combo(me, foe, "a")
    assert turo in me.discard
    assert nrg in me.discard
    assert mewtwo in me.hand or any(m.card_i == mewtwo for m in me.in_play())
    body = next(m for m in me.in_play() if m.card_i == mewtwo)
    assert body.damage == 0
    assert game.events.get("bounce:Professor Turo's Scenario") == 1


def test_cheren_ignores_psychic_and_lifts_a_damaged_colorless():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    nrg = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    aipom = _add(game, "Aipom")
    cheren = _add(game, "Cheren's Care")
    holder = Pokemon(card_i=fairy, played_turn=0, damage=40, energy=[nrg])
    colorless = Pokemon(card_i=aipom, played_turn=0, damage=30, energy=[])
    # Give the Colorless body the energy so the printed sentence can return it.
    holder.energy = []
    colorless.energy = [nrg]
    me.active = holder
    me.bench = [colorless]
    me.hand = [cheren]
    eff = parse_trainer_effects(me.card(cheren).text)[0]
    assert holder not in game._legal_bounce_targets(me, eff)
    assert colorless in game._legal_bounce_targets(me, eff)
    game._forced_bounce_target = colorless
    game._commit_trainer(me, foe, "a", cheren)
    assert aipom in me.hand
    assert nrg in me.hand
    assert fairy in [m.card_i for m in me.in_play()]
    me.hand.remove(aipom)
    played = Pokemon(card_i=aipom, played_turn=game.turn)
    assert played.damage == 0


def test_briney_refuses_pokemon_ex():
    game = _game()
    me = game.players["a"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    briney = next(i for i, c in enumerate(me.cards) if c.name == "Mr. Briney's Compassion")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, damage=50)
    me.bench = [Pokemon(card_i=fairy, played_turn=0, damage=20)]
    eff = parse_trainer_effects(me.card(briney).text)[0]
    legal = game._legal_bounce_targets(me, eff)
    assert me.active not in legal
    assert me.bench[0] in legal


def test_az_discards_attached_cards():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    az = _add(game, "AZ")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    other = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"][1]
    nrg = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    me.active = Pokemon(card_i=fairy, played_turn=0, damage=50, energy=[nrg])
    me.bench = [Pokemon(card_i=other, played_turn=0)]
    me.hand = [az]
    game._forced_bounce_target = me.active
    game._commit_trainer(me, foe, "a", az)
    assert nrg in me.discard
    assert fairy in me.hand
    assert game.events.get("bounce_heal") == 1


def test_seeker_with_no_bench_still_returns_the_opponents():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=fairy, played_turn=0)
    me.bench = []
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=dreepy, played_turn=0)
    foe.bench = [Pokemon(card_i=drak, played_turn=0, damage=20)]
    game._commit_trainer(me, foe, "a", seeker)
    assert drak in foe.hand
    assert foe.bench == []
    assert me.active is not None and me.active.card_i == fairy
    assert game.events.get("bounce_fail") is None
    assert game.events.get("bounce_b:Seeker") == 1
    assert game.events.get("bounce_a:Seeker") is None


def test_seeker_board_wipe_kos_the_last_active():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    lillie = next(i for i, c in enumerate(me.cards) if c.name == "Lillie")
    penny = next(i for i, c in enumerate(me.cards) if c.name == "Penny")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, energy=energies[:2])
    fueled = Pokemon(card_i=fairies[0], played_turn=0, energy=energies[2:4])
    empty = Pokemon(card_i=fairies[1], played_turn=0)
    me.bench = [fueled, empty]
    me.hand = [seeker, lillie, penny]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=dreepy, played_turn=0)
    foe.bench = [Pokemon(card_i=drak, played_turn=0)]
    hp = game._max_hp(foe, foe.active)
    foe.active.damage = max(0, hp - 100)
    assert game._can_active_ko(me, foe)
    hand_before = list(me.hand)
    energy_before = [list(mon.energy) for mon in me.in_play()]
    assert game._seeker_wipe_pending(me, foe, "a")
    assert list(me.hand) == hand_before
    assert [list(mon.energy) for mon in me.in_play()] == energy_before
    assert game._pick_trainer(me) not in {lillie, seeker, penny}
    assert game._try_seeker_board_wipe(me, foe, "a")
    assert fairies[1] in me.hand
    assert fairies[0] not in me.hand
    assert drak in foe.hand
    assert foe.bench == []
    assert game.events.get("seeker_board_wipe") == 1
    game._attack(me, foe, "a")
    assert game._check_ko(foe, me, "b")
    assert game.winner == "a"
    assert game.reason == "opponent has no Pokémon in play"


def test_seeker_board_wipe_refuses_when_the_ko_needs_the_only_bench():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=energies[2:4])]
    me.hand = [seeker]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=drag, played_turn=0)
    foe.bench = [Pokemon(card_i=drak, played_turn=0)]
    hp = game._max_hp(foe, foe.active)
    foe.active.damage = hp - 100
    assert game._can_active_ko(me, foe)
    assert game._try_seeker_board_wipe(me, foe, "a") is False
    assert seeker in me.hand
    assert foe.bench


def test_seeker_board_wipe_needs_exactly_one_bench():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, energy=energies[:4])
    me.bench = []
    me.hand = [seeker]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=dreepy, played_turn=0)
    foe.active.damage = game._max_hp(foe, foe.active) - 40
    foe.bench = [
        Pokemon(card_i=drak, played_turn=0),
        Pokemon(card_i=drag, played_turn=0),
    ]
    assert game._can_active_ko(me, foe)
    hand_before = list(me.hand)
    energy_before = list(me.active.energy)
    assert game._seeker_wipe_pending(me, foe, "a") is False
    assert list(me.hand) == hand_before
    assert list(me.active.energy) == energy_before
    assert game._try_seeker_board_wipe(me, foe, "a") is False
    assert len(foe.bench) == 2


def test_party_holds_lillie_while_penny_line_is_ready():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    penny = next(i for i, c in enumerate(me.cards) if c.name == "Penny")
    lillie = next(i for i, c in enumerate(me.cards) if c.name == "Lillie")
    tele = next(i for i, c in enumerate(me.cards) if c.name == "Telepathic Psychic Energy")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    me.active = Pokemon(card_i=fairy, played_turn=0)
    me.bench = []
    me.hand = [penny, lillie, tele]
    me.deck = [i for i, c in enumerate(me.cards) if c.name == "Clefairy" and i != fairy]
    me.supporter_used = False
    picked = game._pick_trainer(me)
    assert picked not in {lillie, penny}


def test_turo_is_not_scored_as_professors_research():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    turo = next(i for i, c in enumerate(me.cards) if c.name == "Professor Turo's Scenario")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    iono = _add(game, "Iono")
    me.active = Pokemon(card_i=mewtwo, played_turn=0)
    me.bench = []
    me.hand = [turo, iono, energies[0], energies[1]]
    me.deck = energies[2:]
    me.supporter_used = False
    assert game._pick_trainer(me) == iono


def test_seeker_double_prankish_from_two_bench_clefairy_without_switch():
    """Two benched Clefairy: evolve one, Seeker, evolve the other. No Switch."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    clefable = _prankish(game)
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    fires = [i for i, c in enumerate(foe.cards) if c.name == "Fire Energy"]
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=mewtwo, played_turn=0)
    me.bench = [
        Pokemon(card_i=fairies[0], played_turn=0),
        Pokemon(card_i=fairies[1], played_turn=0),
    ]
    me.hand = [clefable, seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=dreepy, played_turn=0, energy=fires[:2])
    foe.bench = [Pokemon(card_i=drak, played_turn=0)]
    game._party_bounce_combo(me, foe, "a")
    assert game.events.get("prankish") == 2
    assert game.events.get("seeker_double_prankish") == 1
    assert seeker in me.discard
    assert len(foe.active.energy) == 0
    assert any(me.card(m.card_i).name == "Clefable" for m in me.in_play())


def test_seeker_saves_benched_ex_boss_can_ko_and_leaves_it_in_hand():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=fairy, played_turn=0)
    wounded = Pokemon(card_i=mewtwo, played_turn=0, damage=180, energy=energies[:2])
    other = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy" and i != fairy)
    me.bench = [wounded, Pokemon(card_i=other, played_turn=0, damage=10)]
    me.hand = [seeker]
    me.supporter_used = False
    fire = next(i for i, c in enumerate(foe.cards) if c.name == "Fire Energy")
    foe.active = Pokemon(card_i=drag, played_turn=0, energy=[fire])
    foe.bench = []
    assert game._max_hp(me, wounded) - wounded.damage == 50
    assert game._seeker_save_target(me, foe) is wounded
    game._party_bounce_combo(me, foe, "a")
    assert game.events.get("seeker_save_ex") == 1
    assert mewtwo in me.hand
    assert energies[0] in me.hand and energies[1] in me.hand
    assert not any(m.card_i == mewtwo for m in me.in_play())
    assert any(m.card_i == other for m in me.bench)


def test_party_holds_iono_while_active_ex_needs_seeker():
    """A damaged Active ex is Seeker'd after attach. Do not spend Iono first."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    ex = next(i for i, c in enumerate(me.cards) if c.name == "Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energy = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    iono = _add(game, "Iono")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    fire = next(i for i, c in enumerate(foe.cards) if c.name == "Fire Energy")
    me.active = Pokemon(card_i=ex, played_turn=0, damage=200)
    me.bench = [Pokemon(card_i=fairy, played_turn=0)]
    me.hand = [seeker, iono, energy]
    me.supporter_used = False
    me.energy_attached = False
    me.retreated = False
    foe.active = Pokemon(card_i=drag, played_turn=0, energy=[fire])
    foe.bench = []
    assert game._seeker_park_save_ready(me, foe, peek_attach=False) is False
    assert game._seeker_park_save_ready(me, foe, peek_attach=True)
    assert game._save_supporter_for_bounce(me, foe)
    assert game._pick_trainer(me) != iono
    game._party_bounce_combo(me, foe, "a")
    assert me.supporter_used is False
    assert seeker in me.hand
    me.active.energy.append(energy)
    me.hand.remove(energy)
    me.energy_attached = True
    game._play_attack_seeker_lines(me, foe, "a")
    assert game.events.get("seeker_save_ex") == 1
    assert ex in me.hand
    assert iono in me.hand


def test_paralyzed_active_ex_still_returns_to_hand():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    ex = next(i for i, c in enumerate(me.cards) if c.name == "Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energy = next(i for i, c in enumerate(me.cards) if c.name == "Psychic Energy")
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    fire = next(i for i, c in enumerate(foe.cards) if c.name == "Fire Energy")
    me.active = Pokemon(card_i=ex, played_turn=0, damage=200, energy=[energy], status=ST_PARALYZED)
    me.bench = [Pokemon(card_i=fairy, played_turn=0)]
    me.hand = [seeker]
    me.supporter_used = False
    me.retreated = False
    foe.active = Pokemon(card_i=drag, played_turn=0, energy=[fire])
    foe.bench = []
    assert game._seeker_then_attack(me, foe, "a", True) is False
    assert seeker in me.hand
    assert ex not in me.hand
    switch = _add(game, "Switch")
    me.hand.append(switch)
    assert game._seeker_then_attack(me, foe, "a", True) is False
    assert game.events.get("seeker_save_ex") == 1
    assert ex in me.hand
    assert switch in me.discard
    assert game.events.get("seeker_board_wipe", 0) == 0


def test_frigid_fangs_does_not_turn_a_blocked_ko_into_a_seeker_wipe():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    me.active = Pokemon(card_i=mewtwo, played_turn=0, energy=energies[:2])
    me.bench = [
        Pokemon(card_i=fairies[0], played_turn=0, energy=energies[2:4]),
        Pokemon(card_i=fairies[1], played_turn=0),
    ]
    me.hand = [seeker]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=dreepy, played_turn=0)
    foe.bench = [Pokemon(card_i=drak, played_turn=0)]
    foe.active.damage = game._max_hp(foe, foe.active) - 100
    game.energy_attack_lock["a"] = 2
    assert game._can_active_ko(me, foe)
    assert game._seeker_wipe_choice(me, foe, peek_attach=False) is not None
    assert game._energy_attack_blocked(me, "a")
    assert game._seeker_then_attack(me, foe, "a", True) is False
    assert seeker in me.hand
    assert game.events.get("seeker_board_wipe", 0) == 0
    assert foe.bench


def test_attack_window_saves_ex_when_wipe_is_only_a_retreat_preview():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    fire = next(i for i, c in enumerate(foe.cards) if c.name == "Fire Energy")
    me.active = Pokemon(card_i=fairies[0], played_turn=0, energy=energies[:2])
    wounded = Pokemon(card_i=mewtwo, played_turn=0, damage=180, energy=energies[2:7])
    me.bench = [wounded]
    me.hand = [seeker]
    me.supporter_used = False
    me.retreated = False
    foe.active = Pokemon(card_i=drag, played_turn=0, damage=250, energy=[fire])
    foe.bench = [Pokemon(card_i=dreepy, played_turn=0)]
    assert game._seeker_wipe_choice(me, foe, peek_attach=False) is None
    assert game._seeker_wipe_pending(me, foe, "a")
    game._play_attack_seeker_lines(me, foe, "a")
    assert game.events.get("seeker_board_wipe", 0) == 0
    assert game.events.get("seeker_save_ex") == 1
    assert mewtwo in me.hand


def test_seeker_does_not_spend_itself_on_a_chipped_clefairy():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    other = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy" and i != fairy)
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=fairy, played_turn=0)
    me.bench = [Pokemon(card_i=other, played_turn=0, damage=20)]
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    foe.bench = []
    game._party_bounce_combo(me, foe, "a")
    assert seeker in me.hand
    assert game.events.get("bounce:Seeker") is None


def test_seeker_returns_opponents_least_valuable_bench_when_they_choose():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    other = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy" and i != fairy)
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    drak = next(i for i, c in enumerate(foe.cards) if c.name == "Drakloak")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=fairy, played_turn=0)
    me.bench = [Pokemon(card_i=other, played_turn=0)]
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drak, played_turn=0)
    foe.bench = [
        Pokemon(card_i=drag, played_turn=0),
        Pokemon(card_i=dreepy, played_turn=0),
    ]
    game._forced_bounce_target = me.bench[0]
    game._commit_trainer(me, foe, "a", seeker)
    assert dreepy in foe.hand
    assert any(m.card_i == drag for m in foe.bench)


def test_seeker_reline_frees_a_full_bench_prankish_for_ex():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    prank = _prankish(game)
    exes = [i for i, c in enumerate(me.cards) if c.name == "Clefable ex"]
    mewtwos = [i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex"]
    mega = _card(game, "Mega Clefable ex")
    clc = next(i for i, c in enumerate(me.cards) if c.name == "Clefable CLC" or (
        c.name == "Clefable" and any(a.name == "Metronome" for a in c.attacks)
    ))
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=clc, played_turn=0)
    me.bench = [
        Pokemon(card_i=prank, played_turn=0, underneath=[fairies[0]]),
        Pokemon(card_i=mewtwos[0], played_turn=0),
        Pokemon(card_i=mewtwos[1], played_turn=0),
        Pokemon(card_i=mewtwos[2], played_turn=0),
        Pokemon(card_i=exes[0], played_turn=0),
    ]
    me.hand = [exes[1], mega, seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    foe.bench = [Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy"), played_turn=0)]
    assert len(me.bench) == game._bench_limit()
    game._party_bounce_combo(me, foe, "a")
    assert game.events.get("seeker_reline") == 1
    assert prank in me.hand
    assert fairies[0] in {m.card_i for m in me.in_play()}
    assert len(me.bench) < game._bench_limit() or any(
        me.card(m.card_i).name == "Clefairy" for m in me.in_play()
    )


def test_seeker_moons_fuel_discards_bounced_energy_to_ko():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    dreepy = next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[2]])]
    me.hand = [seeker]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=drag, played_turn=0, damage=170)
    foe.bench = [Pokemon(card_i=dreepy, played_turn=0)]
    assert game._seeker_moons_fuel_target(me, foe) is me.bench[0]
    assert game.events.get("moons_window", 0) == 0
    assert game._seeker_moons_fuel_target(me, foe, record=True) is me.bench[0]
    assert game.events.get("moons_window") == 1
    assert game._try_seeker_moons_fuel(me, foe, "a")
    assert game.events.get("seeker_moons_fuel") == 1
    assert game.events.get("moons_window") == 1
    assert energies[2] in me.hand
    game._attack(me, foe, "a")
    assert foe.active.damage >= 320
    assert game.events.get("shooting_moons_discard") == 1


def test_seeker_moons_returns_multi_energy_bench_to_fill_discard_cap():
    """Hand is empty. Four Bench Energy become the four Shooting Moons discards."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=energies[2:6])]
    me.hand = [seeker]
    me.supporter_used = False
    me.energy_attached = True
    foe.active = Pokemon(card_i=drag, played_turn=0)
    foe.bench = [Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy"), played_turn=0)]
    assert foe.card(foe.active.card_i).hp == 320
    plan = game._seeker_moons_fuel_plan(me, foe)
    assert plan is not None and plan.mon is me.bench[0]
    assert plan.reaches_cap and not plan.kos
    assert plan.damage == 280
    assert game._seeker_moons_should_lead(me, foe, "a")
    assert game._try_seeker_moons_fuel(me, foe, "a")
    assert all(i in me.hand for i in energies[2:6])
    assert any(m.card_i == fairy for m in me.bench)
    game._attack(me, foe, "a")
    assert foe.active.damage == 280
    assert game.events.get("shooting_moons_discard") == 4
    assert foe.active.damage < foe.card(foe.active.card_i).hp


def test_seeker_moons_ignores_one_energy_that_does_not_ko_or_fill():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[2]])]
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_fuel_target(me, foe) is None
    assert game._seeker_moons_should_lead(me, foe, "a") is False


def test_seeker_moons_two_energy_chips_without_rearranging():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=energies[2:4])]
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    plan = game._seeker_moons_fuel_plan(me, foe)
    assert plan is not None and plan.damage == 200
    assert not plan.kos and not plan.reaches_cap
    assert game._seeker_moons_should_lead(me, foe, "a") is False


def test_seeker_moons_attaches_when_one_bench_energy_knocks_out():
    """Mega is one Energy short. One Bench Energy is the knockout discard."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=[energies[0]])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[1]])]
    me.hand = [seeker, energies[2]]
    me.supporter_used = False
    me.energy_attached = False
    foe.active = Pokemon(card_i=drag, played_turn=0, damage=160)
    assert not game._can_pay_shooting_moons(me, me.active)
    assert game._seeker_moons_wants_attach(me, foe)
    assert game._energy_target(me, game.strats["a"]) is me.active
    assert energies[0] in me.active.energy
    assert energies[2] in me.hand


def test_seeker_moons_attaches_when_one_bench_energy_fills_the_cap():
    """The Energy that pays the attack is not counted as a Shooting Moons discard."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=[energies[0]])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[1]])]
    me.hand = [seeker, *energies[2:6]]
    me.supporter_used = False
    me.energy_attached = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_wants_attach(me, foe)
    assert game._energy_target(me, game.strats["a"]) is me.active


def test_seeker_moons_does_not_attach_for_active_energy_that_only_chips():
    """Seeker cannot return the Active. A +80 bump does not retreat into that pile."""
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    switch = next(i for i, c in enumerate(me.cards) if c.name == "Switch")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=fairy, played_turn=0, energy=energies[1:3])
    me.bench = [Pokemon(card_i=mega, played_turn=0, energy=[energies[0]])]
    me.hand = [seeker, switch, energies[3]]
    me.supporter_used = False
    me.energy_attached = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_wants_attach(me, foe) is False


def test_seeker_moons_attaches_when_retreating_active_energy_knocks_out():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    switch = next(i for i, c in enumerate(me.cards) if c.name == "Switch")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=fairy, played_turn=0, energy=energies[1:3])
    me.bench = [Pokemon(card_i=mega, played_turn=0, energy=[energies[0]])]
    me.hand = [seeker, switch, energies[3]]
    me.supporter_used = False
    me.energy_attached = False
    foe.active = Pokemon(card_i=drag, played_turn=0, damage=120)
    assert game._seeker_moons_wants_attach(me, foe)
    assert game._energy_target(me, game.strats["a"]) is me.bench[0]


def test_seeker_moons_does_not_attach_for_one_energy_that_misses():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=[energies[0]])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[1]])]
    me.hand = [seeker, energies[2]]
    me.supporter_used = False
    me.energy_attached = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_wants_attach(me, foe) is False


def test_seeker_moons_one_energy_fills_the_printed_discard_cap():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=[energies[2]])]
    me.hand = [seeker, *energies[3:6]]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    plan = game._seeker_moons_fuel_plan(me, foe)
    assert plan is not None and plan.reaches_cap and plan.damage == 280


def test_seeker_moons_does_not_bounce_when_hand_already_fills_the_cap():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairy = next(i for i, c in enumerate(me.cards) if c.name == "Clefairy")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    me.bench = [Pokemon(card_i=fairy, played_turn=0, energy=energies[2:6])]
    me.hand = [seeker, *energies[6:10]]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_fuel_target(me, foe, record=True) is None
    assert game.events.get("moons_already_capped") == 1
    assert fairy not in me.hand


def test_seeker_moons_prefers_the_lower_prize_pile_at_the_same_damage():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    mewtwo = next(i for i, c in enumerate(me.cards) if c.name == "Mewtwo ex")
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    drag = next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex")
    me.active = Pokemon(card_i=mega, played_turn=0, energy=energies[:2])
    fairy = Pokemon(card_i=fairies[0], played_turn=0, energy=energies[2:6])
    tank = Pokemon(card_i=mewtwo, played_turn=0, energy=energies[6:10])
    me.bench = [tank, fairy]
    me.hand = [seeker]
    me.supporter_used = False
    foe.active = Pokemon(card_i=drag, played_turn=0)
    assert game._seeker_moons_fuel_target(me, foe) is fairy


def test_retreat_brings_mega_active_then_seeker_fills_shooting_moons():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = _card(game, "Mega Clefable ex")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    me.active = Pokemon(card_i=fairies[0], played_turn=0, energy=energies[:2])
    me.bench = [
        Pokemon(card_i=mega, played_turn=0, energy=energies[2:4]),
        Pokemon(card_i=fairies[1], played_turn=0, energy=energies[4:8]),
    ]
    me.hand = [seeker]
    me.supporter_used = False
    me.retreated = False
    foe.active = Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex"), played_turn=0)
    foe.bench = [Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy"), played_turn=0)]
    assert game._retreat_cost(me, me.active) == 2
    assert game._seeker_moons_should_lead(me, foe, "a")
    game._retreat_party(me, foe, "a")
    assert me.card(me.active.card_i).name == "Mega Clefable ex"
    game._play_attack_seeker_lines(me, foe, "a")
    assert game.events.get("seeker_moons_fuel") == 1
    assert all(i in me.hand for i in energies[4:8])
    assert any(m.card_i == fairies[1] for m in me.bench)
    game._attack(me, foe, "a")
    assert foe.card(foe.active.card_i).name == "Dragapult ex"
    assert foe.active.damage == 280


def test_watch_seeker_replay_keeps_the_previous_board():
    game = Game(
        build_fallback_deck(_script_names()),
        build_fallback_deck(["Dreepy", "Drakloak", "Dragapult ex", "Fire Energy", "Fire Energy"] * 12),
        standard_60_rules(),
        StrategySpec.from_dict("party"),
        StrategySpec.from_dict("phantom"),
        Random(1),
        trace=True,
    )
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    mega = next(i for i, c in enumerate(me.cards) if c.name == "Mega Clefable ex")
    fairies = [i for i, c in enumerate(me.cards) if c.name == "Clefairy"]
    energies = [i for i, c in enumerate(me.cards) if c.name == "Psychic Energy"]
    seeker = next(i for i, c in enumerate(me.cards) if c.name == "Seeker")
    me.active = Pokemon(card_i=fairies[0], played_turn=0, energy=energies[:2])
    me.bench = [
        Pokemon(card_i=mega, played_turn=0, energy=energies[2:4]),
        Pokemon(card_i=fairies[1], played_turn=0, energy=energies[4:8]),
    ]
    me.hand = [seeker]
    me.supporter_used = False
    me.retreated = False
    foe.active = Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dragapult ex"), played_turn=0)
    foe.bench = [Pokemon(card_i=next(i for i, c in enumerate(foe.cards) if c.name == "Dreepy"), played_turn=0)]
    game._retreat_party(me, foe, "a")
    game._play_attack_seeker_lines(me, foe, "a")
    play_at = next(i for i, frame in enumerate(game.frames) if frame["log"] == "A plays Seeker")
    play = game.frames[play_at]
    bench = next(frame for frame in game.frames[play_at:] if frame["log"] == "A benches Clefairy")
    assert all(mon["card_i"] != fairies[1] for mon in play["a"]["bench"])
    assert any(card["name"] == "Clefairy" for card in play["a"]["hand"])
    assert any(mon["card_i"] == fairies[1] for mon in bench["a"]["bench"])
