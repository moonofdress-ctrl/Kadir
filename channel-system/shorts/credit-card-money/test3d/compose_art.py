"""Turn the painted art (assets/art/*.png) into the textures the film uses.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/compose_art.py credit-card-money [sheet.jpg]
- every picture is cropped to what is painted and saved as build/test3d/tex/art_<name>.png, its width/height in art.json
- props that the sets already place (jacket, card, sack, bill, calendar) are overwritten in their existing canvas
- the banknote body gets eyes, a mouth and little legs in three poses"""
import json, os, sys
from PIL import Image, ImageDraw
ep = sys.argv[1]; ART = os.path.join(ep, "assets", "art"); TEX = os.path.join(ep, "build", "test3d", "tex")
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255)

def load(name):
    p = os.path.join(ART, name + ".png")
    if not os.path.exists(p): return None
    im = Image.open(p).convert("RGBA")
    a = im.getchannel("A")
    if name.startswith("sky_"): return im                        # a backdrop: meant to be opaque, keep it whole
    if a.getextrema()[0] > 250:                                  # no transparency came through: key out the corner colour
        import numpy as np
        x = np.asarray(im).astype(np.int16); bg = x[2, 2, :3]
        d = np.abs(x[:, :, :3] - bg).sum(axis=2); x[:, :, 3] = np.clip((d - 24) * 12, 0, 255)
        im = Image.fromarray(x.astype("uint8"), "RGBA"); a = im.getchannel("A")
    bb = a.point(lambda v: 255 if v > 24 else 0).getbbox()
    return im.crop(bb) if bb else im

def contain(im, w, h, pad=0.02):
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); k = min(w * (1 - 2 * pad) / im.width, h * (1 - 2 * pad) / im.height)
    t = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    c.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return c

meta = {}; found = []
for f in sorted(os.listdir(ART)):
    if not f.endswith(".png"): continue
    n = f[:-4]; im = load(n)
    if im is None: continue
    im.save(os.path.join(TEX, f"art_{n}.png")); meta[n] = round(im.width / im.height, 4); found.append(n)
for n, (w, h) in {"jacket": (620, 720), "card": (640, 400), "sack": (400, 460), "paper_bill": (520, 700), "calendar": (360, 420)}.items():
    im = load(n)
    if im is not None: contain(im, w, h).save(os.path.join(TEX, n + ".png"))

def eyes(d, cx, cy, r, look, S):
    for dx in (-r * 1.12, r * 1.12):
        x = cx + dx
        d.ellipse([S * (x - r), S * (cy - r), S * (x + r), S * (cy + r)], fill=INK)
        d.ellipse([S * (x - r + 7), S * (cy - r + 7), S * (x + r - 7), S * (cy + r - 7)], fill=WHITE)
        pr = r * 0.56; px, py = x + look[0], cy + look[1]
        d.ellipse([S * (px - pr), S * (py - pr), S * (px + pr), S * (py + pr)], fill=(12, 12, 20, 255))
        d.ellipse([S * (px + pr * 0.1), S * (py - pr * 0.7), S * (px + pr * 0.6), S * (py - pr * 0.2)], fill=WHITE)

body = load("bill_body")
if body is not None:
    S = 3
    for name, legs, look, mouth in (("bill_run", "run", (8, 0), "grin"), ("bill_tiptoe", "tiptoe", (-10, 4), "o"), ("bill_peek", "none", (-8, -6), "o")):
        im = Image.new("RGBA", (520 * S, 440 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        L = lambda *v, w=22: d.line([S * x for x in v], fill=INK, width=w * S)
        R = lambda *v: d.rounded_rectangle([S * x for x in v], radius=22 * S, fill=INK)
        if legs == "run":
            L(190, 280, 130, 380); L(330, 280, 400, 360); R(70, 366, 170, 416); R(380, 340, 480, 390); L(60, 190, 14, 130, w=18); L(460, 190, 506, 240, w=18)
        elif legs == "tiptoe":
            L(200, 280, 200, 390); L(320, 280, 320, 370); R(170, 380, 250, 420); R(300, 356, 380, 396); L(60, 170, 20, 110, w=18); L(460, 170, 500, 110, w=18)
        b = body.resize((440 * S, 240 * S), Image.LANCZOS); im.alpha_composite(b, (40 * S, 60 * S))
        d = ImageDraw.Draw(im); eyes(d, 260, 158, 44, look, S)
        if mouth == "grin":
            d.chord([S * 215, S * 198, S * 305, S * 270], 0, 180, fill=INK); d.chord([S * 226, S * 208, S * 294, S * 260], 0, 180, fill=(244, 120, 140, 255))
        else: d.ellipse([S * 240, S * 220, S * 280, S * 256], fill=INK)
        im.resize((520, 440), Image.LANCZOS).save(os.path.join(TEX, name + ".png"))
json.dump(meta, open(os.path.join(TEX, "art.json"), "w"), indent=1)
print("art:", ", ".join(found) or "none")
if len(sys.argv) > 2 and found:
    sh = Image.new("RGB", (200 * len(found), 220), (70, 96, 150)); d = ImageDraw.Draw(sh)
    for i, n in enumerate(found):
        t = contain(Image.open(os.path.join(TEX, f"art_{n}.png")), 196, 190); sh.paste(t, (200 * i + 2, 26), t); d.text((200 * i + 6, 6), n, fill=(255, 255, 0))
    sh.save(sys.argv[2], quality=88)
