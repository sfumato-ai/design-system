from imgkit import *
O = f"{ROOT}/apps"
import os; os.makedirs(O, exist_ok=True)
# OG right half: 600x630 face, ascii on the left edge
W, H = 640, 630
lum, photo = face_stage(W, H, height=780, x_face=0.52, y_face=0.47, radius=0.62, aspect=1.25, crush=(0.06, 1.0), blur=1.4, contrast=1.0, gamma=0.95, seed=7)
asc = np.asarray(ascii_layer(lum ** 0.85, (9, 16), mono(13, 500, 87.5)), float)
x = np.linspace(0, 1, W)[None, :, None]; t = np.clip((x - 0.25) / 0.35, 0, 1); t = t * t * (3 - 2 * t)
to_img(asc * (1 - t) + photo * t).save(f"{O}/og-face.jpg", quality=92)
# X header 1500x500
W, H = 1500, 500
lum, photo = face_stage(W, H, height=760, x_face=0.62, y_face=0.47, radius=0.6, aspect=1.4, crush=(0.06, 1.0), blur=1.4, contrast=1.0, gamma=0.95, seed=8)
asc = np.asarray(ascii_layer(lum ** 0.85, (9, 16), mono(13, 500, 87.5)), float)
x = np.linspace(0, 1, W)[None, :, None]; t = np.clip((x - 0.5) / 0.16, 0, 1); t = t * t * (3 - 2 * t)
to_img(asc * (1 - t) + photo * t).save(f"{O}/x-face.jpg", quality=92)
print("ok")
