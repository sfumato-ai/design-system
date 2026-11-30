from marks import *
import os
OUT = "/Users/zuppif/Documents/local-artifacts/sfumato-c/logo/sketch"
os.makedirs(OUT, exist_ok=True)
rows = []
for key, (name, idea, f) in DIRECTIONS.items():
    for n in (16, 32):
        c = raster(f, n)
        open(f"{OUT}/{key}-{n}-dark.svg", "w").write(svg(c, fg="#f4efe7"))
        open(f"{OUT}/{key}-{n}-light.svg", "w").write(svg(c, fg="#0d0b09"))
    rows.append(f"""<div class=row><div class=meta><div class=k>{name}</div><div class=i>{idea}</div></div>
<div class="tile d"><img src="sketch/{key}-32-dark.svg" width=192 height=192></div>
<div class="tile l"><img src="sketch/{key}-32-light.svg" width=192 height=192></div>
<div class="tile d nav"><img src="sketch/{key}-16-dark.svg" width=24 height=24><span>sfumato</span></div>
<div class="tile d sm"><img src="sketch/{key}-16-dark.svg" width=16 height=16><img src="sketch/{key}-16-dark.svg" width=32 height=32><img class=z src="sketch/{key}-16-dark.svg" width=96 height=96></div>
<div class="tile l sm"><img src="sketch/{key}-16-light.svg" width=16 height=16><img src="sketch/{key}-16-light.svg" width=32 height=32><img class=z src="sketch/{key}-16-light.svg" width=96 height=96></div></div>""")
html = """<!doctype html><html><head><meta charset=utf-8><link rel=stylesheet href="../src/fonts.css"><style>
body{margin:0;background:#0d0b09;width:1600px;font-family:'Martian Mono';color:#f4efe7}
.row{display:grid;grid-template-columns:300px 240px 240px 260px 1fr 1fr;border-bottom:1px solid #393431;height:240px}
.meta{padding:28px}.k{font:500 15px 'Martian Mono';letter-spacing:.08em;text-transform:uppercase}.i{font:400 13px/1.6 'Host Grotesk';color:#a39d98;margin-top:12px}
.tile{display:flex;align-items:center;justify-content:center;gap:24px}.d{background:#0d0b09;border-left:1px solid #393431}.l{background:#f4efe7}
.nav span{font:500 20px 'Martian Mono';font-stretch:87.5%;letter-spacing:-.03em}.nav{gap:10px;justify-content:flex-start;padding-left:28px}
img{image-rendering:pixelated}
</style></head><body>""" + "".join(rows) + "</body></html>"
open("/Users/zuppif/Documents/local-artifacts/sfumato-c/logo/sketch-sheet.html", "w").write(html)
