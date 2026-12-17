"""Tests for the domain classes in ``f1_championship_analyzer.models``.

The objects are built by hand from real rows of ``data/cleaned/``
(the 2024 Austrian Grand Prix), so the tests do not read any file.
"""

import dataclasses
import datetime

import pytest

from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
)


@pytest.fixture
def russell() -> Driver:
    return Driver(
        driver_id=847,
        code="RUS",
        first_name="George",
        last_name="Russell",
        date_of_birth=datetime.date(1998, 2, 15),
        nationality="British",
        country_code="GBR",
        permanent_number=63,
    )


@pytest.fixture
def mercedes() -> Team:
    return Team(
        team_id=48, name="Mercedes", nationality="German", country_code="DEU"
    )


@pytest.fixture
def red_bull_ring() -> Circuit:
    return Circuit(
        circuit_id=34,
        name="Red Bull Ring",
        locality="Spielberg",
        country="Austria",
        country_code="AUT",
        latitude=47.2197,
        longitude=14.7647,
        altitude_m=678,
    )


@pytest.fixture
def austria_2024(red_bull_ring: Circuit) -> Race:
    return Race(
        race_id=1112,
        season=2024,
        round=11,
        name="Austrian Grand Prix",
        date=datetime.date(2024, 6, 30),
        circuit=red_bull_ring,
        has_sprint=True,
        race_laps=71,
        sprint_laps=23,
    )


@pytest.fixture
def win(russell: Driver, mercedes: Team, austria_2024: Race) -> RaceResult:
    """Russell's win at the 2024 Austrian Grand Prix (result 46107)."""
    return RaceResult(
        result_id=46107,
        race=austria_2024,
        session="race",
        driver=russell,
        team=mercedes,
        car_number=63,
        grid=3,
        position=1,
        points=25,
        laps=71,
        status="Finished",
        is_classified=True,
        finish_time=datetime.timedelta(hours=1, minutes=24, seconds=22.798),
        fastest_lap_rank=5,
        qualifying_position=3,
        qualifying_stage="Q3",
    )


def test_driver_full_name_and_str(russell: Driver) -> None:
    assert russell.full_name == "George Russell"
    assert str(russell) == "George Russell (RUS)"


def test_driver_permanent_number_defaults_to_none() -> None:
    driver = Driver(
        703,
        "MSC",
        "Michael",
        "Schumacher",
        datetime.date(1969, 1, 3),
        "German",
        "DEU",
    )

    assert driver.permanent_number is None


@pytest.mark.parametrize("code", ["RU", "RUSS", "rus"])
def test_driver_rejects_bad_code(code: str) -> None:
    with pytest.raises(ValueError, match="driver code"):
        Driver(1, code, "A", "B", datetime.date(2000, 1, 1), "X", "XXX")


def test_objects_cannot_be_changed(russell: Driver) -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        russell.code = "HAM"  # type: ignore[misc]


def test_equal_objects_can_be_dictionary_keys(russell: Driver) -> None:
    same_driver = dataclasses.replace(russell)
    points = {russell: 25.0}

    assert same_driver == russell
    assert points[same_driver] == 25.0


def test_team_and_circuit_str(mercedes: Team, red_bull_ring: Circuit) -> None:
    assert str(mercedes) == "Mercedes"
    assert str(red_bull_ring) == "Red Bull Ring (Spielberg, Austria)"


def test_race_str_and_circuit_link(austria_2024: Race) -> None:
    assert str(austria_2024) == "2024 Austrian Grand Prix (round 11)"
    assert austria_2024.circuit.country == "Austria"


def test_race_rejects_round_zero(austria_2024: Race) -> None:
    with pytest.raises(ValueError, match="round"):
        dataclasses.replace(austria_2024, round=0)


@pytest.mark.parametrize(
    ("has_sprint", "sprint_laps"), [(True, None), (False, 23)]
)
def test_race_rejects_sprint_mismatch(
    austria_2024: Race, has_sprint: bool, sprint_laps: int | None
) -> None:
    with pytest.raises(ValueError, match="sprint_laps"):
        dataclasses.replace(
            austria_2024, has_sprint=has_sprint, sprint_laps=sprint_laps
        )


def test_winning_result_helpers(win: RaceResult) -> None:
    assert win.is_win()
    assert win.is_podium()
    assert win.scored_points()
    assert not win.is_dnf()
    assert not win.is_sprint()
    assert not win.has_fastest_lap()
    assert not win.started_from_pit_lane()


def test_unclassified_result_is_dnf(win: RaceResult) -> None:
    retired = dataclasses.replace(
        win,
        position=18,
        points=0,
        laps=40,
        status="Retired",
        is_classified=False,
        finish_time=None,
    )

    assert retired.is_dnf()
    assert not retired.scored_points()
    assert not retired.is_podium()
    assert str(retired).startswith("NC ")


def test_classified_retirement_is_not_dnf(win: RaceResult) -> None:
    late_failure = dataclasses.replace(
        win, position=15, points=0, laps=69, status="Engine"
    )

    assert not late_failure.is_dnf()


def test_fastest_lap_and_pit_lane_start(win: RaceResult) -> None:
    result = dataclasses.replace(win, grid=0, fastest_lap_rank=1)

    assert result.has_fastest_lap()
    assert result.started_from_pit_lane()


def test_sprint_result_without_qualifying(win: RaceResult) -> None:
    sprint = dataclasses.replace(
        win,
        session="sprint",
        points=8,
        qualifying_position=None,
        qualifying_stage=None,
    )

    assert sprint.is_sprint()
    assert sprint.qualifying_stage is None


def test_result_str_and_repr(win: RaceResult) -> None:
    assert str(win) == "P1 George Russell (RUS), Mercedes, 25 pts, Finished"
    assert repr(win) == (
        "RaceResult(result_id=46107, race_id=1112, session='race', "
        "driver='RUS', team='Mercedes', position=1, points=25)"
    )


def test_half_points_are_shown(win: RaceResult) -> None:
    assert "12.5 pts" in str(dataclasses.replace(win, points=12.5))


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("session", "qualifying", "session"),
        ("qualifying_stage", "Q4", "qualifying stage"),
        ("grid", -1, "negative"),
        ("laps", -1, "negative"),
        ("points", -1, "negative"),
        ("position", 0, "position"),
    ],
)
def test_result_rejects_impossible_values(
    win: RaceResult, field: str, value: object, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        dataclasses.replace(win, **{field: value})
