"""Finishes the rendered landscapes: smooths edges, puts the hero's far dunes slightly out of focus, copies phone versions.
Usage: python3 soften.py <folder of rendered landscapes>"""
import os, shutil, sys
from PIL import Image, ImageChops, ImageFilter
Image.MAX_IMAGE_PIXELS = None
f = sys.argv[1]
for big, name, size in (("hero2", "hero", (1692, 2020)), ("hero2-front", "hero-front", (1692, 2020)), ("hero2-ph-front", "hero-ph-front", (1020, 2460))):
    Image.open(f"{f}/{big}.png").resize(size, Image.LANCZOS if name == "hero" else Image.BOX).save(f"{f}/{name}.png"); os.remove(f"{f}/{big}.png")
for n in ("hero", "hero-ph"):
    im = Image.open(f"{f}/{n}.png").convert("RGB"); grain = Image.effect_noise(im.size, 1.6).convert("RGB")
    ImageChops.add(im.filter(ImageFilter.GaussianBlur(7)), grain, 1, -128).save(f"{f}/{n}.png")
for n in ("calliq", "ist", "klaros", "aviation", "gco", "halla", "medluxe"):
    shutil.copy(f"{f}/{n}.png", f"{f}/{n}-ph.png")
