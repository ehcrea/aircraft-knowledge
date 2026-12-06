#!/usr/bin/env python3
"""Render the favicon and app icons.

    pip install pymupdf pillow
    python3 tools/make_icons.py

From icons/icon.svg (the detailed front view): icons/apple-touch-icon.png (180 px), icons/icon-192.png and
icons/icon-512.png. From icons/favicon.svg (the same aircraft with bigger shapes, readable at tab size):
icons/favicon.ico (16, 32, 48 px). Browsers that take an SVG favicon use icons/favicon.svg directly.
"""
import io
import pathlib

import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
SRC = ICONS / "icon.svg"


def render(size, src=SRC):
    doc = pymupdf.open(src)
    page = doc[0]
    zoom = size / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=True)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")


big = render(1024).convert("RGB")   # app icons are full squares: no transparency
for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
    big.resize((size, size), Image.LANCZOS).save(ICONS / name, optimize=True)
    print("wrote", f"icons/{name}")
small = render(1024, ICONS / "favicon.svg")
small.resize((48, 48), Image.LANCZOS).save(ICONS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote icons/favicon.ico")
