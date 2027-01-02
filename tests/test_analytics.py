"""Tests for ``f1_championship_analyzer.analytics``.

The results are small hand-made objects, so the tests do not read any
file from ``data/``.
"""

import datetime
from dataclasses import replace

import pytest

from f1_championship_analyzer.analytics import (
    compare_drivers,
    get_driver_career,
    get_driver_metrics,
    get_team_career,
)
from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
)


def make_driver(driver_id: int, code: str) -> Driver:
    return Driver(
        driver_id=driver_id,
        code=code,
        first_name=code,
        last_name=code,
        date_of_birth=datetime.date(1995, 1, 1),
        nationality="Test",
        country_code="TST",
        permanent_number=driver_id,
    )


def make_team(team_id: int, name: str) -> Team:
    return Team(
        team_id=team_id, name=name, nationality="Test", country_code="TST"
    )


ALPHA = make_driver(1, "AAA")
BRAVO = make_driver(2, "BBB")
CHARLIE = make_driver(3, "CCC")
TEAM_T = make_team(10, "Team T")
TEAM_U = make_team(11, "Team U")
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


def make_race(
    race_id: int, season: int, round: int, has_sprint: bool = False
) -> Race:
    return Race(
        race_id=race_id,
        season=season,
        round=round,
        name=f"Race {race_id}",
        date=datetime.date(season, 1, 1) + datetime.timedelta(days=round),
        circuit=CIRCUIT,
        has_sprint=has_sprint,
        race_laps=50,
        sprint_laps=20 if has_sprint else None,
    )


def make_result(
    result_id: int,
    race: Race,
    driver: Driver,
    team: Team,
    position: int,
    points: float,
    *,
    session: str = "race",
    classified: bool = True,
    qualifying: int | None = None,
) -> RaceResult:
    """Build a RaceResult with sensible defaults for the other fields."""
    return RaceResult(
        result_id=result_id,
        race=race,
        session=session,
        driver=driver,
        team=team,
        car_number=1,
        grid=position,
        position=position,
        points=points,
        laps=50,
        status="Finished" if classified else "Retired",
        is_classified=classified,
        qualifying_position=qualifying,
        qualifying_stage="Q1" if qualifying is not None else None,
    )


@pytest.fixture
def season_results() -> list[RaceResult]:
    r101 = make_race(101, 2024, 1, has_sprint=True)
    r102 = make_race(102, 2024, 2)
    r103 = make_race(103, 2024, 3)
    r104 = make_race(104, 2024, 4)
    r201 = make_race(201, 2023, 1)
    return [
        make_result(1, r101, ALPHA, TEAM_T, 1, 25),
        make_result(2, r102, ALPHA, TEAM_T, 3, 15),
        make_result(3, r103, ALPHA, TEAM_T, 10, 1),
        make_result(4, r104, ALPHA, TEAM_T, 18, 0, classified=False),
        make_result(5, r101, ALPHA, TEAM_T, 1, 8, session="sprint"),
        make_result(6, r201, ALPHA, TEAM_T, 1, 25),
        make_result(7, r101, BRAVO, TEAM_T, 2, 18),
    ]


def test_driver_metrics_counts(season_results: list[RaceResult]) -> None:
    m = get_driver_metrics(season_results, 1, 2024)
    assert m.driver.driver_id == 1 and m.season == 2024
    assert (m.races, m.wins, m.podiums, m.dnfs) == (4, 1, 2, 1)
    assert m.points == 49  # 25 + 15 + 1 + 0 + 8 (sprint counts)


def test_driver_metrics_rates(season_results: list[RaceResult]) -> None:
    m = get_driver_metrics(season_results, 1, 2024)
    assert m.win_rate == 25.0
    assert m.podium_rate == 50.0
    assert m.dnf_rate == 25.0
    assert m.average_finish == pytest.approx(14 / 3)  # 1, 3, 10


def test_sprint_win_is_not_a_race_win() -> None:
    race = make_race(101, 2024, 1, has_sprint=True)
    results = [
        make_result(1, race, ALPHA, TEAM_T, 1, 8, session="sprint"),
        make_result(2, race, ALPHA, TEAM_T, 5, 10),
    ]
    m = get_driver_metrics(results, 1, 2024)
    assert (m.races, m.wins, m.podiums) == (1, 0, 0)
    assert m.points == 18


def test_average_finish_is_none_without_classified_finish() -> None:
    race = make_race(101, 2024, 1)
    results = [make_result(1, race, ALPHA, TEAM_T, 15, 0, classified=False)]
    m = get_driver_metrics(results, 1, 2024)
    assert m.average_finish is None
    assert m.dnf_rate == 100.0


def test_driver_metrics_unknown_driver_or_season_raises(
    season_results: list[RaceResult],
) -> None:
    with pytest.raises(ValueError, match="no race results"):
        get_driver_metrics(season_results, 1, 1999)
    with pytest.raises(ValueError, match="no race results"):
        get_driver_metrics(season_results, 99, 2024)


@pytest.fixture
def teammate_results() -> list[RaceResult]:
    r101 = make_race(101, 2024, 1, has_sprint=True)
    r102 = make_race(102, 2024, 2)
    r103 = make_race(103, 2024, 3)
    r104 = make_race(104, 2024, 4)
    r105 = make_race(105, 2024, 5)
    r201 = make_race(201, 2023, 1)
    return [
        make_result(1, r101, ALPHA, TEAM_T, 1, 25, qualifying=1),
        make_result(2, r101, BRAVO, TEAM_T, 2, 18, qualifying=2),
        make_result(3, r101, ALPHA, TEAM_T, 2, 7, session="sprint"),
        make_result(4, r101, BRAVO, TEAM_T, 1, 8, session="sprint"),
        make_result(
            5, r102, ALPHA, TEAM_T, 5, 0, classified=False, qualifying=4
        ),
        make_result(6, r102, BRAVO, TEAM_T, 4, 12, qualifying=3),
        make_result(7, r103, ALPHA, TEAM_T, 2, 18, qualifying=2),
        make_result(8, r103, BRAVO, TEAM_T, 3, 15, qualifying=2),
        make_result(9, r104, ALPHA, TEAM_T, 6, 8),
        make_result(10, r104, BRAVO, TEAM_T, 7, 6, qualifying=5),
        make_result(11, r105, ALPHA, TEAM_T, 1, 25, qualifying=1),
        make_result(12, r105, BRAVO, TEAM_U, 8, 4, qualifying=6),
        make_result(13, r201, ALPHA, TEAM_T, 1, 25, qualifying=1),
        make_result(14, r201, BRAVO, TEAM_T, 2, 18, qualifying=2),
        make_result(15, r101, CHARLIE, TEAM_U, 3, 15),
    ]


def test_head_to_head_counts(teammate_results: list[RaceResult]) -> None:
    h = compare_drivers(teammate_results, 1, 2, 2024)
    assert h.driver_1.driver_id == 1 and h.driver_2.driver_id == 2
    assert h.season == 2024
    assert h.races_together == 4
    assert (h.qualifying_wins_1, h.qualifying_wins_2) == (1, 1)
    assert h.qualifying_draws == 1
    assert (h.race_wins_1, h.race_wins_2) == (3, 0)
    assert h.points_1 == 58
    assert h.points_2 == 59
    assert h.points_delta == -1


def test_head_to_head_reverse_order_mirrors(
    teammate_results: list[RaceResult],
) -> None:
    h = compare_drivers(teammate_results, 2, 1, 2024)
    assert (h.qualifying_wins_1, h.qualifying_wins_2) == (1, 1)
    assert (h.race_wins_1, h.race_wins_2) == (0, 3)
    assert h.points_delta == 1


def test_head_to_head_not_teammates_raises(
    teammate_results: list[RaceResult],
) -> None:
    with pytest.raises(ValueError, match="never teammates"):
        compare_drivers(teammate_results, 1, 3, 2024)


def test_head_to_head_same_driver_raises(
    teammate_results: list[RaceResult],
) -> None:
    with pytest.raises(ValueError, match="two different drivers"):
        compare_drivers(teammate_results, 1, 1, 2024)


@pytest.fixture
def career_results() -> list[RaceResult]:
    """Three seasons of ALPHA against BRAVO; 2024 is won by BRAVO."""
    r201 = make_race(201, 2022, 1, has_sprint=True)
    r301 = make_race(301, 2023, 1)
    r401 = make_race(401, 2024, 1)
    return [
        replace(
            make_result(1, r201, ALPHA, TEAM_T, 1, 25), fastest_lap_rank=1
        ),
        replace(
            make_result(2, r201, ALPHA, TEAM_T, 1, 8, session="sprint"),
            fastest_lap_rank=1,
        ),
        make_result(3, r201, BRAVO, TEAM_T, 2, 18),
        make_result(4, r301, ALPHA, TEAM_U, 3, 15),
        make_result(5, r301, BRAVO, TEAM_T, 4, 12),
        make_result(6, r401, ALPHA, TEAM_U, 2, 18),
        make_result(7, r401, BRAVO, TEAM_T, 1, 25),
    ]


def test_driver_career_adds_up_all_seasons(
    career_results: list[RaceResult],
) -> None:
    c = get_driver_career(career_results, 1)
    assert c.driver.driver_id == 1
    assert (c.seasons, c.races, c.wins, c.podiums) == (3, 3, 1, 3)
    assert c.points == 66  # 25 + 8 (sprint) + 15 + 18


def test_driver_career_counts_grand_prix_fastest_laps_only(
    career_results: list[RaceResult],
) -> None:
    assert get_driver_career(career_results, 1).fastest_laps == 1


def test_driver_career_titles_are_seasons_led(
    career_results: list[RaceResult],
) -> None:
    assert get_driver_career(career_results, 1).titles == (2022, 2023)
    assert get_driver_career(career_results, 2).titles == (2024,)


def test_driver_career_gives_no_title_for_an_unfinished_season(
    career_results: list[RaceResult],
) -> None:
    c = get_driver_career(career_results, 2, unfinished_seasons={2024})
    assert c.titles == ()
    assert (c.seasons, c.wins, c.points) == (3, 1, 55)


def test_driver_career_without_results_raises(
    career_results: list[RaceResult],
) -> None:
    with pytest.raises(ValueError, match="no race results"):
        get_driver_career(career_results, 99)


def test_team_career_counts_one_race_for_two_cars(
    career_results: list[RaceResult],
) -> None:
    c = get_team_career(career_results, 10)
    assert c.team == TEAM_T
    assert (c.seasons, c.races) == (3, 3)  # four race results, three races
    assert (c.wins, c.podiums) == (2, 3)  # the sprint win does not count
    assert c.best_position == 1


def test_team_career_best_position_is_the_highest_rank() -> None:
    first = make_race(201, 2022, 1)
    second = make_race(301, 2023, 1)
    results = [
        make_result(1, first, ALPHA, TEAM_U, 1, 25),
        make_result(2, first, BRAVO, TEAM_T, 2, 18),
        make_result(3, second, ALPHA, TEAM_U, 1, 25),
        make_result(4, second, BRAVO, TEAM_T, 3, 15),
    ]
    assert get_team_career(results, 10).best_position == 2


def test_team_career_without_results_raises(
    career_results: list[RaceResult],
) -> None:
    with pytest.raises(ValueError, match="no race results"):
        get_team_career(career_results, 99)
