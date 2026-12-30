"""Tests for ``f1_championship_analyzer.classification``.

The results are small hand-made objects, so the tests do not read any
file from ``data/``.
"""

import datetime

from f1_championship_analyzer.classification import (
    find_race,
    get_classification,
    get_qualifying_order,
)
from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
)

TEAM = Team(team_id=1, name="Team", nationality="Test", country_code="TST")
CIRCUIT = Circuit(
    circuit_id=1,
    name="Test Circuit",
    locality="Town",
    country="Testland",
    country_code="TST",
    latitude=0.0,
    longitude=0.0,
    altitude_m=0,
)


def make_driver(driver_id: int) -> Driver:
    return Driver(
        driver_id=driver_id,
        code=f"D{driver_id:02}",
        first_name="Test",
        last_name=f"Driver {driver_id}",
        date_of_birth=datetime.date(1995, 1, 1),
        nationality="Test",
        country_code="TST",
        permanent_number=driver_id,
    )


def make_race(race_id: int, round: int, has_sprint: bool = False) -> Race:
    return Race(
        race_id=race_id,
        season=2023,
        round=round,
        name=f"Race {race_id}",
        date=datetime.date(2023, 3, 1) + datetime.timedelta(days=round),
        circuit=CIRCUIT,
        has_sprint=has_sprint,
        race_laps=50,
        sprint_laps=20 if has_sprint else None,
    )


def make_result(
    race: Race,
    driver_id: int,
    position: int,
    *,
    session: str = "race",
    classified: bool = True,
    qualifying: int | None = None,
    stage: str | None = None,
) -> RaceResult:
    """Build a RaceResult with sensible defaults for the other fields."""
    return RaceResult(
        result_id=race.race_id * 100 + driver_id,
        race=race,
        session=session,
        driver=make_driver(driver_id),
        team=TEAM,
        car_number=driver_id,
        grid=position,
        position=position,
        points=0,
        laps=50,
        status="Finished" if classified else "Retired",
        is_classified=classified,
        qualifying_position=qualifying,
        qualifying_stage=stage,
    )


def driver_ids(results: list[RaceResult]) -> list[int]:
    return [result.driver.driver_id for result in results]


def test_find_race_matches_season_and_round() -> None:
    first, second = make_race(1, 1), make_race(2, 2)

    assert find_race([first, second], 2023, 2) is second
    assert find_race([first, second], 2023, 3) is None
    assert find_race([first, second], 2024, 1) is None


def test_classification_follows_the_finishing_order() -> None:
    race, other = make_race(1, 1, has_sprint=True), make_race(2, 2)
    results = [
        make_result(race, 3, 3, classified=False),
        make_result(race, 1, 1),
        make_result(race, 9, 1, session="sprint"),
        make_result(other, 8, 1),
        make_result(race, 2, 2),
    ]

    assert driver_ids(get_classification(results, race)) == [1, 2, 3]
    assert driver_ids(get_classification(results, race, "sprint")) == [9]


def test_classification_of_a_missing_sprint_is_empty() -> None:
    race = make_race(1, 1)

    assert get_classification([make_result(race, 1, 1)], race, "sprint") == []


def test_qualifying_order_puts_missing_positions_last() -> None:
    race = make_race(1, 1)
    results = [
        make_result(race, 1, 1, qualifying=2, stage="Q3"),
        make_result(race, 2, 2, qualifying=None, stage=None),
        make_result(race, 3, 3, qualifying=1, stage="Q3"),
    ]

    assert driver_ids(get_qualifying_order(results, race)) == [3, 1, 2]


def test_qualifying_tie_puts_the_later_stage_first() -> None:
    race = make_race(1, 1)
    results = [
        make_result(race, 1, 1, qualifying=15, stage="Q1"),
        make_result(race, 2, 2, qualifying=15, stage="Q2"),
    ]

    assert driver_ids(get_qualifying_order(results, race)) == [2, 1]
