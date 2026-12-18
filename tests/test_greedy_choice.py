"""The greedy step keeps the first cut that is not a 悖论提升."""

import importlib.util

_spec = importlib.util.spec_from_file_location("glad", "data/lab/set_doll_gladion.py")
glad = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(glad)


def _row(cut, weighted, *, paradox, finished=True, forward=0.0, reverse=0.0, worst=0.1, copies=1):
    return {
        "cut": cut,
        "weighted": weighted,
        "worst": worst,
        "copies_before": copies,
        "paradox": paradox,
        "paradox_finished": finished,
        "forward": forward,
        "reverse": reverse,
    }


def test_first_non_paradox_wins_over_a_higher_rate():
    rows = [
        _row("Field Blower", 0.50, paradox=True, forward=0.02, reverse=0.03),
        _row("Igglybuff", 0.48, paradox=False, forward=0.01, reverse=-0.01),
        _row("Arven", 0.40, paradox=False, forward=-0.02, reverse=-0.01),
    ]
    winner, how = glad._choose_cut(rows)
    assert how == "first"
    assert winner["cut"] == "Igglybuff"


def test_all_paradox_keeps_the_largest_forward_minus_reverse():
    rows = [
        _row("Field Blower", 0.50, paradox=True, forward=0.04, reverse=0.03),
        _row("Slumbering Forest", 0.49, paradox=True, forward=0.01, reverse=-0.02),
        _row("Life Dew", 0.30, paradox=True, forward=-0.05, reverse=0.01),
    ]
    winner, how = glad._choose_cut(rows)
    assert how == "net"
    assert winner["cut"] == "Slumbering Forest"
    assert winner["forward"] - winner["reverse"] == 0.03


def _pair(wins: int) -> dict:
    cell = {"wins": wins, "games": 400, "events": {}, "reasons": {}}
    return {"a": cell, "b": dict(cell)}


def test_a_parked_foe_inside_the_prefix_is_not_finished():
    view = {"played": _pair(400), "parked": _pair(0)}
    score = glad._reverse_score(view, view, {"parked"}, {"played": "Played", "parked": "Parked"})
    assert score["finished"] is False
    assert score["paradox"] is False
    assert "Parked" in score["note"]


def test_a_parked_foe_outside_the_prefix_stays_a_finished_check():
    view = {"played": _pair(0), "parked": _pair(400)}
    score = glad._reverse_score(view, view, {"parked"}, {"played": "Played", "parked": "Parked"})
    assert score["finished"] is True
    assert "leaves out the parked foes: Parked" in score["note"]


def test_unfinished_check_does_not_count_as_a_pass():
    rows = [
        _row("Field Blower", 0.50, paradox=False, finished=False, forward=0.04, reverse=0.0),
        _row("Switch", 0.42, paradox=True, forward=0.01, reverse=0.02),
    ]
    winner, how = glad._choose_cut(rows)
    assert how == "net"
    assert winner["cut"] == "Switch"
