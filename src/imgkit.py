import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "/Users/zuppif/Documents/local-artifacts/sfumato-c"
LAMP = np.array([13, 11, 9], float)
BONE = np.array([244, 239, 231], float)
CINNABAR = (238, 75, 43)
RAMP = " .:-=+*#%@"


def mono(size, weight=500, width=87.5):
    f = ImageFont.truetype(f"{ROOT}/fonts/MartianMono.ttf", size)
    f.set_variation_by_axes([weight, width])
    return f


def sans(size, weight=500):
    f = ImageFont.truetype(f"{ROOT}/fonts/HostGrotesk.ttf", size)
    f.set_variation_by_axes([weight])
    return f


def painting():
    # [Agent] The scan has white mounting tabs in the corners; cropping 36 px off every side removes them.
    im = Image.open("/Users/zuppif/Documents/local-artifacts/sfumato-brand/scapigliata.jpg").convert("RGB")
    w, h = im.size
    return im.crop((36, 36, w - 36, h - 36))


def luma(im):
    a = np.asarray(im.convert("RGB"), float) / 255
    return a @ np.array([0.2126, 0.7152, 0.0722])


def grade(lum, lift=0.0, gamma=1.0, contrast=1.0, pivot=0.4):
    # [Agent] Map grey to the brand's own warm duotone (lamp black → bone) instead of the painting's sepia, so every
    # image on the brand shares one grade. A slight S-curve keeps the face bright and lets the panel fall into shadow.
    x = np.clip((lum - pivot) * contrast + pivot, 0, 1) ** gamma
    x = np.clip(x * (1 - lift) + lift, 0, 1)
    warm = np.stack([x ** 0.92, x ** 1.0, x ** 1.12], -1)
    return LAMP + (BONE - LAMP) * warm


def grain(arr, amount=10, seed=0, size=1.0):
    rng = np.random.default_rng(seed)
    h, w = arr.shape[:2]
    n = rng.normal(0, 1, (int(h / size) + 1, int(w / size) + 1))
    if size != 1.0:
        n = np.asarray(Image.fromarray(n.astype(np.float32)).resize((w, h), Image.BILINEAR))
    n = n[:h, :w]
    return np.clip(arr + n[..., None] * amount, 0, 255)


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def fit(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    # [Agent] Crop to the target aspect around a focus point, then scale; zoom > 1 tightens the framing.
    iw, ih = im.size
    scale = max(w / iw, h / ih) * zoom
    cw, ch = w / scale, h / scale
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
    y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return im.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def ascii_layer(lum, cell, font, ramp=RAMP, fg=BONE, bg=LAMP, tint=None):
    # [Agent] Sample the brightness once per character cell and draw the matching ramp character; the picture is
    # rebuilt only from character density, which is the terminal's version of a soft gradient.
    h, w = lum.shape
    cols, rows = w // cell[0], h // cell[1]
    small = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).resize((cols, rows), Image.BOX), float) / 255
    out = Image.new("RGB", (w, h), tuple(int(v) for v in bg))
    d = ImageDraw.Draw(out)
    for r in range(rows):
        for c in range(cols):
            v = small[r, c]
            ch = ramp[min(int(v * len(ramp)), len(ramp) - 1)]
            if ch == " ":
                continue
            col = tint(v) if tint else tuple(int(x) for x in (bg + (fg - bg) * (0.35 + 0.65 * v)))
            d.text((c * cell[0], r * cell[1]), ch, font=font, fill=col)
    return out


def face_stage(W, H, height=None, x_face=0.5, y_face=0.5, radius=0.55, blur=1.0, seed=0, contrast=1.35, gamma=1.1,
               crush=(0.3, 1.0), aspect=1.15):
    # [Agent] Place the painting so the face sits at (x_face, y_face) of the canvas, then let everything away from the
    # face fall into lamp black with a wide soft falloff. The face appears out of the dark instead of sitting on wood.
    p = painting().filter(ImageFilter.GaussianBlur(blur))
    iw, ih = p.size
    s = (height or H) / ih
    p = p.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    fx, fy = 0.415 * p.size[0], 0.50 * p.size[1]
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    canvas.paste(p, (round(x_face * W - fx), round(y_face * H - fy)))
    lum = luma(canvas)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - x_face * W) / (radius * H), (yy - y_face * H) / (radius * H * aspect))
    t = np.clip((r - 0.3) / 0.7, 0, 1)
    lum = lum * (1 - t * t * (3 - 2 * t))
    lum = np.clip(0.94 * lum / np.percentile(lum, 99.9), 0, 1)
    # [Agent] Push the wood panel's mid-greys down to black and keep the face's highlights: the face reads as light
    # coming out of smoke, and the panel texture stops competing with it.
    c = np.clip((lum - crush[0]) / (crush[1] - crush[0]), 0, 1)
    lum = c * c * (3 - 2 * c)
    return lum, grain(grade(lum, contrast=contrast, gamma=gamma), 8, seed=seed)


BAYER8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
                   [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
                   [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64


def dither(lum, cell=3, fg=BONE, bg=LAMP):
    # [Agent] Ordered dither on a coarse pixel grid: each cell is on or off against the Bayer threshold, so greys become
    # pixel density, a 1-bit screen's sfumato.
    h, w = lum.shape
    small = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).resize((w // cell, h // cell), Image.BOX), float) / 255
    t = np.tile(BAYER8, (small.shape[0] // 8 + 1, small.shape[1] // 8 + 1))[:small.shape[0], :small.shape[1]]
    on = np.kron((small > t).astype(float), np.ones((cell, cell)))
    out = np.zeros((h, w, 3)) + bg
    out[:on.shape[0], :on.shape[1]] = bg + (fg - bg) * on[..., None]
    return out
