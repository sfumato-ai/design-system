#!/usr/bin/env python3
"""Landing assets from the public-domain sources in site/assets/src: 4:5 crops per slot, rendering (noise) and queued
(dither) states, avatars, the ramp-only Scapigliata, and the credits (site/assets/CREDITS.md + the footer line).

  uv run --with numpy --with pillow python make/build.py
"""
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, META = ROOT / "site/assets/src", ROOT / "site/assets", ROOT / "make/meta"
LAMP, BONE = np.array([13, 11, 9], float), np.array([244, 239, 231], float)
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
BAYER8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
                   [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
                   [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64

# slot -> (source slug, face centre x, face centre y as fractions of the source, crop height as a fraction of the source height)
# [Agent] Crops are set by eye from the contact sheet: the face sits on the upper third, head-and-shoulders, like the brand's 4:5 master.
SLOTS = json.loads((ROOT / "make/slots.json").read_text())


def crop(slug, cx, cy, h, aspect=0.8, size=(1000, 1250), anchor=1 / 3):
    im = Image.open(SRC / f"{slug}.jpg").convert("RGB")
    W, H = im.size
    ch = h * H
    cw = ch * aspect
    if cw > W:
        cw, ch = W, W / aspect
    # [Agent] The face goes on the upper third of the frame (anchor 1/3), so the box starts a third of its height above
    # the face; avatars centre it (anchor 1/2).
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = min(max(cy * H - ch * anchor, 0), H - ch)
    return im.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def save(im, name, q=86):
    im.save(OUT / name, quality=q, optimize=True, progressive=True)


def noise_state(im, progress, seed):
    # [Agent] What a sampler shows mid-run: the picture (contrast-stretched, so faint metalpoint still reads) mixed with
    # soft, mostly-grey noise. Linear mix, not variance-preserving: 80 % has to read as a face in grain, 30 % as a shape in static.
    a = np.asarray(im, float) / 255
    lo, hi = np.percentile(a, 2), np.percentile(a, 98)
    a = np.clip((a - lo) / (hi - lo), 0, 1) * 2 - 1
    rng = np.random.default_rng(seed)
    sh = (a.shape[0] // 2 + 1, a.shape[1] // 2 + 1)
    n = 0.65 * rng.normal(0, 1, sh)[..., None] + 0.35 * rng.normal(0, 1, (*sh, 3))
    n = n.repeat(2, 0).repeat(2, 1)[:a.shape[0], :a.shape[1]]
    n = np.asarray(Image.fromarray(((n * 0.3 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), float) / 127.5 - 1
    k = progress ** 1.2
    x = k * a + (1 - k) * n * 2.4
    return Image.fromarray(((x + 1) * 127.5).clip(0, 255).astype(np.uint8))


def dither_state(im, cell=3):
    # [Agent] Queued = the frame as a 1-bit Bayer dither in bone on lamp: it exists, nothing is spent on it yet. A drawing on
    # light paper is inverted first, so its lines (not the paper) become the bone dots and the tile stays a dark screen.
    lum = np.asarray(im.convert("L"), float) / 255
    if lum.mean() > 0.5:
        lum = 1 - lum
    lum = np.clip((lum - np.percentile(lum, 5)) / (np.percentile(lum, 99.5) - np.percentile(lum, 5)), 0, 1)
    h, w = lum.shape
    small = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).resize((w // cell, h // cell), Image.BOX), float) / 255
    t = np.tile(BAYER8, (small.shape[0] // 8 + 1, small.shape[1] // 8 + 1))[:small.shape[0], :small.shape[1]]
    on = np.kron((small > t).astype(float), np.ones((cell, cell)))
    out = np.zeros((h, w, 3)) + LAMP
    out[:on.shape[0], :on.shape[1]] = LAMP + (BONE - LAMP) * on[..., None]
    return Image.fromarray(out.astype(np.uint8))


def ramp_levels(slug, cx, cy, h, cols=72, rows=90):
    # [Agent] La Scapigliata becomes 72 × 90 ramp cells and nothing else: brightness per cell, a soft vignette into lamp,
    # then error diffusion over the 5 levels so the face keeps its gradients with only ░▒▓█ to draw them.
    im = crop(slug, cx, cy, h, size=(cols * 8, rows * 8)).convert("L")
    lum = np.asarray(im.resize((cols, rows), Image.BOX), float) / 255
    lum = np.clip((lum - np.percentile(lum, 4)) / (np.percentile(lum, 99.5) - np.percentile(lum, 4)), 0, 1) ** 1.15
    yy, xx = np.mgrid[0:rows, 0:cols]
    r = np.hypot((xx - cols * 0.5) / (cols * 0.62), (yy - rows * 0.42) / (rows * 0.62))
    lum *= 1 - np.clip((r - 0.55) / 0.45, 0, 1) ** 2
    lv = lum * 4
    out = np.zeros((rows, cols), int)
    for y in range(rows):
        for x in range(cols):
            q = int(np.clip(round(lv[y, x]), 0, 4))
            out[y, x] = q
            e = lv[y, x] - q
            if x + 1 < cols: lv[y, x + 1] += e * 7 / 16
            if y + 1 < rows:
                if x > 0: lv[y + 1, x - 1] += e * 3 / 16
                lv[y + 1, x] += e * 5 / 16
                if x + 1 < cols: lv[y + 1, x + 1] += e * 1 / 16
    return out


def ramp_image(levels, dot=4):
    # [Agent] The no-JS fallback for the cast tile: the same levels drawn as Bayer ramp cells, bone on lamp.
    rows, cols = levels.shape
    mask = np.zeros((rows * 4, cols * 4))
    for y in range(rows):
        for x in range(cols):
            mask[y * 4:y * 4 + 4, x * 4:x * 4 + 4] = BAYER4 < levels[y, x] / 4
    mask = np.kron(mask, np.ones((dot, dot)))
    return Image.fromarray((LAMP + (BONE - LAMP) * mask[..., None]).astype(np.uint8))


def clean(s):
    # [Agent] Commons cells carry hidden Wikidata markup ("label QS:…"); keep only the readable part.
    s = re.split(r"\s(?:title|label|date)\s?QS:|\sQS:", s)[0]
    return re.sub(r"\s+", " ", s).strip(" .")


def main():
    OUT.mkdir(exist_ok=True)
    for name, s in SLOTS.items():
        if name.startswith("_"):
            continue
        kind = s.get("kind", "crop")
        if kind == "ramp":
            lv = ramp_levels(s["slug"], s["cx"], s["cy"], s["h"])
            save(ramp_image(lv), name, q=90)
            js = f'const CAST = {{ cols: {lv.shape[1]}, rows: {lv.shape[0]}, levels: "{"".join(map(str, lv.ravel()))}" }};'
            page = (ROOT / "site/index.html").read_text()
            page = re.sub(r"const CAST = \{.*?\};", lambda _: js, page, count=1, flags=re.S)
            (ROOT / "site/index.html").write_text(page)
            continue
        size = tuple(s.get("size", (480, 600)))
        im = crop(s["slug"], s["cx"], s["cy"], s["h"], aspect=size[0] / size[1], size=size, anchor=0.5 if name.startswith("av-") else 1 / 3)
        if kind == "noise":
            im = noise_state(im, s["p"], seed=len(name))
        elif kind == "dither":
            im = dither_state(im)
        save(im, name)
    credits()
    print("built", len(SLOTS), "slots")


def credits():
    used = []
    for name, s in SLOTS.items():
        if not name.startswith("_") and s["slug"] not in [u[0] for u in used]:
            used.append((s["slug"], name, s.get("kind", "crop")))
    rows, by_artist = [], {}
    for slug, name, kind in used:
        m = json.loads((META / f"{slug}.json").read_text())
        c = SLOTS["_credits"][slug]
        rows.append(f"| {c['title']} | {c['artist']} | {c['date']} | {c['collection']} | {', '.join(m['licences'])} | `{name}`{' (ramp only)' if kind == 'ramp' else ''} | [Commons]({m['page']}) |")
        # [Agent] The footer groups by painter with short titles; attribution notes (attr., school, workshop) ride on the title.
        by_artist.setdefault(c.get("group", c["artist"]), []).append(c.get("short", c["title"]))
    md = ["# Landing imagery credits", "",
          "Every picture on `site/index.html` is a public-domain work from Wikimedia Commons (file pages checked: Public domain / PDM / CC0).",
          "Sources (≤1600 px) are in `src/`; the landing uses crops of them. Each work appears once. La Scapigliata appears only as ramp cells.", "",
          "| work | artist | date | collection | licence on Commons | used as | file page |", "|---|---|---|---|---|---|---|", *rows, ""]
    (OUT / "CREDITS.md").write_text("\n".join(md))
    line = "Placeholders for models: public-domain works via Wikimedia Commons. " + " · ".join(f"{a}: {', '.join(t)}" for a, t in by_artist.items()) + ". Full list: assets/CREDITS.md."
    page = (ROOT / "site/index.html").read_text()
    page = re.sub(r'(<p class="mono mt-6 text-\[10\.5px\][^>]*>).*?(</p>)', lambda m: m.group(1) + line + m.group(2), page, count=1, flags=re.S)
    (ROOT / "site/index.html").write_text(page)


if __name__ == "__main__":
    main()
