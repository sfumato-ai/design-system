from color import *
P = {
 "lamp-950": (0.150, 0.006, 60), "lamp-900": (0.185, 0.007, 60), "lamp-850": (0.225, 0.008, 60),
 "smoke-700": (0.330, 0.009, 65), "smoke-600": (0.450, 0.010, 65), "smoke-500": (0.580, 0.010, 70), "smoke-400": (0.700, 0.010, 70),
 "smoke-300": (0.820, 0.010, 75), "bone-200": (0.900, 0.012, 80), "bone-100": (0.955, 0.012, 80), "bone-50": (0.982, 0.008, 80),
 "cinnabar-400": (0.700, 0.175, 35), "cinnabar-500": (0.640, 0.205, 33), "cinnabar-600": (0.560, 0.190, 32),
}
H = {k: oklch_to_srgb(*v) for k, v in P.items()}
for k, v in H.items(): print(f"{k:13} oklch{P[k]} {hex_of(v)}  vs lamp950 {contrast(v,H['lamp-950']):5.2f}  vs bone50 {contrast(v,H['bone-50']):5.2f}")
print("bone50 on cin500", contrast(H['bone-50'],H['cinnabar-500']), "lamp950 on cin500", contrast(H['lamp-950'],H['cinnabar-500']))
