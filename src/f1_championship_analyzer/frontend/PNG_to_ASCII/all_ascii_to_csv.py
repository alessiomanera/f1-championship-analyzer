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


def export_matrices_to_csv(
    images_dir: Path | str = DEFAULT_IMAGES_DIR,
    output_csv: Path | str = DEFAULT_OUTPUT_CSV,
    orientation: str = "square",
    *,
    overwrite: bool = False,
    target_size: tuple[int, int] | None = None,
    fit: FitMode = "crop",
) -> Path:
    """Create the CSV if missing (unless overwrite=True) and populate it."""
    source_dir = Path(images_dir)
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Images directory not found: {source_dir}")

    target_csv = Path(output_csv)
    if target_csv.exists() and not overwrite:
        return target_csv

    target_csv.parent.mkdir(parents=True, exist_ok=True)
    image_paths = sorted(
        (
            path
            for path in source_dir.glob("*")
            if path.is_file()
            and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )

    with target_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["image_name", "ascii_matrix"])

        for image_path in image_paths:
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
            writer.writerow(
                [image_path.stem, json.dumps(matrix, separators=(",", ":"))]
            )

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
        "--orientation",
        choices=("square", "portrait", "landscape"),
        default="square",
        help="Crop and resize orientation passed to all_to_ascii.call",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the CSV if it already exists",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s: %(message)s"
    )

    try:
        csv_path = export_matrices_to_csv(
            images_dir=args.images_dir,
            output_csv=args.output,
            orientation=args.orientation,
            overwrite=args.overwrite,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"CSV ready: {csv_path}")


if __name__ == "__main__":
    main()
