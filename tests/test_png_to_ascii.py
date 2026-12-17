import pytest
from PIL import Image

from f1_championship_analyzer.frontend.PNG_to_ASCII.imgSizeCut import (
    prepare_image,
)
from f1_championship_analyzer.frontend.PNG_to_ASCII.PNG_to_ASCII import (
    DEFAULT_IMAGE,
)


@pytest.mark.parametrize(
    ("orientation", "expected_size"),
    [
        ("square", (80, 40)),
        ("portrait", (40, 80)),
        ("landscape", (80, 40)),
    ],
)
def test_prepare_image_orientation(orientation, expected_size):
    image = Image.new("RGB", (200, 100))

    prepared = prepare_image(image, orientation)

    assert prepared.size == expected_size


def test_prepare_image_defaults_to_square():
    image = Image.new("RGB", (200, 100))

    assert prepare_image(image).size == (80, 40)


def test_prepare_image_rejects_unknown_orientation():
    image = Image.new("RGB", (200, 100))

    with pytest.raises(ValueError):
        prepare_image(image, "diagonal")


def test_default_image_exists():
    assert DEFAULT_IMAGE.is_file()
