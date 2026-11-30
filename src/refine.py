from marks import *
import os
OUT = "/Users/zuppif/Documents/local-artifacts/sfumato-c/logo/refine"
os.makedirs(OUT, exist_ok=True)
CIN = "#ee4b2b"

def cols(k, full=True):
    def f(x, y):
        m = 0 if full else 1 / 16
        inside = (x > m) & (x < 1 - m) & (y > m) & (y < 1 - m)
        c = np.clip(((x - m) / (1 - 2 * m) * k).astype(int), 0, k - 1)
        return np.where(inside, (c + 1 + (4 - k)) / 4, 0)
    return f

def diag(x, y):
    return np.clip((x + y - 0.25) / 1.3, 0, 1) * 1.15

def two_tone(cells, fg, accent, ncol=4, size=None, bg=None, pad=0, radius=0):
    # [Agent] Paint the last column (the solid █) in the accent; everything else stays in the ink colour.
    n = cells.shape[0]
    a = cells.copy(); a[:, : n - n // ncol] = False
    b = cells & ~a
    s1 = svg(b, size=size, fg=fg, bg=bg, pad=pad, radius=radius)
    s2 = svg(a, fg=accent, pad=pad)
    inner = s2[s2.index('<g'):s2.rindex('</svg>')]
    return s1.replace('</svg>', inner + '</svg>')

V = {
 "r1": ("R1 · four columns", lambda fg: svg(raster(cols(4), 16), fg=fg)),
 "r2": ("R2 · four columns, █ in cinnabar", lambda fg: two_tone(raster(cols(4), 16), fg, CIN)),
 "r3": ("R3 · three steps ▒▓█", lambda fg: svg(raster(cols(3), 16), fg=fg)),
 "r4": ("R4 · diagonal ramp", lambda fg: svg(raster(diag, 16), fg=fg)),
}
rows = []
for k, (name, make) in V.items():
    open(f"{OUT}/{k}-dark.svg", "w").write(make("#f4efe7"))
    open(f"{OUT}/{k}-light.svg", "w").write(make("#0d0b09"))
    rows.append(f"""<div class=row><div class=meta><div class=k>{name}</div></div>
<div class="tile d"><img src="refine/{k}-dark.svg" width=176 height=176></div>
<div class="tile l"><img src="refine/{k}-light.svg" width=176 height=176></div>
<div class="tile d nav"><img src="refine/{k}-dark.svg" width=20 height=20><span>sfumato</span></div>
<div class="tile l nav"><img src="refine/{k}-light.svg" width=20 height=20><span style="color:#0d0b09">sfumato</span></div>
<div class="tile d sm"><img src="refine/{k}-dark.svg" width=16 height=16><img src="refine/{k}-dark.svg" width=32 height=32><div class=app><img src="refine/{k}-dark.svg" width=40 height=40></div><div class=av><img src="refine/{k}-dark.svg" width=26 height=26></div></div></div>""")
html = """<!doctype html><html><head><meta charset=utf-8><link rel=stylesheet href="../src/fonts.css"><style>
body{margin:0;background:#0d0b09;width:1600px;font-family:'Martian Mono';color:#f4efe7}
.row{display:grid;grid-template-columns:240px 220px 220px 260px 260px 1fr;border-bottom:1px solid #393431;height:220px}
.meta{padding:28px}.k{font:500 14px/1.5 'Martian Mono';letter-spacing:.06em;text-transform:uppercase}
.tile{display:flex;align-items:center;justify-content:center;gap:22px}.d{background:#0d0b09;border-left:1px solid #393431}.l{background:#f4efe7}
.nav span{font:500 17px 'Martian Mono';font-stretch:87.5%;letter-spacing:-.03em}.nav{gap:9px}
img{image-rendering:pixelated}.app{width:72px;height:72px;border-radius:16px;background:#1f1b18;display:flex;align-items:center;justify-content:center}
.av{width:48px;height:48px;border-radius:50%;background:#1f1b18;display:flex;align-items:center;justify-content:center}
</style></head><body>""" + "".join(rows) + "</body></html>"
open("/Users/zuppif/Documents/local-artifacts/sfumato-c/logo/refine-sheet.html", "w").write(html)
