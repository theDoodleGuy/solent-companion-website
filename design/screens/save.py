"""Saves out/*.png as the website's WebP images."""
from pathlib import Path
from PIL import Image
here = Path(__file__).parent
for f in (here / "out").glob("*.png"):
    Image.open(f).save(here / f"../../assets/img/app-{f.stem}.webp", quality=84, method=6)
