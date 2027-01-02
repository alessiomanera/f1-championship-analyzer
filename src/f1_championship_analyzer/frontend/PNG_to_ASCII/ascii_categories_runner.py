"""Export ASCII matrices for all asset categories using the shared pipeline."""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path

from .all_ascii_to_csv import export_matrices_to_csv

LOGGER = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[4]
FRONTEND_DIR = Path(__file__).resolve().parents[1]
ASCII_DATA_DIR = REPO_ROOT / "data" / "ASCII"


@dataclass(frozen=True)
class CategorySpec:
    name: str
    images_dir: Path
    output_csv: Path
    id_column: str
    orientation: str
    target_size: tuple[int, int]
    fit: str


CATEGORIES: dict[str, CategorySpec] = {
    "drivers": CategorySpec(
        name="drivers",
        images_dir=FRONTEND_DIR / "drivers_images",
        output_csv=ASCII_DATA_DIR / "driver_ascii_matrices.csv",
        id_column="driver_id",
        orientation="square",
        target_size=(80, 40),
        fit="crop",
    ),
    "circuits": CategorySpec(
        name="circuits",
        images_dir=FRONTEND_DIR / "circuits_images",
        output_csv=ASCII_DATA_DIR / "circuit_ascii_matrices.csv",
        id_column="circuit_id",
        orientation="landscape",
        target_size=(120, 48),
        fit="contain",
    ),
    "flags": CategorySpec(
        name="flags",
        images_dir=FRONTEND_DIR / "flags_images",
        output_csv=ASCII_DATA_DIR / "flag_ascii_matrices.csv",
        id_column="country_code",
        orientation="square",
        target_size=(72, 24),
        fit="contain",
    ),
    "logos": CategorySpec(
        name="logos",
        images_dir=FRONTEND_DIR / "logos_images",
        output_csv=ASCII_DATA_DIR / "logo_ascii_matrices.csv",
        id_column="team_id",
        orientation="square",
        target_size=(60, 40),
        fit="contain",
    ),
}


def run_categories(
    categories: list[str] | None = None,
    *,
    overwrite: bool = False,
) -> list[Path]:
    """Run CSV export for the selected categories."""
    selected = categories or list(CATEGORIES.keys())
    generated: list[Path] = []

    for name in selected:
        spec = CATEGORIES[name]
        if not spec.images_dir.is_dir():
            LOGGER.warning(
                "Skipping %s: directory missing (%s)", name, spec.images_dir
            )
            continue

        csv_path = export_matrices_to_csv(
            images_dir=spec.images_dir,
            output_csv=spec.output_csv,
            id_column=spec.id_column,
            orientation=spec.orientation,
            target_size=spec.target_size,
            fit=spec.fit,
            overwrite=overwrite,
        )
        generated.append(csv_path)

    return generated


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--categories",
        nargs="+",
        choices=tuple(CATEGORIES.keys()),
        default=list(CATEGORIES.keys()),
        help="Categories to export",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Update existing CSV files with the images in the folders",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s: %(message)s"
    )
    paths = run_categories(args.categories, overwrite=args.overwrite)
    for path in paths:
        print(f"CSV ready: {path}")


if __name__ == "__main__":
    main()
