"""Cinematic plates for Camisa 10 redesign v2 — real Instagram sources only."""
from __future__ import annotations

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

IMG = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\images"


def cover(im: Image.Image, tw: int, th: int, focus=(0.5, 0.4)) -> Image.Image:
    im = im.convert("RGB")
    ratio = max(tw / im.width, th / im.height)
    nw, nh = math.ceil(im.width * ratio), math.ceil(im.height * ratio)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = max(0, min(int((nw - tw) * focus[0]), nw - tw))
    top = max(0, min(int((nh - th) * focus[1]), nh - th))
    return im.crop((left, top, left + tw, top + th))


def cinematic(im: Image.Image, dark: float = 0.32) -> Image.Image:
    im = ImageEnhance.Contrast(im).enhance(1.18)
    im = ImageEnhance.Color(im).enhance(0.88)
    im = ImageEnhance.Brightness(im).enhance(0.92)
    overlay = Image.new("RGB", im.size, (12, 12, 12))
    im = Image.blend(im, overlay, dark)
    # subtle red grade at edges
    red = Image.new("RGB", im.size, (181, 30, 48))
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    w, h = im.size
    d.rectangle((int(w * 0.55), 0, w, h), fill=90)
    mask = mask.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(Image.blend(im, red, 0.22), im, mask)
    # vignette
    vig = Image.new("L", im.size, 0)
    ImageDraw.Draw(vig).ellipse((-w * 0.1, -h * 0.15, w * 1.1, h * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(im, Image.new("RGB", im.size, (8, 8, 8)), vig)
    return im


def main() -> None:
    team = Image.open(os.path.join(IMG, "ig-07.jpg"))
    athlete = Image.open(os.path.join(IMG, "ig-06.jpg"))

    # Full-bleed cinematic hero from team photo
    hero = cover(team, 1920, 1080, focus=(0.5, 0.38))
    hero = cinematic(hero, dark=0.38)
    hero.save(os.path.join(IMG, "hero.jpg"), quality=92, optimize=True)

    # Athlete for about / secondary
    about = cover(athlete, 1100, 1400, focus=(0.5, 0.18))
    about = ImageEnhance.Contrast(about).enhance(1.12)
    about = ImageEnhance.Color(about).enhance(1.02)
    about.save(os.path.join(IMG, "institucional.jpg"), quality=91, optimize=True)

    # Gallery set — real sources only
    specs = [
        ("galeria-wide.jpg", "ig-07.jpg", (1600, 900), (0.5, 0.4)),
        ("galeria-01.jpg", "ig-06.jpg", (900, 1200), (0.5, 0.18)),
        ("galeria-02.jpg", "ig-07.jpg", (900, 1200), (0.55, 0.35)),
        ("galeria-03.jpg", "ig-09.jpg", (900, 1100), (0.5, 0.4)),
        ("galeria-04.jpg", "ig-11.jpg", (900, 1100), (0.5, 0.45)),
    ]
    for name, src, size, focus in specs:
        frame = cover(Image.open(os.path.join(IMG, src)), *size, focus=focus)
        frame = ImageEnhance.Contrast(frame).enhance(1.1)
        frame.save(os.path.join(IMG, name), quality=90, optimize=True)
        print("ok", name)

    # Conversion plate
    conv = cover(athlete, 1800, 1000, focus=(0.5, 0.22))
    conv = cinematic(conv, dark=0.2)
    # push red
    red = Image.new("RGB", conv.size, (181, 30, 48))
    conv = Image.blend(conv, red, 0.55)
    conv.save(os.path.join(IMG, "conversao.jpg"), quality=90, optimize=True)
    print("hero/conversao ready")


if __name__ == "__main__":
    main()
