import resvg_py
from logo_build import mark_svg, INK, BONE
A = "/Users/zuppif/Documents/local-artifacts/sfumato-c/assets"


def png(svg, path, size):
    open(path, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)))


# [Agent] Every export is a whole number of device pixels per grid cell (16/32/48 px, 180 = 30 × 6, 1024 = 32 × 32,
# 408 = 34 × 12) so the dither never lands between pixels and blurs.
for s in (16, 32, 48):
    png(mark_svg(BONE, INK), f"{A}/favicon-{s}.png", s)
open(f"{A}/apple-touch-icon.svg", "w").write(mark_svg(BONE, INK, pad=7))
png(mark_svg(BONE, INK, pad=7), f"{A}/apple-touch-icon-180.png", 180)
png(mark_svg(BONE, INK, pad=8, radius=7.2), f"{A}/app-icon-1024.png", 1024)
png(mark_svg(BONE, INK, pad=9, circle=True), f"{A}/avatar-408.png", 408)
png(mark_svg(BONE, INK, pad=9), f"{A}/avatar-square-408.png", 408)
png(mark_svg(INK, BONE, pad=9), f"{A}/avatar-light-408.png", 408)
for f in ("sfumato-lockup-dark", "sfumato-lockup-light"):
    open(f"{A}/{f}-1024w.png", "wb").write(bytes(resvg_py.svg_to_bytes(svg_path=f"{A}/{f}.svg", width=1024)))
