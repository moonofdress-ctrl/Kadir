"""Draw the flat character parts and small props for the 3D look test. Usage: python -I draw_parts.py <out_dir>
Everything is drawn 3x and scaled down, with the same dark ink line as the library heads."""
import os, sys, math
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK = (14, 18, 40, 255); SS = 3
WHITE = (247, 246, 252, 255)

def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def s(*v): return [x * SS for x in v]
def save(im, name):
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, name))

def limb(name, col):
    im, d = canvas(96, 256)
    d.rounded_rectangle(s(4, 4, 92, 252), radius=44 * SS, fill=INK)
    d.rounded_rectangle(s(15, 15, 81, 241), radius=33 * SS, fill=col)
    save(im, name)

def hand():
    im, d = canvas(160, 160)
    d.ellipse(s(6, 6, 154, 154), fill=INK); d.ellipse(s(22, 22, 138, 138), fill=WHITE)
    save(im, "hand.png")

def shoe(name, col, sole):
    im, d = canvas(240, 120)
    d.rounded_rectangle(s(6, 14, 234, 114), radius=48 * SS, fill=INK)
    d.rounded_rectangle(s(18, 26, 222, 102), radius=36 * SS, fill=col)
    d.rounded_rectangle(s(18, 82, 222, 102), radius=10 * SS, fill=sole)
    save(im, name)

def torso_base(d, col, w=500, h=560):
    d.rounded_rectangle(s(20, 14, w - 20, h - 10), radius=120 * SS, fill=INK)
    d.rounded_rectangle(s(34, 28, w - 34, h - 24), radius=106 * SS, fill=col)

def torso_hoodie():
    im, d = canvas(500, 560); blue = (52, 96, 214, 255); dark = (36, 70, 170, 255)
    torso_base(d, blue)
    d.ellipse(s(150, 2, 350, 120), fill=INK); d.ellipse(s(164, 14, 336, 106), fill=dark)           # hood collar
    d.rounded_rectangle(s(130, 330, 370, 470), radius=40 * SS, fill=INK)                              # pocket
    d.rounded_rectangle(s(142, 342, 358, 458), radius=30 * SS, fill=dark)
    for x in (222, 278):                                                                             # strings
        d.line(s(x, 100, x, 250), fill=INK, width=18 * SS); d.line(s(x, 100, x, 244), fill=WHITE, width=8 * SS)
    d.rounded_rectangle(s(34, 500, 466, 536), radius=16 * SS, fill=dark)                              # hem
    save(im, "torso_hoodie.png")

def torso_suit():
    im, d = canvas(500, 560); suit = (38, 44, 70, 255); lap = (26, 30, 52, 255)
    torso_base(d, suit)
    d.polygon(s(170, 24, 330, 24, 250, 300), fill=INK); d.polygon(s(186, 28, 314, 28, 250, 272), fill=WHITE)   # shirt
    d.polygon(s(250, 60, 282, 96, 262, 250, 250, 276, 238, 250, 218, 96), fill=INK)                             # tie
    d.polygon(s(250, 72, 270, 98, 254, 244, 250, 256, 246, 244, 230, 98), fill=(214, 48, 58, 255))
    d.polygon(s(150, 30, 190, 28, 250, 300, 176, 210), fill=lap); d.polygon(s(350, 30, 310, 28, 250, 300, 324, 210), fill=lap)
    d.line(s(190, 28, 250, 300), fill=INK, width=9 * SS); d.line(s(310, 28, 250, 300), fill=INK, width=9 * SS)
    d.line(s(250, 300, 250, 530), fill=INK, width=8 * SS)
    for y in (360, 430): d.ellipse(s(262, y, 284, y + 22), fill=(230, 176, 60, 255), outline=INK, width=4 * SS)
    d.rounded_rectangle(s(330, 250, 400, 262), radius=4 * SS, fill=WHITE)                                         # pocket square
    save(im, "torso_suit.png")

def torso_apron():
    im, d = canvas(500, 560); teal = (20, 150, 140, 255); cream = (250, 232, 196, 255)
    torso_base(d, teal)
    d.line(s(180, 40, 150, 190), fill=INK, width=30 * SS); d.line(s(320, 40, 350, 190), fill=INK, width=30 * SS)
    d.line(s(180, 40, 150, 190), fill=cream, width=16 * SS); d.line(s(320, 40, 350, 190), fill=cream, width=16 * SS)
    d.rounded_rectangle(s(110, 170, 390, 540), radius=40 * SS, fill=INK)
    d.rounded_rectangle(s(122, 182, 378, 528), radius=30 * SS, fill=cream)
    d.rounded_rectangle(s(180, 330, 320, 440), radius=24 * SS, fill=INK)
    d.rounded_rectangle(s(190, 340, 310, 430), radius=16 * SS, fill=(236, 210, 160, 255))
    save(im, "torso_apron.png")

def owner_head(expr):
    """An original head in the library's style: off-white round face, big ringed eyes, dark ink, auburn bun."""
    im, d = canvas(1000, 1000); hair = (150, 62, 40, 255); hair_d = (120, 46, 30, 255)
    d.ellipse(s(330, 20, 670, 330), fill=INK); d.ellipse(s(350, 40, 650, 310), fill=hair)                 # bun
    d.ellipse(s(60, 440, 200, 640), fill=INK); d.ellipse(s(80, 460, 190, 620), fill=WHITE)                 # ears
    d.ellipse(s(800, 440, 940, 640), fill=INK); d.ellipse(s(810, 460, 920, 620), fill=WHITE)
    d.ellipse(s(110, 150, 890, 970), fill=INK); d.ellipse(s(130, 170, 870, 950), fill=WHITE)               # face
    d.pieslice(s(110, 130, 890, 800), 180, 360, fill=INK)                                                   # hair cap
    d.pieslice(s(130, 150, 870, 780), 180, 360, fill=hair)
    d.polygon(s(130, 460, 130, 420, 520, 250, 870, 420, 870, 470, 700, 400, 520, 330, 300, 400), fill=hair)
    d.line(s(130, 465, 300, 402, 520, 332, 700, 402, 870, 472), fill=INK, width=18 * SS, joint="curve")
    d.arc(s(300, 180, 760, 520), 200, 300, fill=hair_d, width=14 * SS)
    for cx in (360, 640):                                                                                  # earrings, cheeks
        pass
    d.ellipse(s(96, 610, 150, 664), fill=(240, 190, 60, 255), outline=INK, width=8 * SS)
    d.ellipse(s(850, 610, 904, 664), fill=(240, 190, 60, 255), outline=INK, width=8 * SS)
    d.ellipse(s(210, 690, 320, 760), fill=(250, 170, 190, 255)); d.ellipse(s(680, 690, 790, 760), fill=(250, 170, 190, 255))
    for cx in (360, 640):
        if expr == "blink":
            d.arc(s(cx - 90, 520, cx + 90, 640), 20, 160, fill=INK, width=20 * SS)
        else:
            d.ellipse(s(cx - 100, 490, cx + 100, 690), fill=INK); d.ellipse(s(cx - 82, 508, cx + 82, 672), fill=WHITE)
            d.ellipse(s(cx - 58, 532, cx + 58, 648), fill=(12, 12, 20, 255))
            d.ellipse(s(cx + 6, 544, cx + 40, 578), fill=WHITE)
            d.line(s(cx - 100, 520, cx - 130, 492), fill=INK, width=14 * SS); d.line(s(cx + 100, 520, cx + 130, 492), fill=INK, width=14 * SS)
        by = 440 if expr != "neutral" else 455
        d.arc(s(cx - 100, by - 30, cx + 100, by + 60), 205, 335, fill=INK, width=22 * SS)                     # brows
    if expr == "neutral":
        d.arc(s(430, 760, 570, 830), 20, 160, fill=INK, width=18 * SS)
    elif expr in ("happy", "blink"):
        d.arc(s(390, 700, 610, 850), 15, 165, fill=INK, width=20 * SS)
    else:  # grin
        d.chord(s(380, 680, 620, 880), 0, 180, fill=INK); d.chord(s(398, 700, 602, 862), 0, 180, fill=(244, 120, 140, 255))
        d.rectangle(s(404, 776, 596, 800), fill=WHITE); d.line(s(380, 780, 620, 780), fill=INK, width=14 * SS)
    save(im, f"owner_{expr}.png")

def jacket():
    im, d = canvas(620, 720); col = (232, 120, 40, 255); dark = (196, 92, 28, 255)
    d.polygon(s(150, 80, 470, 80, 600, 250, 530, 330, 480, 280, 480, 690, 140, 690, 140, 280, 90, 330, 20, 250), fill=INK)
    d.polygon(s(162, 96, 458, 96, 578, 252, 530, 306, 464, 244, 464, 674, 156, 674, 156, 244, 90, 306, 42, 252), fill=col)
    d.polygon(s(250, 96, 370, 96, 310, 210), fill=INK); d.polygon(s(264, 96, 356, 96, 310, 186), fill=dark)
    d.line(s(310, 200, 310, 674), fill=INK, width=12 * SS)
    for y in (300, 400, 500): d.ellipse(s(326, y, 352, y + 26), fill=(250, 220, 120, 255), outline=INK, width=5 * SS)
    d.rounded_rectangle(s(190, 470, 280, 560), radius=14 * SS, outline=INK, width=10 * SS, fill=dark)
    d.rounded_rectangle(s(350, 470, 440, 560), radius=14 * SS, outline=INK, width=10 * SS, fill=dark)
    d.rounded_rectangle(s(470, 560, 600, 640), radius=10 * SS, fill=INK); d.rounded_rectangle(s(480, 570, 590, 630), radius=6 * SS, fill=WHITE)  # price tag
    save(im, "jacket.png")

def card():
    im, d = canvas(320, 200)
    d.rounded_rectangle(s(4, 4, 316, 196), radius=30 * SS, fill=INK)
    d.rounded_rectangle(s(14, 14, 306, 186), radius=22 * SS, fill=(250, 196, 50, 255))
    d.rectangle(s(14, 44, 306, 76), fill=INK)
    d.rounded_rectangle(s(40, 100, 110, 150), radius=10 * SS, fill=(255, 240, 200, 255), outline=INK, width=6 * SS)
    for x in (140, 190, 240): d.rounded_rectangle(s(x, 132, x + 36, 146), radius=4 * SS, fill=INK)
    save(im, "card.png")

limb("limb_blue.png", (52, 96, 214, 255)); limb("limb_grey.png", (150, 152, 166, 255)); limb("limb_suit.png", (38, 44, 70, 255))
limb("limb_teal.png", (20, 150, 140, 255)); limb("limb_cream.png", (96, 74, 62, 255))
hand(); shoe("shoe_white.png", WHITE, (200, 60, 60, 255)); shoe("shoe_black.png", (30, 30, 40, 255), (90, 90, 100, 255))
shoe("shoe_brown.png", (140, 80, 40, 255), (80, 44, 24, 255))
torso_hoodie(); torso_suit(); torso_apron()
for e in ("neutral", "happy", "grin", "blink"): owner_head(e)
jacket(); card()
print("parts drawn:", len(os.listdir(OUT)))
