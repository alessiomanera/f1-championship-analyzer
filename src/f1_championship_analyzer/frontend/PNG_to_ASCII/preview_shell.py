"""Print one sample ASCII preview per asset category for visual tuning."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from .all_to_ascii import SUPPORTED_IMAGE_EXTENSIONS, convert_image_to_ascii
from .ascii_categories_runner import CATEGORIES, CategorySpec
from .imgSizeCut import prepare_image


def _first_image(images_dir: Path) -> Path | None:
    if not images_dir.is_dir():
        return None
    candidates = sorted(
        (
            path
            for path in images_dir.glob("*")
            if path.is_file()
            and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )
    return candidates[0] if candidates else None


def preview_category(
    spec: CategorySpec,
    *,
    orientation_override: str | None = None,
    all_images: bool = False,
) -> None:
    """Print ASCII preview(s) for a category without writing any CSV."""
    orientation = orientation_override or spec.orientation
    if not spec.images_dir.is_dir():
        print(f"[{spec.name}] cartella mancante: {spec.images_dir}")
        return

    files = sorted(
        (
            path
            for path in spec.images_dir.glob("*")
            if path.is_file()
            and path.suffix.casefold() in SUPPORTED_IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )
    if not files:
        print(f"[{spec.name}] nessuna immagine trovata in {spec.images_dir}")
        return

    targets = files if all_images else files[:1]
    for image_path in targets:
        with Image.open(image_path) as img:
            orig_size = img.size
            prepared = prepare_image(
                img,
                orientation,
                target_size=spec.target_size,
                fit=spec.fit,
            )
            prep_size = prepared.size

        ascii_art = convert_image_to_ascii(
            image_path,
            orientation=orientation,
            target_size=spec.target_size,
            fit=spec.fit,
        )
        print("=" * 80)
        print(
            f"[{spec.name}] {image_path.name} | orig={orig_size} "
            f"| prepared={prep_size} | orientation={orientation}"
        )
        print("-" * 80)
        print(ascii_art)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--categories",
        nargs="+",
        choices=tuple(CATEGORIES.keys()),
        default=list(CATEGORIES.keys()),
        help="Categories to preview (default: all)",
    )
    parser.add_argument(
        "--orientation",
        choices=("square", "portrait", "landscape"),
        help="Override orientation for all selected categories",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Print all images in each category instead of only the first one",
    )
    args = parser.parse_args(argv)

    for name in args.categories:
        preview_category(
            CATEGORIES[name],
            orientation_override=args.orientation,
            all_images=args.all,
        )


if __name__ == "__main__":
    main()
