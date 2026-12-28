import csv
import json
import logging

import pytest
from PIL import Image

from f1_championship_analyzer.frontend.PNG_to_ASCII import (
    all_to_ascii,
    ascii_categories_runner,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.all_ascii_to_csv import (
    export_matrices_to_csv,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.imgSizeCut import (
    prepare_image,
)


def save_image(path, brightness=120):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (60, 60), color=(brightness,) * 3).save(path)


def read_art(path):
    """Return the header and a dictionary from id to matrix."""
    with path.open(newline="", encoding="utf-8") as handle:
        header, *rows = csv.reader(handle)
    return header, {row[0]: json.loads(row[1]) for row in rows}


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
    assert all_to_ascii.DEFAULT_IMAGE.is_file()


def test_call_returns_matrix():
    matrix = all_to_ascii.call(
        all_to_ascii.DEFAULT_IMAGE, orientation="square"
    )

    assert isinstance(matrix, list)
    assert len(matrix) > 0
    assert all(isinstance(row, list) and len(row) > 0 for row in matrix)


def test_export_uses_the_id_at_the_start_of_the_file_name(tmp_path):
    images_dir = tmp_path / "images"
    save_image(images_dir / "1000_driver_c.jpg")
    save_image(images_dir / "830_driver_b.png")
    save_image(images_dir / "83.png")
    output_csv = tmp_path / "new_folder" / "art.csv"

    assert (
        export_matrices_to_csv(images_dir, output_csv, "driver_id")
        == output_csv
    )

    header, art = read_art(output_csv)
    assert header == ["driver_id", "ascii_matrix"]
    assert list(art) == ["83", "830", "1000"]
    assert len(art["83"]) == 40
    assert len(art["83"][0]) == 80


def test_export_keeps_an_existing_file_without_overwrite(tmp_path):
    images_dir = tmp_path / "images"
    save_image(images_dir / "83.png")
    output_csv = tmp_path / "art.csv"
    output_csv.write_text("sentinel\n", encoding="utf-8")

    export_matrices_to_csv(images_dir, output_csv, "driver_id")

    assert output_csv.read_text(encoding="utf-8") == "sentinel\n"


def test_export_overwrite_updates_only_ids_with_an_image(tmp_path):
    images_dir = tmp_path / "images"
    save_image(images_dir / "83_driver_a.png", brightness=0)
    save_image(images_dir / "85_driver_c.png", brightness=0)
    output_csv = tmp_path / "art.csv"
    output_csv.write_text(
        'driver_id,ascii_matrix\n83,"[[1]]"\n84,"[[2]]"\n', encoding="utf-8"
    )

    export_matrices_to_csv(
        images_dir,
        output_csv,
        "driver_id",
        overwrite=True,
        target_size=(1, 1),
    )

    _, art = read_art(output_csv)
    assert art == {"83": [[0]], "84": [[2]], "85": [[0]]}


def test_export_logs_and_skips_an_unreadable_image(tmp_path, caplog):
    images_dir = tmp_path / "images"
    save_image(images_dir / "83_driver_a.png")
    (images_dir / "84_broken.png").write_text("not an image")
    output_csv = tmp_path / "art.csv"

    with caplog.at_level(logging.WARNING):
        export_matrices_to_csv(images_dir, output_csv, "driver_id")

    _, art = read_art(output_csv)
    assert list(art) == ["83"]
    assert "84_broken.png" in caplog.text


def test_export_logs_and_skips_a_second_image_for_an_id(tmp_path, caplog):
    images_dir = tmp_path / "images"
    save_image(images_dir / "83_first.png", brightness=0)
    save_image(images_dir / "83_second.png", brightness=255)
    output_csv = tmp_path / "art.csv"

    with caplog.at_level(logging.WARNING):
        export_matrices_to_csv(
            images_dir, output_csv, "driver_id", target_size=(1, 1)
        )

    _, art = read_art(output_csv)
    assert art == {"83": [[0]]}
    assert "83_second.png" in caplog.text


def test_export_needs_an_images_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        export_matrices_to_csv(
            tmp_path / "missing", tmp_path / "art.csv", "driver_id"
        )


def test_run_categories_exports_each_category_with_its_id_and_size(
    tmp_path, monkeypatch, caplog
):
    save_image(tmp_path / "flags" / "ITA_italy.png")
    flags = ascii_categories_runner.CategorySpec(
        name="flags",
        images_dir=tmp_path / "flags",
        output_csv=tmp_path / "flags.csv",
        id_column="country_code",
        orientation="square",
        target_size=(6, 2),
        fit="contain",
    )
    logos = ascii_categories_runner.CategorySpec(
        name="logos",
        images_dir=tmp_path / "missing",
        output_csv=tmp_path / "logos.csv",
        id_column="team_id",
        orientation="square",
        target_size=(6, 2),
        fit="contain",
    )
    monkeypatch.setattr(
        ascii_categories_runner, "CATEGORIES", {"flags": flags, "logos": logos}
    )

    with caplog.at_level(logging.WARNING):
        paths = ascii_categories_runner.run_categories()

    assert paths == [tmp_path / "flags.csv"]
    assert "Skipping logos" in caplog.text
    header, art = read_art(tmp_path / "flags.csv")
    assert header == ["country_code", "ascii_matrix"]
    assert list(art) == ["ITA"]
    assert len(art["ITA"]) == 2
    assert len(art["ITA"][0]) == 6


def test_prepare_image_contain_preserves_image_and_target_size():
    image = Image.new("RGB", (10, 10), color="red")

    prepared = prepare_image(
        image,
        target_size=(20, 20),
        fit="contain",
    )

    assert prepared.size == (20, 20)
    assert prepared.getpixel((0, 0)) == (255, 255, 255)
    assert prepared.getpixel((0, 5)) == (255, 0, 0)
