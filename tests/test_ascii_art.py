"""Tests for the ASCII art lookup and the ids in ``data/ASCII/``."""

import csv
from pathlib import Path

import pytest

from f1_championship_analyzer.ascii_art import load_ascii_matrix

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def art_csv(tmp_path):
    path = tmp_path / "driver_ascii_matrices.csv"
    path.write_text(
        'driver_id,ascii_matrix\n83,"[[1,2]]"\n830,"[[3,4],[5,6]]"\n',
        encoding="utf-8",
    )
    return path


def test_load_ascii_matrix_finds_the_row_by_id(art_csv):
    assert load_ascii_matrix(art_csv, "driver_id", 830) == [[3, 4], [5, 6]]


def test_load_ascii_matrix_accepts_a_country_code(tmp_path):
    path = tmp_path / "flag_ascii_matrices.csv"
    path.write_text(
        'country_code,ascii_matrix\nITA,"[[7]]"\n', encoding="utf-8"
    )

    assert load_ascii_matrix(path, "country_code", "ITA") == [[7]]


def test_load_ascii_matrix_returns_none_for_an_id_without_art(art_csv):
    assert load_ascii_matrix(art_csv, "driver_id", 8) is None


def test_load_ascii_matrix_returns_none_without_the_file(tmp_path):
    missing = tmp_path / "missing.csv"

    assert load_ascii_matrix(missing, "driver_id", 830) is None


def read_column(path, column):
    with path.open(newline="", encoding="utf-8") as handle:
        return [row[column] for row in csv.DictReader(handle)]


@pytest.mark.parametrize(
    ("art_file", "id_column", "tables"),
    [
        ("driver_ascii_matrices.csv", "driver_id", ["driver.csv"]),
        ("logo_ascii_matrices.csv", "team_id", ["team.csv"]),
        ("circuit_ascii_matrices.csv", "circuit_id", ["circuit.csv"]),
        (
            "flag_ascii_matrices.csv",
            "country_code",
            ["driver.csv", "team.csv"],
        ),
    ],
)
def test_ascii_files_use_ids_of_the_dataset(art_file, id_column, tables):
    art_path = DATA_DIR / "ASCII" / art_file
    with art_path.open(newline="", encoding="utf-8") as handle:
        header = next(csv.reader(handle))
    assert header == [id_column, "ascii_matrix"]

    art_ids = read_column(art_path, id_column)
    known_ids = {
        known_id
        for table in tables
        for known_id in read_column(DATA_DIR / "cleaned" / table, id_column)
    }

    assert art_ids
    assert len(art_ids) == len(set(art_ids))
    assert set(art_ids) <= known_ids
