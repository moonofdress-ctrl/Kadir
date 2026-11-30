"""Index the shared library: measure every character pose (neck stub) and face (head outline) so the
builder can line any pose up under any face. Writes library/characters/<who>/char.json.

Run from the shorts folder after adding images:  python -I <engine>/library.py
Library layout:
  library/characters/<who>/config.json   hand-written: kind, neck_w, neck_z, head_h, place defaults
  library/characters/<who>/poses/*.png   headless bodies ending in a neck stub (ChatGPT)
  library/characters/<who>/faces/*.png   the whole head, one PNG per expression, same framing (ChatGPT)
  library/sets/sets.json + *.png         vertical 1080x1920 backdrops, optional screen rectangle
  library/props/*.png                    transparent props
"""
import json, os, glob, sys
import numpy as np
from PIL import Image

LIB = os.environ.get("SHORTS_LIBRARY") or os.path.join(os.getcwd(), "library")   # run from the shorts folder


def measure_pose(p, cx_hint=None):
    a = np.array(Image.open(p).convert("RGBA"))[..., 3] > 128
    H, W = a.shape
    ys, xs = np.where(a); top, bottom = int(ys.min()), int(ys.max())
    # body centre: the opaque centroid of the chest band
    yc = top + int(0.35 * (bottom - top))
    cx = int(cx_hint) if cx_hint else int(np.median(np.where(a[yc])[0]))   # a raised arm pulls the median: use the idle pose's neck
    # walk up the centre column from the chest; the first gap above is where the head goes
    y = yc
    col = lambda yy: a[yy, max(0, cx - 3):cx + 4].any()
    while y > 0:
        if col(y - 1): y -= 1; continue
        jump = next((k for k in range(2, 14) if y - k >= 0 and col(y - k)), None)   # an outline gap under the stub
        if jump is None: break
        y -= jump
    neck_top = y

    def run(yy):
        r = a[yy]; l = rr = cx
        while l > 0 and r[l - 1]: l -= 1
        while rr < W - 1 and r[rr + 1]: rr += 1
        return l, rr
    l, r = run(min(H - 1, neck_top + int(0.015 * H)))
    return dict(neck_x=(l + r) / 2, neck_y=neck_top, neck_w=r - l, size=W, bottom=bottom)


def measure_face(p):
    a = np.array(Image.open(p).convert("RGBA"))[..., 3] > 128
    H, W = a.shape
    ys, xs = np.where(a)
    # the head's width without stray hair tufts: widest run in the lower 60% of the outline
    y0, y1 = int(ys.min()), int(ys.max())
    lo = a[y0 + int(0.4 * (y1 - y0)):y1 + 1]
    cols = np.where(lo.any(axis=0))[0]
    return dict(bbox=[int(xs.min()), y0, int(xs.max()), y1], head_x0=int(cols.min()), head_x1=int(cols.max()),
                chin=y1, size=W)


def build():
    for d in sorted(glob.glob(os.path.join(LIB, "characters", "*"))):
        cfg = json.load(open(os.path.join(d, "config.json"), encoding="utf-8"))
        cfg["poses"] = {}
        for p in sorted(glob.glob(os.path.join(d, "poses", "*.png"))):
            m = measure_pose(p)
            if not (60 < m["neck_w"] < 260):   # retry on the idle pose's neck column
                idle = glob.glob(os.path.join(d, "poses", "*_idle.png"))
                if idle: m = measure_pose(p, measure_pose(idle[0])["neck_x"])
            idle = glob.glob(os.path.join(d, "poses", "*_idle.png"))
            if idle and p != idle[0]:
                im = measure_pose(idle[0])
                if abs(m["neck_w"] - im["neck_w"]) > 0.15 * im["neck_w"]:   # a hand touches the stub: the stub is fixed, trust the idle's
                    m.update(neck_x=im["neck_x"], neck_y=im["neck_y"], neck_w=im["neck_w"])
            cfg["poses"][os.path.basename(p)[:-4]] = m
        cfg["faces"] = {os.path.basename(p)[:-4]: measure_face(p) for p in sorted(glob.glob(os.path.join(d, "faces", "*.png")))}
        json.dump(cfg, open(os.path.join(d, "char.json"), "w", encoding="utf-8"), indent=1)
        print(os.path.basename(d), len(cfg["poses"]), "poses", len(cfg["faces"]), "faces")
        for k, v in cfg["poses"].items():
            if not (60 < v["neck_w"] < 260): print("  CHECK pose", k, "neck_w", v["neck_w"])


def sheet(out, who=None):
    """One contact sheet of every pose with the neutral face on it, and every face: look once."""
    from PIL import ImageDraw
    tiles = []
    for d in sorted(glob.glob(os.path.join(LIB, "characters", "*"))):
        if who and os.path.basename(d) != who: continue
        c = json.load(open(os.path.join(d, "char.json"), encoding="utf-8"))
        for n in c["faces"]:
            tiles.append((n, Image.open(os.path.join(d, "faces", n + ".png")).convert("RGBA")))
        for n in c["poses"]:
            tiles.append((n, Image.open(os.path.join(d, "poses", n + ".png")).convert("RGBA")))
    T = 220; cols = 8; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * T, rows * (T + 18)), (120, 130, 140)); dr = ImageDraw.Draw(sh)
    for i, (n, im) in enumerate(tiles):
        im.thumbnail((T, T)); x, y = i % cols * T, i // cols * (T + 18)
        sh.paste(im, (x, y), im); dr.text((x + 4, y + T + 2), n, fill=(255, 255, 255))
    sh.save(out, quality=85); print("SHEET", out)


if __name__ == "__main__":
    build()
    if len(sys.argv) > 1:
        sheet(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
