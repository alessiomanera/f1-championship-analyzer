"""Check the computed standings against the official season tables.

The standings in :mod:`f1_championship_analyzer.standings` add up the
points in ``result.csv``. The official tables in ``data/cleaned/`` come
from Jolpica and include the championship decisions, so a few rows
differ on purpose. Those rows are named in the constants below, each
with its own test; every other row of every season must match the
official table in order, points and wins.

These tests read the real data, so they check the loader and the
standings together (the end-to-end check of issue #9).
"""

import csv
from pathlib import Path

import pytest

from f1_championship_analyzer.loader import (
    DEFAULT_DATA_DIR,
    F1Data,
    load_data,
)
from f1_championship_analyzer.standings import (
    calculate_constructor_standings,
    calculate_driver_standings,
)

SEASONS = range(2006, 2027)
"""Every season in ``data/cleaned/``, 2006 to 2026."""

STAND_IN_DRIVERS = {
    2007: {799},  # Markus Winkelhock
    2014: {827},  # André Lotterer
    2015: {824},  # Kevin Magnussen
    2017: {759, 812},  # Jenson Button, Paul di Resta
}
"""Drivers with results but no row in the official table.

They each stood in for one race and scored no points.
"""

EXCLUDED_TEAMS = {2007: {117}}
"""McLaren, excluded from the 2007 constructors' championship."""

PENALISED_TEAMS = {2020: {208: (210.0, 195.0)}}
"""Racing Point in 2020: summed and official points.

The 15-point penalty puts it behind McLaren in the official table.
"""

Row = tuple[int, float, int]
"""One standing as ``(id, points, wins)``, the columns compared."""


def read_official(name: str, id_column: str) -> dict[int, list[Row]]:
    """Read an official table, each season ordered by position."""
    seasons: dict[int, list[tuple[int, Row]]] = {}
    path: Path = DEFAULT_DATA_DIR / name
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            standing = (
                int(row[id_column]),
                float(row["points"]),
                int(row["wins"]),
            )
            season = seasons.setdefault(int(row["season"]), [])
            season.append((int(row["position"]), standing))
    return {
        season: [standing for _, standing in sorted(rows)]
        for season, rows in seasons.items()
    }


def without(rows: list[Row], ids: set[int]) -> list[Row]:
    """Return the rows whose id is not in ``ids``, keeping the order."""
    return [row for row in rows if row[0] not in ids]


@pytest.fixture(scope="module")
def data() -> F1Data:
    """Load the real data once for the whole module."""
    return load_data()


@pytest.fixture(scope="module")
def official_drivers() -> dict[int, list[Row]]:
    """The official drivers' table, by season."""
    return read_official("driver_standing_by_season.csv", "driver_id")


@pytest.fixture(scope="module")
def official_teams() -> dict[int, list[Row]]:
    """The official constructors' table, by season."""
    return read_official("team_standing_by_season.csv", "team_id")


def driver_rows(data: F1Data, season: int) -> list[Row]:
    """Compute the drivers' standings of a season as rows."""
    return [
        (standing.driver.driver_id, standing.points, standing.wins)
        for standing in calculate_driver_standings(data.results, season)
    ]


def team_rows(data: F1Data, season: int) -> list[Row]:
    """Compute the constructors' standings of a season as rows."""
    return [
        (standing.team.team_id, standing.points, standing.wins)
        for standing in calculate_constructor_standings(data.results, season)
    ]


def test_official_tables_cover_every_season(
    official_drivers: dict[int, list[Row]],
    official_teams: dict[int, list[Row]],
) -> None:
    """Both official tables hold exactly the seasons checked here."""
    assert sorted(official_drivers) == list(SEASONS)
    assert sorted(official_teams) == list(SEASONS)


@pytest.mark.parametrize("season", SEASONS)
def test_driver_standings_match_official(
    data: F1Data, official_drivers: dict[int, list[Row]], season: int
) -> None:
    """Order, points and wins match, apart from the stand-ins."""
    known = STAND_IN_DRIVERS.get(season, set())
    computed = without(driver_rows(data, season), known)
    assert computed == official_drivers[season]


@pytest.mark.parametrize("season", SEASONS)
def test_team_standings_match_official(
    data: F1Data, official_teams: dict[int, list[Row]], season: int
) -> None:
    """Order, points and wins match, apart from the named teams."""
    known = EXCLUDED_TEAMS.get(season, set()) | set(
        PENALISED_TEAMS.get(season, {})
    )
    computed = without(team_rows(data, season), known)
    assert computed == without(official_teams[season], known)


@pytest.mark.parametrize("season", sorted(STAND_IN_DRIVERS))
def test_stand_in_drivers_have_no_official_row(
    data: F1Data, official_drivers: dict[int, list[Row]], season: int
) -> None:
    """Each stand-in has a computed row, no points, no official row."""
    computed = {row[0]: row for row in driver_rows(data, season)}
    official_ids = {row[0] for row in official_drivers[season]}
    for driver_id in STAND_IN_DRIVERS[season]:
        assert computed[driver_id][1] == 0
        assert driver_id not in official_ids


@pytest.mark.parametrize("season", sorted(EXCLUDED_TEAMS))
def test_excluded_teams_have_no_official_row(
    data: F1Data, official_teams: dict[int, list[Row]], season: int
) -> None:
    """An excluded team scores points but has no official row."""
    computed = {row[0]: row for row in team_rows(data, season)}
    official_ids = {row[0] for row in official_teams[season]}
    for team_id in EXCLUDED_TEAMS[season]:
        assert computed[team_id][1] > 0
        assert team_id not in official_ids


@pytest.mark.parametrize("season", sorted(PENALISED_TEAMS))
def test_penalised_teams_differ_by_the_penalty(
    data: F1Data, official_teams: dict[int, list[Row]], season: int
) -> None:
    """A penalised team's summed and official points are as named."""
    computed = {row[0]: row[1] for row in team_rows(data, season)}
    official = {row[0]: row[1] for row in official_teams[season]}
    for team_id, (summed, awarded) in PENALISED_TEAMS[season].items():
        assert computed[team_id] == summed
        assert official[team_id] == awarded
