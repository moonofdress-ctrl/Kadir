"""The main character (the beanie design the user picked): head in nine expressions, vest torso, thin ink limbs.
Usage: python -I draw_hero.py <out_dir> [sheet.jpg]"""
import os, sys, math
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SS = 3
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255)
GREEN = (40, 150, 110, 255); GREEN_D = (26, 112, 82, 255); ORANGE = (238, 112, 36, 255); ORANGE_D = (204, 86, 22, 255)
def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def s(*v): return [x * SS for x in v]
def save(im, name): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, name))

# expression: lids (0 open .. 1 shut) left/right, pupil offset, pupil size, brow tilt, mouth
EXPR = {
    "neutral":  dict(lid=(0.45, 0.45), look=(0, 6), pup=31, mouth="flat"),
    "happy":    dict(lid=(0.3, 0.3), look=(0, 2), pup=33, mouth="smile", blush=True),
    "grin":     dict(lid=(0.12, 0.12), look=(0, 0), pup=33, mouth="grin", blush=True),
    "laugh":    dict(lid=(1, 1), look=(0, 0), pup=0, mouth="laugh", blush=True, arcs=True),
    "confused": dict(lid=(0.5, 0.08), look=(10, 0), pup=29, mouth="wavy", brow=(-14, 16)),
    "shock":    dict(lid=(0, 0), look=(0, 0), pup=18, mouth="o", brow=(0, 0), wide=True),
    "worried":  dict(lid=(0.1, 0.1), look=(0, 8), pup=29, mouth="frown", brow=(18, -18), sweat=True),
    "side_eye": dict(lid=(0.5, 0.5), look=(24, 4), pup=29, mouth="flat"),
    "blink":    dict(lid=(1, 1), look=(0, 0), pup=0, mouth="flat"),
}

def head(name, e):
    im, d = canvas(1000, 1000); cx, cy, r = 500, 600, 330
    d.ellipse(s(118, 540, 250, 700), fill=INK); d.ellipse(s(136, 558, 240, 682), fill=WHITE)               # ears
    d.ellipse(s(750, 540, 882, 700), fill=INK); d.ellipse(s(760, 558, 864, 682), fill=WHITE)
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=INK); d.ellipse(s(cx - r + 20, cy - r + 20, cx + r - 20, cy + r - 20), fill=WHITE)
    ey = 684; er = 84 if not e.get("wide") else 94
    for i, sx in enumerate((-1, 1)):
        x = cx + sx * 140; lid = e["lid"][i]
        if e.get("arcs"):
            d.arc(s(x - 60, ey - 40, x + 60, ey + 60), 200, 340, fill=INK, width=22 * SS)
        elif lid >= 1:
            d.line(s(x - 56, ey + 6, x + 56, ey + 6), fill=INK, width=20 * SS)
        else:
            d.ellipse(s(x - er, ey - er, x + er, ey + er), fill=INK); d.ellipse(s(x - er + 16, ey - er + 16, x + er - 16, ey + er - 16), fill=WHITE)
            p = e["pup"]; px, py = x + e["look"][0], ey + e["look"][1] + (8 if lid > 0.3 else 0)
            d.ellipse(s(px - p, py - p * 1.15, px + p, py + p * 1.15), fill=INK)
            d.ellipse(s(px + p * 0.1, py - p * 0.8, px + p * 0.6, py - p * 0.25), fill=WHITE)
            if lid > 0:
                a = math.degrees(math.asin(max(-1, min(1, (2 * lid * er - er) / er))))
                d.chord(s(x - er, ey - er, x + er, ey + er), 180 - a, 360 + a, fill=INK)
                d.chord(s(x - er + 14, ey - er + 14, x + er - 14, ey + er - 14 - 12), 180 - a, 360 + a, fill=(226, 224, 236, 255)) if lid < 0.9 else None
        if "brow" in e:
            t = e["brow"][i]; d.line(s(x - 70, 582 + t * sx * -1, x + 70, 582 + t * sx), fill=INK, width=22 * SS)
        if e.get("blush"): d.ellipse(s(x - 52 + sx * 60, ey + 96, x + 52 + sx * 60, ey + 146), fill=(250, 176, 190, 255))
    my = 850; m = e["mouth"]
    if m == "flat": d.line(s(cx - 50, my + 6, cx + 58, my - 10), fill=INK, width=20 * SS)
    elif m == "smile": d.arc(s(cx - 76, my - 70, cx + 76, my + 26), 20, 160, fill=INK, width=20 * SS)
    elif m == "grin":
        d.chord(s(cx - 92, my - 84, cx + 92, my + 56), 0, 180, fill=INK); d.chord(s(cx - 74, my - 70, cx + 74, my + 38), 0, 180, fill=(244, 120, 140, 255))
        d.rectangle(s(cx - 72, my - 16, cx + 72, my + 2), fill=WHITE); d.line(s(cx - 92, my - 14, cx + 92, my - 14), fill=INK, width=16 * SS)
    elif m == "laugh":
        d.chord(s(cx - 110, my - 130, cx + 110, my + 80), 0, 180, fill=INK); d.chord(s(cx - 90, my - 112, cx + 90, my + 60), 0, 180, fill=(120, 36, 50, 255))
        d.chord(s(cx - 60, my + 4, cx + 60, my + 90), 180, 360, fill=(244, 120, 140, 255)); d.line(s(cx - 110, my - 24, cx + 110, my - 24), fill=INK, width=18 * SS)
    elif m == "o": d.ellipse(s(cx - 44, my - 50, cx + 44, my + 50), fill=INK); d.ellipse(s(cx - 26, my - 32, cx + 26, my + 32), fill=(120, 36, 50, 255))
    elif m == "frown": d.arc(s(cx - 70, my - 20, cx + 70, my + 70), 200, 340, fill=INK, width=20 * SS)
    elif m == "wavy":
        pts = [(cx - 70 + i * 14, my + 12 * math.sin(i * 1.3)) for i in range(11)]
        d.line(s(*[c for p in pts for c in p]), fill=INK, width=18 * SS, joint="curve")
    if e.get("sweat"):
        d.polygon(s(790, 430, 752, 510, 828, 510), fill=(120, 190, 250, 255)); d.ellipse(s(752, 478, 828, 554), fill=(120, 190, 250, 255))
    # the beanie
    d.pieslice(s(cx - 350, 150, cx + 350, 850), 180, 360, fill=INK); d.pieslice(s(cx - 328, 172, cx + 328, 828), 180, 360, fill=GREEN)
    for k in (-200, -100, 0, 100, 200):
        d.arc(s(cx + k * 1.2 - 300, 172, cx + k * 1.2 + 300, 1100), 262 - k * 0.02, 278 - k * 0.02, fill=GREEN_D, width=10 * SS) if False else None
    d.rounded_rectangle(s(cx - 362, 448, cx + 362, 556), radius=44 * SS, fill=INK)
    d.rounded_rectangle(s(cx - 342, 466, cx + 342, 538), radius=30 * SS, fill=GREEN_D)
    for x in range(cx - 300, cx + 301, 60): d.line(s(x, 472, x, 532), fill=GREEN, width=8 * SS)
    d.ellipse(s(cx - 72, 60, cx + 72, 204), fill=INK); d.ellipse(s(cx - 52, 80, cx + 52, 184), fill=WHITE)
    save(im, f"hero_{name}.png"); return im

def torso():
    im, d = canvas(500, 560); grey = (196, 200, 212, 255)
    d.polygon(s(96, 30, 404, 30, 430, 540, 70, 540), fill=INK); d.rounded_rectangle(s(90, 14, 410, 110), radius=44 * SS, fill=INK)
    d.rounded_rectangle(s(60, 470, 440, 552), radius=30 * SS, fill=INK)
    d.polygon(s(112, 44, 388, 44, 412, 528, 88, 528), fill=grey); d.rounded_rectangle(s(106, 30, 394, 110), radius=34 * SS, fill=grey)
    d.arc(s(196, -10, 304, 78), 10, 170, fill=INK, width=12 * SS)                                             # tee collar
    for sx in (-1, 1):                                                                                       # puffer vest panels
        a = [(250 + sx * 60, 22), (250 + sx * 168, 22), (250 + sx * 192, 546), (250 + sx * 66, 546)]
        d.polygon(s(*[c for p in a for c in p]), fill=INK)
        b = [(250 + sx * 76, 38), (250 + sx * 152, 38), (250 + sx * 174, 530), (250 + sx * 80, 530)]
        d.polygon(s(*[c for p in b for c in p]), fill=ORANGE)
        for y in (160, 290, 420):
            d.line(s(250 + sx * 78, y, 250 + sx * 168, y), fill=INK, width=9 * SS)
            d.line(s(250 + sx * 84, y + 14, 250 + sx * 160, y + 14), fill=ORANGE_D, width=7 * SS)
        d.ellipse(s(250 + sx * 86 - 9, 96, 250 + sx * 86 + 9, 114), fill=(250, 220, 120, 255), outline=INK, width=4 * SS)
    save(im, "torso_vest.png")

def limb_ink(name, w):
    im, d = canvas(96, 256); x0 = 48 - w / 2
    d.rounded_rectangle(s(x0, 4, x0 + w, 252), radius=int(w / 2) * SS, fill=INK)
    save(im, name)

heads = {k: head(k, e) for k, e in EXPR.items()}
torso(); limb_ink("limb_ink.png", 30); limb_ink("limb_ink_leg.png", 34)
if len(sys.argv) > 2:
    sh = Image.new("RGB", (300 * len(heads), 300), (60, 90, 140))
    for i, (k, im) in enumerate(heads.items()):
        t = im.resize((300, 300), Image.LANCZOS); sh.paste(t, (300 * i, 0), t)
    sh.save(sys.argv[2], quality=90)
print("hero drawn")
