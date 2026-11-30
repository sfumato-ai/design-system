# [Agent] Contact sheet for looking at renders: labelled thumbnails in rows, so a whole batch is judged side by side.
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = [Path(f) for f in sys.argv[4:]]
h = int(w * 1.25)
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 22)), (13, 11, 9))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/Users/zuppif/Documents/local-artifacts/sfumato-c/fonts/MartianMono.ttf", 13)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB")
    im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS).crop((0, 0, w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 22)
    sheet.paste(im, (x, y))
    d.text((x + 4, y + h + 3), f.stem[:48], fill=(244, 239, 231), font=font)
sheet.save(out, quality=88)
print(out, sheet.size)
