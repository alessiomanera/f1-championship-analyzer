"""Convert images to ASCII matrices and print previews."""

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from PIL import Image

from .imgSizeCut import FitMode, prepare_image
from .imgTolist import image_to_grayscale_matrix
from .List_to_ASCII import grayscale_matrix_to_ascii

DEFAULT_IMAGE = (
    Path(__file__).resolve().parents[1]
    / "drivers_images"
    / "kimi_antonelli.png"
)

SUPPORTED_IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg"})


def normalize_asset_name(name: str) -> str:
    """Normalize an asset or entity name to match CSV/file keys."""
    normalized = name.strip().casefold().replace(" ", "_")
    if not normalized:
        raise ValueError("Asset name must not be empty")
    return normalized


def call(
    image_path: Path | str = DEFAULT_IMAGE,
    orientation: str = "square",
    *,
    target_size: tuple[int, int] | None = None,
    fit: FitMode = "crop",
) -> list[list[Any]]:
    """Load, prepare, and return the grayscale matrix for an image."""
    with Image.open(Path(image_path)) as image:
        prepared_image = prepare_image(
            image,
            orientation,
            target_size=target_size,
            fit=fit,
        )
        return image_to_grayscale_matrix(prepared_image)


def convert_image_to_ascii(
    image_path: Path | str = DEFAULT_IMAGE,
    orientation: str = "square",
    *,
    target_size: tuple[int, int] | None = None,
    fit: FitMode = "crop",
) -> str:
    """Load, prepare, and convert an image to ASCII art."""
    grayscale_matrix = call(
        image_path,
        orientation,
        target_size=target_size,
        fit=fit,
    )
    return grayscale_matrix_to_ascii(grayscale_matrix)


def load_matrix_from_csv(
    asset_name: str,
    csv_path: Path | str,
    key_column: str = "image_name",
    matrix_column: str = "ascii_matrix",
) -> list[list[Any]] | None:
    """Return a precomputed ASCII matrix from a CSV if present."""
    target = normalize_asset_name(asset_name)
    csv_file_path = Path(csv_path)
    if not csv_file_path.is_file():
        return None

    with csv_file_path.open(newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            raw_key = row.get(key_column, "")
            if raw_key.casefold() == target:
                raw_matrix = row.get(matrix_column)
                if raw_matrix:
                    return json.loads(raw_matrix)
    return None


def resolve_asset_image(
    asset_name: str,
    images_dir: Path | str,
    extensions: frozenset[str] = SUPPORTED_IMAGE_EXTENSIONS,
) -> Path:
    """Resolve a single image file for an asset inside a directory."""
    target = normalize_asset_name(asset_name)
    directory = Path(images_dir)

    candidates = [
        path
        for path in directory.glob("*")
        if path.is_file()
        and path.stem.casefold() == target
        and path.suffix.casefold() in extensions
    ]

    if not candidates:
        raise FileNotFoundError(
            f"No supported image found for {asset_name!r} in {directory}"
        )
    if len(candidates) > 1:
        raise ValueError(
            f"Multiple image files found for {asset_name!r} in {directory}"
        )
    return candidates[0]


def get_asset_matrix(
    asset_name: str,
    *,
    images_dir: Path | str,
    csv_path: Path | str | None = None,
    orientation: str = "square",
    key_column: str = "image_name",
    matrix_column: str = "ascii_matrix",
) -> list[list[Any]]:
    """Load an asset matrix from CSV, or compute it if missing."""
    if csv_path is not None:
        matrix = load_matrix_from_csv(
            asset_name,
            csv_path=csv_path,
            key_column=key_column,
            matrix_column=matrix_column,
        )
        if matrix is not None:
            return matrix

    image_path = resolve_asset_image(asset_name, images_dir=images_dir)
    return call(image_path, orientation=orientation)


def print_asset_ascii(
    asset_name: str,
    *,
    images_dir: Path | str,
    csv_path: Path | str | None = None,
    orientation: str = "square",
    key_column: str = "image_name",
    matrix_column: str = "ascii_matrix",
) -> None:
    """Print an asset's ASCII art using CSV cache when available."""
    matrix = get_asset_matrix(
        asset_name,
        images_dir=images_dir,
        csv_path=csv_path,
        orientation=orientation,
        key_column=key_column,
        matrix_column=matrix_column,
    )
    print(grayscale_matrix_to_ascii(matrix))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "image",
        nargs="?",
        type=Path,
        default=DEFAULT_IMAGE,
        help="Image file to convert",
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
        ascii_art = convert_image_to_ascii(args.image, args.orientation)
        if args.output is None:
            print(ascii_art)
        else:
            args.output.write_text(ascii_art, encoding="utf-8")
            print(f"ASCII art saved to {args.output}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
