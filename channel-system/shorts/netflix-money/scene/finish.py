"""Film finish for every rendered frame: gentle grade, red-orange halation on highlights, vignette, film grain.

Adapted from ESCAPEMENT tools/edit.py (glow, vignette, grain, grade), MIT License, Copyright (c) 2026 Leon Lin,
https://github.com/Leonxlnx/escapement . Values tuned down for a bright cartoon Short.

Usage: python -I scene/finish.py <in_dir> <out_dir>   (frames f_0001.jpg ... -> same names, JPEG q95)
"""
import math, os, sys, glob
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)

def luma(img):
    return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722

def box_blur(img, r, axis):
    if r < 1: return img
    c = np.cumsum(img, axis=axis, dtype=np.float32)
    pad = [(0, 0)] * img.ndim; pad[axis] = (r + 1, r)
    c = np.pad(c, pad, mode='edge')
    hi = [slice(None)] * img.ndim; lo = [slice(None)] * img.ndim; n = img.shape[axis]
    hi[axis] = slice(2 * r + 1, 2 * r + 1 + n); lo[axis] = slice(0, n)
    return (c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)

def blur(img, r, passes=2):
    for _ in range(passes): img = box_blur(box_blur(img, r, 0), r, 1)
    return img

def down(img, k):
    h, w = img.shape[0] // k * k, img.shape[1] // k * k
    return img[:h, :w].reshape(h // k, k, w // k, k, -1).mean(axis=(1, 3))

def up(img, k, shape):
    u = np.repeat(np.repeat(img, k, axis=0), k, axis=1)
    out = np.zeros(shape, np.float32); out[:u.shape[0], :u.shape[1]] = u[:shape[0], :shape[1]]
    if u.shape[0] < shape[0]: out[u.shape[0]:] = out[u.shape[0] - 1]
    if u.shape[1] < shape[1]: out[:, u.shape[1]:] = out[:, u.shape[1] - 1:u.shape[1]]
    return out

def glow(img, threshold=0.78, radius=26, strength=0.16, tint=(1.0, 0.5, 0.3)):
    """Halation: blurred highlights added back, tinted red-orange like film."""
    k = 4
    hl = np.clip(img - threshold, 0, None) / (1 - threshold)
    small = blur(down(hl, k), max(1, radius // k), passes=3)
    return img + up(small, k, img.shape) * np.array(tint, np.float32) * strength

_vig = {}
def vignette(img, strength=0.22, softness=0.8):
    h, w = img.shape[:2]; key = (h, w)
    if key not in _vig:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
        _vig[key] = (1 - strength * smoothstep(1 - softness, 1.05, d))[..., None].astype(np.float32)
    return img * _vig[key]

def grain(img, amount=0.018, seed=0):
    h, w = img.shape[:2]
    n = np.random.default_rng(seed).standard_normal((h, w, 1)).astype(np.float32)
    n = box_blur(box_blur(n, 1, 0), 1, 1) * 1.8
    lum = luma(img)[..., None]
    weight = 0.35 + 0.65 * (4 * lum * (1 - lum))          # strongest in mid-tones
    return img + n * np.array([1.0, 0.92, 1.08], np.float32) * amount * weight

def grade(x, lift=(0.012, 0.008, 0.02), gain=(1.02, 1.0, 0.98), con=0.12, sat=1.06):
    x = np.clip(x, 0, None) * np.array(gain, np.float32) + np.array(lift, np.float32) * (1 - x)
    x = np.clip(x, 0, 1); s = x * x * (3 - 2 * x); x = x + (s - x) * con
    l = luma(x)[..., None]
    return l + (x - l) * sat

def one(args):
    src, dst, k = args
    img = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255.0
    img = grain(vignette(glow(grade(img))), seed=k)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, quality=95)
    return k

if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1], sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src_dir, "f_*.jpg")))
    jobs = [(f, os.path.join(out_dir, os.path.basename(f)), i) for i, f in enumerate(files)]
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 4) - 2)) as ex:
        for _ in ex.map(one, jobs, chunksize=8): pass
    print("FINISH_OK", len(files))
