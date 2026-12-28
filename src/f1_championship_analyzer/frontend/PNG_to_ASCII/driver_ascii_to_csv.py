"""Export grayscale matrices for driver PNG images into a CSV file."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from f1_championship_analyzer.frontend.PNG_to_ASCII.driver_to_ascii import (
    SUPPORTED_IMAGE_EXTENSIONS,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.driver_to_ascii import (
    call as get_ascii_matrix,
)

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_IMAGES_DIR = Path(__file__).resolve().parents[1] / "drivers_images"
DEFAULT_OUTPUT_CSV = REPO_ROOT / "data" / "ASCII" / "driver_ascii_matrices.csv"


def export_matrices_to_csv(
    images_dir: Path = DEFAULT_IMAGES_DIR,
    output_csv: Path = DEFAULT_OUTPUT_CSV,
    orientation: str = "square",
    *,
    overwrite: bool = False,
) -> Path:
    """Create the CSV if missing, unless overwrite is true."""
    output_csv = Path(output_csv)
    if output_csv.exists() and not overwrite:
        return output_csv

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    image_paths = sorted(
        (
            path
            for path in Path(images_dir).glob("*")
            if path.is_file()
            and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )

    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["image_name", "ascii_matrix"])

        for image_path in image_paths:
            matrix = get_ascii_matrix(image_path, orientation=orientation)
            # Store the matrix as JSON to keep each CSV row on one line.
            writer.writerow(
                [image_path.stem, json.dumps(matrix, separators=(",", ":"))]
            )

    return output_csv


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--images-dir",
        type=Path,
        default=DEFAULT_IMAGES_DIR,
        help="Directory containing driver PNG images",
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
        help="Crop and resize orientation passed to driver_to_Ascii.call",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the CSV if it already exists",
    )
    args = parser.parse_args()

    csv_path = export_matrices_to_csv(
        images_dir=args.images_dir,
        output_csv=args.output,
        orientation=args.orientation,
        overwrite=args.overwrite,
    )
    print(f"CSV ready: {csv_path}")


if __name__ == "__main__":
    main()
