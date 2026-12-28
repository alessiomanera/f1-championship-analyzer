"""Convert a PNG image to ASCII art and print it in the terminal."""

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from PIL import Image

from .imgSizeCut import prepare_image
from .imgTolist import image_to_grayscale_matrix
from .List_to_ASCII import grayscale_matrix_to_ascii

DEFAULT_IMAGE = (
    Path(__file__).resolve().parents[1]
    / "drivers_images"
    / "kimi_antonelli.png"
)

ASCII_CSV = (
    Path(__file__).resolve().parents[4]
    / "data"
    / "ASCII"
    / ("driver_ascii_matrices.csv")
)
DRIVER_IMAGES_DIR = Path(__file__).resolve().parents[1] / "drivers_images"

SUPPORTED_IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg"})


def call(
    image_path: Path | str = DEFAULT_IMAGE,
    orientation: str = "square",
) -> list[list[Any]]:
    """Load, prepare, and return the grayscale matrix for a PNG image."""
    with Image.open(Path(image_path)) as image:
        prepared_image = prepare_image(image, orientation)
        return image_to_grayscale_matrix(prepared_image)


def convert_png_to_ascii(
    image_path: Path | str = DEFAULT_IMAGE,
    orientation: str = "square",
) -> str:
    """Load, prepare, and convert a PNG image to ASCII art."""
    grayscale_matrix = call(image_path, orientation)
    return grayscale_matrix_to_ascii(grayscale_matrix)


def print_driver_ascii(driver_name: str) -> None:
    """Print a driver's ASCII art, using the CSV matrix when available."""
    image_name = driver_name.strip().casefold().replace(" ", "_")
    if not image_name:
        raise ValueError("driver_name must not be empty")

    if ASCII_CSV.is_file():
        with ASCII_CSV.open(newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                if row["image_name"].casefold() == image_name:
                    matrix = json.loads(row["ascii_matrix"])
                    print(grayscale_matrix_to_ascii(matrix))
                    return

    candidates = [
        path
        for path in DRIVER_IMAGES_DIR.glob("*")
        if path.is_file()
        and path.stem.casefold() == image_name
        and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
    ]

    if not candidates:
        raise FileNotFoundError(
            f"No supported image found for driver {driver_name!r}"
        )
    if len(candidates) > 1:
        raise ValueError(
            f"Multiple image files found for driver {driver_name!r}"
        )

    matrix = call(candidates[0])
    print(grayscale_matrix_to_ascii(matrix))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "image",
        nargs="?",
        type=Path,
        default=DEFAULT_IMAGE,
        help="PNG file to convert",
    )
    parser.add_argument(
        "--orientation",
        choices=("square", "portrait", "landscape"),
        default="square",
        help="crop and resize orientation",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write the ASCII art to a text file instead of the terminal",
    )
    args = parser.parse_args()

    try:
        ascii_art = convert_png_to_ascii(args.image, args.orientation)
        if args.output is None:
            print(ascii_art)
        else:
            args.output.write_text(ascii_art, encoding="utf-8")
            print(f"ASCII art saved to {args.output}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
