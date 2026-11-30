"""Measure each pose cut-out: where the neck stub is and how wide the body is, so every pose of a character
lines up under the same head at the same scale. Writes scene/poses.json."""
import json, os, glob
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(os.path.dirname(HERE), "assets")
out = {}
for p in sorted(glob.glob(os.path.join(A, "v_*.png")) + glob.glob(os.path.join(A, "f_*.png"))):
    a = np.array(Image.open(p).convert("RGBA"))[..., 3] > 128
    H, W = a.shape
    band = a[:, int(W * 0.38):int(W * 0.62)]                 # raised hands sit outside this band
    rows = np.where(band.any(axis=1))[0]; top = int(rows[0])
    ys, xs = np.where(a); bottom = int(ys.max())

    def run(y):  # the contiguous opaque run through the body centre on row y
        r = a[y]; cx = int(np.where(band[y])[0].mean()) + int(W * 0.38)
        l = cx
        while l > 0 and r[l - 1]: l -= 1
        rr = cx
        while rr < W - 1 and r[rr + 1]: rr += 1
        return l, rr
    l, r = run(top + int(0.015 * H))
    neck_x, neck_w = (l + r) / 2, r - l
    tl, tr = run(min(H - 1, top + int(0.28 * (bottom - top))))   # chest, below the shoulders
    out[os.path.basename(p)] = dict(neck_x=neck_x, neck_y=top, neck_w=neck_w, torso_w=tr - tl,
                                    content_h=bottom - top, size=W)
json.dump(out, open(os.path.join(HERE, "poses.json"), "w"), indent=1)
for k, v in out.items(): print(k, v)
