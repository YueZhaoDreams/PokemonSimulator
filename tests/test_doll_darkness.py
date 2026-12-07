"""Darkness Energy pays Sableye's Junk Hunt.

Dark Explorers 62: Junk Hunt [Darkness] —
"Put 2 Item cards from your discard pile into your hand."

Basic Darkness Energy has no effect sentence. It provides Darkness.
Doll attaches one to a Sableye that cannot yet pay Junk Hunt.
A second copy in hand stays there while that attack is already paid,
and attaches once the attached Darkness is gone and Junk Hunt is unpaid again.
"""

from random import Random

from app.engine.doll import energy_card
from app.engine.game import Game, Pokemon
from app.engine.models import standard_60_rules
from app.engine.strategies import StrategySpec
from app.seed_data import fallback_named

_JUNK = "Put 2 Item cards from your discard pile into your hand."


def _cards(*names: str):
    out = [fallback_named(name) for name in names]
    while len(out) < 60:
        out.append(fallback_named("Psychic Energy"))
    return out


def test_second_darkness_attaches_only_while_junk_hunt_is_unpaid():
    hunt = fallback_named("Sableye").attacks[0]
    assert hunt.name == "Junk Hunt"
    assert hunt.cost == ["Darkness"]
    assert hunt.text == _JUNK
    energy = fallback_named("Darkness Energy")
    assert energy.is_energy
    assert energy.stage == "Basic"
    assert energy.energy_type == "Darkness"
    assert not (energy.text or "").strip()

    game = Game(
        _cards("Sableye", "Sableye", "Darkness Energy", "Darkness Energy", "Cleffa"),
        _cards("Cleffa"),
        standard_60_rules(),
        StrategySpec.from_dict("doll"),
        StrategySpec.from_dict("doll"),
        Random(1),
    )
    used: set[int] = set()

    def take(name: str) -> int:
        for i, card in enumerate(game.players["a"].cards):
            if i in used or card.name != name:
                continue
            used.add(i)
            return i
        raise AssertionError(name)

    me = game.players["a"]
    me.active = Pokemon(card_i=take("Sableye"))
    me.hand = [take("Darkness Energy"), take("Darkness Energy")]
    me.deck = [take("Cleffa")]
    first = energy_card(game, me, me.active)
    assert me.card(first).name == "Darkness Energy"
    assert game.events.get("darkness_on_sableye") == 1
    me.hand.remove(first)
    me.active.energy.append(first)
    assert energy_card(game, me, me.active) is None
    me.active.energy.clear()
    second = energy_card(game, me, me.active)
    assert me.card(second).name == "Darkness Energy"
    assert second in me.hand
    assert game.events.get("darkness_on_sableye") == 2
