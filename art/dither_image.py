"""Ordered (Bayer) dither an image into a small palette with crisp, chunky pixels.

    python dither_image.py <in> <out> [--pixel 3] [--colors 16] [--spread 48] [--width 2560]

--pixel   size of one dither dot on the output, in output pixels
--colors  palette size (median-cut from the source)
--spread  dither strength, in 0-255 channel units
"""

import argparse

from PIL import Image, ImageChops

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

parser = argparse.ArgumentParser()
parser.add_argument("src")
parser.add_argument("out")
parser.add_argument("--pixel", type=int, default=3)
parser.add_argument("--colors", type=int, default=16)
parser.add_argument("--spread", type=int, default=48)
parser.add_argument("--width", type=int, default=2560)
parser.add_argument("--quality", type=int, default=90)
parser.add_argument("--mono", action="store_true", help="black and white, evenly spaced greys")
parser.add_argument("--gamma", type=float, default=1.0, help="tone curve before dithering; >1 darkens")
args = parser.parse_args()

source = Image.open(args.src).convert("RGB")
if args.mono:
    source = source.convert("L").convert("RGB")
if args.gamma != 1.0:
    source = source.point(lambda v: round(255 * (v / 255) ** args.gamma))
out_w = args.width
out_h = round(source.height * out_w / source.width)
small_w, small_h = out_w // args.pixel, out_h // args.pixel
small = source.resize((small_w, small_h), Image.LANCZOS)

# Bayer threshold map tiled over the image, as a 0..spread offset.
tile = Image.new("L", (8, 8))
tile.putdata([round((v + 0.5) / 64 * args.spread) for row in BAYER8 for v in row])
offset = Image.new("L", (small_w, small_h))
for y in range(0, small_h, 8):
    for x in range(0, small_w, 8):
        offset.paste(tile, (x, y))
half = Image.new("L", (small_w, small_h), args.spread // 2)

# Palette from the undithered image, then snap the jittered image to it.
if args.mono:
    greys = [round(i * 255 / (args.colors - 1)) for i in range(args.colors)]
    palette_image = Image.new("P", (1, 1))
    palette_image.putpalette([c for g in greys for c in (g, g, g)] + [0] * (768 - 3 * len(greys)))
else:
    palette_image = small.quantize(
        colors=args.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
channels = [ImageChops.subtract(ImageChops.add(ch, offset), half) for ch in small.split()]
jittered = Image.merge("RGB", channels)
dithered = jittered.quantize(palette=palette_image, dither=Image.Dither.NONE).convert("RGB")

result = dithered.resize((small_w * args.pixel, small_h * args.pixel), Image.NEAREST)
if args.out.lower().endswith((".jpg", ".jpeg")):
    result.save(args.out, quality=args.quality, subsampling=0, optimize=True)
else:
    result.save(args.out, optimize=True)
print(f"wrote {args.out} {result.size[0]}x{result.size[1]} ({small_w}x{small_h} dots, {args.colors} colors)")
