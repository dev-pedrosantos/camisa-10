"""Build editorial sports plates from Instagram downloads."""
from __future__ import annotations

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

IMG = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\images"
BRAND = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\brand"


def cover(im: Image.Image, tw: int, th: int, focus=(0.5, 0.35)) -> Image.Image:
    im = im.convert("RGB")
    ratio = max(tw / im.width, th / im.height)
    nw, nh = math.ceil(im.width * ratio), math.ceil(im.height * ratio)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int((nw - tw) * focus[0])
    top = int((nh - th) * focus[1])
    left = max(0, min(left, nw - tw))
    top = max(0, min(top, nh - th))
    return im.crop((left, top, left + tw, top + th))


def grade_red_dark(im: Image.Image, strength: float = 0.35) -> Image.Image:
    dark = Image.new("RGB", im.size, (16, 10, 12))
    red = Image.new("RGB", im.size, (165, 29, 45))
    im = Image.blend(im, dark, strength * 0.55)
    im = Image.blend(im, red, strength * 0.28)
    im = ImageEnhance.Contrast(im).enhance(1.18)
    im = ImageEnhance.Color(im).enhance(0.92)
    return im


def diagonal_mask(size: tuple[int, int], soft: int = 90) -> Image.Image:
    w, h = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    # diagonal split: left photo, right red field
    draw.polygon([(0, 0), (int(w * 0.62), 0), (int(w * 0.38), h), (0, h)], fill=255)
    return mask.filter(ImageFilter.GaussianBlur(soft))


def noise(size: tuple[int, int], opacity: int = 28) -> Image.Image:
    import random

    n = Image.new("RGBA", size, (0, 0, 0, 0))
    px = n.load()
    w, h = size
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            v = random.randint(0, 255)
            a = random.randint(0, opacity)
            px[x, y] = (v, v, v, a)
    return n.filter(ImageFilter.GaussianBlur(0.6))


def build_hero() -> None:
    # Portrait athlete with trophy — strongest Camisa 10 emotional shot
    portrait = cover(Image.open(os.path.join(IMG, "ig-06.jpg")), 900, 1200, focus=(0.48, 0.22))
    portrait = grade_red_dark(portrait, 0.42)
    portrait = ImageOps.autocontrast(portrait, cutoff=1)

    team = cover(Image.open(os.path.join(IMG, "ig-07.jpg")), 1600, 1000, focus=(0.5, 0.4))
    team = grade_red_dark(team, 0.5)
    team = team.filter(ImageFilter.GaussianBlur(1.2))

    canvas = Image.new("RGB", (1600, 1000), (16, 16, 16))
    # left dark textured base
    left = Image.new("RGB", (1600, 1000), (18, 12, 16))
    # right red textured field
    right = Image.new("RGB", (1600, 1000), (165, 29, 45))
    wine = Image.new("RGB", (1600, 1000), (101, 18, 28))
    right = Image.blend(right, wine, 0.35)

    # place blurred team into right side softly
    canvas.paste(right, (0, 0))
    canvas = Image.blend(canvas, team, 0.22)

    # paste portrait on left with diagonal soft edge
    portrait_layer = Image.new("RGB", (1600, 1000), (16, 16, 16))
    # position portrait toward left
    pl = cover(portrait, 820, 1000, focus=(0.5, 0.2))
    portrait_layer.paste(pl, (0, 0))
    mask = diagonal_mask((1600, 1000), soft=70)
    canvas = Image.composite(portrait_layer, canvas, mask)

    # smear / motion edge
    smear = canvas.copy().filter(ImageFilter.GaussianBlur(18))
    smear_mask = Image.new("L", (1600, 1000), 0)
    ImageDraw.Draw(smear_mask).rectangle((520, 0, 820, 1000), fill=180)
    smear_mask = smear_mask.filter(ImageFilter.GaussianBlur(55))
    canvas = Image.composite(smear, canvas, smear_mask)

    # vignette + grain
    vig = Image.new("L", (1600, 1000), 0)
    ImageDraw.Draw(vig).ellipse((-120, -80, 1720, 1080), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(70))
    canvas = Image.composite(canvas, Image.new("RGB", canvas.size, (8, 8, 8)), vig)
    rgba = canvas.convert("RGBA")
    rgba = Image.alpha_composite(rgba, noise((1600, 1000), 34))
    canvas = rgba.convert("RGB")
    canvas = ImageEnhance.Contrast(canvas).enhance(1.08)
    canvas.save(os.path.join(IMG, "hero.jpg"), quality=92, optimize=True)

    # portrait cutout-style for floating hero subject
    por = cover(Image.open(os.path.join(IMG, "ig-06.jpg")), 780, 1040, focus=(0.5, 0.18))
    por = grade_red_dark(por, 0.25)
    por = ImageEnhance.Contrast(por).enhance(1.15)
    por.save(os.path.join(IMG, "hero-athlete.jpg"), quality=92, optimize=True)

    # institucional
    inst = cover(Image.open(os.path.join(IMG, "ig-07.jpg")), 1000, 1250, focus=(0.5, 0.35))
    inst = ImageEnhance.Contrast(inst).enhance(1.1)
    inst.save(os.path.join(IMG, "institucional.jpg"), quality=90, optimize=True)

    # conversao
    conv = cover(Image.open(os.path.join(IMG, "ig-06.jpg")), 1600, 900, focus=(0.5, 0.25))
    conv = grade_red_dark(conv, 0.55)
    conv.save(os.path.join(IMG, "conversao.jpg"), quality=90, optimize=True)

    # gallery mapping — prefer Camisa 10 authored / team moments
    mapping = [
        ("galeria-01.jpg", "ig-06.jpg", (900, 1200), (0.5, 0.2)),
        ("galeria-02.jpg", "ig-07.jpg", (1200, 800), (0.5, 0.4)),
        ("galeria-03.jpg", "ig-09.jpg", (900, 1100), (0.5, 0.4)),
        ("galeria-04.jpg", "ig-11.jpg", (900, 1100), (0.5, 0.45)),
        ("galeria-05.jpg", "ig-10.jpg", (900, 1100), (0.5, 0.35)),
        ("galeria-06.jpg", "ig-12.jpg", (900, 1100), (0.5, 0.4)),
    ]
    for dest, src, size, focus in mapping:
        im = cover(Image.open(os.path.join(IMG, src)), size[0], size[1], focus=focus)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Color(im).enhance(1.05)
        im.save(os.path.join(IMG, dest), quality=90, optimize=True)
        print("gallery", dest)

    # texture overlays
    tex = Image.new("RGB", (1600, 1000), (165, 29, 45))
    tex = Image.alpha_composite(tex.convert("RGBA"), noise((1600, 1000), 55)).convert("RGB")
    tex.save(os.path.join(IMG, "texture-red.jpg"), quality=85)
    print("hero built")


if __name__ == "__main__":
    build_hero()
