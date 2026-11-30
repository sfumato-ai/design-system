from imgkit import *
G = (126, 121, 116)

# --- resolve strip: the same face at six noise levels, the way a diffusion sampler sees it
tw, th, n, gap = 300, 375, 6, 12
lum, _ = face_stage(tw, th, height=520, x_face=0.5, y_face=0.5, radius=0.7, aspect=1.2, crush=(0.08, 1.0), blur=0.8)
rng = np.random.default_rng(4)
noise = rng.normal(0, 1, lum.shape)
strip = Image.new("RGB", (n * tw + (n + 1) * gap, th + 70), (13, 11, 9))
d = ImageDraw.Draw(strip)
for i, t in enumerate(np.linspace(1, 0, n)):
    a = (1 - t) ** 1.5
    x = np.sqrt(a) * (lum * 2 - 1) + np.sqrt(1 - a) * noise
    x = np.clip((x + 1) / 2, 0, 1)
    im = to_img(grain(grade(x), 6, seed=i))
    strip.paste(im, (gap + i * (tw + gap), gap))
    d.text((gap + i * (tw + gap), th + 26), f"t {t:.2f}", font=mono(13, 500, 100), fill=G)
    d.text((gap + i * (tw + gap) + tw - 70, th + 26), f"{int((1 - t) * 30):02d}/30", font=mono(13, 400, 100), fill=(89, 84, 80))
d.ellipse((gap + 5 * (tw + gap) + 90, th + 30, gap + 5 * (tw + gap) + 99, th + 39), fill=CINNABAR)
strip.save(f"{ROOT}/mood/resolve.png")

# --- texture study: one gradient, four ways to draw it
S = 400
grad = np.tile(np.linspace(0, 1, S), (S, 1))
yy, xx = np.mgrid[0:S, 0:S]
rad = np.clip(1 - np.hypot(xx - S * 0.5, yy - S * 0.5) / (S * 0.48), 0, 1) ** 1.6
tiles = []
# [Agent] 8x8 Bayer threshold map, the classic ordered dither: a fixed pattern decides which pixels light up at each grey.
b = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
              [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
              [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64
cell = 4
small = rad[::cell, ::cell]
bay = (small > np.tile(b, (S // cell // 8 + 1,) * 2)[:small.shape[0], :small.shape[1]]).astype(float)
bay = np.kron(bay, np.ones((cell, cell)))
tiles.append(("ordered dither", LAMP + (BONE - LAMP) * bay[..., None]))
hal = Image.new("L", (S, S), 0); hd = ImageDraw.Draw(hal); step = 14
for y in range(0, S, step):
    for x in range(0, S, step):
        v = rad[min(y + step // 2, S - 1), min(x + step // 2, S - 1)]
        r = step * 0.62 * np.sqrt(v)
        if r > 0.4:
            hd.ellipse((x + step / 2 - r, y + step / 2 - r, x + step / 2 + r, y + step / 2 + r), fill=255)
tiles.append(("halftone", LAMP + (BONE - LAMP) * (np.asarray(hal, float) / 255)[..., None]))
tiles.append(("ascii ramp", np.asarray(ascii_layer(rad, (10, 18), mono(15, 500, 87.5)), float)))
tiles.append(("sfumato + grain", grain(grade(rad, gamma=1.1), 12, seed=3)))
tex = Image.new("RGB", (4 * S + 5 * 16, S + 64), (13, 11, 9))
d = ImageDraw.Draw(tex)
for i, (name, arr) in enumerate(tiles):
    tex.paste(to_img(arr), (16 + i * (S + 16), 16))
    d.text((16 + i * (S + 16), S + 32), name.upper(), font=mono(12, 500, 100), fill=G)
tex.save(f"{ROOT}/mood/texture.png")
