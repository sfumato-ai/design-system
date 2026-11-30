from imgkit import *
from PIL import ImageEnhance
tw, th = 360, 450
base = Image.open(f"{ROOT}/site/img/set-01.jpg").resize((tw, th))
src = fit(painting(), tw, th, cx=0.42, cy=0.47, zoom=1.25)
l = luma(src)
# do: the house grade
do1 = base
# don't: neon / gloss
neon = np.stack([np.clip(l * 1.6 - 0.1, 0, 1) * 255, l ** 2 * 120, np.clip(l * 1.3, 0, 1) * 255], -1)
dont1 = to_img(neon).filter(ImageFilter.UnsharpMask(4, 250, 0))
# don't: hard flash, crushed, oversharpened
hard = np.clip((l - 0.45) * 3.2 + 0.5, 0, 1)
dont2 = to_img(np.stack([hard * 255, hard * 235, hard * 215], -1)).filter(ImageFilter.UnsharpMask(3, 300, 0))
# do: crop guides on the house grade
guide = base.copy(); d = ImageDraw.Draw(guide)
for k in (1, 2):
    d.line((0, th * k / 3, tw, th * k / 3), fill=(132, 127, 122), width=1); d.line((tw * k / 3, 0, tw * k / 3, th), fill=(132, 127, 122), width=1)
sw = th * 9 / 16
d.rectangle(((tw - sw) / 2, 0, (tw + sw) / 2 - 1, th - 1), outline=CINNABAR, width=2)
d.text((10, 10), "4:5 feed · 9:16 safe", font=mono(12, 500, 100), fill=(244, 239, 231))
panels = [(do1, "DO · the house grade", "soft key, warm shadow, lifted black, grain"), (guide, "DO · framing", "eyes on the top third; 9:16 safe inside 4:5"),
          (dont1, "DON'T · neon gloss", "no tinted light, no plastic skin, no glow"), (dont2, "DON'T · hard flash", "no clipped whites, no oversharpening")]
sheet = Image.new("RGB", (4 * tw + 5 * 20, th + 110), (13, 11, 9)); d = ImageDraw.Draw(sheet)
for i, (im, t, c) in enumerate(panels):
    x = 20 + i * (tw + 20)
    sheet.paste(im, (x, 20))
    d.text((x, th + 38), t, font=mono(14, 500, 100), fill=(244, 239, 231) if t.startswith("DO ") else (247, 111, 77))
    d.text((x, th + 64), c, font=mono(11, 400, 100), fill=(132, 127, 122))
sheet.save(f"{ROOT}/system/imagery.png")
print("ok")
