"""Convert a PNG image to ASCII art and print it in the terminal."""

import argparse
from pathlib import Path

from PIL import Image

from .imgSizeCut import prepare_image
from .imgTolist import image_to_grayscale_matrix
from .List_to_ASCII import grayscale_matrix_to_ascii

DEFAULT_IMAGE = (
    Path(__file__).resolve().parents[1]
    / "examples_images"
    / "kimi_antonelli.png"
)


def convert_png_to_ascii(image_path: Path, orientation: str = "square") -> str:
    """Load, prepare, and convert a PNG image to ASCII art."""
    with Image.open(image_path) as image:
        prepared_image = prepare_image(image, orientation)
        grayscale_matrix = image_to_grayscale_matrix(prepared_image)
    return grayscale_matrix_to_ascii(grayscale_matrix)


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
