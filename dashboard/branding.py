"""Prepare the supplied transparent wordmark for Streamlit branding."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageOps


@lru_cache(maxsize=4)
def load_brand_images(path: Path):
    """Crop transparent margins and make a square tab icon from the 10 mark."""
    with Image.open(path) as source:
        image = source.convert("RGBA")
    alpha = image.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value > 16 else 0).getbbox()
    if bounds is None:
        raise ValueError("The Dastak logo is transparent.")
    left, top, right, bottom = bounds
    padding = 12
    wordmark = image.crop((max(0, left - padding), max(0, top - padding),
                           min(image.width, right + padding), min(image.height, bottom + padding)))
    mark = image.crop((left, top, left + round((right - left) * 0.405), bottom))
    mark = ImageOps.contain(mark, (80, 80), Image.Resampling.LANCZOS)
    icon = Image.new("RGBA", (96, 96))
    icon.alpha_composite(mark, ((96 - mark.width) // 2, (96 - mark.height) // 2))
    return wordmark, icon
