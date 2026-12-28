"""Look up precomputed ASCII art by the id of our dataset.

The CSV files in ``data/ASCII/`` hold one picture per row: the id of a
driver, team or circuit (or a country code for flags) and the picture
as rows of brightness values, stored as JSON. This module only reads
them, with the standard library, so no image is converted while the
CLI runs.
"""

import csv
import json
from pathlib import Path


def load_ascii_matrix(
    csv_path: Path, id_column: str, asset_id: int | str
) -> list[list[int]] | None:
    """Return the brightness rows stored for an id, or None without art."""
    if not csv_path.is_file():
        return None

    # CSV cells are text, so the number 830 is compared as "830".
    wanted = str(asset_id)
    with csv_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row[id_column] == wanted:
                return json.loads(row["ascii_matrix"])
    return None
