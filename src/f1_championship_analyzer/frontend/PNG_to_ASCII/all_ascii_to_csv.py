"""Export grayscale ASCII matrices for images into a CSV file."""

from __future__ import annotations

import argparse
import csv
import json
import logging
from pathlib import Path

from .all_to_ascii import (
    DEFAULT_IMAGE,
    SUPPORTED_IMAGE_EXTENSIONS,
)
from .all_to_ascii import (
    call as get_ascii_matrix,
)
from .imgSizeCut import FitMode

LOGGER = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_IMAGES_DIR = DEFAULT_IMAGE.parent
DEFAULT_OUTPUT_CSV = REPO_ROOT / "data" / "ASCII" / "ascii_matrices.csv"


def id_from_file_name(image_path: Path) -> str:
    """Return the id before the first underscore: 830_sainz.png -> 830."""
    return image_path.stem.split("_", 1)[0]


def read_stored_matrices(csv_path: Path, id_column: str) -> dict[str, str]:
    """Return the matrices already in the CSV, as JSON text by id."""
    if not csv_path.exists():
        return {}
    with csv_path.open(newline="", encoding="utf-8") as handle:
        return {
            row[id_column]: row["ascii_matrix"]
            for row in csv.DictReader(handle)
        }


def export_matrices_to_csv(
    images_dir: Path | str = DEFAULT_IMAGES_DIR,
    output_csv: Path | str = DEFAULT_OUTPUT_CSV,
    id_column: str = "driver_id",
    orientation: str = "square",
    *,
    overwrite: bool = False,
    target_size: tuple[int, int] | None = None,
    fit: FitMode = "crop",
) -> Path:
    """Write one row per image, keyed by the id in the file name.

    An existing CSV is left alone unless overwrite is true. Then the ids
    that have an image are updated and the other rows stay, because the
    images are deleted once they are converted.
    """
    source_dir = Path(images_dir)
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Images directory not found: {source_dir}")

    target_csv = Path(output_csv)
    if target_csv.exists() and not overwrite:
        return target_csv

    image_paths = sorted(
        (
            path
            for path in source_dir.glob("*")
            if path.is_file()
            and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )

    converted: dict[str, str] = {}
    for image_path in image_paths:
        asset_id = id_from_file_name(image_path)
        if asset_id in converted:
            LOGGER.warning(
                "Skipping %s: another image has the id %s",
                image_path,
                asset_id,
            )
            continue
        try:
            matrix = get_ascii_matrix(
                image_path,
                orientation=orientation,
                target_size=target_size,
                fit=fit,
            )
        except (OSError, ValueError) as exc:
            LOGGER.warning("Skipping %s: %s", image_path, exc)
            continue
        # Store the matrix as JSON so each CSV record stays on one line.
        converted[asset_id] = json.dumps(matrix, separators=(",", ":"))

    # Open the file only now, so a failed conversion cannot empty it.
    matrices = read_stored_matrices(target_csv, id_column) | converted
    target_csv.parent.mkdir(parents=True, exist_ok=True)
    with target_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([id_column, "ascii_matrix"])
        # Shorter ids first, so 83 comes before 830 and 1000.
        for asset_id in sorted(matrices, key=lambda key: (len(key), key)):
            writer.writerow([asset_id, matrices[asset_id]])

    return target_csv


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--images-dir",
        type=Path,
        default=DEFAULT_IMAGES_DIR,
        help="Directory containing source images",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_CSV,
        help="Output CSV path",
    )
    parser.add_argument(
        "--id-column",
        default="driver_id",
        help="Name of the id column (default: driver_id)",
    )
    parser.add_argument(
        "--orientation",
        choices=("square", "portrait", "landscape"),
        default="square",
        help="Crop and resize orientation passed to all_to_ascii.call",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Update an existing CSV with the images in the folder",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s: %(message)s"
    )

    try:
        csv_path = export_matrices_to_csv(
            images_dir=args.images_dir,
            output_csv=args.output,
            id_column=args.id_column,
            orientation=args.orientation,
            overwrite=args.overwrite,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"CSV ready: {csv_path}")


if __name__ == "__main__":
    main()
