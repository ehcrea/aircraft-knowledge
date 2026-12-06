#!/usr/bin/env python3
"""Render the favicon and app icons from icons/icon.svg.

    pip install pymupdf pillow
    python3 tools/make_icons.py

Writes icons/favicon.ico (16, 32, 48 px), icons/apple-touch-icon.png (180 px),
icons/icon-192.png and icons/icon-512.png.
"""
import io
import pathlib

import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
SRC = ICONS / "icon.svg"


def render(size):
    doc = pymupdf.open(SRC)
    page = doc[0]
    zoom = size / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")


big = render(1024)
for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
    big.resize((size, size), Image.LANCZOS).save(ICONS / name, optimize=True)
    print("wrote", f"icons/{name}")
big.resize((48, 48), Image.LANCZOS).save(ICONS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote icons/favicon.ico")
