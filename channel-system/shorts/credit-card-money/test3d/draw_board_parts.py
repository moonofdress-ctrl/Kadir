"""Extra drawn parts for the storyboard: the runaway dollar bills, the sack, the bill, the calendar, pipe signs.
Usage: python -I draw_board_parts.py <out_dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK = (14, 18, 40, 255); WHITE = (247, 246, 252, 255); SS = 3
FONT = lambda px: ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", px * SS)
def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def s(*v): return [x * SS for x in v]
def save(im, name): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, name))

def eyes(d, cx, cy, r, look=(0, 0), happy=False):
    for dx in (-r * 1.15, r * 1.15):
        x = cx + dx
        d.ellipse(s(x - r, cy - r, x + r, cy + r), fill=INK); d.ellipse(s(x - r + 7, cy - r + 7, x + r - 7, cy + r - 7), fill=WHITE)
        pr = r * 0.55; px, py = x + look[0], cy + look[1]
        d.ellipse(s(px - pr, py - pr, px + pr, py + pr), fill=(12, 12, 20, 255))
        d.ellipse(s(px + pr * 0.1, py - pr * 0.7, px + pr * 0.6, py - pr * 0.2), fill=WHITE)

def bill(name, legs="run", look=(8, 0), mouth="grin"):
    """A plain green note with a face and little legs: a character, not a copy of real money."""
    im, d = canvas(520, 440); g = (72, 176, 96, 255); gd = (40, 128, 70, 255); gl = (150, 222, 150, 255)
    if legs == "run":
        d.line(s(190, 280, 130, 380), fill=INK, width=22 * SS); d.line(s(330, 280, 400, 360), fill=INK, width=22 * SS)
        d.rounded_rectangle(s(70, 366, 170, 416), radius=24 * SS, fill=INK); d.rounded_rectangle(s(380, 340, 480, 390), radius=24 * SS, fill=INK)
        d.line(s(60, 190, 14, 130), fill=INK, width=18 * SS); d.line(s(460, 190, 506, 240), fill=INK, width=18 * SS)
    elif legs == "tiptoe":
        d.line(s(200, 280, 200, 390), fill=INK, width=22 * SS); d.line(s(320, 280, 320, 370), fill=INK, width=22 * SS)
        d.rounded_rectangle(s(170, 380, 250, 420), radius=20 * SS, fill=INK); d.rounded_rectangle(s(300, 356, 380, 396), radius=20 * SS, fill=INK)
        d.line(s(60, 170, 20, 110), fill=INK, width=18 * SS); d.line(s(460, 170, 500, 110), fill=INK, width=18 * SS)
    d.rounded_rectangle(s(40, 60, 480, 300), radius=30 * SS, fill=INK)
    d.rounded_rectangle(s(54, 74, 466, 286), radius=20 * SS, fill=g)
    d.rounded_rectangle(s(76, 96, 444, 264), radius=12 * SS, outline=gd, width=8 * SS)
    for cx in (110, 410): d.ellipse(s(cx - 22, 228 - 22, cx + 22, 228 + 22), fill=gl, outline=gd, width=5 * SS)
    eyes(d, 260, 150, 44, look)
    if mouth == "grin":
        d.chord(s(215, 190, 305, 262), 0, 180, fill=INK); d.chord(s(226, 200, 294, 252), 0, 180, fill=(244, 120, 140, 255))
    else:
        d.ellipse(s(240, 212, 280, 248), fill=INK)
    save(im, name)

def sack():
    im, d = canvas(400, 460); c = (196, 150, 90, 255); cd = (150, 108, 60, 255)
    d.ellipse(s(20, 110, 380, 450), fill=INK); d.ellipse(s(36, 126, 364, 434), fill=c)
    d.polygon(s(130, 130, 270, 130, 320, 20, 80, 20), fill=INK); d.polygon(s(144, 122, 256, 122, 296, 36, 104, 36), fill=c)
    d.rounded_rectangle(s(120, 100, 280, 140), radius=14 * SS, fill=INK); d.rounded_rectangle(s(130, 108, 270, 132), radius=8 * SS, fill=cd)
    d.text(s(200, 290), "$", font=FONT(150), anchor="mm", fill=INK)
    save(im, "sack.png")

def paper_bill():
    im, d = canvas(520, 700)
    d.rounded_rectangle(s(10, 10, 510, 690), radius=20 * SS, fill=INK); d.rounded_rectangle(s(24, 24, 496, 676), radius=10 * SS, fill=WHITE)
    d.text(s(260, 90), "BILL", font=FONT(70), anchor="mm", fill=INK)
    for i, y in enumerate(range(170, 470, 50)):
        d.rounded_rectangle(s(60, y, 330 - (i % 3) * 40, y + 20), radius=8 * SS, fill=(170, 174, 196, 255))
        d.rounded_rectangle(s(380, y, 460, y + 20), radius=8 * SS, fill=(170, 174, 196, 255))
    d.line(s(60, 490, 460, 490), fill=INK, width=8 * SS)
    d.rounded_rectangle(s(110, 530, 410, 640), radius=16 * SS, outline=(214, 48, 58, 255), width=14 * SS)
    d.text(s(260, 585), "+22%", font=FONT(74), anchor="mm", fill=(214, 48, 58, 255))
    save(im, "paper_bill.png")

def calendar():
    im, d = canvas(360, 420)
    d.rounded_rectangle(s(8, 8, 352, 412), radius=16 * SS, fill=INK); d.rounded_rectangle(s(20, 20, 340, 400), radius=8 * SS, fill=WHITE)
    d.rectangle(s(20, 20, 340, 110), fill=(214, 48, 58, 255))
    for x in (100, 260): d.ellipse(s(x - 14, 6, x + 14, 44), fill=INK)
    for r in range(4):
        for c in range(5):
            x, y = 50 + c * 56, 140 + r * 62
            d.rounded_rectangle(s(x, y, x + 36, y + 36), radius=6 * SS, fill=(190, 194, 214, 255))
    d.line(s(46, 136, 90, 180), fill=(214, 48, 58, 255), width=10 * SS); d.line(s(90, 136, 46, 180), fill=(214, 48, 58, 255), width=10 * SS)
    save(im, "calendar.png")

def sign(name, kind):
    im, d = canvas(360, 300)
    d.rounded_rectangle(s(8, 8, 352, 292), radius=30 * SS, fill=INK); d.rounded_rectangle(s(22, 22, 338, 278), radius=20 * SS, fill=(250, 232, 196, 255))
    if kind == "shop":
        d.rectangle(s(90, 130, 270, 250), fill=INK); d.rectangle(s(102, 142, 258, 250), fill=(20, 150, 140, 255))
        d.polygon(s(70, 130, 290, 130, 262, 60, 98, 60), fill=INK); d.polygon(s(88, 120, 272, 120, 252, 72, 108, 72), fill=(232, 120, 40, 255))
        d.rectangle(s(160, 180, 200, 250), fill=INK)
    else:
        d.rounded_rectangle(s(60, 110, 300, 146), radius=10 * SS, fill=INK); d.rounded_rectangle(s(70, 118, 290, 138), radius=6 * SS, fill=(190, 120, 70, 255))
        d.line(s(90, 146, 90, 250), fill=INK, width=20 * SS); d.line(s(270, 146, 270, 250), fill=INK, width=20 * SS)
        d.rounded_rectangle(s(150, 50, 210, 112), radius=8 * SS, fill=INK); d.rounded_rectangle(s(158, 58, 202, 104), radius=4 * SS, fill=WHITE)
    save(im, name)

def owner_worried():
    """Same head as draw_parts.owner_head, with a dropped face."""
    im, d = canvas(1000, 1000); hair = (150, 62, 40, 255)
    d.ellipse(s(330, 20, 670, 330), fill=INK); d.ellipse(s(350, 40, 650, 310), fill=hair)
    d.ellipse(s(60, 440, 200, 640), fill=INK); d.ellipse(s(80, 460, 190, 620), fill=WHITE)
    d.ellipse(s(800, 440, 940, 640), fill=INK); d.ellipse(s(810, 460, 920, 620), fill=WHITE)
    d.ellipse(s(110, 150, 890, 970), fill=INK); d.ellipse(s(130, 170, 870, 950), fill=WHITE)
    d.pieslice(s(110, 130, 890, 800), 180, 360, fill=INK); d.pieslice(s(130, 150, 870, 780), 180, 360, fill=hair)
    d.polygon(s(130, 460, 130, 420, 520, 250, 870, 420, 870, 470, 700, 400, 520, 330, 300, 400), fill=hair)
    d.line(s(130, 465, 300, 402, 520, 332, 700, 402, 870, 472), fill=INK, width=18 * SS, joint="curve")
    d.ellipse(s(96, 610, 150, 664), fill=(240, 190, 60, 255), outline=INK, width=8 * SS)
    d.ellipse(s(850, 610, 904, 664), fill=(240, 190, 60, 255), outline=INK, width=8 * SS)
    for cx, sgn in ((360, 1), (640, -1)):
        d.ellipse(s(cx - 100, 500, cx + 100, 700), fill=INK); d.ellipse(s(cx - 82, 518, cx + 82, 682), fill=WHITE)
        d.ellipse(s(cx - 40, 590, cx + 40, 670), fill=(12, 12, 20, 255)); d.ellipse(s(cx + 4, 600, cx + 28, 624), fill=WHITE)
        d.line(s(cx - 90 * sgn, 430, cx + 80 * sgn, 470), fill=INK, width=24 * SS)
    d.ellipse(s(440, 760, 560, 880), fill=INK); d.ellipse(s(458, 778, 542, 862), fill=(120, 40, 50, 255))
    d.polygon(s(800, 300, 760, 380, 840, 380), fill=(120, 190, 250, 255)); d.ellipse(s(760, 350, 840, 420), fill=(120, 190, 250, 255))
    save(im, "owner_worried.png")

bill("bill_run.png", "run", (8, 0), "grin"); bill("bill_tiptoe.png", "tiptoe", (-10, 4), "o"); bill("bill_peek.png", "none", (-8, -6), "o")
sack(); paper_bill(); calendar(); sign("sign_shop.png", "shop"); sign("sign_table.png", "table"); owner_worried()
print("board parts drawn")
