"""Tests for ``f1_championship_analyzer.loader``.

Most tests write a few real rows of ``data/cleaned/`` into a temporary
folder, so each test controls exactly what the loader reads. The last
test loads the real files once.
"""

import datetime
from pathlib import Path

import pytest

from f1_championship_analyzer.loader import (
    DEFAULT_DATA_DIR,
    DataError,
    load_data,
)

SAMPLE = {
    "driver.csv": """\
driver_id,code,first_name,last_name,date_of_birth,nationality,\
country_code,permanent_number
703,MSC,Michael,Schumacher,1969-01-03,German,DEU,
831,VER,Max,Verstappen,1997-09-30,Dutch,NLD,3
847,RUS,George,Russell,1998-02-15,British,GBR,63
""",
    "team.csv": """\
team_id,name,nationality,country_code
6,Ferrari,Italian,ITA
48,Mercedes,German,DEU
191,Red Bull,Austrian,AUT
""",
    "circuit.csv": """\
circuit_id,name,locality,country,country_code,latitude,longitude,altitude_m
34,Red Bull Ring,Spielberg,Austria,AUT,47.2197,14.7647,678
61,Bahrain International Circuit,Sakhir,Bahrain,BHR,26.0325,50.5106,7
""",
    "race.csv": """\
race_id,season,round,name,date,circuit_id,has_sprint,race_laps,sprint_laps
751,2006,1,Bahrain Grand Prix,2006-03-12,61,false,57,
1112,2024,11,Austrian Grand Prix,2024-06-30,34,true,71,23
""",
    "result.csv": """\
result_id,race_id,session,driver_id,team_id,car_number,grid,position,\
points,laps,finish_time,fastest_lap_rank,status,is_classified,\
qualifying_position,qualifying_stage
21561,751,race,703,6,5,1,2,8,57,01:29:47.451,2,Finished,true,1,Q3
46107,1112,race,847,48,63,3,1,25,71,01:24:22.798,5,Finished,true,3,Q3
46131,1112,sprint,831,191,1,1,1,8,23,00:26:41.389,3,Finished,true,,
""",
}


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    """A folder holding the five sample tables."""
    for name, text in SAMPLE.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def replace_in(folder: Path, name: str, old: str, new: str) -> None:
    """Edit one sample file to break it in a controlled way."""
    path = folder / name
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_loads_every_row(data_dir: Path) -> None:
    data = load_data(data_dir)

    assert sorted(data.drivers) == [703, 831, 847]
    assert sorted(data.teams) == [6, 48, 191]
    assert sorted(data.circuits) == [34, 61]
    assert sorted(data.races) == [751, 1112]
    assert [r.result_id for r in data.results] == [21561, 46107, 46131]


def test_converts_types(data_dir: Path) -> None:
    data = load_data(data_dir)
    win = data.results[1]

    assert data.drivers[847].date_of_birth == datetime.date(1998, 2, 15)
    assert data.circuits[34].latitude == 47.2197
    assert data.races[1112].has_sprint is True
    assert win.points == 25.0
    assert win.is_classified is True
    assert win.finish_time == datetime.timedelta(
        hours=1, minutes=24, seconds=22.798
    )


def test_empty_cells_become_none(data_dir: Path) -> None:
    data = load_data(data_dir)
    sprint = data.results[2]

    assert data.drivers[703].permanent_number is None
    assert data.races[751].sprint_laps is None
    assert sprint.qualifying_position is None
    assert sprint.qualifying_stage is None


def test_links_objects_by_id(data_dir: Path) -> None:
    data = load_data(data_dir)
    win = data.results[1]

    assert win.race is data.races[1112]
    assert win.driver is data.drivers[847]
    assert win.team is data.teams[48]
    assert win.race.circuit is data.circuits[34]
    assert str(win) == "P1 George Russell (RUS), Mercedes, 25 pts, Finished"


def test_missing_file(data_dir: Path) -> None:
    (data_dir / "team.csv").unlink()

    with pytest.raises(DataError, match="data file not found: .*team.csv"):
        load_data(data_dir)


def test_unknown_id_names_file_and_line(data_dir: Path) -> None:
    replace_in(
        data_dir, "result.csv", "46107,1112,race,847", "46107,1112,race,999"
    )

    with pytest.raises(
        DataError, match="result.csv, line 3: unknown driver_id 999"
    ):
        load_data(data_dir)


def test_empty_required_cell(data_dir: Path) -> None:
    replace_in(data_dir, "team.csv", "6,Ferrari", "6,")

    with pytest.raises(DataError, match="team.csv, line 2: .*'name' is empty"):
        load_data(data_dir)


def test_missing_column(data_dir: Path) -> None:
    replace_in(data_dir, "team.csv", "team_id,name", "team_id,team_name")

    with pytest.raises(DataError, match="team.csv, line 2: missing column"):
        load_data(data_dir)


@pytest.mark.parametrize(
    ("name", "old", "new", "message"),
    [
        ("result.csv", "true,1,Q3", "yes,1,Q3", "not true or false"),
        ("result.csv", "01:29:47.451", "89:47.451", "not HH:MM:SS.sss"),
        ("driver.csv", "1969-01-03", "03/01/1969", "Invalid isoformat"),
    ],
)
def test_invalid_values(
    data_dir: Path, name: str, old: str, new: str, message: str
) -> None:
    replace_in(data_dir, name, old, new)

    with pytest.raises(DataError, match=f"{name}, line 2: .*{message}"):
        load_data(data_dir)


@pytest.mark.parametrize(
    ("new", "fields"),
    [("British", 6), ("British,GBR,63,63", 9)],
    ids=["short", "long"],
)
def test_row_length_names_file_and_line(
    data_dir: Path, new: str, fields: int
) -> None:
    replace_in(data_dir, "driver.csv", "British,GBR,63", new)

    with pytest.raises(
        DataError,
        match=f"driver.csv, line 4: {fields} fields, the header has 8",
    ):
        load_data(data_dir)


@pytest.mark.parametrize(
    ("name", "old", "new", "message"),
    [
        (
            "driver.csv",
            "847,RUS",
            "831,RUS",
            "line 4: duplicate driver_id 831",
        ),
        (
            "team.csv",
            "48,Mercedes",
            "6,Mercedes",
            "line 3: duplicate team_id 6",
        ),
        (
            "circuit.csv",
            "61,Bahrain",
            "34,Bahrain",
            "line 3: duplicate circuit_id 34",
        ),
        ("race.csv", "1112,2024", "751,2024", "line 3: duplicate race_id 751"),
    ],
)
def test_duplicate_id_names_file_line_and_id(
    data_dir: Path, name: str, old: str, new: str, message: str
) -> None:
    replace_in(data_dir, name, old, new)

    with pytest.raises(DataError, match=f"{name}, {message}"):
        load_data(data_dir)


def test_model_checks_are_reported(data_dir: Path) -> None:
    replace_in(data_dir, "race.csv", "true,71,23", "true,71,")

    with pytest.raises(DataError, match="race.csv, line 3: sprint_laps"):
        load_data(data_dir)


def test_loads_the_real_cleaned_data() -> None:
    data = load_data(DEFAULT_DATA_DIR)

    assert len(data.drivers) == 104
    assert len(data.teams) == 33
    assert len(data.circuits) == 39
    assert len(data.races) == 418
    assert len(data.results) == 9419
