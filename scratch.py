"""Scratch-paper backgrounds: a black sheet with the picture's own colors showing through thin strokes.

    python scratch.py OUT.webp IMAGE            screenshot
    python scratch.py OUT.webp --code FILE HEX  source code scratched out in one color

Needs numpy and Pillow (only for making the images, not for build.py).
"""
import colorsys
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

BLACK = (9, 8, 7)


def blur(a, r):
    lo, hi = float(a.min()), float(a.max())
    if hi - lo < 1e-9:
        return a
    im = Image.fromarray(((a - lo) / (hi - lo) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, float) / 255 * (hi - lo) + lo


def vivid(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return tuple(int(c * 255) for c in colorsys.hls_to_rgb(h, min(0.72, max(0.38, l * 1.15)), min(0.8, s * (0.7 + min(1, s * 2.5) * 0.7))))


def scratch(src, size, seed=4):
    w, h = size
    rng = np.random.default_rng(seed)
    im = ImageOps.autocontrast(ImageOps.fit(src.convert("RGB"), size, Image.LANCZOS), cutoff=1)
    soft = im.filter(ImageFilter.GaussianBlur(1.6))
    rgb = np.asarray(soft)
    lum = np.asarray(soft.convert("L"), float) / 255
    gy, gx = np.gradient(lum)
    mag = np.hypot(gx, gy)
    mag = np.clip(mag / np.percentile(mag, 97), 0, 1)
    # stroke direction follows the shapes, smoothed so neighbours agree
    c2, s2 = blur(gx * gx - gy * gy, 4), blur(2 * gx * gy, 4)
    angle = np.arctan2(s2, c2) / 2 + np.pi / 2
    strength = np.clip(np.hypot(c2, s2) / (np.percentile(np.hypot(c2, s2), 80) + 1e-9), 0, 1)

    out = Image.new("RGB", (w * 2, h * 2), BLACK)
    d = ImageDraw.Draw(out)

    def strokes(n, weight, lo, hi, wide, dim):
        p = weight.ravel() / weight.sum()
        for i in rng.choice(p.size, n, p=p):
            y, x = divmod(int(i), w)
            a = angle[y, x] if strength[y, x] > 0.25 else -0.9
            a += rng.normal(0, 0.09)
            r = rng.uniform(lo, hi) / 2
            dx, dy = np.cos(a) * r, np.sin(a) * r
            k = dim * rng.uniform(0.65, 1)
            col = tuple(int(b + (c - b) * k) for b, c in zip(BLACK, vivid(rgb[y, x])))
            d.line([(x - dx) * 2, (y - dy) * 2, (x + dx) * 2, (y + dy) * 2], fill=col, width=wide)

    # leave the middle mostly unscratched so the banner on top stays readable
    yy, xx = np.mgrid[0:h, 0:w]
    calm = np.clip(1.25 - np.hypot((xx / w - 0.5) / 0.46, (yy / h - 0.5) / 0.34), 0, 1)
    keep = 1 - 0.8 * calm

    area = w * h
    strokes(area // 95, (lum ** 1.6 + 0.02) * keep, 10, 26, 2, 0.42)     # hatching in the lit areas
    strokes(area // 38, (mag ** 1.7 + 1e-4) * keep, 5, 15, 2, 0.85)      # outlines
    return out.resize(size, Image.LANCZOS)


def code(path, color, size, seed=4):
    w, h = size
    rng = np.random.default_rng(seed)
    text = [l.rstrip().expandtabs(4) for l in open(path, encoding="utf-8", errors="ignore") if l.strip()]
    text = text[len(text) // 4:]
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 17)
    mask = Image.new("L", (w + 400, h + 400), 0)
    d = ImageDraw.Draw(mask)
    col_w, y, x = 620, 0, 0
    for l in text:
        d.text((x, y), l[:56], font=font, fill=int(rng.uniform(70, 200)))
        y += 25
        if y > h + 400:
            x, y = x + col_w, 0
            if x > w + 400:
                break
    mask = mask.rotate(8, Image.BICUBIC).crop((200, 200, 200 + w, 200 + h))
    base = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    return Image.composite(Image.new("RGB", size, base), Image.new("RGB", size, BLACK), mask)


if __name__ == "__main__":
    out = sys.argv[1]
    for suffix, size in (("", (760, 428)), ("-wide", (1920, 640))):
        if sys.argv[2] == "--code":
            pic = code(sys.argv[3], sys.argv[4], size)
        else:
            big = (size[0] * 3 // 2, size[1] * 3 // 2) if not suffix else size
            pic = scratch(Image.open(sys.argv[2]), big).resize(size, Image.LANCZOS)
        pic.save(out.replace(".webp", suffix + ".webp"), quality=78, method=6)
