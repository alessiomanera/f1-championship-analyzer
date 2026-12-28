"""Prepare an image for ASCII output by cropping it to a selected
orientation."""

from typing import Literal

from PIL import Image, ImageOps

ORIENTATIONS = {
    "square": (1.0, (80, 40)),
    "portrait": (0.5, (40, 80)),
    "landscape": (2.0, (80, 40)),
}

FitMode = Literal["crop", "contain"]
ASCII_CELL_WIDTH_TO_HEIGHT = 0.5


def prepare_image(
    image: Image.Image,
    orientation: str = "square",
    *,
    target_size: tuple[int, int] | None = None,
    fit: FitMode = "crop",
) -> Image.Image:
    """Crop or contain an image, then resize it for ASCII output."""
    if orientation not in ORIENTATIONS:
        raise ValueError(
            "orientation must be 'square', 'portrait', or 'landscape'"
        )
    if fit not in ("crop", "contain"):
        raise ValueError("fit must be 'crop' or 'contain'")

    target_ratio, default_size = ORIENTATIONS[orientation]
    output_size = default_size if target_size is None else target_size
    if any(dimension <= 0 for dimension in output_size):
        raise ValueError("target_size dimensions must be positive")

    image = ImageOps.exif_transpose(image).convert("RGB")

    if fit == "contain":
        # Terminal characters are roughly twice as tall as they are wide.
        corrected_width = round(image.width / ASCII_CELL_WIDTH_TO_HEIGHT)
        corrected = image.resize(
            (corrected_width, image.height),
            Image.Resampling.LANCZOS,
        )
        fitted = ImageOps.contain(
            corrected,
            output_size,
            method=Image.Resampling.LANCZOS,
        )
        canvas = Image.new("RGB", output_size, "white")
        left = (output_size[0] - fitted.width) // 2
        top = (output_size[1] - fitted.height) // 2
        canvas.paste(fitted, (left, top))
        return canvas

    width, height = image.size
    image_ratio = width / height

    if image_ratio > target_ratio:
        crop_width = max(1, round(height * target_ratio))
        left = (width - crop_width) // 2
        image = image.crop((left, 0, left + crop_width, height))
    elif image_ratio < target_ratio:
        crop_height = max(1, round(width / target_ratio))
        top = (height - crop_height) // 2
        image = image.crop((0, top, width, top + crop_height))

    return image.resize(output_size, Image.Resampling.LANCZOS)
