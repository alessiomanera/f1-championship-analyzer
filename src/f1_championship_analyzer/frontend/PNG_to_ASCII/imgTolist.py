"""Convert an image to a matrix of grayscale pixel brightness values."""

from typing import List

from PIL import Image


def image_to_grayscale_matrix(image: Image.Image) -> List[List[int]]:
    """Return image brightness as rows of values from 0 (black) to
    255 (white)."""
    rgba_image = image.convert("RGBA")
    background = Image.new("RGBA", rgba_image.size, (255, 255, 255, 255))
    grayscale = Image.alpha_composite(background, rgba_image).convert("L")
    pixels = list(grayscale.get_flattened_data())
    width, height = grayscale.size

    matrix = []
    for row in range(height):
        start = row * width
        stop = start + width
        matrix.append(pixels[start:stop])

    return matrix
