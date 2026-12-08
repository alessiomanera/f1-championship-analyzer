from collections import Counter

from f1_championship_analyzer.standings import (
    add_points,
    count_finishes,
    count_wins,
    sort_drivers,
)


def test_add_points():
    rows = [
        {"driver_id": "A", "points": "25"},
        {"driver_id": "A", "points": "8"},
    ]
    assert add_points(rows) == {"A": 33.0}


def test_sprint_is_not_a_win():
    rows = [
        {"driver_id": "A", "session": "sprint", "position": "1"},
    ]
    assert count_wins(rows) == {}


def test_wins_break_a_tie():
    totals = {"A": 25.0, "B": 25.0}
    finishes = {"A": Counter(), "B": Counter({1: 1})}
    assert sort_drivers(totals, finishes) == ["B", "A"]


def test_counts_second_places():
    rows = [
        {
            "driver_id": "A",
            "session": "race",
            "is_classified": "true",
            "position": "2",
        },
        {
            "driver_id": "A",
            "session": "race",
            "is_classified": "true",
            "position": "2",
        },
    ]
    assert count_finishes(rows)["A"][2] == 2
