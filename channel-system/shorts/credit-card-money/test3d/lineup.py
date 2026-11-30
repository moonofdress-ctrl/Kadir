"""Four candidate designs for the main character, side by side. Usage: python -I lineup.py <out.jpg>"""
import sys, math
from PIL import Image, ImageDraw, ImageFont

SS = 3; W, H = 560, 980
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255)
def s(*v): return [x * SS for x in v]
FB = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 44 * SS); FS = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 24 * SS)

def line(d, pts, w, col=INK):
    d.line(s(*[c for p in pts for c in p]), fill=col, width=w * SS, joint="curve")
    for x, y in pts: d.ellipse(s(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)

def mitten(d, x, y, r=22):
    d.ellipse(s(x - r, y - r, x + r, y + r), fill=INK); d.ellipse(s(x - r + 7, y - r + 7, x + r - 7, y + r - 7), fill=WHITE)

def shoe(d, x, y, col, flip=1):
    d.rounded_rectangle(s(x - 40 + 10 * flip, y - 18, x + 40 + 10 * flip, y + 18), radius=18 * SS, fill=INK)
    d.rounded_rectangle(s(x - 32 + 10 * flip, y - 11, x + 32 + 10 * flip, y + 8), radius=10 * SS, fill=col)

def limbs(d, cx, sh_y, hip_y, foot_y, w, col, sleeve=None, wave=True, shoe_col=WHITE):
    # legs
    for sx in (-1, 1):
        line(d, [(cx + sx * 34, hip_y), (cx + sx * 40, foot_y - 14)], w + 8); line(d, [(cx + sx * 34, hip_y), (cx + sx * 40, foot_y - 14)], w, col)
        shoe(d, cx + sx * 40, foot_y, shoe_col, sx)
    c2 = sleeve or col
    # left arm down, right arm waving
    line(d, [(cx - 70, sh_y), (cx - 108, sh_y + 70), (cx - 100, sh_y + 140)], w + 8); line(d, [(cx - 70, sh_y), (cx - 108, sh_y + 70), (cx - 100, sh_y + 140)], w, c2)
    mitten(d, cx - 100, sh_y + 150)
    pts = [(cx + 70, sh_y), (cx + 130, sh_y + 30), (cx + 160, sh_y - 60)] if wave else [(cx + 70, sh_y), (cx + 108, sh_y + 70), (cx + 100, sh_y + 140)]
    line(d, pts, w + 8); line(d, pts, w, c2); mitten(d, pts[-1][0] + 2, pts[-1][1] - 12)

def head(d, cx, cy, r, eyes="dot", mouth="smile", blush=True):
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=INK); d.ellipse(s(cx - r + 11, cy - r + 11, cx + r - 11, cy + r - 11), fill=WHITE)
    ex = r * 0.38; ey = cy + r * 0.05
    for sx in (-1, 1):
        x = cx + sx * ex
        if eyes == "dot":
            d.ellipse(s(x - 13, ey - 22, x + 13, ey + 22), fill=INK); d.ellipse(s(x - 2, ey - 16, x + 7, ey - 6), fill=WHITE)
        elif eyes == "ring":
            d.ellipse(s(x - 40, ey - 44, x + 40, ey + 44), fill=INK); d.ellipse(s(x - 30, ey - 34, x + 30, ey + 34), fill=WHITE)
            d.ellipse(s(x - 17, ey - 20, x + 17, ey + 20), fill=INK); d.ellipse(s(x + 1, ey - 15, x + 11, ey - 4), fill=WHITE)
            d.line(s(x - 34, ey - 62, x + 30, ey - 68 + 6 * sx), fill=INK, width=10 * SS)
        elif eyes == "lid":
            d.ellipse(s(x - 26, ey - 26, x + 26, ey + 26), fill=INK); d.ellipse(s(x - 18, ey - 18, x + 18, ey + 18), fill=WHITE)
            d.ellipse(s(x - 9, ey - 6, x + 9, ey + 14), fill=INK)
            d.pieslice(s(x - 27, ey - 27, x + 27, ey + 27), 180, 360, fill=INK)
        if blush: d.ellipse(s(x - 26 + sx * 26, ey + 46, x + 26 + sx * 26, ey + 74), fill=(250, 176, 190, 255))
    my = cy + r * 0.52
    if mouth == "smile": d.arc(s(cx - 38, my - 34, cx + 38, my + 16), 20, 160, fill=INK, width=10 * SS)
    elif mouth == "grin":
        d.chord(s(cx - 44, my - 40, cx + 44, my + 30), 0, 180, fill=INK); d.chord(s(cx - 34, my - 32, cx + 34, my + 20), 0, 180, fill=(244, 120, 140, 255))
    else: d.line(s(cx - 26, my, cx + 30, my - 8), fill=INK, width=10 * SS)

def torso(d, cx, top, bot, wt, wb, col, rad=40):
    d.polygon(s(cx - wt - 9, top - 9, cx + wt + 9, top - 9, cx + wb + 9, bot + 9, cx - wb - 9, bot + 9), fill=INK)
    d.rounded_rectangle(s(cx - wt - 9, top - 14, cx + wt + 9, top + 40), radius=rad * SS, fill=INK)
    d.polygon(s(cx - wt, top, cx + wt, top, cx + wb, bot, cx - wb, bot), fill=col)
    d.rounded_rectangle(s(cx - wt, top - 5, cx + wt, top + 40), radius=(rad - 8) * SS, fill=col)

def fig_a(d, cx):
    """Minimal: plain round head, dot eyes, thin ink limbs, a mustard hoodie, one hair tuft."""
    limbs(d, cx, 530, 690, 850, 14, INK)
    torso(d, cx, 500, 700, 74, 84, (240, 180, 40, 255))
    d.rounded_rectangle(s(cx - 44, 620, cx + 44, 676), radius=18 * SS, outline=INK, width=8 * SS, fill=(214, 152, 24, 255))
    for x in (cx - 16, cx + 16): d.line(s(x, 510, x, 590), fill=WHITE, width=7 * SS)
    head(d, cx, 350, 168, "dot", "smile")
    d.polygon(s(cx - 30, 196, cx + 10, 120, cx + 24, 176, cx + 70, 136, cx + 62, 200), fill=INK)
    d.polygon(s(cx - 16, 194, cx + 6, 144, cx + 22, 190, cx + 58, 158, cx + 52, 198), fill=(150, 72, 44, 255))

def fig_b(d, cx):
    """The library head we have (big ringed eyes) on a slimmer body: red varsity jacket, cream sleeves."""
    red = (206, 52, 58, 255); cream = (246, 236, 214, 255)
    limbs(d, cx, 540, 700, 850, 26, (60, 70, 110, 255), sleeve=cream)
    torso(d, cx, 510, 708, 78, 80, red)
    d.line(s(cx, 520, cx, 706), fill=INK, width=7 * SS)
    d.rounded_rectangle(s(cx - 80, 680, cx + 80, 712), radius=10 * SS, fill=INK); d.rounded_rectangle(s(cx - 72, 687, cx + 72, 705), radius=6 * SS, fill=cream)
    d.text(s(cx + 40, 590), "$", font=ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 50 * SS), anchor="mm", fill=cream)
    head(d, cx, 350, 176, "ring", "grin")
    hair = (140, 66, 42, 255)
    d.pieslice(s(cx - 188, 160, cx + 188, 440), 180, 360, fill=INK); d.pieslice(s(cx - 174, 174, cx + 174, 426), 180, 360, fill=hair)
    d.polygon(s(cx - 174, 300, cx - 150, 262, cx - 96, 296, cx - 40, 258, cx + 20, 300, cx + 80, 256, cx + 130, 300, cx + 174, 262, cx + 174, 300), fill=hair)

def fig_c(d, cx):
    """A beanie, sleepy-lid eyes, an orange puffer vest over a grey tee: a dry, deadpan type."""
    limbs(d, cx, 535, 695, 850, 16, INK, wave=False)
    torso(d, cx, 505, 704, 70, 76, (190, 194, 206, 255))
    for sx in (-1, 1):
        d.polygon(s(cx + sx * 20, 500, cx + sx * 84, 500, cx + sx * 92, 712, cx + sx * 22, 712), fill=INK)
        d.polygon(s(cx + sx * 28, 508, cx + sx * 76, 508, cx + sx * 84, 704, cx + sx * 30, 704), fill=(238, 112, 36, 255))
        for y in (570, 636): d.line(s(cx + sx * 30, y, cx + sx * 82, y), fill=INK, width=6 * SS)
    head(d, cx, 360, 164, "lid", "flat", blush=False)
    green = (40, 150, 110, 255)
    d.pieslice(s(cx - 178, 150, cx + 178, 520), 180, 360, fill=INK); d.pieslice(s(cx - 164, 164, cx + 164, 506), 180, 360, fill=green)
    d.rounded_rectangle(s(cx - 184, 300, cx + 184, 356), radius=22 * SS, fill=INK); d.rounded_rectangle(s(cx - 174, 309, cx + 174, 347), radius=16 * SS, fill=(28, 120, 88, 255))
    d.ellipse(s(cx - 34, 110, cx + 34, 178), fill=INK); d.ellipse(s(cx - 24, 120, cx + 24, 168), fill=WHITE)

def fig_d(d, cx):
    """Round glasses, a neat side part, a teal cardigan and a tie: the curious student of money."""
    teal = (24, 140, 150, 255)
    limbs(d, cx, 535, 695, 850, 22, (70, 60, 80, 255), sleeve=teal, shoe_col=(150, 90, 50, 255))
    torso(d, cx, 505, 704, 74, 80, teal)
    d.polygon(s(cx - 34, 500, cx + 34, 500, cx, 600), fill=INK); d.polygon(s(cx - 24, 502, cx + 24, 502, cx, 584), fill=WHITE)
    d.polygon(s(cx, 520, cx + 14, 540, cx + 6, 590, cx, 600, cx - 6, 590, cx - 14, 540), fill=(214, 60, 60, 255), outline=INK)
    for y in (630, 670): d.ellipse(s(cx - 9, y - 9, cx + 9, y + 9), fill=(250, 220, 120, 255), outline=INK, width=4 * SS)
    head(d, cx, 352, 170, "dot", "smile")
    ey = 352 + 170 * 0.05
    for sx in (-1, 1):
        x = cx + sx * 170 * 0.38; d.ellipse(s(x - 50, ey - 50, x + 50, ey + 50), outline=INK, width=10 * SS)
    d.line(s(cx - 16, ey, cx + 16, ey), fill=INK, width=10 * SS)
    hair = (40, 36, 52, 255)
    d.pieslice(s(cx - 182, 168, cx + 182, 430), 180, 360, fill=INK); d.pieslice(s(cx - 168, 182, cx + 168, 416), 180, 360, fill=hair)
    d.polygon(s(cx - 168, 300, cx - 168, 330, cx - 110, 300, cx + 60, 276, cx + 168, 312, cx + 168, 298), fill=hair)
    d.line(s(cx - 50, 200, cx - 30, 290), fill=INK, width=8 * SS)

figs = [("A", "Minimal", fig_a), ("B", "Sporcu ceketi", fig_b), ("C", "Bereli", fig_c), ("D", "Gözlüklü", fig_d)]
sheet = Image.new("RGB", (W * 4 * SS, H * SS), (38, 52, 84)); d = ImageDraw.Draw(sheet, "RGBA")
for i, (k, name, fn) in enumerate(figs):
    ox = i * W
    d.rounded_rectangle(s(ox + 14, 14, ox + W - 14, H - 14), radius=30 * SS, fill=(70, 98, 150, 255) if i % 2 == 0 else (196, 120, 80, 255))
    d.ellipse(s(ox + W / 2 - 150, 846, ox + W / 2 + 150, 892), fill=(0, 0, 0, 70))
    fn(d, ox + W // 2)
    d.text(s(ox + 50, 70), k, font=FB, anchor="lm", fill=WHITE); d.text(s(ox + 100, 72), name, font=FS, anchor="lm", fill=WHITE)
sheet.resize((W * 4, H), Image.LANCZOS).save(sys.argv[1], quality=92); print(sys.argv[1])
