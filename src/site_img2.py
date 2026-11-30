from imgkit import *
O = f"{ROOT}/site/img"
rng = np.random.default_rng(9)
for i, (src, t) in enumerate([("set-02", 0.75), ("set-05", 0.5), ("set-07", 0.25)]):
    a = luma(Image.open(f"{O}/{src}.jpg"))
    n = rng.normal(0, 1, a.shape)
    k = (1 - t) ** 1.5
    x = np.clip((np.sqrt(k) * (a * 2 - 1) + np.sqrt(1 - k) * n + 1) / 2, 0, 1)
    to_img(grain(grade(x), 4, seed=i)).save(f"{O}/pending-{i + 1}.jpg", quality=85)
lum, _ = face_stage(600, 750, height=1000, x_face=0.5, y_face=0.48, radius=0.7, aspect=1.2, crush=(0.0, 1.08))
to_img(dither(lum ** 1.3, 6)).save(f"{O}/queued.png")
print("ok")
