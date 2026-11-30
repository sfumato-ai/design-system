"""Builds the final Ramp mark, the wordmark (outlined from Martian Mono 500, wdth 87.5) and the lockups."""
import os

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

from marks import BAYER4

ROOT = "/Users/zuppif/Documents/local-artifacts/sfumato-c"
OUT = f"{ROOT}/logo/final"
os.makedirs(OUT, exist_ok=True)
INK, BONE, CIN = "#0d0b09", "#f4efe7", "#ee4b2b"


# [Agent] The Bayer map is shifted one cell down and right so every column's last lit row is row 15: the mark stands
# on the baseline next to the wordmark, and the ragged dither edge is at the top and left, where smoke would leave.
PHASE = np.roll(BAYER4, (1, 1), axis=(0, 1))
CELLS = np.tile((np.arange(16) // 4 + 1) / 4, (16, 1)) > np.tile(PHASE, (4, 4))


def mark_rects(x0=0.0, y0=0.0, unit=1.0):
    # [Agent] Horizontal runs of lit cells become one rect each, so the 16x16 grid stays exact at any scale.
    out = []
    for r in range(16):
        c = 0
        while c < 16:
            if CELLS[r, c]:
                s = c
                while c < 16 and CELLS[r, c]:
                    c += 1
                out.append(f'<rect x="{x0 + s * unit:g}" y="{y0 + r * unit:g}" width="{(c - s) * unit:g}" height="{unit:g}"/>')
            else:
                c += 1
    return "".join(out)


def mark_svg(fg="currentColor", bg=None, size=None, pad=0, radius=0, circle=False):
    t = 16 + 2 * pad
    dim = f' width="{size}" height="{size}"' if size else ""
    back = ""
    if bg and circle:
        back = f'<circle cx="{t / 2:g}" cy="{t / 2:g}" r="{t / 2:g}" fill="{bg}"/>'
    elif bg:
        back = f'<rect width="{t:g}" height="{t:g}" rx="{radius:g}" fill="{bg}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {t:g} {t:g}"{dim} shape-rendering="crispEdges">'
            f'{back}<g fill="{fg}">{mark_rects(pad, pad)}</g></svg>')


font = instancer.instantiateVariableFont(TTFont(f"{ROOT}/fonts/MartianMono.ttf"), {"wght": 500, "wdth": 87.5})
GLYPHS, CMAP = font.getGlyphSet(), font.getBestCmap()
ASC = 865  # top of the f
TRACK = -22


def word_path(text, scale, x0, baseline):
    # [Agent] Draw each glyph through a transform pen: font units flip to SVG's downward y and land on the baseline.
    d, x = [], x0
    for ch in text:
        g = GLYPHS[CMAP[ord(ch)]]
        pen = SVGPathPen(GLYPHS)
        g.draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
        d.append(pen.getCommands())
        x += (g.width + TRACK) * scale
    return " ".join(d), x - TRACK * scale


def lockup(fg, mark_fg=None, gap=0.42):
    # [Agent] The mark is exactly as tall as the f: mark top = ascender, mark bottom = baseline, so the lockup sits
    # on one line like typed text. The gap is 42% of the mark, wide enough that the dithered ░ column never touches s.
    h = 16.0
    scale = h / ASC
    x_word = h * (1 + gap)
    path, right = word_path("sfumato", scale, x_word, h)
    s_left = 96.4 * scale  # the s's left side bearing, so the visible gap is what we set
    w = right - 0.0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -0.5 {w - s_left + 0.5:.2f} 17">'
            f'<g fill="{mark_fg or fg}" shape-rendering="crispEdges">{mark_rects()}</g>'
            f'<path transform="translate({-s_left:.3f} 0)" fill="{fg}" d="{path}"/></svg>')


def wordmark(fg):
    scale = 16 / ASC
    path, right = word_path("sfumato", scale, 0, 16)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -0.5 {right:.2f} 17"><path fill="{fg}" d="{path}"/></svg>'


if __name__ == "__main__":
    files = {
        "sfumato-mark.svg": mark_svg(),
        "sfumato-mark-dark.svg": mark_svg(BONE),
        "sfumato-mark-light.svg": mark_svg(INK),
        "sfumato-lockup-dark.svg": lockup(BONE),
        "sfumato-lockup-light.svg": lockup(INK),
        "sfumato-lockup.svg": lockup("currentColor"),
        "sfumato-wordmark-dark.svg": wordmark(BONE),
        "sfumato-wordmark-light.svg": wordmark(INK),
        "favicon.svg": mark_svg(BONE, INK, pad=0),
        "app-icon.svg": mark_svg(BONE, INK, pad=8, radius=7.2),
        "avatar.svg": mark_svg(BONE, INK, pad=9, circle=True),
    }
    for name, s in files.items():
        open(f"{OUT}/{name}", "w").write(s)
    print("\n".join(files))
