import csv
from collections import Counter
from pathlib import Path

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


def read_table(name):
    path = Path("data/cleaned") / name
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_2023_order_is_official():
    races = {
        r["race_id"] for r in read_table("race.csv") if r["season"] == "2023"
    }
    rows = [r for r in read_table("result.csv") if r["race_id"] in races]
    mine = sort_drivers(add_points(rows), count_finishes(rows))
    table = read_table("driver_standing_by_season.csv")
    official = [r for r in table if r["season"] == "2023"]
    official.sort(key=lambda r: int(r["position"]))
    assert len(mine) > 0
    assert mine == [r["driver_id"] for r in official]
