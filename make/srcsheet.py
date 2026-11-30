# [Agent] Contact sheets of the sources with 10 % gridlines (red = 50 %), so crop centres can be read off as fractions.
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out, files = sys.argv[1], [Path(f) for f in sys.argv[2:]]
font = ImageFont.truetype("/Users/zuppif/Documents/local-artifacts/sfumato-c/fonts/MartianMono.ttf", 12)
cols, w, h = 6, 260, 340
sheet = Image.new("RGB", (cols * w, ((len(files) + cols - 1) // cols) * (h + 18)), (13, 11, 9))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB"); im.thumbnail((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 18)
    sheet.paste(im, (x, y))
    for k in range(1, 10):
        c = (238, 75, 43) if k == 5 else (90, 80, 70)
        d.line([(x + im.width * k / 10, y), (x + im.width * k / 10, y + im.height)], fill=c)
        d.line([(x, y + im.height * k / 10), (x + im.width, y + im.height * k / 10)], fill=c)
    d.text((x + 2, y + h + 2), f.stem[:34], fill=(244, 239, 231), font=font)
sheet.save(out, quality=85)
print(out)
