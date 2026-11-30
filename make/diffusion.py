# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow"]
# ///
# [Agent] A diffusion render of a painting in the house treatment: pigment noise → coarse structure → fine detail → the
# settled picture. It mimics a sampler: x_t = a·blur(x0, σ_t) + (1 − a)·noise, with σ shrinking as a grows, so low
# frequencies resolve first. Every frame is drawn with the same rules as site/treat.js (Bayer dots, auto-levels,
# nearest pigment, warm pale → ochre), so the last frame is the picture the site shows.
# usage: uv run make/diffusion.py site/assets/hero-1.jpg system/diffusion-belle.mp4 [--steps 28]
import argparse, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LAMP, BONE = (13, 11, 9), (244, 239, 231)
PAL = np.array([[96, 62, 38], [168, 86, 46], [214, 160, 82], [244, 239, 231], [238, 75, 43], [62, 92, 160]], float)
BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4)
W, H, DOT = 800, 1000, 2
CELL = DOT * 4
FONT = Path(__file__).resolve().parent.parent / "fonts" / "MartianMono.ttf"


def load_cells(src: Path, cols: int, rows: int) -> np.ndarray:
    im = Image.open(src).convert("RGB")
    k = max(cols / im.width, rows / im.height)
    w, h = round(cols / k), round(rows / k)
    box = ((im.width - w) // 2, (im.height - h) // 2, (im.width + w) // 2, (im.height + h) // 2)
    return np.asarray(im.crop(box).resize((cols, rows), Image.Resampling.LANCZOS), float) / 255


def blur(cells: np.ndarray, sigma: float) -> np.ndarray:
    if sigma < 0.3:
        return cells
    im = Image.fromarray((cells * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(float(sigma))), float) / 255


def pigments(rgb: np.ndarray) -> np.ndarray:
    # [Agent] Nearest pigment per cell; a warm pale cell that lands on bone goes to ochre (skin keeps its features).
    d = ((rgb[..., None, :] * 255 - PAL) ** 2).sum(-1)
    idx = d.argmin(-1)
    hi, lo = rgb.max(-1), rgb.min(-1)
    warm = (idx == 3) & (hi > 0) & ((hi - lo) / np.maximum(hi, 1e-6) > 0.12)
    return np.where(warm, 2, idx)


def draw(rgb: np.ndarray, lo: float, hi: float) -> Image.Image:
    rows, cols, _ = rgb.shape
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    v = np.clip((lum - lo) / max(0.05, hi - lo), 0, 1) ** 1.1
    yy, xx = np.mgrid[0:rows, 0:cols]
    level = np.where(v < 0.05, 0, np.minimum(4, np.floor(v * 4 + BAYER[yy % 4, xx % 4] / 16))).astype(int)
    colour = PAL[pigments(rgb)].astype(np.uint8)
    # [Agent] A cell is 4 × 4 dots; dot i is lit when BAYER[i] < level·4, so level 4 is a full cell.
    on = BAYER[None, None] < (level * 4)[..., None, None]                       # rows, cols, 4, 4
    img = np.empty((rows, 4, DOT, cols, 4, DOT, 3), np.uint8)
    img[:] = LAMP
    lit = on.transpose(0, 2, 1, 3)[:, :, None, :, :, None]                        # rows, 4, 1, cols, 4, 1
    img = np.where(lit[..., None], colour[:, None, None, :, None, None, :], img)
    return Image.fromarray(img.reshape(rows * CELL, cols * CELL, 3)).crop((0, 0, W, H))


def tag(im: Image.Image, text: str) -> Image.Image:
    font = ImageFont.truetype(str(FONT), 22)
    d = ImageDraw.Draw(im, "RGBA")
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font)
    pad, left, bottom = 12, 24, H - 24
    d.rectangle((left, bottom - (y1 - y0) - 2 * pad, left + x1 + 2 * pad, bottom), fill=(*LAMP, 210))
    d.text((left + pad, bottom - pad - y1), text, font=font, fill=BONE)
    return im


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--steps", type=int, default=28)
    a = ap.parse_args()
    cols, rows = -(-W // CELL), -(-H // CELL)
    x0 = load_cells(Path(a.src), cols, rows)
    lum = x0 @ np.array([0.2126, 0.7152, 0.0722])
    lo, hi = np.percentile(lum, 2), np.percentile(lum, 98)
    noise = np.random.default_rng(7).random(x0.shape)
    frames = []
    for step in range(a.steps + 1):
        t = step / a.steps
        alpha = float(np.sin(t * np.pi / 2) ** 1.4)                              # eased cosine schedule
        xt = alpha * blur(x0, 6 * (1 - alpha) ** 1.5) + (1 - alpha) * noise
        label = f"step {step:02d}/{a.steps} · {alpha:.2f}" if step < a.steps else f"set · resolved · {a.steps}/{a.steps}"
        frames.append(tag(draw(np.clip(xt, 0, 1), lo, hi), label))
    with tempfile.TemporaryDirectory() as tmp:
        lst = Path(tmp) / "list.txt"
        rows_txt = []
        for i, f in enumerate(frames):
            f.save(Path(tmp) / f"{i:03d}.png")
            hold = 1.6 if i == len(frames) - 1 else 0.11
            rows_txt += [f"file '{tmp}/{i:03d}.png'", f"duration {hold}"]
        rows_txt.append(f"file '{tmp}/{len(frames) - 1:03d}.png'")
        lst.write_text("\n".join(rows_txt) + "\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", "fps=30,format=yuv420p", "-movflags", "+faststart", a.out], check=True)
        strip = [frames[i].resize((W // 4, H // 4)) for i in (0, 7, 14, 21, a.steps)]
        sheet = Image.new("RGB", (5 * (W // 4) + 4 * 8, H // 4), LAMP)
        for i, f in enumerate(strip):
            sheet.paste(f, (i * (W // 4 + 8), 0))
        sheet.save(Path(a.out).with_suffix(".png"))
    print(a.out, f"{len(frames)} frames")


if __name__ == "__main__":
    main()
