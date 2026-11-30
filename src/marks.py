"""Pixel marks: each direction is a density field on the unit square, rasterised to an N×N grid with ordered dither."""
import numpy as np

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def raster(field, n):
    # [Agent] Sample each cell's centre, then compare against a 4x4 Bayer threshold: a density of 0.25 becomes the
    # terminal's ░ pattern, 0.5 the ▒ checker, 0.75 the ▓ pattern, exactly as the block characters draw them.
    c = (np.arange(n) + 0.5) / n
    x, y = np.meshgrid(c, c)
    d = field(x, y)
    t = np.tile(BAYER4, (n // 4 + 1, n // 4 + 1))[:n, :n]
    return d > t


def ramp(x, y):
    inside = (x > 1 / 16) & (x < 15 / 16) & (y > 1 / 16) & (y < 15 / 16)
    col = np.clip(((x - 1 / 16) / (14 / 16) * 4).astype(int), 0, 3)
    return np.where(inside, (col + 1) / 4, 0)


def sphere(x, y):
    r = np.hypot(x - 0.5, y - 0.5)
    inside = r < 0.44
    nx, ny = (x - 0.5) / 0.44, (y - 0.5) / 0.44
    nz = np.sqrt(np.clip(1 - nx**2 - ny**2, 0, 1))
    lam = np.clip(nx * -0.55 + ny * -0.55 + nz * 0.63, 0, 1)
    return np.where(inside, np.clip((lam - 0.05) / 0.5, 0, 1), 0)


# [Agent] A five-by-five block S: rows are the three bars, the two single cells are the joints.
S_CELLS = ["#####", "#....", "#####", "....#", "#####"]
S_ORDER = [(0, 4), (0, 3), (0, 2), (0, 1), (0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (3, 4),
           (4, 4), (4, 3), (4, 2), (4, 1), (4, 0)]


def smoke_s(x, y):
    m = 1.5 / 16
    gx = ((x - m) / (1 - 2 * m) * 5).astype(int)
    gy = ((y - m) / (1 - 2 * m) * 5).astype(int)
    ok = (gx >= 0) & (gx < 5) & (gy >= 0) & (gy < 5) & (x > m) & (y > m) & (x < 1 - m) & (y < 1 - m)
    out = np.zeros_like(x)
    for i, (r, c) in enumerate(S_ORDER):
        # [Agent] Density falls along the stroke from the start of the S to its tail: solid where it begins, smoke
        # where it ends.
        out = np.where(ok & (gy == r) & (gx == c), np.clip(1.25 - i / len(S_ORDER) * 1.1, 0, 1), out)
    return out


def signal_dot(x, y):
    r = np.hypot(x - 0.5, y - 0.5)
    return np.where(r < 0.2, 1, np.clip((0.47 - r) / 0.27, 0, 1) ** 1.4)


def resolve_frame(x, y):
    inside = (x > 2.5 / 16) & (x < 13.5 / 16) & (y > 1 / 16) & (y < 15 / 16)
    return np.where(inside, np.clip((y - 0.08) / 0.55, 0, 1), 0)


DIRECTIONS = {
    "ramp": ("Ramp", "░▒▓█: the terminal's own gradient, four characters from smoke to solid", ramp),
    "sphere": ("Lit sphere", "the first study of every portrait: light on a form, the terminator done in dither", sphere),
    "smoke-s": ("Smoke S", "a block S that starts solid and leaves as smoke", smoke_s),
    "signal-dot": ("Signal dot", "the feed's notification dot, its edge made of smoke", signal_dot),
    "resolve": ("Resolve", "a 4:5 post resolving bottom-up out of noise", resolve_frame),
}


def svg(cells, size=None, fg="#f4efe7", bg=None, radius=0, pad=0):
    # [Agent] One <rect> per horizontal run of lit cells keeps the file small and the edges exact on the pixel grid.
    n = cells.shape[0]
    total = n + 2 * pad
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}"'
             + (f' width="{size}" height="{size}"' if size else "") + ' shape-rendering="crispEdges">']
    if bg:
        parts.append(f'<rect width="{total}" height="{total}" rx="{radius}" fill="{bg}"/>')
    parts.append(f'<g fill="{fg}">')
    for r in range(n):
        c = 0
        while c < n:
            if cells[r, c]:
                s = c
                while c < n and cells[r, c]:
                    c += 1
                parts.append(f'<rect x="{s + pad}" y="{r + pad}" width="{c - s}" height="1"/>')
            else:
                c += 1
    parts.append("</g></svg>")
    return "".join(parts)
