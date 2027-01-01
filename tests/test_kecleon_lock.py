"""Locked Kecleon list and the printed sentences that list uses."""

import json
from dataclasses import replace
from random import Random

from app.engine.effects import (
    can_pay_energy,
    energy_provided,
    parse_ability_effects,
    parse_effects,
    parse_energy_effects,
    parse_trainer_effects,
)
from app.engine.game import ST_ASLEEP, ST_PARALYZED, Game, Pokemon
from app.engine.legality import copy_violations
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed import load_seed_payload
from app.seed_data import (
    SET_KECLEON_NAMES,
    build_doll_deck,
    build_fallback_deck,
    build_kecleon_deck,
    fallback_named,
)

WHIP = (
    "Reveal any number of Pokémon from your hand, and this attack does 30 damage "
    "for each different type of Pokémon you revealed in this way."
)
RING = (
    "When you play this Pokémon from your hand onto your Bench, you may search your deck "
    "for up to 3 Pokémon-EX (except for Hoopa-EX), reveal them, and put them into your hand. "
    "Shuffle your deck afterward."
)
RADAR = (
    "Look at the top 5 cards of your deck, choose as many Pokémon as you like, show them to your "
    "opponent, and put them into your hand. Put the other cards back on top of your deck. "
    "Shuffle your deck afterward."
)
TEAMMATES = (
    "You can play this card only if 1 of your Pokémon was Knocked Out during your opponent's last turn. "
    "Search your deck for up to 2 cards and put them into your hand. Shuffle your deck afterward."
)

# The Hilda lock supplies Penny, Special Charge and Neutralization Zone in the
# scripted pilot scenarios below. Its order also fixes the seeded prize draws.
_PRE_BRACE_NAMES = (
    ["Kecleon"] * 4
    + ["Hoopa-EX"] * 2
    + ["Fezandipiti ex"] * 2
    + ["Jirachi-EX", "Latias ex", "Volcanion-EX"]
    + ["M Gardevoir-EX", "M Steelix-EX", "M Sceptile-EX", "M Manectric-EX", "M Tyranitar-EX", "M Latios-EX"]
    + ["Double Colorless Energy"] * 4
    + ["Prism Energy"] * 4
    + ["Psychic Energy"] * 3
    + ["Arven"] * 4
    + ["Teammates"] * 4
    + ["Penny", "Hilda", "Boss's Orders"]
    + ["Poké Radar"] * 3
    + ["Nest Ball"] * 2
    + ["Rescue Scarf"] * 2
    + ["Colress's Tenacity", "Scoop Up Net", "Night Stretcher", "Special Charge"]
    + ["Dual Ball"] * 4
    + ["Luxury Ball", "Neutralization Zone"]
    + ["Twin Energy"] * 4
)


def test_printed_sentences_parse_their_numbers():
    whip = parse_effects(WHIP, "30×")
    assert {"kind": "reveal_hand_types", "per": 30} in whip
    assert not any(e.get("kind") == "times" for e in whip)
    ring = parse_ability_effects(RING)
    assert {
        "kind": "search_hyphen_ex_from_hand",
        "count": 3,
        "except_name": "hoopa-ex",
    } in ring
    radar = parse_trainer_effects(RADAR)
    assert {"kind": "look_top_pokemon", "look": 5} in radar
    mates = parse_trainer_effects(TEAMMATES)
    assert {"kind": "search_if_ko_last_turn", "count": 2} in mates


def test_kecleon_list_is_sixty_and_named():
    assert len(SET_KECLEON_NAMES) == 60
    assert SET_KECLEON_NAMES.count("Boss's Orders") == 1
    assert SET_KECLEON_NAMES.count("Poké Radar") == 2
    assert SET_KECLEON_NAMES.count("Junk Arm") == 1
    assert SET_KECLEON_NAMES.count("Scoop Up Net") == 1
    assert SET_KECLEON_NAMES.count("Twin Energy") == 4
    assert SET_KECLEON_NAMES.count("M Tyranitar-EX") == 1
    assert "Counter Energy" not in SET_KECLEON_NAMES
    assert "Fire Energy" not in SET_KECLEON_NAMES
    assert "Penny" not in SET_KECLEON_NAMES
    assert "Neutralization Zone" not in SET_KECLEON_NAMES
    assert "Special Charge" not in SET_KECLEON_NAMES
    assert SET_KECLEON_NAMES.count("Arven") == 3
    assert SET_KECLEON_NAMES.count("Prism Energy") == 4
    assert SET_KECLEON_NAMES.count("Psychic Energy") == 2
    assert SET_KECLEON_NAMES.count("Survival Brace") == 1
    assert SET_KECLEON_NAMES.count("Parallel City") == 4
    assert SET_KECLEON_NAMES.count("Hilda") == 1
    assert SET_KECLEON_NAMES.count("Night Stretcher") == 1
    assert SET_KECLEON_NAMES.count("Colress's Tenacity") == 1
    assert SET_KECLEON_NAMES.count("Energy Loto") == 0
    assert SET_KECLEON_NAMES.count("VS Seeker") == 0
    deck = build_kecleon_deck()
    assert [c.name for c in deck] == list(SET_KECLEON_NAMES)
    assert copy_violations(deck, standard_60_rules()) == []
    kecleon = fallback_named("Kecleon")
    assert kecleon.catalog_id == "me06-083"
    assert kecleon.image == "https://assets.tcgdex.net/en/me/me06/083/low.webp"
    assert kecleon.hp == 90
    assert any(a.name == "Colorful Whip" for a in kecleon.attacks)
    druddigon = fallback_named("Druddigon")
    assert druddigon.catalog_id == "sv10.5w-071"
    assert druddigon.image == "https://assets.tcgdex.net/en/sv/sv10.5w/071/low.webp"
    colress = fallback_named("Colress's Tenacity")
    assert colress.catalog_id == "sv06.5-057"
    assert colress.image == "https://assets.tcgdex.net/en/sv/sv06.5/057/low.webp"
    locked = load_seed_payload(repair=False)["kecleon"]
    assert locked["name"] == "Kecleon"
    assert locked["id"] == "seed-kecleon"
    assert locked["cards"] == [card.to_dict() for card in deck]
    pictures = {c["name"]: c for c in locked["cards"]}
    assert pictures["Kecleon"]["catalog_id"] == "me06-083"
    assert pictures["Kecleon"]["image"] == kecleon.image
    assert "Druddigon" not in pictures
    luxury = fallback_named("Luxury Ball")
    assert pictures["Luxury Ball"]["catalog_id"] == "dp7-86"
    assert pictures["Luxury Ball"]["image"] == luxury.image
    assert pictures["Colress's Tenacity"]["catalog_id"] == "sv06.5-057"
    assert pictures["Colress's Tenacity"]["image"] == colress.image
    assert "Energy Loto" not in pictures
    net = fallback_named("Scoop Up Net")
    assert pictures["Scoop Up Net"]["catalog_id"] == "swsh2-165"
    assert net.image == "https://assets.tcgdex.net/en/swsh/swsh2/165/low.webp"
    assert pictures["Scoop Up Net"]["image"] == net.image
    stretcher = fallback_named("Night Stretcher")
    assert stretcher.catalog_id == "sv06.5-061"
    assert stretcher.image == "https://assets.tcgdex.net/en/sv/sv06.5/061/low.webp"
    assert pictures["Night Stretcher"]["catalog_id"] == "sv06.5-061"
    assert pictures["Night Stretcher"]["image"] == stretcher.image
    assert "VS Seeker" not in pictures
    ball = fallback_named("Dual Ball")
    assert pictures["Dual Ball"]["catalog_id"] == "ex11-89"
    assert pictures["Dual Ball"]["image"] == ball.image
    assert pictures["Survival Brace"]["catalog_id"] == "sv06-164"
    assert pictures["Survival Brace"]["image"] == "https://assets.tcgdex.net/en/sv/sv06/164/low.webp"
    assert pictures["Parallel City"]["catalog_id"] == "xy8-145"
    assert pictures["Parallel City"]["image"] == "https://assets.tcgdex.net/en/xy/xy8/145/low.webp"
    assert pictures["Junk Arm"]["catalog_id"] == "hgss4-87"
    assert pictures["Junk Arm"]["image"] == "https://assets.tcgdex.net/en/hgss/hgss4/87/low.webp"


def _game(*, trace: bool = False):
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 4 + ["Psychic Energy"] * 4 + ["Cubone"] * 51)
    return Game(
        build_fallback_deck(_PRE_BRACE_NAMES),
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
        trace=trace,
    )


def _idx(player, name, skip=0):
    found = [i for i, card in enumerate(player.cards) if card.name == name]
    return found[skip]


def test_colorful_whip_counts_each_type_on_a_dual_type_card():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    extra = _idx(me, "Kecleon", 1)
    volcanion = _idx(me, "Volcanion-EX")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, energy=[dce], played_turn=0)
    me.bench = []
    me.hand = [extra, volcanion]
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, extra, volcanion, dce}]
    me.discard = []
    foe.active = Pokemon(card_i=_idx(foe, "Starly"), played_turn=0)
    whip = next(a for a in me.card(kecleon).attacks if a.name == "Colorful Whip")
    # Extra Kecleon is Colorless. Volcanion-EX is Fire and Water.
    assert game._raw_attack_damage(me, foe, me.active, whip) == 90
    me.hand = [volcanion]
    assert game._raw_attack_damage(me, foe, me.active, whip) == 60
    game._attack(me, foe, "a")
    assert foe.active.damage == 60
    assert game.events.get("colorful_whip") == 1
    assert game.events.get("colorful_whip_types") == 2


def test_scoundrel_ring_searches_only_from_the_hand():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    package = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Latios-EX"),
        _idx(me, "Fezandipiti ex"),
    ]
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = []
    me.hand = [hoopa]
    me.deck = package + [
        i
        for i in range(len(me.cards))
        if i not in {kecleon, hoopa, *package} and me.card(i).name != "Jirachi-EX"
    ]
    me.discard = []
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.bench)
    found = {me.card(i).name for i in me.hand}
    assert {"M Gardevoir-EX", "M Steelix-EX", "Volcanion-EX"} <= found
    assert "Hoopa-EX" not in found
    assert "Fezandipiti ex" not in found
    assert "M Latios-EX" not in found
    assert game.events.get("scoundrel_ring") == 3

    traced = _game(trace=True)
    traced_me = traced.players["a"]
    traced_kecleon = _idx(traced_me, "Kecleon")
    traced_hoopa = _idx(traced_me, "Hoopa-EX")
    traced_package = [
        _idx(traced_me, "M Gardevoir-EX"),
        _idx(traced_me, "M Steelix-EX"),
        _idx(traced_me, "Volcanion-EX"),
        _idx(traced_me, "M Latios-EX"),
        _idx(traced_me, "Fezandipiti ex"),
    ]
    traced_me.active = Pokemon(card_i=traced_kecleon, played_turn=0)
    traced_me.bench = []
    traced_me.hand = [traced_hoopa]
    traced_me.deck = traced_package + [
        i
        for i in range(len(traced_me.cards))
        if i not in {traced_kecleon, traced_hoopa, *traced_package} and traced_me.card(i).name != "Jirachi-EX"
    ]
    traced_me.discard = []
    traced._play_basics(traced_me)
    bench_frame = next(frame for frame in traced.frames if frame["log"] == "A benches Hoopa-EX")
    assert {"M Gardevoir-EX", "M Steelix-EX", "Volcanion-EX"} <= {card["name"] for card in bench_frame["a"]["hand"]}

    game.events.clear()
    me.bench.clear()
    me.hand = []
    me.deck = [_idx(me, "Hoopa-EX", 1), _idx(me, "Volcanion-EX")]
    game._bench_basic_from_deck(me, "a", source="nest ball")
    assert me.bench == []
    assert game.events.get("scoundrel_ring") is None


def test_poke_radar_takes_every_pokemon_from_the_printed_look():
    game = _game()
    me = game.players["a"]
    radar = _idx(me, "Poké Radar")
    top = [
        _idx(me, "Kecleon"),
        _idx(me, "Twin Energy"),
        _idx(me, "Fezandipiti ex"),
        _idx(me, "Colress's Tenacity"),
        _idx(me, "Psychic Energy"),
    ]
    me.hand = [radar]
    me.deck = list(top)
    me.discard = []
    card = me.card(radar)
    game._resolve_trainer(me, game.players["b"], card, who="a", card_i=radar)
    assert _idx(me, "Kecleon") in me.hand
    assert _idx(me, "Fezandipiti ex") in me.hand
    assert _idx(me, "Twin Energy") not in me.hand
    assert game.events.get("poke_radar") == 2


def test_teammates_waits_for_the_knock_out():
    game = _game()
    me = game.players["a"]
    mates = _idx(me, "Teammates")
    dce = _idx(me, "Double Colorless Energy")
    filler = _idx(me, "Special Charge")
    me.hand = []
    me.deck = [dce, filler]
    me.discard = [mates]
    me.ko_since_opp_turn = False
    me.supporter_used = True
    game._resolve_trainer(me, game.players["b"], me.card(mates), who="a", card_i=mates)
    assert mates in me.hand
    assert me.deck == [dce, filler]
    assert me.supporter_used is False

    me.hand.remove(mates)
    me.discard.append(mates)
    me.supporter_used = True
    me.ko_since_opp_turn = True
    game._resolve_trainer(me, game.players["b"], me.card(mates), who="a", card_i=mates)
    assert {dce, filler} <= set(me.hand)
    assert game.events.get("teammates") == 1


def test_skyliner_lets_a_stuck_basic_retreat_into_kecleon():
    """Printed Skyliner: Your Basic Pokémon in play have no Retreat Cost."""
    deck = build_fallback_deck(
        ["Kecleon", "Druddigon", "Latias ex", "Double Colorless Energy"] + ["Psychic Energy"] * 56
    )
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 59)
    game = Game(
        deck,
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(2),
    )
    me = game.players["a"]
    drud = _idx(me, "Druddigon")
    kec = _idx(me, "Kecleon")
    lat = _idx(me, "Latias ex")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=drud, played_turn=0)
    me.bench = [Pokemon(card_i=kec, energy=[dce], played_turn=0)]
    me.hand = []
    assert game._retreat_cost(me, me.active) == 2
    game._maybe_retreat(me, game.players["b"], "a")
    assert me.card(me.active.card_i).name == "Druddigon"

    me.bench.append(Pokemon(card_i=lat, played_turn=0))
    assert game._retreat_cost(me, me.active) == 0
    game._maybe_retreat(me, game.players["b"], "a")
    assert me.card(me.active.card_i).name == "Kecleon"


def test_promote_and_switch_choose_kecleon():
    deck = build_fallback_deck(
        ["Kecleon", "Druddigon", "Hoopa-EX", "Latias ex", "Double Colorless Energy"] + ["Psychic Energy"] * 55
    )
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 59)
    game = Game(
        deck,
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(3),
    )
    me = game.players["a"]
    me.active = Pokemon(card_i=_idx(me, "Hoopa-EX"), played_turn=0)
    me.bench = [
        Pokemon(card_i=_idx(me, "Druddigon"), played_turn=0),
        Pokemon(card_i=_idx(me, "Latias ex"), played_turn=0),
        Pokemon(card_i=_idx(me, "Kecleon"), energy=[_idx(me, "Double Colorless Energy")], played_turn=0),
    ]
    assert me.card(me.bench[game._promote_idx(me, "a")].card_i).name == "Kecleon"
    assert me.card(me.bench[game._switch_target_idx(me, "a")].card_i).name == "Kecleon"


def test_one_latias_ex_benches_and_does_not_open():
    deck = build_fallback_deck(
        ["Kecleon", "Latias ex", "Latias ex", "Druddigon", "Hoopa-EX"] + ["Psychic Energy"] * 55
    )
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 59)
    game = Game(
        deck,
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(4),
    )
    me = game.players["a"]
    kec = _idx(me, "Kecleon")
    lat = [_idx(me, "Latias ex"), _idx(me, "Latias ex", 1)]
    me.hand = [kec, *lat]
    me.deck = [i for i in range(len(me.cards)) if i not in set(me.hand)]
    me.active = None
    me.bench = []
    game._play_basics(me)
    assert me.card(me.active.card_i).name == "Kecleon"
    benched = [me.card(mon.card_i).name for mon in me.bench]
    assert benched.count("Latias ex") == 1
    spare = next(i for i in lat if i in me.hand)

    me.hand = []
    me.deck = [spare, _idx(me, "Druddigon")]
    game._bench_basic_from_deck(me, "a", source="nest ball")
    assert [me.card(mon.card_i).name for mon in me.bench].count("Latias ex") == 1
    assert me.card(me.bench[-1].card_i).name == "Druddigon"


def test_energy_retrieval_leaves_special_energy():
    deck = build_fallback_deck(
        ["Kecleon", "Energy Retrieval", "Fire Energy", "Double Colorless Energy"] + ["Psychic Energy"] * 56
    )
    game = Game(
        deck,
        build_fallback_deck(["Starly"] + ["Hop"] * 59),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = game.players["a"]
    retrieval = _idx(me, "Energy Retrieval")
    fire = _idx(me, "Fire Energy")
    dce = _idx(me, "Double Colorless Energy")
    me.hand = [retrieval]
    me.discard = [dce, fire]
    game._resolve_trainer(me, game.players["b"], me.card(retrieval), who="a", card_i=retrieval)
    assert fire in me.hand
    assert dce in me.discard


STELLAR = (
    "When you play this Pokémon from your hand onto your Bench, you may search your deck "
    "for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward."
)
HYPN = "Both this Pokémon and the Defending Pokémon are now Asleep."
PENNY = "Put 1 of your Basic Pokémon and all attached cards into your hand."
CATCHER = (
    "You can use this card only if you have more Prize cards remaining than your opponent.\n\n"
    "Switch in 1 of your opponent's Benched Pokémon to the Active Spot."
)


def test_jirachi_ex_prints_parse():
    card = fallback_named("Jirachi-EX")
    assert card.text == STELLAR or any(abi.text == STELLAR for abi in card.abilities)
    assert card.types == ["Metal"]
    assert card.hp == 90
    guidance = parse_ability_effects(STELLAR)
    assert guidance[0]["kind"] == "search_supporter_on_bench"
    strike = parse_effects(HYPN, "60")
    assert any(e.get("kind") == "status" and e.get("status") == "asleep" and e.get("target") != "self" for e in strike)
    assert any(e.get("kind") == "status" and e.get("status") == "asleep" and e.get("target") == "self" for e in strike)
    assert {"kind": "return_pokemon_to_hand", "basic_only": True, "attachments": "hand"} in parse_trainer_effects(PENNY)
    assert any(e.get("kind") == "force_opponent_active" for e in parse_trainer_effects(CATCHER))


def test_hoopa_searches_two_dual_types_then_jirachi():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    spare = _idx(me, "Jirachi-EX")
    package = [
        spare,
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Latios-EX"),
    ]
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = []
    me.hand = [hoopa]
    me.deck = package + [i for i in range(len(me.cards)) if i not in {kecleon, hoopa, *package}]
    me.discard = []
    game._play_basics(me)
    found = {me.card(i).name for i in me.hand}
    assert any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.bench)
    assert "Jirachi-EX" not in found
    assert len({"M Gardevoir-EX", "M Steelix-EX", "Volcanion-EX", "M Latios-EX"} & found) == 2
    assert game.events.get("scoundrel_ring") == 3
    assert game.events.get("stellar_guidance") == 1


def test_penny_replays_hoopa_and_searches_again():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    penny = _idx(me, "Arven")
    me.cards[penny] = fallback_named("Penny")
    exes = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
        _idx(me, "M Manectric-EX"),
        _idx(me, "M Latios-EX"),
    ]
    jirachi = _idx(me, "Jirachi-EX")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = []
    me.hand = [hoopa, penny]
    me.deck = exes + [
        i for i in range(len(me.cards)) if i not in {kecleon, hoopa, penny, jirachi, *exes}
    ]
    me.discard = [jirachi]
    game._play_basics(me)
    assert game.events.get("scoundrel_ring") == 3
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.bench)
    game._play_trainers(me, game.players["b"], "a")
    assert hoopa in me.hand
    assert not any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.in_play())
    game._play_basics(me)
    assert game.events.get("scoundrel_ring") == 6
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.bench)


def test_jirachi_from_hand_searches_penny_for_the_board():
    deck = build_fallback_deck(
        ["Kecleon", "Hoopa-EX", "Jirachi-EX", "Penny", "Arven", "Double Colorless Energy"] + ["Psychic Energy"] * 54
    )
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 4 + ["Psychic Energy"] * 55)
    game = Game(
        deck,
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(3),
    )
    me = game.players["a"]
    foe_p = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    arven = _idx(me, "Arven")
    ex = _idx(me, "Hoopa-EX")  # only one; deck still needs an EX for the penny target after Hoopa is out
    # A second EX so Penny's replay line is live while Jirachi chooses.
    spare = _idx(me, "Psychic Energy")
    me.cards[spare] = fallback_named("Volcanion-EX")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [jirachi]
    me.deck = [penny, arven, spare]
    me.discard = []
    foe_p.active = Pokemon(card_i=_idx(foe_p, "Starly"), played_turn=0)
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.bench)
    assert penny in me.hand
    assert game.events.get("stellar_guidance") == 1
    assert (me.active.status & ST_ASLEEP) == 0


def test_hypnostrike_sleeps_both_pokemon():
    deck = build_fallback_deck(["Jirachi-EX", "Metal Energy"] + ["Psychic Energy"] * 58)
    foe = build_fallback_deck(["Starly"] + ["Hop"] * 59)
    game = Game(
        deck,
        foe,
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(5),
    )
    me = game.players["a"]
    foe_p = game.players["b"]
    jirachi = _idx(me, "Jirachi-EX")
    energy = [_idx(me, "Metal Energy"), _idx(me, "Psychic Energy"), _idx(me, "Psychic Energy", 1)]
    me.active = Pokemon(card_i=jirachi, energy=energy, played_turn=0)
    me.hand = []
    me.bench = []
    foe_p.active = Pokemon(card_i=_idx(foe_p, "Starly"), played_turn=0)
    game._attack(me, foe_p, "a")
    assert me.active.status & ST_ASLEEP
    assert foe_p.active.status & ST_ASLEEP


PRISM = (
    "As long as this card is attached to a Pokémon, it provides {C} Energy.\n\n"
    "If this card is attached to a Basic Pokémon, this card provides every type of Energy "
    "but provides only 1 Energy at a time."
)


def test_prism_energy_is_every_type_on_a_basic():
    prism = fallback_named("Prism Energy")
    assert prism.text == PRISM
    spec = next(e for e in parse_energy_effects(prism.text) if e["kind"] == "provides_any_when")
    assert spec["count"] == 1
    assert spec["basic_only"] is True
    assert energy_provided(prism, host=fallback_named("Kecleon")) == ["Any"]
    assert energy_provided(prism, host=fallback_named("Druddigon")) == ["Any"]
    assert energy_provided(prism, host=fallback_named("Fezandipiti ex")) == ["Any"]
    assert energy_provided(prism, host=fallback_named("M Gardevoir-EX")) == ["Colorless"]
    assert can_pay_energy(["Any"], ["Fire"])
    assert can_pay_energy(["Any"], ["Water"])
    assert not can_pay_energy(["Colorless"], ["Fire"])


def test_teammates_can_find_prism_energy():
    game = _game()
    me = game.players["a"]
    me.hand = []
    prefer = game._kecleon_teammates_prefer(me)
    assert prefer.index("Double Colorless Energy") < prefer.index("Prism Energy")
    assert prefer.index("Prism Energy") < prefer.index("Latias ex")


def test_prism_attaches_to_the_basic_fighter_that_needs_the_type():
    deck = build_fallback_deck(
        ["Druddigon", "Kecleon", "Kecleon", "Double Colorless Energy", "Fire Energy"]
        + ["Psychic Energy"] * 3
        + ["Hop"] * 52
    )
    game = Game(
        deck,
        build_fallback_deck(["Starly"] + ["Hop"] * 59),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("balanced"),
        Random(1),
    )
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    druddigon = _idx(me, "Druddigon")
    dce = _idx(me, "Double Colorless Energy")
    fire = _idx(me, "Fire Energy")
    psychic = _idx(me, "Psychic Energy")
    me.cards[psychic] = fallback_named("Prism Energy")
    prism = psychic
    me.active = Pokemon(card_i=druddigon, played_turn=0)
    me.bench = [Pokemon(card_i=kecleon, energy=[dce], played_turn=0)]
    me.hand = [prism, fire]
    me.deck = [i for i in range(len(me.cards)) if i not in me.hand and i != kecleon and i != druddigon and i != dce]
    strat = StrategySpec.from_dict("kecleon")
    assert me.card(game._kecleon_energy_target(me).card_i).name == "Druddigon"
    assert game._choose_energy_card(me, me.active, strat) == fire

    me.hand = [prism, _idx(me, "Psychic Energy", 1)]
    assert game._choose_energy_card(me, me.active, strat) == prism
    game._attach_energy(me, "a")
    assert me.active.energy == [prism]
    assert energy_provided(me.card(prism), host=me.card(druddigon)) == ["Any"]
    assert game.events.get("prism_any_a") == 1
    shred = next(atk for atk in me.card(druddigon).attacks if atk.name == "Shred")
    assert can_pay_energy(game._energy_pool(me, me.active), shred.cost)

    unpaid = Pokemon(card_i=_idx(me, "Kecleon", 1), played_turn=0)
    me.active = unpaid
    me.bench = []
    me.energy_attached = False
    me.hand = [dce, prism]
    assert game._choose_energy_card(me, unpaid, strat) == dce


def test_kecleon_attaches_counter_energy_before_prism_when_counter_pays_whip():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    prism = _idx(me, "Prism Energy")
    counter = _idx(me, "Twin Energy")
    me.cards[counter] = fallback_named("Counter Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = [prism, counter]
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, prism, counter}]
    foe.prizes = list(foe.prizes)[: max(0, len(me.prizes) - 1)]
    strat = StrategySpec.from_dict("kecleon")
    assert game._prizes_behind(me)
    assert game._choose_energy_card(me, me.active, strat) == counter
    game._attach_energy(me, "a")
    whip = next(atk for atk in me.card(kecleon).attacks if atk.name == "Colorful Whip")
    assert can_pay_energy(game._energy_pool(me, me.active), game._attack_cost(me, me.active, whip))
    assert counter in me.active.energy
    assert prism in me.hand


def test_second_counter_catcher_leaves_the_last_counter_gain():
    from data.lab.kecleon_greedy import _leave_last_counter_gain

    assert _leave_last_counter_gain("Counter Catcher", 2, "Counter Gain", 1)
    assert not _leave_last_counter_gain("Counter Catcher", 2, "Energy Loto", 3)
    assert not _leave_last_counter_gain("Counter Catcher", 1, "Counter Gain", 2)
    assert not _leave_last_counter_gain("Penny", 2, "Counter Gain", 1)


def test_penny_and_jirachi_stop_at_two_copies():
    from data.lab.kecleon_greedy import INCOMING, _copy_cap

    assert _copy_cap("Penny") == 2
    assert _copy_cap("Jirachi-EX") == 2
    assert _copy_cap("Counter Catcher") == 4
    assert _copy_cap("Prism Energy") == 4
    assert INCOMING[-2:] == ("Prism Energy", "Scoop Up Cyclone")
    assert _copy_cap("Scoop Up Cyclone") == 1


CYCLONE = (
    "You can't have more than 1 ACE SPEC card in your deck.\n\n"
    "Put 1 of your Pokémon and all attached cards into your hand."
)


def test_scoop_up_cyclone_sentence_returns_any_pokemon_with_attachments():
    card = fallback_named("Scoop Up Cyclone")
    assert card.catalog_id == "sv06-162"
    assert card.trainer_kind == "item"
    assert card.text == CYCLONE
    assert "ace spec" in [trait.lower() for trait in card.traits]
    assert parse_trainer_effects(CYCLONE) == [
        {"kind": "return_pokemon_to_hand", "attachments": "hand"}
    ]
    assert parse_trainer_effects(PENNY) == [
        {"kind": "return_pokemon_to_hand", "basic_only": True, "attachments": "hand"}
    ]
    plasma = "Put 1 of your Pokémon and all cards attached to it into your hand."
    assert all(effect.get("kind") != "return_pokemon_to_hand" for effect in parse_trainer_effects(plasma))


STELLAR = (
    "When you play this Pokémon from your hand onto your Bench, you may search your deck "
    "for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward."
)


def test_scoop_up_cyclone_returns_hoopa_while_the_deck_has_another_ex():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    mega = _idx(me, "M Gardevoir-EX")
    jirachi = _idx(me, "Jirachi-EX")
    cyclone = _idx(me, "Special Charge")
    me.cards[cyclone] = fallback_named("Scoop Up Cyclone")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [
        Pokemon(card_i=hoopa, played_turn=0),
        Pokemon(card_i=jirachi, played_turn=0),
        Pokemon(card_i=mega, played_turn=0, damage=40),
    ]
    me.hand = [cyclone]
    used = {kecleon, hoopa, mega, jirachi, cyclone}
    me.deck = [i for i in range(len(me.cards)) if i not in used]
    me.discard = []
    game._play_trainers(me, game.players["b"], "a")
    assert hoopa in me.hand
    assert cyclone in me.discard
    assert any(me.card(mon.card_i).name == "M Gardevoir-EX" for mon in me.in_play())
    assert any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.in_play())
    assert game.events.get("bounce_a:Scoop Up Cyclone") == 1


def test_scoop_up_cyclone_returns_jirachi_and_searches_a_supporter():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    jirachi = _idx(me, "Jirachi-EX")
    assert me.cards[jirachi].abilities[0].text == STELLAR
    mega = _idx(me, "M Gardevoir-EX")
    energy = _idx(me, "Psychic Energy")
    cyclone = _idx(me, "Special Charge")
    me.cards[cyclone] = fallback_named("Scoop Up Cyclone")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [
        Pokemon(card_i=jirachi, played_turn=0),
        Pokemon(card_i=mega, played_turn=0, damage=30, energy=[energy]),
    ]
    me.hand = [cyclone]
    used = {kecleon, jirachi, mega, energy, cyclone}
    me.deck = [i for i in range(len(me.cards)) if i not in used]
    me.discard = []
    assert any(me.card(i).is_supporter for i in me.deck)
    game._play_trainers(me, game.players["b"], "a")
    assert jirachi in me.hand
    gardevoir = next(mon for mon in me.in_play() if me.card(mon.card_i).name == "M Gardevoir-EX")
    assert energy in gardevoir.energy
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.in_play())
    assert any(me.card(i).is_supporter for i in me.hand)
    assert game.events.get("stellar_guidance_a") == 1
    assert cyclone in me.discard


def test_scoop_up_cyclone_returns_a_damaged_mega_and_its_energy():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    mega = _idx(me, "M Gardevoir-EX")
    energy = _idx(me, "Psychic Energy")
    cyclone = _idx(me, "Special Charge")
    me.cards[cyclone] = fallback_named("Scoop Up Cyclone")
    me.active = Pokemon(card_i=kecleon, played_turn=0, damage=10)
    me.bench = [Pokemon(card_i=mega, played_turn=0, damage=30, energy=[energy])]
    me.hand = [cyclone]
    used = {kecleon, mega, energy, cyclone}
    me.deck = [i for i in range(len(me.cards)) if i not in used and me.card(i).name != "Hoopa-EX"]
    me.discard = []
    game._play_trainers(me, game.players["b"], "a")
    assert mega in me.hand
    assert energy in me.hand
    assert kecleon == me.active.card_i
    assert cyclone in me.discard
    assert game.events.get("bounce_a:Scoop Up Cyclone") == 1


def test_second_penny_stops_when_its_best_cut_is_below_one_penny():
    from data.lab.kecleon_greedy import _leave_negative_second_penny

    assert _leave_negative_second_penny("Penny", 2, -0.0032)
    assert not _leave_negative_second_penny("Penny", 2, 0.001)
    assert not _leave_negative_second_penny("Penny", 2, 0.0)
    assert not _leave_negative_second_penny("Penny", 1, -0.01)
    assert not _leave_negative_second_penny("Jirachi-EX", 2, -0.01)


def test_wrong_kecleon_prints_keep_appletun_off_energy_loto():
    """sv08-140 is Appletun. A real Appletun must keep that picture."""
    from app.catalog import fill_missing_card_image

    loto = fill_missing_card_image(
        {
            "name": "Energy Loto",
            "catalog_id": "sv08-140",
            "image": "https://assets.tcgdex.net/en/sv/sv08/140/low.webp",
        }
    )
    assert loto["catalog_id"] == "swsh10-140"
    assert loto["image"] == "https://assets.tcgdex.net/en/swsh/swsh10/140/low.webp"
    apple = fill_missing_card_image(
        {
            "name": "Appletun",
            "catalog_id": "sv08-140",
            "image": "https://assets.tcgdex.net/en/sv/sv08/140/low.webp",
        }
    )
    assert apple["catalog_id"] == "sv08-140"
    assert apple["image"] == "https://assets.tcgdex.net/en/sv/sv08/140/low.webp"
    kecleon = fill_missing_card_image(
        {
            "name": "Kecleon",
            "catalog_id": "me6-83",
            "image": "https://assets.tcgdex.net/en/me/me6/83/low.webp",
        }
    )
    assert kecleon["catalog_id"] == "me06-083"
    assert "me06/083" in kecleon["image"]
    druddigon = fill_missing_card_image(
        {"name": "Druddigon", "catalog_id": "rsv10pt5-71", "image": None}
    )
    assert druddigon["catalog_id"] == "sv10.5w-071"
    assert "sv10.5w/071" in druddigon["image"]


def test_scoop_up_net_art_repairs_saved_card_without_remapping_victini():
    from app.catalog import fill_missing_card_image

    old_art = "https://assets.tcgdex.net/en/swsh/swsh5/165/low.webp"
    net = fill_missing_card_image({"name": "Scoop Up Net", "catalog_id": "swsh5-165", "image": old_art})
    assert net["catalog_id"] == "swsh2-165"
    assert net["image"] == "https://assets.tcgdex.net/en/swsh/swsh2/165/low.webp"
    assert fill_missing_card_image({**net, "image": old_art}) == net
    victini = {"name": "Victini VMAX", "catalog_id": "swsh5-165", "image": old_art}
    assert fill_missing_card_image(victini) == victini


def test_existing_kecleon_seed_updates_to_the_new_lock(tmp_path, monkeypatch):
    monkeypatch.setattr("app.db.DB_PATH", tmp_path / "app.db")
    from app.db import connect, get_deck, init_db

    init_db()
    old_names = [name for name in _PRE_BRACE_NAMES if name != "Twin Energy"]
    old_names.extend(["Counter Energy"] * 3 + ["Fire Energy"])
    old_cards = [card.to_dict() for card in build_fallback_deck(old_names)]
    with connect() as conn:
        conn.execute("UPDATE decks SET cards_json=? WHERE id='seed-kecleon'", (json.dumps(old_cards),))
    init_db()
    assert get_deck("seed-kecleon")["cards"] == [card.to_dict() for card in build_kecleon_deck()]


def test_existing_kecleon_seed_replaces_wrong_art(tmp_path, monkeypatch):
    monkeypatch.setattr("app.db.DB_PATH", tmp_path / "app.db")
    from app.db import connect, init_db

    init_db()
    with connect() as conn:
        raw = conn.execute("SELECT cards_json FROM decks WHERE id='seed-kecleon'").fetchone()["cards_json"]
        cards = json.loads(raw)
        for card in cards:
            if card.get("name") == "Kecleon":
                card["catalog_id"] = "me6-83"
                card["image"] = "https://assets.tcgdex.net/en/me/me6/83/low.webp"
            elif card.get("name") == "Luxury Ball":
                card["catalog_id"] = "dp7-00"
                card["image"] = None
            elif card.get("name") == "Colress's Tenacity":
                card["catalog_id"] = "sv01-084"
                card["image"] = "https://assets.tcgdex.net/en/sv/sv01/084/low.webp"
            elif card.get("name") == "Scoop Up Net":
                card["catalog_id"] = "swsh5-165"
                card["image"] = "https://assets.tcgdex.net/en/swsh/swsh5/165/low.webp"
        conn.execute(
            "UPDATE decks SET cards_json=? WHERE id='seed-kecleon'",
            (json.dumps(cards),),
        )
    init_db()
    with connect() as conn:
        stored = json.loads(
            conn.execute("SELECT cards_json FROM decks WHERE id='seed-kecleon'").fetchone()["cards_json"]
        )
    kecleon = next(c for c in stored if c.get("name") == "Kecleon")
    luxury = next(c for c in stored if c.get("name") == "Luxury Ball")
    colress = next(c for c in stored if c.get("name") == "Colress's Tenacity")
    net = next(c for c in stored if c.get("name") == "Scoop Up Net")
    assert kecleon["catalog_id"] == "me06-083"
    assert "me06/083" in kecleon["image"]
    assert "Colorful Whip" in kecleon["attacks"][0]["name"]
    assert luxury["catalog_id"] == "dp7-86"
    assert "dp/dp7/86" in luxury["image"]
    assert not any(c.get("name") == "Druddigon" for c in stored)
    assert colress["catalog_id"] == "sv06.5-057"
    assert "sv06.5/057" in colress["image"]
    assert "sv01/084" not in colress["image"]
    assert net["catalog_id"] == "swsh2-165"
    assert net["image"] == fallback_named("Scoop Up Net").image


def _doll_game():
    return Game(
        build_kecleon_deck(),
        build_doll_deck(),
        standard_60_rules(),
        StrategySpec.from_dict("kecleon"),
        StrategySpec.from_dict("doll"),
        Random(1),
    )


def _first_idx(player, name):
    return next(i for i, card in enumerate(player.cards) if card.name == name)


def _script_board(player, active, hand, energy=None):
    used = {active, *hand, *(energy or [])}
    player.active = Pokemon(card_i=active, energy=list(energy or []), played_turn=0)
    player.bench = []
    player.hand = list(hand)
    player.discard = []
    player.prizes = [i for i in player.prizes if i not in used]
    parked = set(player.prizes)
    player.deck = [i for i in range(len(player.cards)) if i not in used and i not in parked]


def test_doll_hold_skips_cards_when_whip_already_kos():
    game = _doll_game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    dce = _first_idx(me, "Double Colorless Energy")
    hoopa = _first_idx(me, "Hoopa-EX")
    arven = _first_idx(me, "Arven")
    volcanion = _first_idx(me, "Volcanion-EX")
    _script_board(me, kecleon, [hoopa, arven, volcanion], energy=[dce])
    doll = _first_idx(foe, "Lillie's Poké Doll")
    _script_board(foe, doll, [])
    assert game._kecleon_doll_hold_plays(me)
    game._play_basics(me)
    game._play_trainers(me, foe, "a")
    assert me.hand == [hoopa, arven, volcanion]
    assert me.bench == []
    assert game.events["doll_hold"] == 1
    game._attack(me, foe, "a")
    assert foe.active is None or foe.active.card_i != doll or foe.active.damage >= 30


def test_doll_hold_waits_when_the_doll_is_not_in_range():
    game = _doll_game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    dce = _first_idx(me, "Double Colorless Energy")
    hoopa = _first_idx(me, "Hoopa-EX")
    arven = _first_idx(me, "Arven")
    _script_board(me, kecleon, [hoopa, arven], energy=[dce])
    snorlax = _first_idx(foe, "Snorlax Doll")
    _script_board(foe, snorlax, [])
    assert not game._kecleon_doll_hold_plays(me)
    game._play_basics(me)
    assert hoopa not in me.hand


def test_doll_hold_waits_until_whip_can_be_paid():
    game = _doll_game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    hoopa = _first_idx(me, "Hoopa-EX")
    arven = _first_idx(me, "Arven")
    _script_board(me, kecleon, [hoopa, arven])
    doll = _first_idx(foe, "Lillie's Poké Doll")
    _script_board(foe, doll, [])
    assert not game._kecleon_doll_hold_plays(me)
    game._play_basics(me)
    assert hoopa not in me.hand


NET = (
    "Put 1 of your Pokémon that isn't a Pokémon V or a Pokémon-GX into your hand. "
    "(Discard all attached cards.)"
)


def test_scoop_up_net_sentence_discards_attachments_and_skips_v_and_gx():
    card = fallback_named("Scoop Up Net")
    assert card.trainer_kind == "item"
    assert card.text == NET
    assert "ace spec" not in [trait.lower() for trait in card.traits]
    assert parse_trainer_effects(NET) == [
        {"kind": "scoop_non_v_gx_to_hand", "discard_attached": True}
    ]
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    energy = _idx(me, "Psychic Energy")
    raikou = _idx(me, "Latias ex")
    gx = _idx(me, "Fezandipiti ex")
    me.cards[raikou] = fallback_named("Raikou V")
    me.cards[gx] = fallback_named("Electrode-GX")
    me.active = Pokemon(card_i=raikou, played_turn=0, energy=[energy])
    me.bench = [Pokemon(card_i=gx, played_turn=0)]
    me.hand = []
    me.deck = []
    me.discard = []
    game._scoop_up_net(me, "a")
    assert game.events.get("scoop_net_fail") == 1
    assert raikou not in me.hand
    assert gx not in me.hand
    assert energy in me.active.energy
    legal = kecleon
    scarf = _idx(me, "Rescue Scarf")
    me.active = Pokemon(card_i=legal, played_turn=0, energy=[energy], tool=scarf)
    me.bench = [Pokemon(card_i=raikou, played_turn=0)]
    game._scoop_up_net(me, "a")
    assert legal in me.hand
    assert energy in me.discard
    assert scarf in me.discard
    assert raikou not in me.hand
    assert any(me.card(mon.card_i).name == "Raikou V" for mon in me.in_play())
    vmax = replace(fallback_named("Raikou V"), name="Eternatus VMAX")
    me.cards[gx] = vmax
    me.active = Pokemon(card_i=legal, played_turn=0)
    me.bench = [Pokemon(card_i=gx, played_turn=0, energy=[energy])]
    me.hand = []
    me.discard = []
    assert not game._scoop_legal(vmax)
    game._scoop_up_net(me, "a")
    assert legal in me.hand
    assert gx not in me.hand


def test_kecleon_arven_finds_net_and_a_tool_then_bounces_hoopa():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    energy = _idx(me, "Prism Energy")
    arven = _idx(me, "Arven")
    net = _idx(me, "Scoop Up Net")
    scarf = _idx(me, "Rescue Scarf")
    mega = _idx(me, "M Gardevoir-EX")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0, energy=[energy])]
    me.hand = [arven]
    used = {kecleon, hoopa, energy, arven, net, scarf, mega}
    me.deck = [net, scarf, mega] + [i for i in range(len(me.cards)) if i not in used]
    me.discard = []
    assert game._kecleon_net_target(me) is me.bench[0]
    game._play_trainers(me, game.players["b"], "a")
    assert arven in me.discard
    assert net in me.discard
    assert hoopa in me.hand
    assert energy in me.discard
    assert me.supporter_used
    assert me.active is not None and me.active.tool is not None
    assert game._is_tool_card(me.card(me.active.tool))
    assert game.events.get("scoop_net") == 1
    assert game.events.get("arven") == 1
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.in_play())


def test_jirachi_searches_arven_ahead_of_penny_for_scoop_up_net():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = []
    used = {kecleon, hoopa}
    me.deck = [net] + [i for i in range(len(me.cards)) if i not in used and i != net]
    order = game._jirachi_supporter_prefer(me, game.players["b"])
    assert order.index("Arven") < order.index("Penny")


def test_kecleon_boss_pulls_game_closing_two_prizer_over_low_hp_one_prizer():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 4
    me.ko_since_opp_turn = True
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    teammates = _idx(me, "Teammates")
    # 7 distinct types in hand -> 210 Whip (KOs 210 HP Fezandipiti ex and 70 HP Kecleon).
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, teammates, *fuel], energy=[dce])
    foe.cards[0] = fallback_named("M Tyranitar-EX")  # 240 HP (not in 210 Whip range)
    foe.cards[1] = fallback_named("Kecleon")  # 70 HP, 1 prize
    foe.cards[2] = fallback_named("Fezandipiti ex")  # 210 HP, 2 prizes (closes game from 4 prizes)
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0), Pokemon(card_i=2, played_turn=0)]
    game._play_trainers(me, foe, "a")
    assert boss in me.discard
    assert teammates in me.hand
    assert foe.active is not None and foe.card(foe.active.card_i).name == "Fezandipiti ex"


def test_kecleon_boss_holds_when_no_prize_upgrade_exists():
    game = _doll_game()
    game.turn = 3
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    # 1 type in hand -> 30 Whip (cannot KO 70 HP bench Sableye; Doll is 0 prizes).
    hoopa = _idx(me, "Hoopa-EX")
    _script_board(me, kecleon, [boss, hoopa], energy=[dce])
    doll_a = _first_idx(foe, "Lillie's Poké Doll")
    doll_b = next(i for i, c in enumerate(foe.cards) if c.name == "Lillie's Poké Doll" and i != doll_a)
    sableye = _first_idx(foe, "Sableye")
    foe.active = Pokemon(card_i=doll_a, played_turn=0)
    foe.bench = [Pokemon(card_i=doll_b, played_turn=0), Pokemon(card_i=sableye, played_turn=0)]
    assert game._kecleon_gust_plan(me, foe) is None
    assert game._kecleon_trainer_score(me, foe, me.card(boss)) < 0


def test_kecleon_doll_hold_allows_boss_past_zero_prize_doll():
    game = _doll_game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    dce = _first_idx(me, "Double Colorless Energy")
    boss = _first_idx(me, "Boss's Orders")
    arven = _first_idx(me, "Arven")
    fuel = [_first_idx(me, "M Gardevoir-EX"), _first_idx(me, "M Steelix-EX")]  # 4 types -> 120 Whip
    _script_board(me, kecleon, [boss, arven, *fuel], energy=[dce])
    doll = _first_idx(foe, "Lillie's Poké Doll")
    sableye = _first_idx(foe, "Sableye")
    _script_board(foe, doll, [])
    foe.bench = [Pokemon(card_i=sableye, played_turn=0)]
    assert game._kecleon_doll_hold_plays(me)
    game._play_trainers(me, foe, "a")
    assert boss in me.discard
    assert arven in me.hand
    assert foe.active is not None and foe.card(foe.active.card_i).name == "Sableye"


def test_kecleon_boss_follows_a_low_hp_kecleon_that_stays_to_whip():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 4
    kecleon = _idx(me, "Kecleon")
    bench_kecleon = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    boss = _idx(me, "Boss's Orders")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, *fuel], energy=[dce, prism])
    me.active.damage = 60  # 30 HP left, and two Energy pay the retreat cost of 2.
    me.bench = [Pokemon(card_i=bench_kecleon, played_turn=0)]
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    # The Benched Kecleon cannot Whip, so the charged Active stays and Boss's
    # Orders can pull the closing Fezandipiti ex.
    assert game._kecleon_low_hp_bench_slot(me) is None
    assert game._kecleon_gust_plan(me, foe) is not None
    game._play_trainers(me, foe, "a")
    assert boss in me.discard
    assert foe.active is not None and foe.card(foe.active.card_i).name == "Fezandipiti ex"


def test_kecleon_boss_waits_when_a_low_hp_kecleon_retreats_into_an_unpaid_bench():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 4
    kecleon = _idx(me, "Kecleon")
    bench_kecleon = _idx(me, "Kecleon", skip=1)
    latias = _idx(me, "Latias ex")
    boss = _idx(me, "Boss's Orders")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, *fuel])
    me.active.damage = 60
    me.bench = [Pokemon(card_i=bench_kecleon, played_turn=0), Pokemon(card_i=latias, played_turn=0)]
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    assert game._retreat_cost(me, me.active) == 0
    assert game._kecleon_low_hp_bench_slot(me) is me.bench[0]
    assert game._kecleon_gust_plan(me, foe) is None
    game._play_trainers(me, foe, "a")
    assert boss in me.hand
    assert foe.active is not None and foe.card(foe.active.card_i).name == "M Tyranitar-EX"


def test_kecleon_net_takes_a_damaged_basic_after_the_supporter_is_spent():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0, damage=40)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = [penny, net]
    me.supporter_used = True
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, bench, penny, net}]
    assert game._kecleon_net_target(me) is me.active
    me.supporter_used = False
    assert game._kecleon_net_target(me) is None


def test_kecleon_net_keeps_the_paid_active_when_the_bench_cannot_attack():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0, damage=40, energy=[dce])
    me.bench = [Pokemon(card_i=bench, played_turn=0, damage=10)]
    psychic = _idx(me, "Psychic Energy")
    me.hand = [penny, net, psychic]
    me.supporter_used = True
    me.energy_attached = False
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, bench, dce, penny, net, psychic}]
    # Net would discard Double Colorless Energy. One Psychic Energy in hand
    # cannot pay Colorful Whip after that discard.
    assert game._kecleon_net_target(me) is me.bench[0]


def test_kecleon_net_can_lift_an_unpaid_active_onto_a_paid_bench_kecleon():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Fezandipiti ex")
    bench = _idx(me, "Kecleon")
    psychic = _idx(me, "Psychic Energy")
    dce = _idx(me, "Double Colorless Energy")
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=active, played_turn=0, damage=40, energy=[psychic])
    me.bench = [Pokemon(card_i=bench, played_turn=0, energy=[dce])]
    me.hand = [penny, net]
    me.supporter_used = True
    me.deck = [i for i in range(len(me.cards)) if i not in {active, bench, psychic, dce, penny, net}]
    # Retreat is already paid, so Kecleon comes in without discarding its Energy.
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_net_target(me) is not me.active

    me.active.energy = []
    assert not game._kecleon_can_retreat(me)
    assert game._kecleon_net_target(me) is me.active
    game._forced_bounce_target = me.active
    game._scoop_up_net(me, "a")
    game._forced_bounce_target = None
    assert me.active is not None and me.card(me.active.card_i).name == "Kecleon"
    assert dce in me.active.energy


def test_kecleon_net_promotes_the_paid_benched_kecleon():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Fezandipiti ex")
    unpaid = _idx(me, "Kecleon")
    paid = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, played_turn=0, damage=40)
    me.bench = [
        Pokemon(card_i=unpaid, played_turn=0),
        Pokemon(card_i=paid, played_turn=0, energy=[dce]),
    ]
    me.hand = []
    me.supporter_used = True
    me.deck = [i for i in range(len(me.cards)) if i not in {active, unpaid, paid, dce}]
    game._forced_bounce_target = me.active
    game._scoop_up_net(me, "a")
    game._forced_bounce_target = None
    assert me.active is not None and me.active.card_i == paid
    assert dce in me.active.energy


def test_kecleon_teammates_can_search_scoop_up_net():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    teammates = _idx(me, "Teammates")
    net = _idx(me, "Scoop Up Net")
    dce = _idx(me, "Double Colorless Energy")
    twin = _idx(me, "Twin Energy")
    prism = _idx(me, "Prism Energy")
    latias = _idx(me, "Latias ex")
    jirachi = _idx(me, "Jirachi-EX")
    me.active = Pokemon(card_i=kecleon, energy=[dce], played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [teammates, latias, jirachi]
    me.discard = []
    used = {kecleon, hoopa, teammates, latias, jirachi, dce}
    me.deck = [i for i in range(len(me.cards)) if i not in used]
    me.ko_since_opp_turn = True
    assert net in me.deck
    assert twin in me.deck and prism in me.deck
    assert "Scoop Up Net" in game._kecleon_teammates_prefer(me)
    game._search_if_ko_last_turn(me, teammates, 2)
    assert net in me.hand


def test_kecleon_boss_counts_types_still_in_hand_after_basics_leave():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 5
    kecleon = _idx(me, "Kecleon")
    bench_slot = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    # Only one type stays in hand once the extra Kecleon is benched. 30 Whip
    # does not Knock Out the 70 HP bench Kecleon, so Boss's Orders stays.
    spare = _idx(me, "Kecleon", skip=2)
    _script_board(me, kecleon, [boss, spare], energy=[dce])
    me.bench = [Pokemon(card_i=bench_slot, played_turn=0)]
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Kecleon")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    assert game._kecleon_types_left_in_hand(me) == 1
    assert game._kecleon_gust_plan(me, foe) is None
    game._play_trainers(me, foe, "a")
    assert boss in me.hand


def test_kecleon_types_keep_the_extra_kecleon_past_the_play_cap():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    extra_a = _idx(me, "Kecleon", skip=1)
    extra_b = _idx(me, "Kecleon", skip=2)
    volcanion = _idx(me, "Volcanion-EX")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = []
    me.hand = [extra_a, extra_b, volcanion]
    # One Kecleon benches. The second stays with Volcanion-EX, so Whip still
    # sees Colorless, Fire, and Water.
    assert game._kecleon_types_left_in_hand(me) == 3


def test_kecleon_types_follow_bench_order_when_one_slot_remains():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench_kecleon = _idx(me, "Kecleon", skip=1)
    fez = _idx(me, "Fezandipiti ex")
    latias = _idx(me, "Latias ex")
    bench_hoopa = _idx(me, "Hoopa-EX")
    hand_hoopa = _idx(me, "Hoopa-EX", skip=1)
    jirachi = _idx(me, "Jirachi-EX")
    steelix = _idx(me, "M Steelix-EX")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [
        Pokemon(card_i=bench_kecleon, played_turn=0),
        Pokemon(card_i=fez, played_turn=0),
        Pokemon(card_i=latias, played_turn=0),
        Pokemon(card_i=bench_hoopa, played_turn=0),
    ]
    # Hand order would bench Hoopa-EX first. Play order benches Jirachi-EX,
    # so Psychic stays in hand beside M Steelix-EX's Metal and Fighting.
    me.hand = [hand_hoopa, jirachi, steelix]
    assert game._kecleon_types_left_in_hand(me) == 3
    game._play_basics(me)
    left: set[str] = set()
    for card_i in me.hand:
        card = me.card(card_i)
        if card.is_pokemon:
            left.update(card.types or [])
    assert len(left) == 3


def test_kecleon_strikers_stay_on_fezandipiti_when_attach_misses_retreat():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    fez = _idx(me, "Fezandipiti ex")
    bench_kecleon = _idx(me, "Kecleon")
    prism = _idx(me, "Prism Energy")
    me.active = Pokemon(card_i=fez, played_turn=0)
    me.bench = [Pokemon(card_i=bench_kecleon, played_turn=0)]
    me.hand = [prism]
    me.energy_attached = False
    strikers = game._kecleon_strikers(me)
    assert len(strikers) == 1
    assert me.card(strikers[0].card_i).name == "Fezandipiti ex"


def test_kecleon_boss_sees_cruel_arrow_from_fezandipiti():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fez = _idx(me, "Fezandipiti ex")
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    boss = _idx(me, "Boss's Orders")
    me.active = Pokemon(card_i=fez, energy=[dce, prism], played_turn=0)
    me.bench = []
    me.hand = [boss]
    me.energy_attached = True
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Mewtwo")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    cruel = (
        "This attack does 100 damage to 1 of your opponent's Pokémon. "
        "(Don't apply Weakness and Resistance for Benched Pokémon.)"
    )
    assert fallback_named("Fezandipiti ex").attacks[0].text == cruel
    # 130 HP Mewtwo survives the Bench hit. Weakness on the Active Spot makes
    # Cruel Arrow 200, so Boss's Orders turns that into the Knock Out.
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None
    assert foe.card(plan[0].card_i).name == "Mewtwo"


def test_kecleon_boss_skips_a_cruel_arrow_bench_knock_out():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fez = _idx(me, "Fezandipiti ex")
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    boss = _idx(me, "Boss's Orders")
    me.active = Pokemon(card_i=fez, energy=[dce, prism], played_turn=0)
    me.bench = []
    me.hand = [boss]
    me.energy_attached = True
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Kecleon")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    # Active M Tyranitar-EX has 240 HP, so Cruel Arrow hits the 90 HP Bench
    # Kecleon. Boss's Orders would spend the Supporter on that same prize.
    assert game._kecleon_gust_plan(me, foe) is None
    game._play_trainers(me, foe, "a")
    assert boss in me.hand


def test_kecleon_jirachi_and_vs_seeker_fetch_boss_to_close_game():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 4
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    arven = _idx(me, "Arven")
    vs_seeker = _idx(me, "Special Charge")
    me.cards[vs_seeker] = fallback_named("VS Seeker")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [*fuel], energy=[dce])
    assert boss in me.deck
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    order = game._jirachi_supporter_prefer(me, foe)
    assert order[0] == "Boss's Orders"

    # Now put Boss's Orders and Arven in discard and test VS Seeker recovery.
    me.deck.remove(boss)
    if arven in me.deck:
        me.deck.remove(arven)
    me.discard = [arven, boss]
    me.hand.append(vs_seeker)
    assert game._kecleon_trainer_score(me, foe, me.card(vs_seeker)) > 40.0
    game._vs_seeker(me)
    assert boss in me.hand
    assert arven in me.discard


def test_doll_hold_keeps_hand_types_that_the_hold_will_not_bench():
    game = _doll_game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    extra = _idx(me, "Kecleon", skip=1)
    volcanion = _first_idx(me, "Volcanion-EX")
    dce = _first_idx(me, "Double Colorless Energy")
    _script_board(me, kecleon, [extra, volcanion], energy=[dce])
    foe.cards[0] = fallback_named("Sableye")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = []
    # Hold keeps the extra Kecleon in hand: Colorless, Fire, and Water. 90 Whip
    # Knocks Out 70 HP Sableye. Benching that Kecleon would leave 60.
    assert game._hand_pokemon_type_count(me) == 3
    assert game._kecleon_types_left_in_hand(me) == 2
    assert game._kecleon_doll_hold_plays(me)
    game._play_basics(me)
    assert extra in me.hand
    assert volcanion in me.hand


def test_kecleon_strikers_follow_a_low_hp_fezandipiti_retreat():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    fez = _idx(me, "Fezandipiti ex")
    hoopa = _idx(me, "Hoopa-EX")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=fez, energy=[dce], played_turn=0, damage=180)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = []
    strikers = game._kecleon_strikers(me)
    assert len(strikers) == 1
    assert me.card(strikers[0].card_i).name == "Hoopa-EX"


def test_kecleon_closing_boss_waits_for_scoop_up_net():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    me.prizes_taken = 4
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    net = _idx(me, "Scoop Up Net")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, net, *fuel], energy=[dce])
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.deck = [i for i in me.deck if i != hoopa]
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None and plan[3]
    assert game._kecleon_net_target(me) is me.bench[0]
    assert game._kecleon_trainer_score(me, foe, me.card(boss)) < game._kecleon_trainer_score(
        me, foe, me.card(net)
    )
    game._play_trainers(me, foe, "a")
    assert net in me.discard
    assert boss in me.discard
    assert me.discard.index(net) < me.discard.index(boss)


def test_kecleon_boss_does_not_count_asleep_mime_jr_as_a_knock_out():
    game = _doll_game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _first_idx(me, "Kecleon")
    dce = _first_idx(me, "Double Colorless Energy")
    boss = _first_idx(me, "Boss's Orders")
    fuel = [_first_idx(me, "M Gardevoir-EX"), _first_idx(me, "M Steelix-EX")]
    _script_board(me, kecleon, [boss, *fuel], energy=[dce])
    mime = _first_idx(foe, "Mime Jr.")
    sableye = _first_idx(foe, "Sableye")
    foe.cards[mime] = fallback_named("mime jr. col")
    foe.active = Pokemon(card_i=mime, played_turn=0, status=ST_ASLEEP)
    foe.bench = [Pokemon(card_i=sableye, played_turn=0)]
    remain = game._max_hp(foe, foe.active) - foe.active.damage
    assert remain == 30
    assert not game._kecleon_mon_can_ko(me, foe, me.active, remain, attach=False)
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None
    assert foe.card(plan[0].card_i).name == "Sableye"


def test_kecleon_boss_counts_life_dew_prize_cut():
    game = _doll_game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, *fuel], energy=[dce])
    sableye = _first_idx(foe, "Sableye")
    dew = _first_idx(foe, "Life Dew")
    fez = 0
    foe.cards[fez] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=sableye, played_turn=0, tool=dew)
    foe.bench = [Pokemon(card_i=fez, played_turn=0)]
    assert fallback_named("Life Dew").text == (
        "If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card."
    )
    assert game._kecleon_prizes_from_mon(foe, foe.active) == 0
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None
    assert foe.card(plan[0].card_i).name == "Fezandipiti ex"


def test_kecleon_net_keeps_an_unpaid_active_when_the_attach_pays_whip():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0, damage=40)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = [penny, net, dce]
    me.supporter_used = True
    me.energy_attached = False
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, bench, dce, penny, net}]
    # Trainers resolve before the attach. Returning this Active would leave an
    # unpaid Bench Kecleon, and Double Colorless Energy would have paid Whip.
    assert game._kecleon_net_target(me) is None


def test_kecleon_vs_seeker_fetches_boss_when_life_dew_cuts_the_active_prize():
    game = _doll_game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    arven = _idx(me, "Arven")
    vs_seeker = _idx(me, "Scoop Up Net")
    me.cards[vs_seeker] = fallback_named("VS Seeker")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [*fuel], energy=[dce])
    me.deck.remove(boss)
    if arven in me.deck:
        me.deck.remove(arven)
    me.discard = [arven, boss]
    me.hand.append(vs_seeker)
    sableye = _first_idx(foe, "Sableye")
    dew = _first_idx(foe, "Life Dew")
    fez = 0
    foe.cards[fez] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=sableye, played_turn=0, tool=dew)
    foe.bench = [Pokemon(card_i=fez, played_turn=0)]
    assert game._kecleon_prizes_from_mon(foe, foe.active) == 0
    game._vs_seeker(me)
    assert boss in me.hand
    assert arven in me.discard


def test_kecleon_boss_does_not_count_a_wave_veil_bench_snipe():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    fez = _idx(me, "Fezandipiti ex")
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    boss = _idx(me, "Boss's Orders")
    me.active = Pokemon(card_i=fez, energy=[dce, prism], played_turn=0)
    me.bench = []
    me.hand = [boss]
    me.energy_attached = True
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Kecleon")
    foe.cards[2] = fallback_named("Manaphy")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0), Pokemon(card_i=2, played_turn=0)]
    assert fallback_named("Manaphy").abilities[0].text == (
        "Prevent all damage done to your Benched Pokémon by attacks from "
        "your opponent's Pokémon."
    )
    strikers = game._kecleon_strikers(me)
    assert game._kecleon_snipe_prizes(me, foe, strikers, False, me.active) == 0
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None
    assert foe.card(plan[0].card_i).name == "Kecleon"


def test_kecleon_whip_plan_matches_combat_against_minimize():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    extra = _idx(me, "Kecleon", skip=1)
    hoopa = _idx(me, "Hoopa-EX")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, energy=[dce], played_turn=0)
    me.bench = []
    me.hand = [extra, hoopa]
    me.deck = [i for i in range(len(me.cards)) if i not in {kecleon, extra, hoopa, dce}]
    clefable = fallback_named("clefable clc")
    foe.cards[0] = clefable
    foe.active = Pokemon(card_i=0, played_turn=0, damage=10, reduce_damage_next_turn=20)
    whip = next(a for a in me.card(kecleon).attacks if a.name == "Colorful Whip")
    # Combat returns Whip damage before Minimize. Colorless and Psychic do 60
    # into 60 HP left, and the planner uses that same number.
    assert clefable.attacks[1].text == (
        "During your opponent's next turn, this Pokémon takes 20 less damage "
        "from attacks (after applying Weakness and Resistance)."
    )
    assert game._hand_pokemon_type_count(me) == 2
    assert game._raw_attack_damage(me, foe, me.active, whip) == 60
    remain = game._max_hp(foe, foe.active) - foe.active.damage
    assert remain == 60
    assert game._kecleon_mon_can_ko(me, foe, me.active, remain, attach=False, leave_basics=False)
    game._attack(me, foe, "a")
    assert foe.active is None or foe.active.damage >= 70


def test_kecleon_boss_does_not_wait_for_an_item_lock():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    dual = _idx(me, "Dual Ball")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, dual, *fuel], energy=[dce])
    foe.cards[0] = fallback_named("M Tyranitar-EX")
    foe.cards[1] = fallback_named("Kecleon")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    plan = game._kecleon_gust_plan(me, foe)
    assert plan is not None and not plan[3]
    me.item_lock = True
    assert not game._kecleon_wait_for_item_before_boss(me, foe)
    assert game._kecleon_trainer_score(me, foe, me.card(boss)) > 0
    game._play_trainers(me, foe, "a")
    assert boss in me.discard
    assert dual in me.hand
    assert foe.active is not None and foe.card(foe.active.card_i).name == "Kecleon"


def test_kecleon_net_returns_an_asleep_active_onto_a_paid_bench_attacker():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    dce_b = _idx(me, "Double Colorless Energy", skip=1)
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=active, played_turn=0, damage=40, energy=[dce], status=ST_ASLEEP)
    me.bench = [Pokemon(card_i=bench, played_turn=0, energy=[dce_b])]
    me.hand = [penny, net]
    me.supporter_used = True
    me.deck = [i for i in range(len(me.cards)) if i not in {active, bench, dce, dce_b, penny, net}]
    # Asleep cannot attack or retreat. Net can still bring up the paid Bench Kecleon.
    assert game._kecleon_net_target(me) is me.active
    me.active.status = ST_PARALYZED
    assert game._kecleon_net_target(me) is me.active


def test_kecleon_net_promotes_a_paid_fezandipiti_over_an_unpaid_kecleon():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    unpaid = _idx(me, "Kecleon", skip=1)
    fez = _idx(me, "Fezandipiti ex")
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    active_dce = _idx(me, "Double Colorless Energy", skip=1)
    penny = _idx(me, "Penny")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(
        card_i=active, played_turn=0, damage=40, energy=[active_dce], status=ST_ASLEEP
    )
    me.bench = [
        Pokemon(card_i=unpaid, played_turn=0),
        Pokemon(card_i=fez, played_turn=0, energy=[dce, prism]),
    ]
    me.hand = [penny, net]
    me.supporter_used = True
    me.deck = [
        i
        for i in range(len(me.cards))
        if i not in {active, unpaid, fez, dce, prism, active_dce, penny, net}
    ]
    assert game._kecleon_mon_paid_attack(me, me.bench[1])
    assert game._kecleon_net_target(me) is me.active
    game._forced_bounce_target = me.active
    game._scoop_up_net(me, "a")
    game._forced_bounce_target = None
    assert me.active is not None and me.active.card_i == fez


STRETCHER = "Put a Pokémon or a Basic Energy card from your discard pile into your hand."


def test_night_stretcher_sentence_takes_a_pokemon_or_basic_energy_and_skips_special_energy():
    card = fallback_named("Night Stretcher")
    assert card.trainer_kind == "item"
    assert card.text == STRETCHER
    assert parse_trainer_effects(STRETCHER) == [{"kind": "night_stretcher"}]
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    psychic = _idx(me, "Psychic Energy")
    dce = _idx(me, "Double Colorless Energy")
    twin = _idx(me, "Twin Energy")
    me.hand = []
    me.deck = []
    me.discard = [dce, twin, psychic, kecleon]
    game._night_stretcher(me, "a")
    assert kecleon in me.hand
    assert dce in me.discard
    assert twin in me.discard
    assert psychic in me.discard
    assert game.events.get("night_stretcher") == 1
    me.hand = []
    me.discard = [dce, psychic]
    game._night_stretcher(me, "a")
    assert psychic in me.hand
    assert dce in me.discard
    me.hand = []
    me.discard = [dce, twin]
    game._night_stretcher(me, "a")
    assert me.discard == [dce, twin]
    assert me.hand == []


def test_kecleon_plays_night_stretcher_from_the_printed_sentence():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    recovered = _idx(me, "Kecleon", skip=1)
    stretcher = _idx(me, "Night Stretcher")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [stretcher]
    me.discard = [recovered]
    me.deck = [i for i in range(len(me.cards)) if i not in {active, recovered, stretcher}]
    assert me.card(stretcher).text == STRETCHER
    game._play_trainers(me, foe, "a")
    assert stretcher in me.discard
    assert recovered in me.hand
    assert game.events.get("night_stretcher") == 1


def test_kecleon_arven_finds_night_stretcher_and_a_tool_then_recovers_kecleon():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    recovered = _idx(me, "Kecleon", skip=1)
    arven = _idx(me, "Arven")
    stretcher = _idx(me, "Night Stretcher")
    scarf = _idx(me, "Rescue Scarf")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [arven]
    me.discard = [recovered]
    used = {active, recovered, arven, stretcher, scarf, net}
    me.deck = [stretcher, scarf] + [i for i in range(len(me.cards)) if i not in used]
    assert net not in me.deck
    game._play_trainers(me, game.players["b"], "a")
    assert arven in me.discard
    assert stretcher in me.discard
    assert recovered in me.hand
    assert me.supporter_used
    assert me.active is not None and me.active.tool is not None
    assert game._is_tool_card(me.card(me.active.tool))
    assert game.events.get("night_stretcher") == 1
    assert game.events.get("arven") == 1


def test_night_stretcher_takes_kecleon_when_no_attacker_is_left():
    game = _game()
    me = game.players["a"]
    hoopa = _idx(me, "Hoopa-EX")
    kecleon = _idx(me, "Kecleon")
    latias = _idx(me, "Latias ex")
    me.active = Pokemon(card_i=hoopa, played_turn=0)
    me.bench = []
    me.hand = []
    me.discard = [latias, kecleon]
    assert game._kecleon_stretcher_choice(me) == kecleon
    game._night_stretcher(me, "a")
    assert kecleon in me.hand
    assert latias in me.discard


def test_night_stretcher_takes_latias_to_save_retreat_energy():
    game = _game()
    me = game.players["a"]
    hoopa = _idx(me, "Hoopa-EX")
    kecleon = _idx(me, "Kecleon")
    latias = _idx(me, "Latias ex")
    extra = _idx(me, "Kecleon", skip=1)
    me.active = Pokemon(card_i=hoopa, played_turn=0)
    me.bench = [Pokemon(card_i=kecleon, played_turn=0)]
    me.hand = []
    me.discard = [extra, latias, _idx(me, "Hoopa-EX", skip=1)]
    assert game._retreat_cost(me, me.active) > 0
    assert game._kecleon_needs_free_retreat(me)
    assert game._kecleon_stretcher_choice(me) == latias
    game._night_stretcher(me, "a")
    assert latias in me.hand
    assert extra in me.discard


def test_night_stretcher_drawn_by_flip_the_script_still_benches_hoopa():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    fez = _idx(me, "Fezandipiti ex")
    hoopa = _idx(me, "Hoopa-EX")
    hoopa_b = _idx(me, "Hoopa-EX", skip=1)
    stretcher = _idx(me, "Night Stretcher")
    filler = _idx(me, "Psychic Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=fez, played_turn=0)]
    me.hand = []
    me.discard = [hoopa, hoopa_b]
    me.ko_since_opp_turn = True
    blocked = {kecleon, fez, hoopa, hoopa_b, stretcher, filler, *me.prizes}
    rest = [i for i in range(len(me.cards)) if i not in blocked]
    # Draws pop the end of the deck. The opening draw takes filler, then Flip
    # the Script draws Night Stretcher.
    me.deck = rest + [stretcher, filler]
    foe.active = Pokemon(card_i=_idx(foe, "Starly"), played_turn=0)
    assert me.card(stretcher).text == STRETCHER
    game._take_turn("a")
    assert game.events.get("night_stretcher") == 1
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.in_play())
    assert hoopa not in me.hand and hoopa_b not in me.hand
    assert game.events.get("scoundrel_ring", 0) >= 1
    if any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.in_play()):
        assert me.supporter_used


def test_night_stretcher_takes_hoopa_so_scoundrel_ring_can_search_again():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    latias = _idx(me, "Latias ex")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=latias, played_turn=0)]
    me.hand = []
    me.discard = [hoopa, _idx(me, "Kecleon", skip=1)]
    assert game._kecleon_stretcher_choice(me) == hoopa
    game._night_stretcher(me, "a")
    assert hoopa in me.hand
    game._play_basics(me)
    assert any(me.card(mon.card_i).name == "Hoopa-EX" for mon in me.in_play())
    assert game.events.get("scoundrel_ring", 0) >= 1


def test_night_stretcher_takes_the_second_hoopa_while_the_first_is_in_play():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    latias = _idx(me, "Latias ex")
    hoopa_out = _idx(me, "Hoopa-EX")
    hoopa_ko = _idx(me, "Hoopa-EX", skip=1)
    extra = _idx(me, "Kecleon", skip=1)
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [
        Pokemon(card_i=latias, played_turn=0),
        Pokemon(card_i=hoopa_out, played_turn=0),
    ]
    me.hand = []
    me.discard = [extra, hoopa_ko]
    assert game._kecleon_stretcher_choice(me) == hoopa_ko
    game._night_stretcher(me, "a")
    assert hoopa_ko in me.hand
    assert extra in me.discard


def test_night_stretcher_is_not_urgent_when_the_bench_is_full():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    bench = [
        _idx(me, "Kecleon", skip=1),
        _idx(me, "Fezandipiti ex"),
        _idx(me, "Jirachi-EX"),
        _idx(me, "Latias ex"),
        _idx(me, "Fezandipiti ex", skip=1),
    ]
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [Pokemon(card_i=card_i, played_turn=0) for card_i in bench]
    me.hand = []
    me.discard = [hoopa]
    assert len(me.bench) == game._bench_limit(me)
    assert game._kecleon_stretcher_choice(me) == hoopa
    assert not game._kecleon_stretcher_urgent(me)


def test_jirachi_searches_arven_ahead_of_penny_for_night_stretcher():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    recovered = _idx(me, "Hoopa-EX")
    stretcher = _idx(me, "Night Stretcher")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = []
    me.discard = [recovered]
    used = {active, recovered, stretcher, net}
    me.deck = [stretcher] + [i for i in range(len(me.cards)) if i not in used]
    order = game._jirachi_supporter_prefer(me, game.players["b"])
    assert order.index("Arven") < order.index("Penny")


COLRESS_TENACITY = (
    "Search your deck for a Stadium card and an Energy card, reveal them, "
    "and put them into your hand. Then, shuffle your deck."
)


def test_colress_tenacity_sentence_searches_a_stadium_and_an_energy():
    card = fallback_named("Colress's Tenacity")
    assert card.is_supporter
    assert card.text == COLRESS_TENACITY
    assert parse_trainer_effects(COLRESS_TENACITY) == [{"kind": "search_stadium_and_energy"}]
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    dce = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = [colress]
    used = {kecleon, colress, zone, dce, prism}
    me.deck = [zone, prism, dce] + [i for i in range(len(me.cards)) if i not in used]
    game._play_trainers(me, game.players["b"], "a")
    assert colress in me.discard
    assert dce in me.hand
    assert prism not in me.hand
    assert zone in me.hand or (game.stadium_name or "") == "Neutralization Zone"
    assert game.events.get("colress") == 1
    assert game.events.get("colress_a") == 1
    game._play_trainers(me, game.players["b"], "a")
    assert (game.stadium_name or "") == "Neutralization Zone"


def test_boss_beats_colress_when_the_gust_raises_this_turns_prizes():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    foe.prizes_taken = 1
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    _script_board(me, kecleon, [boss, colress, *fuel], energy=[dce])
    me.deck = [zone] + [i for i in me.deck if i != zone]
    foe.cards[0] = fallback_named("Kecleon")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    assert game._kecleon_gust_plan(me, foe) is not None
    assert game._kecleon_gust_plan(me, foe)[3] is False
    assert game._kecleon_zone_missing(me)
    assert game._kecleon_trainer_score(me, foe, me.card(boss)) > game._kecleon_trainer_score(
        me, foe, me.card(colress)
    )
    game._play_trainers(me, foe, "a")
    assert boss in me.discard
    assert colress in me.hand
    assert foe.active is not None and foe.card(foe.active.card_i).name == "Fezandipiti ex"


def test_colress_tenacity_still_takes_double_colorless_when_one_copy_is_in_hand():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    attached = _idx(me, "Double Colorless Energy")
    held = _idx(me, "Double Colorless Energy", skip=1)
    deck_dce = _idx(me, "Double Colorless Energy", skip=2)
    twin = _idx(me, "Twin Energy")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    me.active = Pokemon(card_i=kecleon, played_turn=0, energy=[attached])
    me.hand = [colress, held]
    used = {kecleon, attached, held, deck_dce, twin, colress, zone}
    me.deck = [zone, deck_dce, twin] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_energy_search_needed(me)
    assert game._kecleon_zone_missing(me)
    game._play_trainers(me, game.players["b"], "a")
    assert colress in me.discard
    assert deck_dce in me.hand
    assert twin not in me.hand
    assert game.events.get("colress") == 1


def test_colress_tenacity_beats_arven_when_only_neutralization_zone_is_missing():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    dce = _idx(me, "Double Colorless Energy")
    colress = _idx(me, "Colress's Tenacity")
    arven = _idx(me, "Arven")
    zone = _idx(me, "Neutralization Zone")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0, energy=[dce])
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [colress, arven]
    used = {kecleon, hoopa, dce, colress, arven, zone, net}
    me.deck = [zone, net] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_energy_search_needed(me)
    assert game._kecleon_zone_missing(me)
    assert game._kecleon_net_target(me) is not None
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert arven in me.hand
    assert zone in me.hand or (game.stadium_name or "") == "Neutralization Zone"
    assert game.events.get("colress") == 1


def test_kecleon_plays_colress_tenacity_when_whip_has_no_energy():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    colress = _idx(me, "Colress's Tenacity")
    arven = _idx(me, "Arven")
    dce = _idx(me, "Double Colorless Energy")
    zone = _idx(me, "Neutralization Zone")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [colress, arven]
    used = {active, colress, arven, dce, zone}
    me.deck = [dce, zone] + [i for i in range(len(me.cards)) if i not in used]
    assert me.card(colress).text == COLRESS_TENACITY
    assert game._kecleon_trainer_score(me, foe, me.card(colress)) > game._kecleon_trainer_score(
        me, foe, me.card(arven)
    )
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert dce in me.hand
    assert zone in me.hand or (game.stadium_name or "") == "Neutralization Zone"
    assert game.events.get("colress") == 1


def test_colress_tenacity_beats_penny_after_jirachi_finds_it():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    zone = _idx(me, "Neutralization Zone")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0, damage=20)]
    me.hand = [jirachi, penny]
    used = {active, bench, jirachi, penny, colress, dce, zone}
    me.deck = [colress, dce, zone] + [i for i in range(len(me.cards)) if i not in used]
    me.prizes = [_idx(me, "Hilda")]
    me.deck.remove(me.prizes[0])
    game._play_basics(me)
    assert colress in me.hand
    assert game._kecleon_penny_target(me) is not None
    assert game._kecleon_trainer_score(me, foe, me.card(colress)) > game._kecleon_trainer_score(
        me, foe, me.card(penny)
    )
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert penny in me.hand
    assert any(me.card(i).name == "Double Colorless Energy" for i in me.hand)
    assert game.events.get("colress") == 1


def test_penny_waits_while_night_stretcher_can_recover_jirachi_for_colress():
    game = _game()
    game.turn = 2
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    stretcher = _idx(me, "Night Stretcher")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    zone = _idx(me, "Neutralization Zone")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0, damage=20)]
    me.hand = [penny, stretcher]
    me.discard = [jirachi]
    used = {active, bench, jirachi, penny, stretcher, colress, dce, zone}
    me.deck = [colress, dce, zone] + [i for i in range(len(me.cards)) if i not in used]
    me.prizes = [_idx(me, "Hilda")]
    me.deck.remove(me.prizes[0])
    assert game._kecleon_penny_target(me) is not None
    assert game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_trainer_score(me, foe, me.card(penny)) < 0
    game._play_trainers(me, foe, "a")
    assert penny in me.hand
    assert not me.supporter_used
    assert jirachi in me.hand
    game._play_basics(me)
    assert colress in me.hand
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert any(me.card(i).name == "Double Colorless Energy" for i in me.hand)
    assert game.events.get("colress") == 1


def test_jirachi_searches_colress_tenacity_when_energy_or_zone_is_missing():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = []
    used = {kecleon, colress, zone, dce}
    me.deck = [colress, zone, dce] + [i for i in range(len(me.cards)) if i not in used]
    order = game._jirachi_supporter_prefer(me, game.players["b"])
    assert "Colress's Tenacity" in order
    assert order.index("Colress's Tenacity") < order.index("Arven")


def test_jirachi_searches_boss_before_colress_when_the_gust_raises_prizes():
    game = _game()
    game.turn = 4
    me = game.players["a"]
    foe = game.players["b"]
    foe.prizes_taken = 1
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    jirachi = _idx(me, "Jirachi-EX")
    dce = _idx(me, "Double Colorless Energy")
    boss = _idx(me, "Boss's Orders")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    fuel = [
        _idx(me, "M Gardevoir-EX"),
        _idx(me, "M Steelix-EX"),
        _idx(me, "Volcanion-EX"),
        _idx(me, "M Sceptile-EX"),
    ]
    me.active = Pokemon(card_i=kecleon, played_turn=0, energy=[dce])
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [jirachi, *fuel]
    used = {kecleon, hoopa, jirachi, dce, boss, colress, zone, *fuel}
    me.deck = [boss, colress, zone] + [i for i in range(len(me.cards)) if i not in used]
    foe.cards[0] = fallback_named("Kecleon")
    foe.cards[1] = fallback_named("Fezandipiti ex")
    foe.active = Pokemon(card_i=0, played_turn=0)
    foe.bench = [Pokemon(card_i=1, played_turn=0)]
    assert game._kecleon_gust_plan(me, foe) is not None
    assert game._kecleon_gust_plan(me, foe)[3] is False
    assert game._kecleon_zone_missing(me)
    order = game._jirachi_supporter_prefer(me, foe)
    assert order.index("Boss's Orders") < order.index("Colress's Tenacity")
    game._play_basics(me)
    assert boss in me.hand
    assert colress not in me.hand


def test_teammates_leaves_colress_tenacity_in_the_deck():
    game = _game()
    game.stadium_name = "Neutralization Zone"
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    teammates = _idx(me, "Teammates")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    twins = [i for i, card in enumerate(me.cards) if card.name == "Twin Energy"]
    prisms = [i for i, card in enumerate(me.cards) if card.name == "Prism Energy"]
    mega = _idx(me, "M Gardevoir-EX")
    me.active = Pokemon(card_i=kecleon, played_turn=0, energy=[dce])
    me.hand = [teammates, *twins, *prisms]
    me.ko_since_opp_turn = True
    used = {kecleon, teammates, colress, dce, mega, *twins, *prisms}
    me.deck = [colress, mega] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_energy_search_needed(me)
    assert game._kecleon_colress_ready(me) is False
    game._search_if_ko_last_turn(me, teammates, 2)
    assert colress not in me.hand
    assert colress in me.deck


def test_jirachi_searches_colress_for_neutralization_zone_before_scoop_up_net():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    jirachi = _idx(me, "Jirachi-EX")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    dce = _idx(me, "Double Colorless Energy")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0, energy=[dce])
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [jirachi]
    used = {kecleon, hoopa, jirachi, colress, zone, dce, net}
    me.deck = [colress, zone, net] + [i for i in range(len(me.cards)) if i not in used]
    me.prizes = [_idx(me, "Hilda")]
    me.deck.remove(me.prizes[0])
    assert not game._kecleon_energy_search_needed(me)
    assert game._kecleon_zone_missing(me)
    assert game._kecleon_net_target(me) is not None
    order = game._jirachi_supporter_prefer(me, game.players["b"])
    assert order.index("Colress's Tenacity") < order.index("Arven")
    game._play_basics(me)
    assert colress in me.hand
    assert net not in me.hand


def test_penny_plays_when_flip_the_script_is_the_only_path_to_jirachi():
    game = _game()
    game.turn = 3
    game.stadium_name = "Neutralization Zone"
    me = game.players["a"]
    foe = game.players["b"]
    fez = _idx(me, "Fezandipiti ex")
    bench = _idx(me, "Kecleon")
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=fez, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0, damage=20)]
    me.hand = [penny]
    me.ko_since_opp_turn = True
    used = {fez, bench, jirachi, penny, colress, dce}
    me.deck = [jirachi, colress, dce] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_penny_target(me) is not None
    assert game._kecleon_trainer_score(me, foe, me.card(penny)) > 0
    game._play_trainers(me, foe, "a")
    assert penny in me.discard
    assert me.supporter_used


def test_colress_tenacity_still_searches_when_prism_energy_cannot_pay_whip():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    prism = _idx(me, "Prism Energy")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = [prism]
    used = {kecleon, prism, dce}
    me.deck = [dce] + [i for i in range(len(me.cards)) if i not in used]
    assert game._kecleon_energy_search_needed(me)


def test_teammates_takes_neutralization_zone_and_double_colorless_energy():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    teammates = _idx(me, "Teammates")
    colress = _idx(me, "Colress's Tenacity")
    zone = _idx(me, "Neutralization Zone")
    dce = _idx(me, "Double Colorless Energy")
    net = _idx(me, "Scoop Up Net")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = [teammates, net]
    me.ko_since_opp_turn = True
    used = {kecleon, teammates, colress, zone, dce, net}
    me.deck = [colress, zone, dce] + [i for i in range(len(me.cards)) if i not in used]
    game._search_if_ko_last_turn(me, teammates, 2)
    assert zone in me.hand
    assert any(me.card(i).name == "Double Colorless Energy" for i in me.hand)
    assert colress not in me.hand


def test_teammates_takes_double_colorless_before_scoop_up_net():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    teammates = _idx(me, "Teammates")
    net = _idx(me, "Scoop Up Net")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0)]
    me.hand = [teammates]
    me.ko_since_opp_turn = True
    used = {kecleon, hoopa, teammates, net, dce}
    me.deck = [net, dce] + [i for i in range(len(me.cards)) if i not in used]
    game.stadium_name = "Neutralization Zone"
    assert game._kecleon_net_target(me) is not None
    game._search_if_ko_last_turn(me, teammates, 2)
    assert any(me.card(i).name == "Double Colorless Energy" for i in me.hand)


def test_teammates_takes_counter_energy_after_double_colorless_is_gone():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    teammates = _idx(me, "Teammates")
    counter = _idx(me, "Twin Energy")
    me.cards[counter] = fallback_named("Counter Energy")
    volcanion = _idx(me, "Volcanion-EX")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = [teammates]
    me.ko_since_opp_turn = True
    # Counter Energy provides two Energy only while this player has more
    # Prize cards remaining. Double Colorless Energy is already gone.
    me.prizes = list(me.prizes)
    foe.prizes = list(foe.prizes)[: max(0, len(me.prizes) - 1)]
    used = {kecleon, teammates, counter, volcanion}
    me.deck = [volcanion, counter] + [
        i
        for i in range(len(me.cards))
        if i not in used and me.card(i).name not in {"Double Colorless Energy", "Twin Energy"}
    ]
    game.stadium_name = "Neutralization Zone"
    whip = game._kecleon_whip_attack(me, me.active)
    assert whip is not None
    assert game._prizes_behind(me)
    assert game._kecleon_deck_attach_pays(me, me.active, whip)
    game._search_if_ko_last_turn(me, teammates, 2)
    assert any(me.card(i).name == "Counter Energy" for i in me.hand)
    assert volcanion not in me.hand


def test_teammates_takes_prism_energy_when_one_energy_already_pays_half_of_whip():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    kecleon = _idx(me, "Kecleon")
    teammates = _idx(me, "Teammates")
    attached = _idx(me, "Prism Energy")
    prism = _idx(me, "Prism Energy", skip=1)
    latias = _idx(me, "Latias ex")
    volcanion = _idx(me, "Volcanion-EX")
    me.active = Pokemon(card_i=kecleon, energy=[attached], played_turn=0)
    me.hand = [teammates]
    me.ko_since_opp_turn = True
    me.prizes = list(me.prizes)
    foe.prizes = list(me.prizes)
    used = {kecleon, teammates, attached, prism, latias, volcanion}
    me.deck = [latias, volcanion, prism] + [
        i
        for i in range(len(me.cards))
        if i not in used
        and me.card(i).name not in {"Double Colorless Energy", "Twin Energy", "Counter Energy"}
    ]
    game.stadium_name = "Neutralization Zone"
    whip = game._kecleon_whip_attack(me, me.active)
    assert whip is not None
    assert not can_pay_energy(
        game._energy_pool(me, me.active), game._attack_cost(me, me.active, whip)
    )
    assert game._kecleon_energy_search_needed(me)
    assert game._kecleon_whip_energy_name(me) == "Prism Energy"
    game._search_if_ko_last_turn(me, teammates, 2)
    assert any(me.card(i).name == "Prism Energy" for i in me.hand)
    assert latias not in me.hand
    assert volcanion not in me.hand


def test_colress_tenacity_does_not_search_when_deck_energy_cannot_pay_whip():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    prism = _idx(me, "Prism Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0)
    me.hand = []
    me.deck = [prism] + [
        i
        for i in range(len(me.cards))
        if i not in {kecleon, prism} and not me.card(i).is_energy
    ]
    game.stadium_name = "Neutralization Zone"
    game.players["b"].prizes = list(me.prizes)
    assert not game._kecleon_energy_search_needed(me)


def test_colress_tenacity_does_not_search_prism_for_a_healthy_unpaid_active():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    latias = _idx(me, "Latias ex")
    charged = _idx(me, "Prism Energy")
    deck_prism = _idx(me, "Prism Energy", skip=1)
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [
        Pokemon(card_i=bench, energy=[charged], played_turn=0),
        Pokemon(card_i=latias, played_turn=0),
    ]
    me.hand = []
    me.deck = [deck_prism] + [
        i
        for i in range(len(me.cards))
        if i not in {active, bench, latias, charged, deck_prism}
        and me.card(i).name not in {"Double Colorless Energy", "Twin Energy", "Counter Energy"}
    ]
    game.stadium_name = "Neutralization Zone"
    game.players["b"].prizes = list(me.prizes)
    assert game._retreat_cost(me, me.active) == 0
    assert game._kecleon_whip_attacker(me, deck=True) is me.active
    assert game._kecleon_energy_target(me) is me.active
    assert not game._kecleon_energy_search_needed(me)
    colress = fallback_named("Colress's Tenacity")
    assert game._kecleon_colress_score(me) < 0


def test_colress_tenacity_does_not_search_energy_for_fezandipiti():
    game = _game()
    me = game.players["a"]
    fez = _idx(me, "Fezandipiti ex")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=fez, played_turn=0)
    me.hand = []
    me.deck = [dce] + [i for i in range(len(me.cards)) if i not in {fez, dce}]
    game.stadium_name = "Neutralization Zone"
    assert not game._kecleon_energy_search_needed(me)
    colress = fallback_named("Colress's Tenacity")
    assert game._kecleon_colress_score(me) < 0


def test_arven_beats_colress_when_night_stretcher_recovers_kecleon():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Fezandipiti ex")
    recovered = _idx(me, "Kecleon")
    stretcher = _idx(me, "Night Stretcher")
    arven = _idx(me, "Arven")
    colress = _idx(me, "Colress's Tenacity")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [arven, colress]
    me.discard = [recovered]
    me.deck = [stretcher] + [
        i for i in range(len(me.cards)) if i not in {active, recovered, stretcher, arven, colress}
    ]
    assert game._kecleon_stretcher_urgent(me)
    assert game._kecleon_trainer_score(me, foe, me.card(arven)) > game._kecleon_trainer_score(
        me, foe, me.card(colress)
    )
    # Night Stretcher is still in the deck and Arven is gone, so Colress's
    # Tenacity is the Supporter that can still change this turn.
    me.hand = [colress]
    assert game._kecleon_colress_score(me) > 0
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert game.events.get("colress") == 1


def test_colress_tenacity_plays_under_item_lock_when_night_stretcher_cannot():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    foe = game.players["b"]
    me.item_lock = True
    active = _idx(me, "Fezandipiti ex")
    recovered = _idx(me, "Kecleon")
    stretcher = _idx(me, "Night Stretcher")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    zone = _idx(me, "Neutralization Zone")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [colress, stretcher]
    me.discard = [recovered]
    used = {active, recovered, stretcher, colress, dce, zone}
    me.deck = [dce, zone] + [i for i in range(len(me.cards)) if i not in used]
    assert game._kecleon_stretcher_urgent(me)
    assert game._kecleon_colress_score(me) > 0
    game._play_trainers(me, foe, "a")
    assert colress in me.discard
    assert stretcher in me.hand
    assert game.events.get("colress") == 1


def test_penny_plays_under_item_lock_when_night_stretcher_cannot_recover_jirachi():
    game = _game()
    game.turn = 3
    game.stadium_name = "Neutralization Zone"
    me = game.players["a"]
    foe = game.players["b"]
    me.item_lock = True
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    stretcher = _idx(me, "Night Stretcher")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, played_turn=0, energy=[dce])
    me.bench = [Pokemon(card_i=bench, played_turn=0, damage=20)]
    me.hand = [penny, stretcher]
    me.discard = [jirachi]
    used = {active, bench, jirachi, penny, stretcher, colress, dce}
    me.deck = [colress] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_penny_target(me) is not None
    assert game._kecleon_trainer_score(me, foe, me.card(penny)) > 0
    game._play_trainers(me, foe, "a")
    assert penny in me.discard
    assert stretcher in me.hand
    assert me.supporter_used


def test_penny_still_plays_when_jirachi_has_been_in_play_since_last_turn():
    game = _game()
    game.turn = 3
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    jirachi = _idx(me, "Jirachi-EX")
    penny = _idx(me, "Penny")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [
        Pokemon(card_i=bench, played_turn=0, damage=20),
        Pokemon(card_i=jirachi, played_turn=1),
    ]
    me.hand = [penny]
    used = {active, bench, jirachi, penny, colress, dce}
    me.deck = [colress, dce] + [i for i in range(len(me.cards)) if i not in used]
    game.stadium_name = "Neutralization Zone"
    assert not game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_penny_target(me) is not None
    assert game._kecleon_trainer_score(me, foe, me.card(penny)) > 0
    game._play_trainers(me, foe, "a")
    assert penny in me.discard
    assert me.supporter_used


def test_arven_recovers_discarded_jirachi_when_night_stretcher_is_still_in_the_deck():
    game = _game()
    game.turn = 2
    game.stadium_name = "Neutralization Zone"
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Kecleon")
    jirachi = _idx(me, "Jirachi-EX")
    stretcher = _idx(me, "Night Stretcher")
    arven = _idx(me, "Arven")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.hand = [arven]
    me.discard = [jirachi]
    used = {active, jirachi, stretcher, arven, colress, dce}
    me.deck = [stretcher, colress, dce] + [i for i in range(len(me.cards)) if i not in used]
    assert not game._kecleon_stretcher_urgent(me)
    assert game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_trainer_score(me, foe, me.card(arven)) > 0
    game._play_trainers(me, foe, "a")
    assert arven in me.discard
    assert stretcher in me.hand or jirachi in me.hand
    game._play_trainers(me, foe, "a")
    game._play_basics(me)
    assert jirachi in me.hand or any(me.card(mon.card_i).name == "Jirachi-EX" for mon in me.in_play())
    assert colress in me.hand or colress in me.discard


def test_arven_still_finds_night_stretcher_when_jirachi_can_find_colress():
    game = _game()
    me = game.players["a"]
    foe = game.players["b"]
    active = _idx(me, "Fezandipiti ex")
    recovered = _idx(me, "Kecleon")
    jirachi = _idx(me, "Jirachi-EX")
    stretcher = _idx(me, "Night Stretcher")
    arven = _idx(me, "Arven")
    colress = _idx(me, "Colress's Tenacity")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, played_turn=0)
    me.bench = [Pokemon(card_i=jirachi, played_turn=0)]
    me.hand = [arven]
    me.discard = [recovered]
    used = {active, recovered, jirachi, stretcher, arven, colress, dce}
    me.deck = [stretcher, colress, dce] + [i for i in range(len(me.cards)) if i not in used]
    assert game._kecleon_stretcher_urgent(me)
    assert game._kecleon_jirachi_can_find_colress(me)
    assert game._kecleon_trainer_score(me, foe, me.card(arven)) > 0
    game._play_trainers(me, foe, "a")
    assert arven in me.discard
    assert recovered in me.hand or stretcher in me.hand


def test_colress_tenacity_does_not_charge_bench_kecleon_when_active_cannot_retreat():
    game = _game()
    me = game.players["a"]
    fez = _idx(me, "Fezandipiti ex")
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=fez, played_turn=0)
    me.bench = [Pokemon(card_i=kecleon, played_turn=0)]
    me.hand = []
    me.deck = [dce] + [i for i in range(len(me.cards)) if i not in {fez, kecleon, dce}]
    game.stadium_name = "Neutralization Zone"
    assert game._retreat_cost(me, me.active) > 0
    assert not game._kecleon_energy_search_needed(me)


def test_colress_tenacity_does_not_search_energy_for_a_benched_kecleon():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, energy=[dce], played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = []
    me.deck = [i for i in range(len(me.cards)) if i not in {active, bench, dce}]
    game.stadium_name = "Neutralization Zone"
    assert not game._kecleon_energy_search_needed(me)


def test_colress_tenacity_searches_energy_when_low_hp_retreats_into_unpaid_kecleon():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    attached = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    deck_dce = _idx(me, "Double Colorless Energy", skip=1)
    # Double Colorless Energy pays retreat, so the search can fuel the Bench.
    me.active = Pokemon(card_i=active, energy=[attached, prism], damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i
        for i in range(len(me.cards))
        if i not in {active, bench, attached, prism, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._max_hp(me, me.active) - me.active.damage <= 30
    assert game._retreat_cost(me, me.active) == 2
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_energy_target(me).card_i == bench
    assert game._kecleon_energy_search_needed(me)


def test_colress_tenacity_does_not_search_when_low_hp_retreats_into_hoopa():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    bench = _idx(me, "Kecleon", skip=1)
    attached = _idx(me, "Double Colorless Energy")
    prism = _idx(me, "Prism Energy")
    deck_dce = _idx(me, "Double Colorless Energy", skip=1)
    me.active = Pokemon(card_i=active, energy=[attached, prism], damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=hoopa, played_turn=0), Pokemon(card_i=bench, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i
        for i in range(len(me.cards))
        if i not in {active, hoopa, bench, attached, prism, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._max_hp(me, me.active) - me.active.damage <= 30
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_energy_target(me).card_i == bench
    assert not game._kecleon_energy_search_needed(me)


def test_colress_tenacity_searches_energy_when_latias_lets_unpaid_low_hp_kecleon_retreat():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    latias = _idx(me, "Latias ex")
    deck_dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0), Pokemon(card_i=latias, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i for i in range(len(me.cards)) if i not in {active, bench, latias, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._max_hp(me, me.active) - me.active.damage <= 30
    assert game._retreat_cost(me, me.active) == 0
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_energy_target(me).card_i == bench
    assert game._kecleon_energy_search_needed(me)


def test_colress_tenacity_searches_energy_when_low_hp_kecleon_stays_ahead_of_hoopa():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    hoopa = _idx(me, "Hoopa-EX")
    bench = _idx(me, "Kecleon", skip=1)
    latias = _idx(me, "Latias ex")
    deck_dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, damage=60, played_turn=0)
    me.bench = [
        Pokemon(card_i=hoopa, played_turn=0),
        Pokemon(card_i=bench, played_turn=0),
        Pokemon(card_i=latias, played_turn=0),
    ]
    me.hand = []
    me.deck = [deck_dce] + [
        i
        for i in range(len(me.cards))
        if i not in {active, hoopa, bench, latias, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._retreat_cost(me, me.active) == 0
    assert game._kecleon_can_retreat(me)
    # Hoopa-EX cannot use Colorful Whip, so the charged Kecleon stays Active.
    assert game._kecleon_low_hp_bench_slot(me, deck=True) is None
    assert game._kecleon_energy_target(me).card_i == active
    assert game._kecleon_energy_search_needed(me)


def test_colress_tenacity_still_searches_when_unpaid_low_hp_kecleon_cannot_retreat():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    deck_dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i for i in range(len(me.cards)) if i not in {active, bench, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._retreat_cost(me, me.active) == 2
    assert not game._kecleon_can_retreat(me)
    assert game._kecleon_energy_target(me).card_i == active
    assert game._kecleon_energy_search_needed(me)


def test_colress_tenacity_searches_for_the_bench_when_one_double_colorless_pays_retreat():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    attached = _idx(me, "Double Colorless Energy")
    deck_dce = _idx(me, "Double Colorless Energy", skip=1)
    me.active = Pokemon(card_i=active, energy=[attached], damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i for i in range(len(me.cards)) if i not in {active, bench, attached, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._max_hp(me, me.active) - me.active.damage <= 30
    assert game._retreat_cost(me, me.active) == 2
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_energy_search_needed(me)


def test_low_hp_kecleon_stays_when_the_second_energy_pays_whip_and_retreat():
    game = _game()
    me = game.players["a"]
    active = _idx(me, "Kecleon")
    bench = _idx(me, "Kecleon", skip=1)
    attached = _idx(me, "Prism Energy")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=active, energy=[attached], damage=60, played_turn=0)
    me.bench = [Pokemon(card_i=bench, played_turn=0)]
    me.hand = [dce]
    me.deck = [i for i in range(len(me.cards)) if i not in {active, bench, attached, dce}]
    game.stadium_name = "Neutralization Zone"
    assert game._retreat_cost(me, me.active) == 2
    assert not game._kecleon_can_retreat(me)
    assert game._kecleon_energy_target(me).card_i == active
    game._attach_energy(me, "a")
    assert dce in me.active.energy
    game._maybe_retreat(me, game.players["b"], "a")
    assert me.active is not None and me.active.card_i == active
    game._maybe_retreat(me, game.players["b"], "a")
    whip = game._kecleon_whip_attack(me, me.active)
    assert whip is not None
    assert can_pay_energy(game._energy_pool(me, me.active), game._attack_cost(me, me.active, whip))


def test_colress_tenacity_does_not_search_energy_for_an_asleep_active_kecleon():
    game = _game()
    me = game.players["a"]
    kecleon = _idx(me, "Kecleon")
    dce = _idx(me, "Double Colorless Energy")
    me.active = Pokemon(card_i=kecleon, played_turn=0, status=ST_ASLEEP)
    me.hand = []
    me.deck = [dce] + [i for i in range(len(me.cards)) if i not in {kecleon, dce}]
    game.stadium_name = "Neutralization Zone"
    assert not game._kecleon_energy_search_needed(me)


def test_colress_tenacity_counts_the_retreat_units_of_double_colorless_on_hoopa():
    game = _game()
    me = game.players["a"]
    hoopa = _idx(me, "Hoopa-EX")
    kecleon = _idx(me, "Kecleon")
    attached = _idx(me, "Double Colorless Energy")
    deck_dce = _idx(me, "Double Colorless Energy", skip=1)
    me.active = Pokemon(card_i=hoopa, energy=[attached], played_turn=0)
    me.bench = [Pokemon(card_i=kecleon, played_turn=0)]
    me.hand = []
    me.deck = [deck_dce] + [
        i for i in range(len(me.cards)) if i not in {hoopa, kecleon, attached, deck_dce}
    ]
    game.stadium_name = "Neutralization Zone"
    assert game._retreat_cost(me, me.active) == 2
    assert game._kecleon_can_retreat(me)
    assert game._kecleon_energy_search_needed(me)

