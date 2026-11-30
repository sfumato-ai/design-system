from imgkit import *
O = f"{ROOT}/site/img"

def look(lum, bone, lamp=LAMP, seed=0, g=7):
    x = np.stack([lum ** 0.92, lum, lum ** 1.12], -1)
    return to_img(grain(lamp + (np.array(bone, float) - lamp) * x, g, seed=seed))

# hero: 4:5, signal on the left third, smoke on the right
W, H = 1000, 1250
lum, photo = face_stage(W, H, height=1450, x_face=0.47, y_face=0.46, radius=0.62, aspect=1.25, crush=(0.06, 1.0), blur=1.6, contrast=1.0, gamma=0.95, seed=2)
asc = np.asarray(ascii_layer(lum ** 0.85, (10, 18), mono(15, 500, 87.5)), float)
x = np.linspace(0, 1, W)[None, :, None]
t = np.clip((x - 0.22) / 0.3, 0, 1); t = t * t * (3 - 2 * t)
to_img(asc * (1 - t) + photo * t).save(f"{O}/hero.jpg", quality=90)

# the set: same face, nine framings and three looks
LOOKS = {"late-window": (244, 232, 214), "overcast": (232, 234, 232), "tungsten": (250, 222, 190)}
frames = [(900, .5, .45, False), (560, .55, .52, True), (1150, .58, .55, False), (700, .42, .5, True), (620, .5, .5, False),
          (1000, .45, .4, True), (820, .52, .58, False), (520, .5, .48, True), (1300, .5, .5, False)]
for i, (h, xf, yf, fl) in enumerate(frames):
    lum, _ = face_stage(600, 750, height=h * 600 / 360, x_face=xf, y_face=yf, radius=0.7, aspect=1.2, crush=(0.0, 1.08), blur=1.6, seed=i)
    name = list(LOOKS)[i % 3]
    im = look(lum, LOOKS[name], seed=i)
    (im.transpose(Image.FLIP_LEFT_RIGHT) if fl else im).save(f"{O}/set-{i + 1:02d}.jpg", quality=88)

# a 9:16 story frame and an ASCII tile
lum, _ = face_stage(720, 1280, height=1500, x_face=0.5, y_face=0.42, radius=0.62, aspect=1.6, crush=(0.0, 1.05), blur=1.6, seed=11)
look(lum, LOOKS["late-window"], seed=11).save(f"{O}/story.jpg", quality=88)
lum, _ = face_stage(600, 750, height=1100, x_face=0.5, y_face=0.48, radius=0.75, aspect=1.2, crush=(0.06, 1.0))
ascii_layer(lum ** 0.85, (10, 18), mono(15, 500, 87.5)).save(f"{O}/ascii.png")
print("ok")
