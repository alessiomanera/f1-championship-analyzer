"""Prepare an image for ASCII output by cropping it to a selected
orientation."""

from PIL import Image, ImageOps

ORIENTATIONS = {
    "square": (1.0, (80, 40)),
    "portrait": (0.5, (40, 80)),
    "landscape": (2.0, (80, 40)),
}


def prepare_image(
    image: Image.Image, orientation: str = "square"
) -> Image.Image:
    """Center-crop an image to the selected orientation and resize it."""
    if orientation not in ORIENTATIONS:
        raise ValueError(
            "orientation must be 'square', 'portrait', or 'landscape'"
        )

    image = ImageOps.exif_transpose(image).convert("RGB")
    target_ratio, output_size = ORIENTATIONS[orientation]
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
