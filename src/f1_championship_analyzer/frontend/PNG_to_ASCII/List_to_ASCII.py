"""Convert grayscale brightness values to their corresponding ASCII
characters."""

from typing import Sequence

DEFAULT_SHADES = "@%#*+=-:. "


def grayscale_matrix_to_ascii(
    matrix: Sequence[Sequence[int]], shades: str = DEFAULT_SHADES
) -> str:
    """Map each 0-255 brightness value to a character, darkest to lightest."""
    if not shades:
        raise ValueError("shades must contain at least one character")
    if not matrix:
        return ""

    expected_width = len(matrix[0])
    lines = []
    for row in matrix:
        if len(row) != expected_width:
            raise ValueError("matrix rows must all have the same length")

        line = []
        for brightness in row:
            if not 0 <= brightness <= 255:
                raise ValueError("brightness values must be between 0 and 255")
            shade_index = (brightness * (len(shades) - 1) + 127) // 255
            line.append(shades[shade_index])
        lines.append("".join(line))

    return "\n".join(lines)
