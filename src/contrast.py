from color import *
T = {"lamp-950": (0.150, 0.006, 60), "lamp-900": (0.185, 0.007, 60), "lamp-850": (0.225, 0.008, 60), "smoke-700": (0.330, 0.009, 65),
     "smoke-600": (0.450, 0.010, 65), "smoke-500": (0.600, 0.010, 70), "smoke-400": (0.700, 0.010, 70), "smoke-300": (0.820, 0.010, 75),
     "bone-200": (0.900, 0.012, 80), "bone-100": (0.955, 0.012, 80), "bone-50": (0.982, 0.008, 80), "faint-light": (0.540, 0.010, 70),
     "cinnabar-400": (0.700, 0.175, 35), "cinnabar-500": (0.640, 0.205, 33), "cinnabar-600": (0.560, 0.190, 32)}
H = {k: oklch_to_srgb(*v) for k, v in T.items()}
for k, v in T.items(): print(f"| `{k}` | `oklch({v[0]:.3f} {v[1]:.3f} {v[2]})` | `{hex_of(H[k])}` |")
pairs = [("dark", "text", "bone-100", "lamp-950"), ("dark", "text-muted", "smoke-400", "lamp-950"), ("dark", "text-faint", "smoke-500", "lamp-950"),
         ("dark", "text-faint on surface", "smoke-500", "lamp-900"), ("dark", "accent-text", "cinnabar-400", "lamp-950"), ("dark", "accent dot / text", "cinnabar-500", "lamp-950"),
         ("dark", "accent-ink on accent (button)", "lamp-950", "cinnabar-500"), ("dark", "line (decorative)", "smoke-700", "lamp-950"),
         ("light", "text", "lamp-950", "bone-50"), ("light", "text-muted", "smoke-600", "bone-50"), ("light", "text-faint", "faint-light", "bone-50"),
         ("light", "accent-text", "cinnabar-600", "bone-50"), ("light", "accent-ink on accent (button)", "lamp-950", "cinnabar-500"), ("light", "bone on lamp (inverted button)", "bone-100", "lamp-950")]
for th, role, fg, bg in pairs:
    c = contrast(H[fg], H[bg]); grade = "AAA" if c >= 7 else "AA" if c >= 4.5 else "AA large" if c >= 3 else "decorative"
    print(f"| {th} | {role} | `{fg}` on `{bg}` | {c:.2f}:1 | {grade} |")
