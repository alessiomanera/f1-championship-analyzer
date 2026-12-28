"""Convert images to ASCII matrices and print previews."""

import argparse
from pathlib import Path
from typing import Any

from PIL import Image

from .imgSizeCut import FitMode, prepare_image
from .imgTolist import image_to_grayscale_matrix
from .List_to_ASCII import grayscale_matrix_to_ascii

DEFAULT_IMAGE = (
    Path(__file__).resolve().parents[1]
    / "drivers_images"
    / "863_kimi_antonelli.png"
)

SUPPORTED_IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg"})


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
