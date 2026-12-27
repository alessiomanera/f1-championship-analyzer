import csv
import json
from pathlib import Path

import pytest
from PIL import Image

from f1_championship_analyzer.frontend.PNG_to_ASCII.driver_ascii_to_csv import (
    export_matrices_to_csv,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.driver_to_ascii import (
    DEFAULT_IMAGE,
    call as get_driver_matrix,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.imgSizeCut import (
    prepare_image,
)


@pytest.mark.parametrize(
    ("orientation", "expected_size"),
    [
        ("square", (80, 40)),
        ("portrait", (40, 80)),
        ("landscape", (80, 40)),
    ],
)
def test_prepare_image_orientation(orientation, expected_size):
    image = Image.new("RGB", (200, 100))

    prepared = prepare_image(image, orientation)

    assert prepared.size == expected_size


def test_prepare_image_defaults_to_square():
    image = Image.new("RGB", (200, 100))

    assert prepare_image(image).size == (80, 40)


def test_prepare_image_rejects_unknown_orientation():
    image = Image.new("RGB", (200, 100))

    with pytest.raises(ValueError):
        prepare_image(image, "diagonal")


def test_default_image_exists():
    assert DEFAULT_IMAGE.is_file()


def test_driver_to_ascii_call_returns_matrix():
    matrix = get_driver_matrix(DEFAULT_IMAGE, orientation="square")

    assert isinstance(matrix, list)
    assert len(matrix) > 0
    assert all(isinstance(row, list) and len(row) > 0 for row in matrix)


def test_export_matrices_to_csv_creates_and_respects_overwrite(tmp_path: Path):
    images_dir = tmp_path / "drivers_images"
    images_dir.mkdir()

    for name in ("driver_b.png", "driver_a.png"):
        Image.new("RGB", (60, 60), color=(120, 120, 120)).save(images_dir / name)

    output_csv = tmp_path / "driver_ascii_matrices.csv"

    first_path = export_matrices_to_csv(images_dir=images_dir, output_csv=output_csv)
    assert first_path == output_csv
    assert output_csv.is_file()

    with output_csv.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))

    assert rows[0] == ["image_name", "ascii_matrix"]
    assert [row[0] for row in rows[1:]] == ["driver_a", "driver_b"]
    assert all(isinstance(json.loads(row[1]), list) for row in rows[1:])

    # Senza overwrite non deve sovrascrivere
    output_csv.write_text("sentinel\n", encoding="utf-8")
    export_matrices_to_csv(images_dir=images_dir, output_csv=output_csv, overwrite=False)
    assert output_csv.read_text(encoding="utf-8") == "sentinel\n"

    # Con overwrite=True rigenera il CSV
    export_matrices_to_csv(images_dir=images_dir, output_csv=output_csv, overwrite=True)
    with output_csv.open(newline="", encoding="utf-8") as handle:
        rows_after = list(csv.reader(handle))
    assert rows_after[0] == ["image_name", "ascii_matrix"]
