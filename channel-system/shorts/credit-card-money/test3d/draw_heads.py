"""One plain round head for the whole cast, in every expression. Hats, hair, glasses and moustaches are separate pictures
laid over it, so the faces are drawn in code and can change on any frame.
Usage: python -I draw_heads.py <out_dir> [sheet.jpg]"""
import os, sys, math
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SS = 3
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255); PINK = (250, 176, 190, 255); MOUTH = (120, 36, 50, 255); TONGUE = (244, 120, 140, 255)
def s(*v): return [x * SS for x in v]

# lid: 0 open .. 1 shut (left, right) | look: pupil offset | brow: tilt per eye, None = no brow
EXPR = {
    "neutral":  dict(lid=(0.42, 0.42), look=(0, 6), pup=31, mouth="flat"),
    "happy":    dict(lid=(0.22, 0.22), look=(0, 2), pup=33, mouth="smile", blush=True),
    "grin":     dict(lid=(0.08, 0.08), look=(0, 0), pup=33, mouth="grin", blush=True),
    "laugh":    dict(lid=(1, 1), mouth="laugh", blush=True, arcs=True),
    "confused": dict(lid=(0.5, 0.06), look=(10, 0), pup=29, mouth="wavy", brow=(-14, 16)),
    "shock":    dict(lid=(0, 0), look=(0, 0), pup=18, mouth="o", brow=(0, 0), wide=True),
    "worried":  dict(lid=(0.08, 0.08), look=(0, 8), pup=29, mouth="frown", brow=(18, -18), sweat=True),
    "side_eye": dict(lid=(0.48, 0.48), look=(26, 4), pup=29, mouth="flat"),
    "side_eye_l": dict(lid=(0.48, 0.48), look=(-26, 4), pup=29, mouth="flat"),
    "sly":      dict(lid=(0.55, 0.55), look=(-18, 6), pup=29, mouth="smirk", brow=(14, -14)),
    "look_down": dict(lid=(0.3, 0.3), look=(0, 26), pup=30, mouth="flat"),
    "blink":    dict(lid=(1, 1), mouth="flat"),
    "talk_a":   dict(lid=(0.35, 0.35), look=(0, 4), pup=31, mouth="talk_a", brow=(-8, 8)),
    "talk_b":   dict(lid=(0.2, 0.2), look=(0, 2), pup=31, mouth="talk_b", brow=(-12, 12)),
}

def head(name, e):
    im = Image.new("RGBA", (1000 * SS, 1000 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy, r = 500, 600, 330
    d.ellipse(s(118, 540, 250, 700), fill=INK); d.ellipse(s(136, 558, 240, 682), fill=WHITE)
    d.ellipse(s(750, 540, 882, 700), fill=INK); d.ellipse(s(760, 558, 864, 682), fill=WHITE)
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=INK); d.ellipse(s(cx - r + 20, cy - r + 20, cx + r - 20, cy + r - 20), fill=WHITE)
    ey = 684; er = 94 if e.get("wide") else 84
    for i, sx in enumerate((-1, 1)):
        x = cx + sx * 140; lid = e["lid"][i]
        if e.get("arcs"): d.arc(s(x - 66, ey - 44, x + 66, ey + 70), 200, 340, fill=INK, width=24 * SS)
        elif lid >= 1: d.line(s(x - 60, ey + 6, x + 60, ey + 6), fill=INK, width=22 * SS)
        else:
            d.ellipse(s(x - er, ey - er, x + er, ey + er), fill=INK); d.ellipse(s(x - er + 16, ey - er + 16, x + er - 16, ey + er - 16), fill=WHITE)
            p = e["pup"]; px, py = x + e["look"][0], ey + e["look"][1] + (8 if lid > 0.3 else 0)
            d.ellipse(s(px - p, py - p * 1.15, px + p, py + p * 1.15), fill=INK)
            d.ellipse(s(px + p * 0.1, py - p * 0.8, px + p * 0.6, py - p * 0.25), fill=WHITE)
            if lid > 0:
                a = math.degrees(math.asin(max(-1, min(1, (2 * lid * er - er) / er))))
                d.chord(s(x - er, ey - er, x + er, ey + er), 180 - a, 360 + a, fill=INK)
                d.chord(s(x - er + 14, ey - er + 14, x + er - 14, ey + er - 26), 180 - a, 360 + a, fill=(226, 224, 236, 255))
        if e.get("brow") is not None:
            t = e["brow"][i]; d.line(s(x - 70, 566 - t * sx, x + 70, 566 + t * sx), fill=INK, width=22 * SS)
        if e.get("blush"): d.ellipse(s(x - 52 + sx * 60, ey + 96, x + 52 + sx * 60, ey + 146), fill=PINK)
    my = 850; m = e["mouth"]
    if m == "flat": d.line(s(cx - 50, my + 6, cx + 58, my - 10), fill=INK, width=20 * SS)
    elif m == "smirk": d.arc(s(cx - 70, my - 60, cx + 90, my + 20), 10, 120, fill=INK, width=20 * SS)
    elif m == "smile": d.arc(s(cx - 76, my - 70, cx + 76, my + 26), 20, 160, fill=INK, width=20 * SS)
    elif m == "grin":
        d.chord(s(cx - 92, my - 84, cx + 92, my + 56), 0, 180, fill=INK); d.chord(s(cx - 74, my - 70, cx + 74, my + 38), 0, 180, fill=TONGUE)
        d.rectangle(s(cx - 72, my - 16, cx + 72, my + 2), fill=WHITE); d.line(s(cx - 92, my - 14, cx + 92, my - 14), fill=INK, width=16 * SS)
    elif m == "laugh":
        d.chord(s(cx - 110, my - 130, cx + 110, my + 80), 0, 180, fill=INK); d.chord(s(cx - 90, my - 112, cx + 90, my + 60), 0, 180, fill=MOUTH)
        d.chord(s(cx - 60, my + 4, cx + 60, my + 90), 180, 360, fill=TONGUE); d.line(s(cx - 110, my - 24, cx + 110, my - 24), fill=INK, width=18 * SS)
    elif m == "o": d.ellipse(s(cx - 44, my - 50, cx + 44, my + 50), fill=INK); d.ellipse(s(cx - 26, my - 32, cx + 26, my + 32), fill=MOUTH)
    elif m == "talk_a": d.ellipse(s(cx - 46, my - 26, cx + 46, my + 26), fill=INK); d.ellipse(s(cx - 30, my - 12, cx + 30, my + 12), fill=MOUTH)
    elif m == "talk_b":
        d.ellipse(s(cx - 60, my - 52, cx + 60, my + 52), fill=INK); d.ellipse(s(cx - 42, my - 34, cx + 42, my + 34), fill=MOUTH)
        d.chord(s(cx - 34, my + 2, cx + 34, my + 50), 180, 360, fill=TONGUE)
    elif m == "frown": d.arc(s(cx - 70, my - 20, cx + 70, my + 70), 200, 340, fill=INK, width=20 * SS)
    elif m == "wavy":
        pts = [(cx - 70 + i * 14, my + 12 * math.sin(i * 1.3)) for i in range(11)]
        d.line(s(*[c for p in pts for c in p]), fill=INK, width=18 * SS, joint="curve")
    if e.get("sweat"):
        d.polygon(s(790, 430, 752, 510, 828, 510), fill=(120, 190, 250, 255)); d.ellipse(s(752, 478, 828, 554), fill=(120, 190, 250, 255))
    im = im.resize((1000, 1000), Image.LANCZOS); im.save(os.path.join(OUT, f"head_{name}.png")); return im

heads = {k: head(k, e) for k, e in EXPR.items()}
if len(sys.argv) > 2:
    sh = Image.new("RGB", (220 * len(heads), 220), (60, 90, 140))
    for i, (k, im) in enumerate(heads.items()):
        t = im.resize((220, 220), Image.LANCZOS); sh.paste(t, (220 * i, 0), t)
    sh.save(sys.argv[2], quality=90)
print("heads:", ", ".join(heads))
