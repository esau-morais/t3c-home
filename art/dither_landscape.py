"""Procedural dithered landscape wallpaper for the personal T3 Code theme.

Draws a value field (cliff-top temple, far pagoda, misty ranges, a wanderer on a
ledge), then ordered-dithers it into a small blue-grey palette and upscales it
with nearest-neighbour so every dither dot stays a crisp square.

    python dither_landscape.py <out.png> [scale]
"""

import math
import random
import sys

from PIL import Image

W, H = 560, 350
SEED = 7

PALETTE = [
    (9, 10, 14),
    (21, 23, 31),
    (37, 41, 53),
    (62, 69, 87),
    (104, 114, 140),
    (160, 170, 196),
]

BAYER8 = [
    [0, 32, 8, 40, 2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21],
]

rng = random.Random(SEED)


def clamp(value, low=0.0, high=1.0):
    return low if value < low else high if value > high else value


def smoothstep(edge0, edge1, value):
    t = clamp((value - edge0) / (edge1 - edge0))
    return t * t * (3 - 2 * t)


def smooth_noise(cells_x, cells_y):
    small = Image.new("L", (cells_x, cells_y))
    small.putdata([rng.randrange(256) for _ in range(cells_x * cells_y)])
    big = small.resize((W, H), Image.BICUBIC)
    data = list(big.get_flattened_data()) if hasattr(big, "get_flattened_data") else list(big.getdata())
    return [data[row * W : (row + 1) * W] for row in range(H)]


NOISE = [smooth_noise(12, 8), smooth_noise(36, 22), smooth_noise(110, 70)]


def noise(x, y):
    xi, yi = min(W - 1, max(0, int(x))), min(H - 1, max(0, int(y)))
    return (
        0.5 * NOISE[0][yi][xi] + 0.3 * NOISE[1][yi][xi] + 0.2 * NOISE[2][yi][xi]
    ) / 255.0


def make_ridge(octaves, base_freq, sharp):
    phases = [rng.uniform(0, math.tau) for _ in range(octaves)]

    def ridge(x):
        total, amp, freq, norm = 0.0, 1.0, base_freq, 0.0
        for octave in range(octaves):
            s = math.sin(x * freq + phases[octave])
            total += amp * ((1 - abs(s)) if sharp else (s * 0.5 + 0.5))
            norm += amp
            amp *= 0.5
            freq *= 2.1
        return total / norm

    return ridge


far_ridge = make_ridge(5, 0.018, True)
mid_ridge = make_ridge(5, 0.026, True)
cliff_jag = make_ridge(4, 0.09, False)
ledge_jag = make_ridge(4, 0.07, False)

value = [[0.0] * W for _ in range(H)]

# Sky with a cold glow behind the temple and soft cloud banks.
glow_x, glow_y = W * 0.28, H * 0.2
for y in range(H):
    for x in range(W):
        v = 0.05 + 0.16 * (y / H) ** 1.4
        dist = ((x - glow_x) / (W * 0.42)) ** 2 + ((y - glow_y) / (H * 0.42)) ** 2
        v += 0.16 * math.exp(-dist * 2.2)
        cloud = smoothstep(0.52, 0.72, noise(x * 0.7, y * 1.6 + 40))
        v += 0.07 * cloud * (1 - y / H)
        value[y][x] = v

# Far range, hazy, with mist rising from its base.
for x in range(W):
    top = H * 0.50 - H * 0.20 * far_ridge(x)
    for y in range(int(top), H):
        depth = (y - top) / (H * 0.22)
        value[y][x] = 0.21 + 0.13 * smoothstep(0, 1, depth) + 0.05 * (noise(x, y) - 0.5)

# A lone spire on the right carrying a pagoda.
spire_x, spire_top = W * 0.83, H * 0.33
for y in range(int(spire_top), H):
    half = 6 + (y - spire_top) * 0.42 + 14 * (noise(y * 2, 7) - 0.5)
    for x in range(int(spire_x - half), int(spire_x + half)):
        if 0 <= x < W:
            depth = (y - spire_top) / (H * 0.35)
            lit = 0.05 if x < spire_x - half + 3 else 0.0
            value[y][x] = 0.15 + 0.14 * smoothstep(0.2, 1, depth) + lit + 0.06 * (noise(x, y) - 0.5)

# Pagoda: five flared tiers.
tier_y = spire_top
for tier in range(5):
    width = 15 - tier * 2.4
    roof_h, wall_h = 2.2, 3.2
    wall_top = tier_y - wall_h
    for y in range(int(wall_top), int(tier_y)):
        for x in range(int(spire_x - width * 0.55), int(spire_x + width * 0.55)):
            value[y][x] = 0.13 if (x - int(spire_x)) % 3 else 0.2
    roof_top = wall_top - roof_h
    for y in range(int(roof_top), int(wall_top)):
        t = (y - roof_top) / roof_h
        span = width * (0.55 + 0.45 * t) + (2 if t > 0.7 else 0)
        for x in range(int(spire_x - span), int(spire_x + span)):
            value[y][x] = 0.34
    tier_y = roof_top
for y in range(int(tier_y - 6), int(tier_y)):
    value[y][int(spire_x)] = 0.34

# Mid range, darker and closer.
for x in range(W):
    top = H * 0.66 - H * 0.16 * mid_ridge(x + 300)
    for y in range(int(top), H):
        depth = (y - top) / (H * 0.18)
        value[y][x] = 0.11 + 0.12 * smoothstep(0, 1, depth) + 0.06 * (noise(x, y) - 0.5)

# Mist band across the valley.
for y in range(H):
    band = math.exp(-(((y - H * 0.74) / (H * 0.05)) ** 2))
    for x in range(W):
        value[y][x] += 0.14 * band * (0.6 + 0.8 * noise(x * 0.5, y))

# Left cliff with a flat top for the temple.
plateau_y = H * 0.36
for y in range(int(plateau_y - 4), H):
    edge = W * 0.33 + (y - plateau_y) * 0.18 + 14 * (cliff_jag(y) - 0.5)
    if y < plateau_y:
        edge = W * 0.30
    for x in range(0, int(max(0, edge))):
        top_here = plateau_y - 3 * cliff_jag(x * 2)
        if y < top_here:
            continue
        rim = 0.12 if edge - x < 3 else 0.0
        ledge_light = 0.10 if y - top_here < 2 else 0.0
        strata = 0.03 * math.sin(y * 0.35 + 9 * noise(x * 0.6, y * 0.4))
        value[y][x] = 0.08 + 0.10 * noise(x, y) + rim + ledge_light + strata

# Pines along the plateau edges.
for tree_x, size in [(W * 0.04, 13), (W * 0.075, 9), (W * 0.285, 11), (W * 0.31, 7)]:
    base = plateau_y - 2
    for y in range(int(base - size * 1.8), int(base)):
        t = (y - (base - size * 1.8)) / (size * 1.8)
        half = size * 0.45 * ((t * 3) % 1.0) * (0.4 + 0.6 * t) + 0.6
        for x in range(int(tree_x - half), int(tree_x + half) + 1):
            value[y][x] = 0.05 + (0.05 if x < tree_x else 0.0)

# Temple on the plateau: stepped base, columns, entablature, pediment.
temple_x, temple_w = W * 0.18, W * 0.15
base_y = plateau_y - 2
left, right = temple_x - temple_w / 2, temple_x + temple_w / 2
for step in range(3):
    y0 = base_y - (step + 1) * 2
    for y in range(int(y0), int(y0 + 2)):
        for x in range(int(left + step * 2), int(right - step * 2)):
            value[y][x] = 0.52 - step * 0.03
col_top = base_y - 6 - H * 0.085
col_bottom = base_y - 6
for y in range(int(col_top), int(col_bottom)):
    for x in range(int(left + 6), int(right - 6)):
        value[y][x] = 0.07
columns = 8
for column in range(columns):
    cx = left + 7 + column * (temple_w - 14) / (columns - 1)
    for y in range(int(col_top), int(col_bottom)):
        for x in range(int(cx - 1), int(cx + 2)):
            value[y][x] = 0.5 if x <= cx else 0.36
ent_y = col_top - 5
for y in range(int(ent_y), int(col_top)):
    for x in range(int(left + 4), int(right - 4)):
        value[y][x] = 0.56 if y < ent_y + 2 else 0.42
ped_h = H * 0.04
for y in range(int(ent_y - ped_h), int(ent_y)):
    t = (y - (ent_y - ped_h)) / ped_h
    half = (temple_w / 2 - 3) * t
    for x in range(int(temple_x - half), int(temple_x + half)):
        value[y][x] = 0.47 if abs(x - temple_x) > half - 2 else 0.30

# Foreground ledge on the right with the wanderer.
ledge_y = H * 0.83
for x in range(int(W * 0.62), W):
    top = ledge_y + 10 * (ledge_jag(x) - 0.5) + max(0, (W * 0.74 - x)) * 0.9
    for y in range(int(top), H):
        rim = 0.11 if y - top < 2 else 0.0
        value[y][x] = 0.05 + 0.08 * noise(x, y) + rim

walker_x = W * 0.9
feet = ledge_y + 10 * (ledge_jag(walker_x) - 0.5) - 1
body_h = H * 0.1
for y in range(int(feet - body_h), int(feet)):
    t = (y - (feet - body_h)) / body_h
    half = 1.6 + 4.2 * t
    for x in range(int(walker_x - half), int(walker_x + half)):
        lit = 0.2 if x < walker_x - half + 1.5 else 0.0
        value[y][x] = 0.02 + lit
for y in range(int(feet - body_h - 5), int(feet - body_h + 1)):
    for x in range(int(walker_x - 2), int(walker_x + 3)):
        if (x - walker_x) ** 2 + (y - (feet - body_h - 2)) ** 2 <= 7:
            value[y][x] = 0.03
staff_x = int(walker_x + 7)
for y in range(int(feet - body_h - 9), int(feet)):
    value[y][staff_x] = 0.03

# Dark foreground scrub along the bottom edge.
for y in range(int(H * 0.9), H):
    for x in range(0, int(W * 0.7)):
        grass = noise(x * 3, y * 2)
        if (y - H * 0.9) / (H * 0.1) > 1 - grass * 1.2:
            value[y][x] = 0.03 + 0.08 * grass

# Vignette.
for y in range(H):
    for x in range(W):
        r = ((x / W - 0.45) ** 2) * 1.4 + ((y / H - 0.42) ** 2) * 1.8
        value[y][x] *= 1 - 0.55 * clamp(r)

levels = len(PALETTE)
out = Image.new("P", (W, H))
flat = []
for row in PALETTE:
    flat.extend(row)
out.putpalette(flat + [0] * (768 - len(flat)))
pixels = []
for y in range(H):
    for x in range(W):
        threshold = (BAYER8[y % 8][x % 8] + 0.5) / 64.0
        level = int(clamp(value[y][x] * 1.9) * (levels - 1) + threshold)
        pixels.append(min(levels - 1, level))
out.putdata(pixels)

scale = int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = out.resize((W * scale, H * scale), Image.NEAREST)
out.save(sys.argv[1], optimize=True)
print(f"wrote {sys.argv[1]} {W * scale}x{H * scale}")
