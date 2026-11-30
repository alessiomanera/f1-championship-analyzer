"""Checks on the CSV files in ``data/cleaned/`` and ``data/manual/``."""

from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CSV_FILES = sorted(
    [*DATA_DIR.glob("cleaned/*.csv"), *DATA_DIR.glob("manual/*.csv")]
)
UTF8_BOM = b"\xef\xbb\xbf"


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
