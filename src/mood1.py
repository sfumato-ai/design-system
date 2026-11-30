import sys
from imgkit import *
W, H = 1600, 1000
def make(crush, radius, aspect, gamma, x_face=0.52, out=None):
    lum, photo = face_stage(W, H, height=1250, x_face=x_face, y_face=0.47, radius=radius, seed=1, contrast=1.0, gamma=gamma, blur=1.6, aspect=aspect, crush=crush)
    a = lum ** 0.85
    asc = np.asarray(ascii_layer(a, (10, 18), mono(15, 500, 87.5), ramp=" .:-=+*#%@"), float)
    x = np.linspace(0, 1, W)[None, :, None]
    t = np.clip((x - 0.42) / 0.2, 0, 1); t = t * t * (3 - 2 * t)
    im = to_img(asc * (1 - t) + photo * t)
    d = ImageDraw.Draw(im)
    d.text((48, 44), "SMOKE & SIGNAL", font=mono(13, 500, 100), fill=(163, 157, 152))
    d.rectangle((40, H - 68, 740, H - 36), fill=(13, 11, 9))
    d.ellipse((48, H - 55, 57, H - 46), fill=CINNABAR)
    d.text((68, H - 59), "La Scapigliata · Leonardo da Vinci, c. 1500–05 · public domain · regraded", font=mono(12, 400, 100), fill=(126, 121, 116))
    return im
make((0.10, 1.0), 0.62, 1.35, 0.9).save(f"{ROOT}/mood/smoke-signal.png")
