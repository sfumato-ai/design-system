import os, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw
from imgkit import mono, LAMP, BONE, CINNABAR, ROOT
from marks import BAYER4

FPS, W, H = 30, 1280, 720
TMP = "/private/tmp/claude-501/-Users-zuppif/6ef82bc1-ec44-4485-81b2-370839412659/scratchpad/frames"
bone, lamp = tuple(int(v) for v in BONE), tuple(int(v) for v in LAMP)
final = np.tile((np.arange(16) // 4 + 1) / 4, (16, 1))
thr = np.tile(np.roll(BAYER4, (1, 1), axis=(0, 1)), (4, 4))
rng = np.random.default_rng(3)
noise = rng.random((16, 16))


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def render(path, frames):
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    for i, im in enumerate(frames):
        im.save(f"{TMP}/{i:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{TMP}/%04d.png", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart", path], check=True)


# --- logo resolve: the 16x16 grid starts as noise and settles into the ramp, then the word types in
def logo_frames():
    cell, word = 14, mono(150, 500, 87.5)
    mark_px = 16 * cell
    wbox = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), "sfumato", font=word)
    total = mark_px + 70 + (wbox[2] - wbox[0])
    x0, y0 = (W - total) // 2, (H - mark_px) // 2
    out = []
    for f in range(int(4.2 * FPS)):
        t = f / FPS
        im = Image.new("RGB", (W, H), lamp); d = ImageDraw.Draw(im)
        # [Agent] Like a sampler: density = a mix of noise and the target, with the target's share growing; the same
        # Bayer threshold turns it into pixels, so the noise visibly organises into ░▒▓█ instead of fading in.
        a = ease((t - 0.2) / 1.6)
        dens = (1 - a) * noise * 0.9 + a * final
        jitter = (1 - a) * (rng.random((16, 16)) - 0.5) * 0.6
        on = (dens + jitter) > thr
        for r in range(16):
            for c in range(16):
                if on[r, c]:
                    d.rectangle((x0 + c * cell, y0 + r * cell, x0 + (c + 1) * cell - 1, y0 + (r + 1) * cell - 1), fill=bone)
        n = int(max(0, (t - 1.9) / 0.07))
        txt = "sfumato"[: min(n, 7)]
        bx = x0 + mark_px + 70
        base_y = y0 + mark_px
        if txt:
            d.text((bx, base_y), txt, font=word, fill=bone, anchor="ls")
        cx = bx + (d.textlength(txt, font=word) if txt else 0) + 8
        if t > 1.8 and (t < 3.0 or (t < 3.8 and int(t * 2.5) % 2 == 0)):
            d.rectangle((cx, base_y - 112, cx + 18, base_y), fill=CINNABAR)
        out.append(im)
    return out


# --- loaders: the ramp cell spinner, the ramp bar, and one frame resolving
def loader_frames():
    out = []
    face = np.asarray(Image.open(f"{ROOT}/site/img/set-03.jpg").convert("L").resize((240, 300)), float) / 255
    nz = np.random.default_rng(5).normal(0, 1, face.shape)
    small = mono(15, 400, 87.5)
    for f in range(int(4 * FPS)):
        t = f / FPS
        im = Image.new("RGB", (W, H), lamp); d = ImageDraw.Draw(im)
        # spinner: one character cell stepping ░ ▒ ▓ █ ▓ ▒, four steps a second, no easing (signal steps)
        dens = [0.25, 0.5, 0.75, 1.0, 0.75, 0.5][int(t * 6) % 6]
        for yy in range(12):
            for xx in range(8):
                if dens > BAYER4[yy % 4, xx % 4]:
                    d.rectangle((170 + xx * 8, 282 + yy * 8, 177 + xx * 8, 289 + yy * 8), fill=bone)
        d.text((150, 470), "spinner · steps", font=small, fill=(132, 127, 122))
        # ramp bar
        p = min(t / 3.4, 1)
        bx, by, bw = 420, 322, 360
        d.rectangle((bx, by, bx + bw, by + 12), fill=(31, 27, 24))
        fill = int(bw * p)
        d.rectangle((bx, by, bx + fill, by + 12), fill=bone)
        for i, dens in enumerate([0.75, 0.5, 0.25]):
            for yy in range(4):
                for xx in range(4):
                    if dens > BAYER4[yy, xx]:
                        px = bx + fill + i * 12 + xx * 3
                        if px < bx + bw:
                            d.rectangle((px, by + yy * 3, px + 2, by + yy * 3 + 2), fill=bone)
        d.text((bx, 360), f"{int(p * 24):2d}/24", font=small, fill=(163, 157, 152))
        d.text((bx, 470), "ramp bar · linear", font=small, fill=(132, 127, 122))
        # frame resolving: noise → face, eased out (smoke)
        a = ease(t / 3.4) ** 1.2
        x = np.clip((np.sqrt(a) * (face * 2 - 1) + np.sqrt(1 - a) * nz + 1) / 2, 0, 1)
        g = np.stack([x ** 0.92, x, x ** 1.12], -1)
        tile = Image.fromarray((LAMP + (BONE - LAMP) * g).astype(np.uint8))
        im.paste(tile, (880, 185))
        d.text((880, 500), f"frame 19 · {int(a * 100):3d}%", font=small, fill=(163, 157, 152))
        d.text((880, 530), "frame · ease-out 640 ms per step", font=small, fill=(132, 127, 122))
        out.append(im)
    return out


os.makedirs(f"{ROOT}/system", exist_ok=True)
render(f"{ROOT}/system/logo-resolve.mp4", logo_frames())
render(f"{ROOT}/system/loaders.mp4", loader_frames())
print("ok")
