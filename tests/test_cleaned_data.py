"""Checks on the CSV files in ``data/cleaned/`` and ``data/manual/``."""

import csv
import re
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CLEANED_DIR = DATA_DIR / "cleaned"
RAW_DIR = DATA_DIR / "raw"
DATA_README = DATA_DIR / "README.md"
CSV_FILES = sorted(
    [*DATA_DIR.glob("cleaned/*.csv"), *DATA_DIR.glob("manual/*.csv")]
)
UTF8_BOM = b"\xef\xbb\xbf"
# The cleaned data starts with the 2006 season (team decision, 4 Dec).
FIRST_SEASON = 2006

# The nine cleaned tables (#37) and their columns, in file order.
COLUMNS = {
    "driver.csv": [
        "driver_id",
        "code",
        "first_name",
        "last_name",
        "date_of_birth",
        "nationality",
        "country_code",
        "permanent_number",
    ],
    "team.csv": ["team_id", "name", "nationality", "country_code"],
    "circuit.csv": [
        "circuit_id",
        "name",
        "locality",
        "country",
        "country_code",
        "latitude",
        "longitude",
        "altitude_m",
    ],
    "race.csv": [
        "race_id",
        "season",
        "round",
        "name",
        "date",
        "circuit_id",
        "has_sprint",
        "race_laps",
        "sprint_laps",
    ],
    "result.csv": [
        "result_id",
        "race_id",
        "session",
        "driver_id",
        "team_id",
        "car_number",
        "grid",
        "position",
        "points",
        "laps",
        "finish_time",
        "fastest_lap_rank",
        "status",
        "is_classified",
        "qualifying_position",
        "qualifying_stage",
    ],
    "driver_standing_by_race.csv": [
        "standing_id",
        "race_id",
        "driver_id",
        "position",
        "points",
        "wins",
    ],
    "driver_standing_by_season.csv": [
        "standing_id",
        "season",
        "driver_id",
        "position",
        "points",
        "wins",
    ],
    "team_standing_by_race.csv": [
        "standing_id",
        "race_id",
        "team_id",
        "position",
        "points",
        "wins",
    ],
    "team_standing_by_season.csv": [
        "standing_id",
        "season",
        "team_id",
        "position",
        "points",
        "wins",
    ],
}
# The only columns that may hold an empty cell: no permanent number
# before 2014, no sprint at most races, no finish time for most
# retirements, no fastest lap rank without a timed lap or in the 2021
# to 2023 sprints, no qualifying on sprint rows or for a missed session.
OPTIONAL_COLUMNS = {
    "permanent_number",
    "sprint_laps",
    "finish_time",
    "fastest_lap_rank",
    "qualifying_position",
    "qualifying_stage",
}
# Columns that identify a row, so no two rows may share their values.
UNIQUE_KEYS = [
    ("driver.csv", ("driver_id",)),
    ("team.csv", ("team_id",)),
    ("circuit.csv", ("circuit_id",)),
    ("race.csv", ("race_id",)),
    ("race.csv", ("season", "round")),
    ("result.csv", ("result_id",)),
    ("result.csv", ("race_id", "session", "driver_id")),
    ("driver_standing_by_race.csv", ("standing_id",)),
    ("driver_standing_by_race.csv", ("race_id", "driver_id")),
    ("driver_standing_by_season.csv", ("standing_id",)),
    ("driver_standing_by_season.csv", ("season", "driver_id")),
    ("team_standing_by_race.csv", ("standing_id",)),
    ("team_standing_by_race.csv", ("race_id", "team_id")),
    ("team_standing_by_season.csv", ("standing_id",)),
    ("team_standing_by_season.csv", ("season", "team_id")),
]
# (file, column, parent file): each value must exist in the parent's
# column of the same name, so every id leads to a real row.
LINKS = [
    ("race.csv", "circuit_id", "circuit.csv"),
    ("result.csv", "race_id", "race.csv"),
    ("result.csv", "driver_id", "driver.csv"),
    ("result.csv", "team_id", "team.csv"),
    ("driver_standing_by_race.csv", "race_id", "race.csv"),
    ("driver_standing_by_race.csv", "driver_id", "driver.csv"),
    ("driver_standing_by_season.csv", "season", "race.csv"),
    ("driver_standing_by_season.csv", "driver_id", "driver.csv"),
    ("team_standing_by_race.csv", "race_id", "race.csv"),
    ("team_standing_by_race.csv", "team_id", "team.csv"),
    ("team_standing_by_season.csv", "season", "race.csv"),
    ("team_standing_by_season.csv", "team_id", "team.csv"),
]
# (file, column, user file): every row must be used by the user file,
# so drivers, teams, circuits and races without results are left out.
USED_BY = [
    ("driver.csv", "driver_id", "result.csv"),
    ("team.csv", "team_id", "result.csv"),
    ("circuit.csv", "circuit_id", "race.csv"),
    ("race.csv", "race_id", "result.csv"),
]
# Standings files: (file, raw table, driver_id or team_id, race or
# season column).
STANDINGS = [
    ("driver_standing_by_race.csv", "driverchampionship", "driver_id", "race"),
    (
        "driver_standing_by_season.csv",
        "driverchampionship",
        "driver_id",
        "season",
    ),
    ("team_standing_by_race.csv", "teamchampionship", "team_id", "race"),
    ("team_standing_by_season.csv", "teamchampionship", "team_id", "season"),
]
# Number of races, drivers' champion (last name) and constructors'
# champion of every complete season, as listed on formula1.com (read
# 5 Dec 2026): https://www.formula1.com/en/results/<year>/races,
# .../<year>/drivers and .../<year>/team. Team names are Jolpica's:
# formula1.com adds the engine ("Brawn Mercedes", "RBR Renault").
OFFICIAL_SEASONS = {
    2006: (18, "Alonso", "Renault"),
    2007: (17, "Räikkönen", "Ferrari"),
    2008: (18, "Hamilton", "Ferrari"),
    2009: (17, "Button", "Brawn"),
    2010: (19, "Vettel", "Red Bull"),
    2011: (19, "Vettel", "Red Bull"),
    2012: (20, "Vettel", "Red Bull"),
    2013: (19, "Vettel", "Red Bull"),
    2014: (19, "Hamilton", "Mercedes"),
    2015: (19, "Hamilton", "Mercedes"),
    2016: (21, "Rosberg", "Mercedes"),
    2017: (20, "Hamilton", "Mercedes"),
    2018: (21, "Hamilton", "Mercedes"),
    2019: (21, "Hamilton", "Mercedes"),
    2020: (17, "Hamilton", "Mercedes"),
    2021: (22, "Verstappen", "Mercedes"),
    2022: (22, "Verstappen", "Red Bull"),
    2023: (22, "Verstappen", "Red Bull"),
    2024: (24, "Verstappen", "McLaren"),
    2025: (24, "Norris", "McLaren"),
}
# Official qualifying order (driver ids, pole first) of one race from
# before 2023 and one from 2023 on, when Jolpica changed how it stores
# qualifying positions. Sources, read 4 Dec 2026:
# https://www.formula1.com/en/results/2021/races/1107/abu-dhabi/qualifying
# https://www.formula1.com/en/results/2024/races/1229/bahrain/qualifying
QUALIFYING_ORDER = {
    ("2021", "Abu Dhabi Grand Prix"): [
        "831",  # Verstappen
        "795",  # Hamilton
        "845",  # Norris
        "815",  # Perez
        "830",  # Sainz
        "820",  # Bottas
        "843",  # Leclerc
        "851",  # Tsunoda
        "838",  # Ocon
        "816",  # Ricciardo
        "763",  # Alonso
        "841",  # Gasly
        "840",  # Stroll
        "839",  # Giovinazzi
        "798",  # Vettel
        "848",  # Latifi
        "847",  # Russell
        "762",  # Raikkonen
        "852",  # Schumacher
        "853",  # Mazepin
    ],
    ("2024", "Bahrain Grand Prix"): [
        "831",  # Verstappen
        "843",  # Leclerc
        "847",  # Russell
        "830",  # Sainz
        "815",  # Perez
        "763",  # Alonso
        "845",  # Norris
        "857",  # Piastri
        "795",  # Hamilton
        "807",  # Hulkenberg
        "851",  # Tsunoda
        "840",  # Stroll
        "846",  # Albon
        "816",  # Ricciardo
        "824",  # Magnussen
        "820",  # Bottas
        "854",  # Zhou
        "856",  # Sargeant
        "838",  # Ocon
        "841",  # Gasly
    ],
}
QUALIFYING_STAGES = {"Q1", "Q2", "Q3"}
# The 2021 Belgian Grand Prix ran only behind the safety car, so it had
# no fastest lap.
RACES_WITHOUT_FASTEST_LAP = {"1047"}
# Texts that stand for a missing value; an empty cell is the only way
# the cleaned data writes one.
PLACEHOLDERS = {"na", "n/a", "nan", "none", "null", "\\n", "-", "?"}
# From 2023 Jolpica writes "Lapped" without the number of laps and
# keeps a time for lapped and retired drivers.
TIMING_CHANGE_SEASON = 2023
LAP_DEFICIT = re.compile(r"\+\d+ Laps?")
# Results before 2023 with a time but not "Finished": two drivers
# disqualified after the flag, and Jolpica's 2011 Malaysian and 2015
# Belgian Grand Prix rows.
TIMED_BEFORE_2023 = {"27808", "31959", "33848", "38025"}
FINISH_TIME = re.compile(r"\d{2}:\d{2}:\d{2}\.\d{3}")


def read_csv(path: Path) -> list[dict[str, str]]:
    """Return every row of a CSV file as a dict."""
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def read_cleaned(name: str) -> list[dict[str, str]]:
    """Return every row of ``data/cleaned/<name>``."""
    return read_csv(CLEANED_DIR / name)


def raw_by_id(name: str) -> dict[str, dict[str, str]]:
    """Return the rows of ``data/raw/formula_one_<name>.csv`` by id."""
    rows = read_csv(RAW_DIR / f"formula_one_{name}.csv")
    return {row["id"]: row for row in rows}


def column_guide() -> dict[str, list[str]]:
    """Return the columns ``data/README.md`` lists for each cleaned file.

    Each file has a heading such as ``### `driver.csv` `` followed by a
    table whose rows start with the column name in backticks.
    """
    guide: dict[str, list[str]] = {}
    columns = None
    for line in DATA_README.read_text(encoding="utf-8").splitlines():
        heading = re.fullmatch(r"### `([a-z_]+\.csv)`", line.strip())
        if heading:
            columns = guide.setdefault(heading.group(1), [])
        elif line.startswith("#"):
            columns = None
        elif columns is not None:
            cell = re.match(r"\| `([a-z_]+)` \|", line)
            if cell:
                columns.append(cell.group(1))
    return guide


def test_cleaned_folder_holds_exactly_the_nine_tables() -> None:
    """The old files are gone and no table is missing."""
    names = {path.name for path in CLEANED_DIR.glob("*.csv")}
    assert names == set(COLUMNS)


@pytest.mark.parametrize("path", CSV_FILES, ids=lambda path: path.name)
def test_csv_name_is_lowercase(path: Path) -> None:
    """Lowercase names match on every OS, case-sensitive or not."""
    assert path.name == path.name.lower()


@pytest.mark.parametrize("path", CSV_FILES, ids=lambda path: path.name)
def test_csv_has_no_byte_order_mark(path: Path) -> None:
    """Loaders open these files with plain ``utf-8``, which keeps a BOM."""
    assert not path.read_bytes().startswith(UTF8_BOM)


@pytest.mark.parametrize("name", COLUMNS)
def test_columns_are_the_agreed_ones(name: str) -> None:
    """Each file has exactly the columns agreed in #37, in order."""
    with (CLEANED_DIR / name).open(encoding="utf-8", newline="") as file:
        header = next(csv.reader(file))
    assert header == COLUMNS[name]


@pytest.mark.parametrize("name", COLUMNS)
def test_column_guide_lists_every_column(name: str) -> None:
    """``data/README.md`` explains every column, so it cannot go stale."""
    assert column_guide().get(name) == COLUMNS[name]


@pytest.mark.parametrize("name", COLUMNS)
def test_only_optional_columns_have_empty_cells(name: str) -> None:
    """Every value is filled except where no value exists."""
    rows = read_cleaned(name)
    assert rows
    empty = {
        column
        for row in rows
        for column, value in row.items()
        if not value and column not in OPTIONAL_COLUMNS
    }
    assert not empty


@pytest.mark.parametrize("path", CSV_FILES, ids=lambda path: path.name)
def test_no_cell_is_a_placeholder(path: Path) -> None:
    """A missing value is an empty cell, never ``NA``, ``None`` or spaces."""
    bad = {
        (column, value)
        for row in read_csv(path)
        for column, value in row.items()
        if value.strip().lower() in PLACEHOLDERS or value != value.strip()
    }
    assert not bad


@pytest.mark.parametrize("name", COLUMNS)
def test_booleans_are_true_or_false(name: str) -> None:
    """Columns named ``is_...`` or ``has_...`` hold ``true`` or ``false``."""
    rows = read_cleaned(name)
    bad = {
        row[column]
        for row in rows
        for column in row
        if column.startswith(("is_", "has_"))
        and row[column] not in {"true", "false"}
    }
    assert not bad


def test_session_is_race_or_sprint() -> None:
    """``session`` uses words, not Jolpica's ``R`` and ``SR``."""
    sessions = {row["session"] for row in read_cleaned("result.csv")}
    assert sessions == {"race", "sprint"}


@pytest.mark.parametrize(
    ("name", "key"), UNIQUE_KEYS, ids=lambda value: str(value)
)
def test_key_is_unique(name: str, key: tuple[str, ...]) -> None:
    """No two rows share the values of a key."""
    rows = read_cleaned(name)
    values = [tuple(row[column] for column in key) for row in rows]
    assert len(values) == len(set(values))


@pytest.mark.parametrize(("name", "column", "parent"), LINKS)
def test_every_id_points_to_an_existing_row(
    name: str, column: str, parent: str
) -> None:
    """The loader can follow every id to a row of the parent file."""
    known = {row[column] for row in read_cleaned(parent)}
    rows = read_cleaned(name)
    assert rows
    unknown = [row[column] for row in rows if row[column] not in known]
    assert not unknown, f"{len(unknown)} rows, first: {unknown[:5]}"


@pytest.mark.parametrize(("name", "column", "user"), USED_BY)
def test_every_row_is_used(name: str, column: str, user: str) -> None:
    """Only drivers, teams, circuits and races with results are kept."""
    used = {row[column] for row in read_cleaned(user)}
    unused = [
        row[column] for row in read_cleaned(name) if row[column] not in used
    ]
    assert not unused, f"{len(unused)} rows, first: {unused[:5]}"


def test_drivers_match_raw_ids() -> None:
    """Each ``driver_id`` is Jolpica's id of the same driver."""
    raw = raw_by_id("driver")
    wrong = [
        row["driver_id"]
        for row in read_cleaned("driver.csv")
        if (
            row["code"],
            row["first_name"],
            row["last_name"],
            row["permanent_number"],
        )
        != (
            raw[row["driver_id"]]["abbreviation"],
            raw[row["driver_id"]]["forename"],
            raw[row["driver_id"]]["surname"],
            raw[row["driver_id"]]["permanent_car_number"],
        )
    ]
    assert not wrong, f"{len(wrong)} drivers, first: {wrong[:5]}"


def test_teams_and_circuits_match_raw_ids() -> None:
    """Each ``team_id`` and ``circuit_id`` is Jolpica's id of the row."""
    teams = raw_by_id("team")
    circuits = raw_by_id("circuit")
    wrong = [
        row["team_id"]
        for row in read_cleaned("team.csv")
        if row["name"] != teams[row["team_id"]]["name"]
    ] + [
        row["circuit_id"]
        for row in read_cleaned("circuit.csv")
        if (row["name"], row["latitude"], row["longitude"])
        != (
            circuits[row["circuit_id"]]["name"],
            circuits[row["circuit_id"]]["latitude"],
            circuits[row["circuit_id"]]["longitude"],
        )
    ]
    assert not wrong, f"{len(wrong)} rows, first: {wrong[:5]}"


def test_races_match_raw_round_ids() -> None:
    """Each ``race_id`` is the id of the same round in Jolpica."""
    rounds = raw_by_id("round")
    seasons = raw_by_id("season")
    wrong = []
    for row in read_cleaned("race.csv"):
        raw = rounds[row["race_id"]]
        expected = (
            seasons[raw["season_id"]]["year"],
            raw["number"],
            raw["name"],
            raw["date"],
            raw["circuit_id"],
        )
        actual = (
            row["season"],
            row["round"],
            row["name"],
            row["date"],
            row["circuit_id"],
        )
        if actual != expected:
            wrong.append(row["race_id"])
    assert not wrong, f"{len(wrong)} races, first: {wrong[:5]}"


def test_results_match_raw_session_entry_ids() -> None:
    """Each ``result_id`` is the id of the same session entry in Jolpica.

    The raw entry must belong to the same race and session and to the
    same driver, team and car, so no result can sit on the wrong id.
    """
    entries = raw_by_id("sessionentry")
    sessions = raw_by_id("session")
    round_entries = raw_by_id("roundentry")
    team_drivers = raw_by_id("teamdriver")
    session_names = {"R": "race", "SR": "sprint"}
    wrong = []
    for row in read_cleaned("result.csv"):
        raw = entries[row["result_id"]]
        session = sessions[raw["session_id"]]
        round_entry = round_entries[raw["round_entry_id"]]
        seat = team_drivers[round_entry["team_driver_id"]]
        expected = (
            session["round_id"],
            session_names.get(session["type"]),
            seat["driver_id"],
            seat["team_id"],
            round_entry["car_number"],
            raw["position"],
            raw["points"],
            # Jolpica writes 0 for "no timed lap"; the cleaned file
            # leaves the cell empty, as for any missing value.
            "" if raw["fastest_lap_rank"] == "0" else raw["fastest_lap_rank"],
        )
        actual = (
            row["race_id"],
            row["session"],
            row["driver_id"],
            row["team_id"],
            row["car_number"],
            row["position"],
            row["points"],
            row["fastest_lap_rank"],
        )
        if actual != expected:
            wrong.append(row["result_id"])
    assert not wrong, f"{len(wrong)} results, first: {wrong[:5]}"


@pytest.mark.parametrize(("name", "table", "owner", "period"), STANDINGS)
def test_standings_match_raw_championship_ids(
    name: str, table: str, owner: str, period: str
) -> None:
    """Each ``standing_id`` is Jolpica's id of the same standing.

    A standing per race is the one after the race itself, not after
    the sprint, so each race has one standing per driver or team.
    """
    raw_standings = raw_by_id(table)
    sessions = raw_by_id("session")
    wrong = []
    for row in read_cleaned(name):
        raw = raw_standings[row["standing_id"]]
        session = sessions[raw["session_id"]]
        if period == "race":
            place = (row["race_id"], "R")
            raw_place = (session["round_id"], session["type"])
        else:
            place = (row["season"],)
            raw_place = (raw["year"],)
        actual = (*place, row[owner], row["position"], row["points"])
        expected = (
            *raw_place,
            raw[owner],
            raw["position"],
            raw["points"],
        )
        if actual != expected or row["wins"] != raw["win_count"]:
            wrong.append(row["standing_id"])
    assert not wrong, f"{len(wrong)} standings, first: {wrong[:5]}"


@pytest.mark.parametrize(
    ("name", "owner"), [("driver", "driver_id"), ("team", "team_id")]
)
def test_season_standing_is_the_last_race_standing(
    name: str, owner: str
) -> None:
    """The end-of-season table equals the table after the last race."""
    last_race = {}
    for race in read_cleaned("race.csv"):
        season = race["season"]
        if season not in last_race or int(race["round"]) > int(
            last_race[season]["round"]
        ):
            last_race[season] = race
    race_season = {
        race["race_id"]: season for season, race in last_race.items()
    }
    fields = ("standing_id", owner, "position", "points", "wins")
    after_last_race = {
        (race_season[row["race_id"]], *(row[f] for f in fields))
        for row in read_cleaned(f"{name}_standing_by_race.csv")
        if row["race_id"] in race_season
    }
    by_season = {
        (row["season"], *(row[f] for f in fields))
        for row in read_cleaned(f"{name}_standing_by_season.csv")
    }
    assert by_season == after_last_race


def test_manual_birthdates_name_the_right_driver() -> None:
    """Each hand-filled birth date sits on the driver it names.

    The ids in ``data/manual/driver_birthdates.csv`` are driver ids,
    never row numbers, so a date cannot land on another driver.
    """
    raw = raw_by_id("driver")
    rows = read_csv(DATA_DIR / "manual" / "driver_birthdates.csv")
    assert rows
    wrong = [
        row["driver_id"]
        for row in rows
        if (row["driver_forename"], row["driver_surname"])
        != (
            raw[row["driver_id"]]["forename"],
            raw[row["driver_id"]]["surname"],
        )
    ]
    assert not wrong


@pytest.mark.parametrize("name", ["race.csv", "driver_standing_by_season.csv"])
def test_no_season_before_first_season(name: str) -> None:
    """No cleaned row belongs to a season before ``FIRST_SEASON``."""
    seasons = {int(row["season"]) for row in read_cleaned(name)}
    assert seasons
    assert min(seasons) == FIRST_SEASON


@pytest.mark.parametrize("year", OFFICIAL_SEASONS)
def test_season_matches_official_results(year: int) -> None:
    """Race count and both champions match formula1.com."""
    drivers = {row["driver_id"]: row for row in read_cleaned("driver.csv")}
    teams = {row["team_id"]: row for row in read_cleaned("team.csv")}
    season = str(year)
    races = [
        row for row in read_cleaned("race.csv") if row["season"] == season
    ]
    [driver_champion] = [
        drivers[row["driver_id"]]["last_name"]
        for row in read_cleaned("driver_standing_by_season.csv")
        if row["season"] == season and row["position"] == "1"
    ]
    [team_champion] = [
        teams[row["team_id"]]["name"]
        for row in read_cleaned("team_standing_by_season.csv")
        if row["season"] == season and row["position"] == "1"
    ]
    actual = (len(races), driver_champion, team_champion)
    assert actual == OFFICIAL_SEASONS[year]


@pytest.mark.parametrize(
    ("year", "name"), QUALIFYING_ORDER, ids=lambda value: value
)
def test_qualifying_matches_official_classification(
    year: str, name: str
) -> None:
    """Race rows carry the official qualifying position and stage.

    Both races had 20 cars: the top 10 reached Q3, places 11 to 15
    were knocked out in Q2 and places 16 to 20 in Q1.
    """
    [race_id] = [
        row["race_id"]
        for row in read_cleaned("race.csv")
        if row["season"] == year and row["name"] == name
    ]
    actual = {
        row["driver_id"]: (row["qualifying_position"], row["qualifying_stage"])
        for row in read_cleaned("result.csv")
        if row["race_id"] == race_id and row["session"] == "race"
    }
    expected = {}
    for position, driver_id in enumerate(QUALIFYING_ORDER[year, name], 1):
        stage = "Q3" if position <= 10 else "Q2" if position <= 15 else "Q1"
        expected[driver_id] = (str(position), stage)
    assert actual == expected


def test_every_race_has_one_fastest_lap() -> None:
    """Each race has exactly one result with ``fastest_lap_rank`` 1.

    Sprints have at most one: Jolpica has no fastest lap ranks for the
    2021 to 2023 sprints. No rank is ``0``, which would sort first.
    """
    fastest: dict[tuple[str, str], int] = {}
    for row in read_cleaned("result.csv"):
        key = (row["race_id"], row["session"])
        fastest[key] = fastest.get(key, 0) + (row["fastest_lap_rank"] == "1")
    wrong = [
        key
        for key, count in fastest.items()
        if count > 1
        or (
            count == 0
            and key[1] == "race"
            and key[0] not in RACES_WITHOUT_FASTEST_LAP
        )
    ]
    assert not wrong, f"{len(wrong)} sessions, first: {wrong[:5]}"
    ranks = {row["fastest_lap_rank"] for row in read_cleaned("result.csv")}
    assert "0" not in ranks


def results_with_season() -> list[tuple[int, dict[str, str]]]:
    """Return every result with the season of its race."""
    season = {
        row["race_id"]: int(row["season"]) for row in read_cleaned("race.csv")
    }
    return [
        (season[row["race_id"]], row) for row in read_cleaned("result.csv")
    ]


def test_lap_deficit_until_2022_lapped_from_2023() -> None:
    """Jolpica writes ``+1 Lap`` until 2022 and ``Lapped`` from 2023."""
    bad = [
        row["result_id"]
        for season, row in results_with_season()
        if (
            LAP_DEFICIT.fullmatch(row["status"])
            and season >= TIMING_CHANGE_SEASON
        )
        or (row["status"] == "Lapped" and season < TIMING_CHANGE_SEASON)
    ]
    assert not bad, f"{len(bad)} rows, first: {bad[:5]}"


def test_finish_time_follows_the_status() -> None:
    """Every finisher has a time; lapped drivers have one from 2023.

    Before 2023 only the results in ``TIMED_BEFORE_2023`` have a time
    without ``Finished``.
    """
    bad = [
        row["result_id"]
        for season, row in results_with_season()
        if (row["status"] == "Finished" and not row["finish_time"])
        or (row["status"] == "Lapped" and not row["finish_time"])
        or (
            season < TIMING_CHANGE_SEASON
            and row["status"] != "Finished"
            and row["finish_time"]
            and row["result_id"] not in TIMED_BEFORE_2023
        )
    ]
    assert not bad, f"{len(bad)} rows, first: {bad[:5]}"


def test_finish_time_has_three_decimals() -> None:
    """Every time is ``HH:MM:SS.sss`` and equals Jolpica's time.

    Jolpica drops trailing zeros (``01:30:50.16``), so only zeros may
    be added to its value.
    """
    entries = raw_by_id("sessionentry")
    bad = []
    for row in read_cleaned("result.csv"):
        time = row["finish_time"]
        raw_time = entries[row["result_id"]]["time"]
        # What the cleaning added to Jolpica's value: only "." and "0".
        added = time.removeprefix(raw_time)
        if time and (
            not FINISH_TIME.fullmatch(time) or set(added) - {".", "0"}
        ):
            bad.append((row["result_id"], time))
    assert not bad, f"{len(bad)} rows, first: {bad[:5]}"


def test_sprint_rows_have_no_qualifying() -> None:
    """Sprint qualifying is left out, so sprint rows stay empty."""
    filled = [
        row["result_id"]
        for row in read_cleaned("result.csv")
        if row["session"] == "sprint"
        and (row["qualifying_position"] or row["qualifying_stage"])
    ]
    assert not filled, f"{len(filled)} rows, first: {filled[:5]}"


def test_qualifying_stage_is_a_session_or_empty() -> None:
    """The stage is the last session reached, and every position has one.

    The stage can be filled without a position: Jolpica has 4
    qualifying entries without a position.
    """
    bad = [
        row["result_id"]
        for row in read_cleaned("result.csv")
        if row["qualifying_stage"] not in {"", *QUALIFYING_STAGES}
        or (row["qualifying_position"] and not row["qualifying_stage"])
    ]
    assert not bad, f"{len(bad)} rows, first: {bad[:5]}"
