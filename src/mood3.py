from imgkit import *
tw, th, gap = 360, 450, 6
def photo(h, xf, yf, rad=0.7, flip=False, seed=0, crush=(0.0, 1.08)):
    lum, im = face_stage(tw, th, height=h, x_face=xf, y_face=yf, radius=rad, aspect=1.2, crush=crush, seed=seed, blur=1.6, gamma=1.0, contrast=0.95)
    im = to_img(im)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def asc():
    lum, _ = face_stage(tw, th, height=620, x_face=0.5, y_face=0.48, radius=0.75, aspect=1.2, crush=(0.08, 1.0))
    return ascii_layer(lum ** 0.85, (9, 16), mono(13, 500, 87.5))
def dith():
    lum, _ = face_stage(tw, th, height=760, x_face=0.52, y_face=0.5, radius=0.8, aspect=1.2, crush=(0.05, 1.0))
    return to_img(dither(lum ** 1.7, 3))
def text_tile(lines, dot=True):
    im = Image.new("RGB", (tw, th), (21, 18, 16)); d = ImageDraw.Draw(im)
    d.text((28, 30), "SET 0412", font=mono(12, 500, 100), fill=(126, 121, 116))
    y = 150
    for l in lines:
        d.text((26, y), l, font=mono(40, 500, 87.5), fill=(244, 239, 231)); y += 50
    if dot: d.ellipse((28, th - 46, 38, th - 36), fill=CINNABAR)
    d.text((48, th - 50), "24/24 · new", font=mono(12, 400, 100), fill=(126, 121, 116))
    return im
tiles = [photo(900, 0.5, 0.45, seed=1), text_tile(["Same", "face.", "Every", "set."]), photo(520, 0.55, 0.52, seed=2, flip=True),
         asc(), photo(1150, 0.58, 0.55, rad=0.9, seed=3), photo(700, 0.42, 0.5, seed=4, flip=True),
         dith(), photo(600, 0.5, 0.5, seed=6), text_tile(["nora", "drop 07"], dot=False)]
grid = Image.new("RGB", (3 * tw + 2 * gap, 3 * th + 2 * gap), (13, 11, 9))
for i, t in enumerate(tiles):
    grid.paste(t, ((i % 3) * (tw + gap), (i // 3) * (th + gap)))
grid.save(f"{ROOT}/mood/feed-grid.png")
