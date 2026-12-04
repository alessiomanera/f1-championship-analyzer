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
