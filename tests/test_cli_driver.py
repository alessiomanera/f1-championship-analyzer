"""Tests for naming a driver on the command line."""

import argparse
import datetime

import pytest

from f1_championship_analyzer.cli import UsageError, find_driver
from f1_championship_analyzer.loader import F1Data
from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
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
TEAM = Team(
    team_id=1, name="Test Team", nationality="Italian", country_code="ITA"
)


def make_driver(driver_id: int, code: str) -> Driver:
    return Driver(
        driver_id=driver_id,
        code=code,
        first_name="First",
        last_name="Last",
        date_of_birth=datetime.date(1990, 1, 1),
        nationality="Italian",
        country_code="ITA",
    )


def make_result(driver: Driver, season: int) -> RaceResult:
    race = Race(
        race_id=season,
        season=season,
        round=1,
        name="Test Grand Prix",
        date=datetime.date(season, 3, 5),
        circuit=CIRCUIT,
        has_sprint=False,
        race_laps=50,
    )
    return RaceResult(
        result_id=season,
        race=race,
        session="race",
        driver=driver,
        team=TEAM,
        car_number=1,
        grid=1,
        position=1,
        points=25,
        laps=50,
        status="Finished",
        is_classified=True,
    )


@pytest.fixture
def data() -> F1Data:
    """Two drivers share the code VER, in different seasons."""
    vergne = make_driver(817, "VER")
    verstappen = make_driver(831, "VER")
    return F1Data(
        drivers={817: vergne, 831: verstappen},
        teams={},
        circuits={},
        races={},
        results=[make_result(vergne, 2012), make_result(verstappen, 2023)],
    )


def args(**values: object) -> argparse.Namespace:
    """Arguments as the parser gives them: unused options are None."""
    return argparse.Namespace(
        **{"id": None, "code": None, "season": None, **values}
    )


def test_find_driver_by_id(data: F1Data) -> None:
    assert find_driver(data, args(id=831)).driver_id == 831


def test_unknown_id_is_a_usage_error(data: F1Data) -> None:
    with pytest.raises(UsageError, match="unknown driver id: 5"):
        find_driver(data, args(id=5))


def test_code_without_season_names_both_ids(data: F1Data) -> None:
    with pytest.raises(UsageError, match="817, 831"):
        find_driver(data, args(code="VER"))


def test_code_and_season_find_one_driver(data: F1Data) -> None:
    assert find_driver(data, args(code="ver", season=2023)).driver_id == 831
