"""Cut a generated picture (one or several objects on a plain white ground) into the transparent PNGs assets/art needs.
Usage (from channel-system/shorts):
  python -I coca-cola-dollar/film3d/cut_sheet.py <sheet.png> <cols>x<rows> name1,name2,...   (names in reading order; "-" skips a cell)
The ground is removed by a flood fill from the picture's border, so white INSIDE an object (a shirt, a label) stays.
Each object is whatever is painted in its cell of the grid; it is cropped to its paint and centred on a square canvas."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(os.path.dirname(HERE), "assets", "art")
src, grid, names = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
cols, rows = (int(v) for v in grid.split("x"))
im = Image.open(src).convert("RGB"); W, H = im.size
# flood the ground from every border pixel that is near white
g = im.copy(); KEY = (255, 0, 255)
px = g.load()
for x in range(0, W, 3):
    for y in (0, H - 1):
        if min(px[x, y]) > 232: ImageDraw.floodfill(g, (x, y), KEY, thresh=46)
for y in range(0, H, 3):
    for x in (0, W - 1):
        if min(px[x, y]) > 232: ImageDraw.floodfill(g, (x, y), KEY, thresh=46)
a = np.asarray(g); ground = (a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255)
rgba = np.dstack([np.asarray(im), np.where(ground, 0, 255).astype(np.uint8)])
# soften the cut edge by one pixel so the outline does not end in stairs
al = Image.fromarray(rgba[:, :, 3]).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(0.8))
rgba[:, :, 3] = np.minimum(rgba[:, :, 3], np.asarray(al).astype(np.uint8) if False else rgba[:, :, 3])
full = Image.fromarray(rgba, "RGBA"); solid = ~ground
# the grid lines go through the emptiest column / row near each even split
def split(n, total, axis):
    cuts = [0]
    for k in range(1, n):
        c = total * k // n; lo, hi = max(1, c - total // (n * 3)), min(total - 1, c + total // (n * 3))
        dens = solid.sum(axis=axis)[lo:hi]; cuts.append(lo + int(np.argmin(dens)))
    return cuts + [total]
xs, ys = split(cols, W, 0), split(rows, H, 1)
i = 0
for r in range(rows):
    for c in range(cols):
        name = names[i] if i < len(names) else "-"; i += 1
        if name == "-": continue
        cell = full.crop((xs[c], ys[r], xs[c + 1], ys[r + 1])); bb = cell.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if not bb: print("empty cell for", name); continue
        obj = cell.crop(bb); S = int(max(obj.size) * 1.08); out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        out.alpha_composite(obj, ((S - obj.width) // 2, (S - obj.height) // 2)); out.save(os.path.join(ART, name + ".png")); print(name, obj.size)
