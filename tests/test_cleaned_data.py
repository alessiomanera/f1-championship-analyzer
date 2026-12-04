"""Checks on the CSV files in ``data/cleaned/`` and ``data/manual/``."""

import csv
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CLEANED_DIR = DATA_DIR / "cleaned"
CSV_FILES = sorted(
    [*DATA_DIR.glob("cleaned/*.csv"), *DATA_DIR.glob("manual/*.csv")]
)
UTF8_BOM = b"\xef\xbb\xbf"
RESULT_FILES = ["session_entry.csv", "merged_session_info.csv"]
# The cleaned data starts with the 2006 season (team decision, 4 Dec).
FIRST_SEASON = 2006
# Each cleaned file that records a season, and the column holding it
# (a year such as "2006" or a date such as "2006-03-12").
YEAR_COLUMNS = [
    ("season.csv", "season_year"),
    ("round.csv", "round_date"),
    ("merged_session_info.csv", "round_date"),
    ("driver_championship.csv", "driver_championship_year"),
    ("merged_driver_championship_info.csv", "driver_championship_year"),
    ("merged_team_championship_info.csv", "round_date"),
    ("merged_driver_info.csv", "season_year"),
]
# Files without a season column: each row must point to a kept parent.
PARENT_LINKS = [
    ("session.csv", "round_id", "round.csv"),
    ("session_entry.csv", "session_id", "session.csv"),
    ("team_championship.csv", "session_id", "session.csv"),
]
# Drivers, teams and circuits have no date: each must be used by a
# kept season, through a seat or a round.
USED_IDS = [
    ("driver.csv", "driver_id", "merged_driver_info.csv"),
    ("team.csv", "team_id", "merged_driver_info.csv"),
    ("team_members.csv", "team_id", "merged_driver_info.csv"),
    ("circuit.csv", "circuit_id", "round.csv"),
]


def read_cleaned(name: str) -> list[dict[str, str]]:
    """Return every row of ``data/cleaned/<name>`` as a dict."""
    with (CLEANED_DIR / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_cleaned_files_exist() -> None:
    """The glob finds the cleaned files, so the checks below run."""
    assert len(CSV_FILES) >= 16


@pytest.mark.parametrize("path", CSV_FILES, ids=lambda path: path.name)
def test_csv_name_is_lowercase(path: Path) -> None:
    """Lowercase names match on every OS, case-sensitive or not."""
    assert path.name == path.name.lower()


@pytest.mark.parametrize("path", CSV_FILES, ids=lambda path: path.name)
def test_csv_has_no_byte_order_mark(path: Path) -> None:
    """Loaders open these files with plain ``utf-8``, which keeps a BOM."""
    assert not path.read_bytes().startswith(UTF8_BOM)


@pytest.mark.parametrize("name", RESULT_FILES)
def test_every_result_has_a_known_driver_and_team(name: str) -> None:
    """Every race and sprint result links to an existing driver and team.

    The models, standings and head-to-head code (#6, #7, #8) join each
    result to its driver and team through these two ids.
    """
    driver_ids = {row["driver_id"] for row in read_cleaned("driver.csv")}
    team_ids = {row["team_id"] for row in read_cleaned("team.csv")}
    rows = read_cleaned(name)
    assert rows
    assert {"driver_id", "team_id"} <= rows[0].keys()
    unknown = [
        row["session_entry_id"]
        for row in rows
        if row["driver_id"] not in driver_ids or row["team_id"] not in team_ids
    ]
    assert not unknown, f"{len(unknown)} results, first: {unknown[:5]}"


@pytest.mark.parametrize(("name", "column"), YEAR_COLUMNS)
def test_no_season_before_first_season(name: str, column: str) -> None:
    """No cleaned row belongs to a season before ``FIRST_SEASON``."""
    rows = read_cleaned(name)
    assert rows
    too_old = [
        row[column] for row in rows if int(row[column][:4]) < FIRST_SEASON
    ]
    assert not too_old, f"{len(too_old)} rows, first: {too_old[:5]}"


@pytest.mark.parametrize(("name", "column", "parent"), PARENT_LINKS)
def test_every_row_links_to_a_kept_parent(
    name: str, column: str, parent: str
) -> None:
    """Rows without a season column belong to a kept round or session."""
    kept = {row[column] for row in read_cleaned(parent)}
    rows = read_cleaned(name)
    assert rows
    orphans = [row[column] for row in rows if row[column] not in kept]
    assert not orphans, f"{len(orphans)} rows, first: {orphans[:5]}"


@pytest.mark.parametrize(("name", "column", "user"), USED_IDS)
def test_every_driver_team_and_circuit_is_used(
    name: str, column: str, user: str
) -> None:
    """Drivers, teams and circuits appear only if a kept season uses them."""
    used = {row[column] for row in read_cleaned(user)}
    rows = read_cleaned(name)
    assert rows
    unused = [row[column] for row in rows if row[column] not in used]
    assert not unused, f"{len(unused)} rows, first: {unused[:5]}"
