"""Extract clean logo + gallery crops from Instagram reference."""
from __future__ import annotations

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SRC = r"C:\Users\Sntxz\.cursor\projects\c-Users-Sntxz-Desktop-Camisa-10\assets\image-4b1497a6-b3d9-4c3f-8c75-6b01e63bf6b9.png"
ROOT = r"C:\Users\Sntxz\Desktop\Camisa 10\assets"
BRAND = os.path.join(ROOT, "brand")
IMAGES = os.path.join(ROOT, "images")


def ensure_dirs() -> None:
    os.makedirs(BRAND, exist_ok=True)
    os.makedirs(IMAGES, exist_ok=True)


def circular_crop(im: Image.Image) -> Image.Image:
    size = min(im.size)
    im = im.crop((0, 0, size, size)).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((1, 1, size - 2, size - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0))
    out.putalpha(mask)
    return out


def extract_logo(img: Image.Image) -> None:
    # Manual box calibrated from screenshot: avatar top-left
    # Instagram mobile avatar ~78px at ~x=14,y~52 on this crop
    boxes = [
        (14, 52, 92, 130),
        (12, 48, 94, 130),
        (10, 45, 96, 131),
        (16, 54, 90, 128),
    ]
    best = None
    best_score = -1.0
    for box in boxes:
        crop = img.crop(box)
        # score: amount of deep red in center
        small = crop.resize((40, 40))
        px = list(small.getdata())
        red = sum(1 for r, g, b in px if r > 90 and r > g * 1.3 and r > b * 1.15)
        score = red / len(px)
        if score > best_score:
            best_score = score
            best = crop
        print("try", box, "score", round(score, 3))

    assert best is not None
    large = best.resize((best.width * 8, best.height * 8), Image.Resampling.LANCZOS)
    large = ImageEnhance.Sharpness(large).enhance(1.35)
    large = ImageEnhance.Contrast(large).enhance(1.08)
    large.save(os.path.join(BRAND, "logo-raw.png"), optimize=True)

    logo = circular_crop(large)
    logo.save(os.path.join(BRAND, "logo.png"), optimize=True)
    logo.resize((64, 64), Image.Resampling.LANCZOS).save(
        os.path.join(BRAND, "favicon.png"), optimize=True
    )
    print("logo saved, score", best_score)


def extract_grid(img: Image.Image) -> list[str]:
    w, h = img.size
    # Grid starts after highlights; calibrated for this screenshot
    # Try detecting first dark/photo row under y=200
    gap = 1
    cell = (w - 2 * gap) // 3
    y0 = None
    pixels = img.load()
    for y in range(170, h - 40):
        # average brightness of midpoints of 3 cells
        brightness = []
        for col in range(3):
            x = col * (cell + gap) + cell // 2
            r, g, b = pixels[x, y]
            brightness.append((r + g + b) / 3)
        # skip white UI
        if min(brightness) > 240:
            continue
        # require some color presence
        if max(brightness) - min(brightness) > 5 or min(brightness) < 220:
            y0 = y
            break
    if y0 is None:
        y0 = 210
    print("grid y0", y0, "cell", cell)

    paths: list[str] = []
    idx = 1
    for row in range(6):
        y = y0 + row * (cell + gap)
        if y + 20 >= h:
            break
        for col in range(3):
            x = col * (cell + gap)
            right = min(w, x + cell)
            bottom = min(h, y + cell)
            if bottom - y < cell * 0.55 or right - x < cell * 0.55:
                continue
            crop = img.crop((x, y, right, bottom))
            extrema = crop.convert("L").getextrema()
            if extrema and extrema[1] - extrema[0] < 10:
                continue
            big = crop.resize((max(720, crop.width * 6), max(720, crop.height * 6)), Image.Resampling.LANCZOS)
            big = ImageEnhance.Contrast(big).enhance(1.1)
            big = ImageEnhance.Color(big).enhance(1.06)
            path = os.path.join(IMAGES, f"galeria-{idx:02d}.jpg")
            big.convert("RGB").save(path, quality=90, optimize=True)
            paths.append(path)
            idx += 1
            if idx > 9:
                return paths
    return paths


def pick_best(paths: list[str], prefer_red: bool = True) -> str:
    best = paths[0]
    best_score = -1.0
    for p in paths:
        im = Image.open(p).resize((48, 48))
        px = list(im.getdata())
        if prefer_red:
            score = sum(1 for r, g, b in px if r > g + 15 and r > b + 10) / len(px)
        else:
            # outdoor green / brighter scenes for team photos
            score = sum(1 for r, g, b in px if g > r and g > b) / len(px)
            score += sum((r + g + b) for r, g, b in px) / (len(px) * 765) * 0.3
        if score > best_score:
            best_score = score
            best = p
    return best


def cover_crop(im: Image.Image, tw: int, th: int) -> Image.Image:
    ratio = max(tw / im.width, th / im.height)
    resized = im.resize((math.ceil(im.width * ratio), math.ceil(im.height * ratio)), Image.Resampling.LANCZOS)
    left = (resized.width - tw) // 2
    top = (resized.height - th) // 2
    return resized.crop((left, top, left + tw, top + th))


def build_hero(paths: list[str]) -> None:
    if not paths:
        return
    # Prefer team / outdoor / trophy looking images for hero — often later in grid
    candidates = paths[::-1] + paths
    src = pick_best(candidates, prefer_red=False)
    # also try red jersey shots
    jersey = pick_best(paths, prefer_red=True)

    base = Image.open(src).convert("RGB")
    frame = cover_crop(base, 1600, 1000)

    # layer jersey photo softly if different
    if jersey != src:
        layer = cover_crop(Image.open(jersey).convert("RGB"), 1600, 1000)
        layer = layer.filter(ImageFilter.GaussianBlur(2))
        frame = Image.blend(frame, layer, 0.22)

    # cinematic dark grade
    dark = Image.new("RGB", frame.size, (12, 8, 10))
    frame = Image.blend(frame, dark, 0.38)
    vignette = Image.new("L", frame.size, 0)
    draw = ImageDraw.Draw(vignette)
    draw.ellipse((-180, -120, 1780, 1120), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(90))
    black = Image.new("RGB", frame.size, (8, 8, 8))
    frame = Image.composite(frame, black, vignette)
    frame = ImageEnhance.Contrast(frame).enhance(1.12)
    frame = ImageEnhance.Color(frame).enhance(0.95)
    frame.save(os.path.join(IMAGES, "hero.jpg"), quality=92, optimize=True)

    # institucional: jersey / team
    sec = Image.open(jersey).convert("RGB")
    sec = cover_crop(sec, 1000, 1300)
    sec = ImageEnhance.Contrast(sec).enhance(1.08)
    sec.save(os.path.join(IMAGES, "institucional.jpg"), quality=90, optimize=True)

    # conversion backdrop
    conv = cover_crop(Image.open(paths[-1]).convert("RGB"), 1600, 900)
    conv = Image.blend(conv, Image.new("RGB", conv.size, (101, 18, 28)), 0.55)
    conv.save(os.path.join(IMAGES, "conversao.jpg"), quality=90, optimize=True)


def cleanup_diag() -> None:
    for name in os.listdir(BRAND):
        if name.startswith("diag-"):
            os.remove(os.path.join(BRAND, name))


def main() -> None:
    ensure_dirs()
    img = Image.open(SRC).convert("RGB")
    print("source", img.size)
    img.save(os.path.join(BRAND, "instagram-reference.png"), optimize=True)
    extract_logo(img)
    paths = extract_grid(img)
    print("gallery", len(paths))
    build_hero(paths)
    cleanup_diag()
    print("done")


if __name__ == "__main__":
    main()
