"""Tests for the championship standings."""

import csv
import datetime

from f1_championship_analyzer.loader import DEFAULT_DATA_DIR, load_data
from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
)
from f1_championship_analyzer.standings import (
    add_points,
    calculate_constructor_standings,
    calculate_driver_standings,
    count_finishes,
)

CIRCUIT = Circuit(
    circuit_id=1,
    name="Test Circuit",
    locality="Town",
    country="Italy",
    country_code="ITA",
    latitude=45.0,
    longitude=9.0,
    altitude_m=100,
)
RACE = Race(
    race_id=1,
    season=2023,
    round=1,
    name="Test Grand Prix",
    date=datetime.date(2023, 3, 5),
    circuit=CIRCUIT,
    has_sprint=True,
    race_laps=50,
    sprint_laps=17,
)
TEAM = Team(
    team_id=1, name="Test Team", nationality="Italian", country_code="ITA"
)


def make_driver(driver_id, code):
    return Driver(
        driver_id=driver_id,
        code=code,
        first_name="First",
        last_name="Last",
        date_of_birth=datetime.date(1990, 1, 1),
        nationality="Italian",
        country_code="ITA",
    )


def make_result(driver, position, points, session="race", classified=True):
    return RaceResult(
        result_id=position,
        race=RACE,
        session=session,
        driver=driver,
        team=TEAM,
        car_number=1,
        grid=1,
        position=position,
        points=points,
        laps=50,
        status="Finished",
        is_classified=classified,
    )


def test_unclassified_finish_is_not_counted():
    a = make_driver(1, "AAA")
    results = [make_result(a, 5, 0, classified=False)]
    assert count_finishes(results)[a][5] == 0


def test_add_points_includes_sprint_points():
    a = make_driver(1, "AAA")
    results = [
        make_result(a, 1, 25),
        make_result(a, 1, 8, session="sprint"),
    ]
    assert add_points(results)[a] == 33


def test_better_finish_breaks_a_points_tie():
    a = make_driver(1, "AAA")
    b = make_driver(2, "BBB")
    results = [
        make_result(a, 2, 10),
        make_result(b, 1, 10),
    ]
    standings = calculate_driver_standings(results, 2023)
    assert [s.driver for s in standings] == [b, a]


def read_official(name, season):
    path = DEFAULT_DATA_DIR / name
    with open(path, newline="", encoding="utf-8") as file:
        rows = [r for r in csv.DictReader(file) if r["season"] == season]
    rows.sort(key=lambda r: int(r["position"]))
    return rows


def test_2023_driver_order_matches_official_table():
    results = load_data().results
    standings = calculate_driver_standings(results, 2023)
    mine = [s.driver.driver_id for s in standings]
    table = read_official("driver_standing_by_season.csv", "2023")
    official = [int(r["driver_id"]) for r in table]
    assert len(mine) > 0
    assert mine == official


def test_2023_constructor_order_matches_official_table():
    results = load_data().results
    standings = calculate_constructor_standings(results, 2023)
    mine = [s.team.team_id for s in standings]
    table = read_official("team_standing_by_season.csv", "2023")
    official = [int(r["team_id"]) for r in table]
    assert len(mine) > 0
    assert mine == official
