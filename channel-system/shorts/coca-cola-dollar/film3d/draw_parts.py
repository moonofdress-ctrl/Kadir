"""Code-drawn parts for the Coca-Cola Short. Each one is a stand-in until its painted picture exists in assets/art
(same name): film.py uses art_<name>.png when compose_art has made it, and these otherwise.
Usage (from channel-system/shorts): python -I coca-cola-dollar/film3d/draw_parts.py coca-cola-dollar/build/test3d/tex"""
import json, math, os, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SS = 3
HERE = os.path.dirname(os.path.abspath(__file__))
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255); PAPER = (246, 238, 214, 255); PAPER_D = (224, 212, 180, 255)
def canvas(w, h, bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w * SS, h * SS), bg); return im, ImageDraw.Draw(im)
def s(*v): return [x * SS for x in v]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, n))
def rr(d, box, r, fill, w=10): d.rounded_rectangle(s(*box), radius=r * SS, fill=fill, outline=INK, width=w * SS)
def squiggle(d, x0, x1, y, col=(96, 92, 110, 255), w=5):
    pts = []; x = x0; k = 0
    while x < x1: pts += [x, y + (3 if k % 2 else -3)]; x += 9; k += 1
    d.line(s(*pts), fill=col, width=w * SS)

# ---- the contract: one page, lines of writing, two signatures, and an EMPTY box where the end date should be
def page(name, h, sign):
    im, d = canvas(520, h); rr(d, (10, 10, 510, h - 10), 10, PAPER)
    y = 60
    if sign: d.rectangle(s(150, 44, 370, 62), fill=(60, 58, 80, 255)); y = 96          # a title bar
    n = 0
    while y < h - (250 if sign else 30):
        squiggle(d, 50, 470 - (90 if n % 4 == 3 else 0), y); y += 30; n += 1
    if sign:
        for x in (60, 290):
            d.line(s(x, h - 190, x + 170, h - 190), fill=INK, width=4 * SS)
            pts = [x + 10, h - 200]
            for k in range(1, 9): pts += [x + 10 + k * 18, h - 200 - (26 if k % 2 else -8) - k]
            d.line(s(*pts), fill=(30, 50, 130, 255), width=5 * SS, joint="curve")
        d.rounded_rectangle(s(120, h - 140, 400, h - 60), radius=10 * SS, outline=(214, 40, 48, 255), width=7 * SS)   # the empty end date
        for k in range(6): d.line(s(140 + k * 42, h - 76, 166 + k * 42, h - 76), fill=(214, 40, 48, 255), width=5 * SS)
    save(im, name)
page("contract.png", 700, True)
page("scroll.png", 520, False)                                       # the page that never ends: tiles along its length

# ---- the map: the same outline film.py builds its 3D map from
POLY = json.load(open(os.path.join(HERE, "usmap.json")))["outline"]
im, d = canvas(1000, 620)
sh = [(x + 10, y + 12) for x, y in POLY]
d.polygon(s(*[c for p in sh for c in p]), fill=(60, 44, 30, 120))
d.polygon(s(*[c for p in POLY for c in p]), fill=(232, 214, 160, 255))
for gx in range(150, 900, 110): d.line(s(gx, 40, gx + 30, 580), fill=(190, 160, 100, 255), width=4 * SS)
for gy in range(150, 520, 105): d.line(s(20, gy, 980, gy + 20), fill=(190, 160, 100, 255), width=4 * SS)
mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon(s(*[c for p in POLY for c in p]), fill=255)
smask = Image.new("L", im.size, 0); ImageDraw.Draw(smask).polygon(s(*[c for p in sh for c in p]), fill=255)
keep = Image.composite(mask, smask, mask); im.putalpha(Image.eval(Image.merge("L", [keep]), lambda v: v).point(lambda v: 255 if v else 0))
d = ImageDraw.Draw(im); d.line(s(*[c for p in POLY + [POLY[0]] for c in p]), fill=INK, width=9 * SS, joint="curve")
save(im, "map_usa.png")

# ---- small props
im, d = canvas(200, 520)                                             # a plain straight-sided bottle: no logo, no contour
rr(d, (62, 150, 138, 500), 14, (150, 96, 52, 255)); d.polygon(s(62, 170, 84, 70, 116, 70, 138, 170), fill=(150, 96, 52, 255), outline=INK)
d.line(s(62, 170, 84, 70, 116, 70, 138, 170), fill=INK, width=10 * SS, joint="curve")
rr(d, (80, 30, 120, 76), 6, (200, 60, 50, 255)); rr(d, (62, 250, 138, 380), 4, (244, 236, 214, 255), 8)
d.line(s(82, 180, 82, 240), fill=(214, 160, 110, 255), width=7 * SS)
save(im, "bottle.png")
for name, fill in (("glass_empty.png", 0.0), ("glass_full.png", 0.86)):  # a soda-fountain glass
    im, d = canvas(240, 420)
    d.polygon(s(40, 40, 200, 40, 170, 330, 70, 330), fill=(214, 236, 246, 170))
    if fill:
        t = 330 - 290 * fill; k = (330 - t) / 290
        d.polygon(s(70 - 30 * k, t, 170 + 30 * k, t, 170, 330, 70, 330), fill=(86, 44, 30, 255))
        d.ellipse(s(70 - 30 * k, t - 16, 170 + 30 * k, t + 14), fill=(244, 232, 210, 255))
        for bx, by in ((96, 250), (140, 200), (120, 130)): d.ellipse(s(bx, by, bx + 14, by + 14), outline=(214, 170, 140, 255), width=3 * SS)
    d.line(s(40, 40, 70, 330, 170, 330, 200, 40), fill=INK, width=10 * SS, joint="curve"); d.line(s(40, 40, 200, 40), fill=INK, width=8 * SS)
    d.line(s(120, 330, 120, 380), fill=INK, width=12 * SS); rr(d, (60, 376, 180, 404), 10, (214, 236, 246, 255))
    save(im, name)
im, d = canvas(420, 460)                                             # a sugar sack
d.polygon(s(60, 110, 360, 110, 392, 430, 28, 430), fill=(238, 232, 220, 255)); d.line(s(60, 110, 360, 110, 392, 430, 28, 430, 60, 110), fill=INK, width=10 * SS, joint="curve")
d.polygon(s(130, 110, 150, 40, 270, 40, 290, 110), fill=(226, 218, 204, 255), outline=INK); d.line(s(130, 110, 150, 40, 270, 40, 290, 110), fill=INK, width=10 * SS, joint="curve")
d.line(s(120, 112, 300, 112), fill=(170, 120, 70, 255), width=12 * SS)
for cx, cy in ((170, 250), (232, 232), (200, 300)): rr(d, (cx, cy, cx + 52, cy + 52), 6, WHITE, 7)
save(im, "sugar_sack.png")
im, d = canvas(360, 460)                                             # a syrup jug
rr(d, (50, 150, 310, 440), 60, (120, 62, 34, 255)); rr(d, (130, 60, 230, 160), 14, (140, 76, 42, 255)); rr(d, (118, 30, 242, 76), 10, (60, 44, 40, 255))
d.arc(s(230, 120, 330, 240), 270, 90, fill=INK, width=16 * SS); rr(d, (100, 250, 260, 350), 8, PAPER, 8)
d.ellipse(s(150, 270, 210, 330), fill=(120, 62, 34, 255)); save(im, "jug.png")
im, d = canvas(300, 360)                                             # a padlock
d.arc(s(70, 30, 230, 220), 180, 0, fill=INK, width=44 * SS); d.arc(s(70, 30, 230, 220), 180, 0, fill=(196, 202, 214, 255), width=24 * SS)
rr(d, (30, 140, 270, 340), 30, (240, 180, 50, 255)); d.ellipse(s(128, 200, 172, 244), fill=INK); d.polygon(s(138, 236, 162, 236, 170, 300, 130, 300), fill=INK)
save(im, "padlock.png")
im, d = canvas(520, 300)                                             # a gavel
d.line(s(250, 150, 480, 250), fill=INK, width=34 * SS); d.line(s(250, 150, 480, 250), fill=(150, 96, 52, 255), width=16 * SS)
rr(d, (40, 40, 300, 180), 26, (120, 70, 36, 255)); rr(d, (30, 30, 80, 190), 12, (240, 180, 50, 255), 8); rr(d, (260, 30, 310, 190), 12, (240, 180, 50, 255), 8)
save(im, "gavel.png")
im, d = canvas(360, 420)                                             # a money sack, no symbol
d.polygon(s(110, 110, 250, 110, 330, 300, 300, 396, 60, 396, 30, 300), fill=(186, 150, 96, 255)); d.line(s(110, 110, 250, 110, 330, 300, 300, 396, 60, 396, 30, 300, 110, 110), fill=INK, width=10 * SS, joint="curve")
d.polygon(s(96, 40, 264, 40, 236, 112, 124, 112), fill=(200, 164, 110, 255)); d.line(s(96, 40, 264, 40, 236, 112, 124, 112, 96, 40), fill=INK, width=10 * SS, joint="curve")
d.line(s(112, 112, 248, 112), fill=(150, 60, 40, 255), width=14 * SS); d.ellipse(s(140, 200, 220, 280), fill=(240, 200, 70, 255), outline=INK, width=8 * SS)
save(im, "money_sack.png")
im, d = canvas(900, 520)                                             # a red delivery truck, the nameplate left blank
rr(d, (30, 60, 640, 400), 22, (206, 44, 40, 255)); rr(d, (640, 170, 870, 400), 26, (206, 44, 40, 255)); rr(d, (690, 196, 840, 290), 12, (190, 226, 244, 255), 8)
rr(d, (120, 130, 550, 290), 14, WHITE, 8); d.line(s(30, 330, 870, 330), fill=(150, 26, 30, 255), width=10 * SS)
for cx in (190, 520, 760):
    d.ellipse(s(cx - 74, 330, cx + 74, 478), fill=INK); d.ellipse(s(cx - 36, 368, cx + 36, 440), fill=(190, 194, 204, 255))
rr(d, (850, 330, 884, 372), 6, (250, 220, 120, 255), 6); save(im, "truck.png")
im, d = canvas(300, 320)                                             # a bottling shed for the wall map
d.polygon(s(30, 150, 150, 50, 270, 150), fill=(190, 70, 54, 255)); d.line(s(30, 150, 150, 50, 270, 150, 30, 150), fill=INK, width=10 * SS, joint="curve")
rr(d, (50, 150, 250, 300), 6, (236, 224, 196, 255)); rr(d, (120, 210, 180, 300), 4, (120, 70, 36, 255), 8); rr(d, (200, 60, 232, 130), 4, (120, 110, 120, 255), 8)
save(im, "shed.png")
im, d = canvas(300, 300)                                             # a slice of the map, for the lawyers to hand out
d.polygon(s(30, 60, 250, 30, 270, 240, 60, 270), fill=(232, 214, 160, 255)); d.line(s(30, 60, 250, 30, 270, 240, 60, 270, 30, 60), fill=INK, width=10 * SS, joint="curve")
d.line(s(70, 110, 220, 90), fill=(190, 160, 100, 255), width=5 * SS); d.line(s(80, 180, 240, 160), fill=(190, 160, 100, 255), width=5 * SS)
save(im, "map_slice.png")
im, d = canvas(380, 300)                                             # scissors
for k in (-1, 1):
    d.line(s(190, 150, 360, 150 + k * 46), fill=INK, width=30 * SS); d.line(s(190, 150, 356, 150 + k * 46), fill=(196, 202, 214, 255), width=14 * SS)
    d.ellipse(s(40, 150 + k * 70 - 46, 150, 150 + k * 70 + 46), outline=INK, width=26 * SS); d.ellipse(s(48, 150 + k * 70 - 38, 142, 150 + k * 70 + 38), outline=(206, 44, 40, 255), width=12 * SS)
    d.line(s(140, 150 + k * 46, 200, 150), fill=INK, width=24 * SS)
save(im, "scissors.png")

# ---- clothes and headwear (the round head and its faces come from credit-card-money/test3d/draw_heads.py)
def torso(name, col, dark, extra):
    im, d = canvas(500, 560); d.rounded_rectangle(s(40, 30, 460, 540), radius=110 * SS, fill=col, outline=INK, width=12 * SS); extra(d, col, dark); save(im, name)
def t_boss(d, col, dark):
    d.polygon(s(170, 40, 250, 250, 330, 40), fill=WHITE); d.line(s(170, 40, 250, 250, 330, 40), fill=INK, width=9 * SS, joint="curve")
    d.polygon(s(250, 120, 190, 80, 190, 160), fill=(200, 44, 44, 255), outline=INK); d.polygon(s(250, 120, 310, 80, 310, 160), fill=(200, 44, 44, 255), outline=INK)
    for y in (300, 370, 440): d.ellipse(s(238, y, 262, y + 24), fill=(240, 200, 70, 255), outline=INK, width=5 * SS)
    d.arc(s(280, 300, 400, 400), 0, 180, fill=(240, 200, 70, 255), width=8 * SS)
def t_lawyer(d, col, dark):
    d.polygon(s(180, 40, 250, 200, 320, 40), fill=WHITE); d.line(s(180, 40, 250, 200, 320, 40), fill=INK, width=9 * SS, joint="curve")
    d.polygon(s(232, 60, 268, 60, 280, 200, 250, 236, 220, 200), fill=dark, outline=INK)
    d.line(s(250, 240, 250, 530), fill=INK, width=8 * SS)
    for y in (300, 380, 460): d.ellipse(s(262, y, 284, y + 22), fill=INK)
def t_robe(d, col, dark):
    d.polygon(s(170, 40, 250, 150, 330, 40), fill=WHITE); d.line(s(170, 40, 250, 150, 330, 40), fill=INK, width=9 * SS, joint="curve")
    for x in (150, 250, 350): d.line(s(x, 200, x - (250 - x) * 0.25, 530), fill=dark, width=10 * SS)
def t_jerk(d, col, dark):
    d.polygon(s(250, 80, 190, 50, 190, 110), fill=INK); d.polygon(s(250, 80, 310, 50, 310, 110), fill=INK)
    d.rounded_rectangle(s(120, 180, 380, 545), radius=20 * SS, fill=(250, 248, 240, 255), outline=INK, width=9 * SS); d.line(s(160, 180, 200, 40), fill=INK, width=9 * SS); d.line(s(340, 180, 300, 40), fill=INK, width=9 * SS)
torso("torso_boss.png", (232, 222, 196, 255), (200, 186, 150, 255), t_boss)
torso("torso_lawyer_a.png", (116, 84, 62, 255), (70, 46, 36, 255), t_lawyer)
torso("torso_lawyer_b.png", (66, 86, 120, 255), (36, 46, 76, 255), t_lawyer)
torso("torso_robe.png", (40, 38, 58, 255), (22, 22, 36, 255), t_robe)
torso("torso_jerk.png", (120, 170, 210, 255), (80, 120, 160, 255), t_jerk)
for name, col in (("hat_bowler_a.png", (70, 46, 36, 255)), ("hat_bowler_b.png", (36, 46, 76, 255))):
    im, d = canvas(520, 300); d.chord(s(110, 20, 410, 420), 180, 0, fill=col, outline=INK, width=12 * SS)
    rr(d, (30, 200, 490, 262), 30, col, 12); d.line(s(124, 196, 396, 196), fill=(230, 200, 120, 255), width=14 * SS); save(im, name)
im, d = canvas(520, 360)                                             # the boss's straw boater
rr(d, (130, 40, 390, 230), 14, (240, 222, 150, 255), 12); d.rectangle(s(136, 150, 384, 214), fill=(200, 44, 44, 255)); rr(d, (20, 214, 500, 270), 26, (240, 222, 150, 255), 12)
save(im, "hat_boater.png")
im, d = canvas(520, 300)                                             # a paper soda-jerk cap
d.polygon(s(90, 250, 130, 60, 400, 40, 430, 250), fill=WHITE); d.line(s(90, 250, 130, 60, 400, 40, 430, 250, 90, 250), fill=INK, width=12 * SS, joint="curve")
d.line(s(100, 200, 424, 200), fill=(200, 44, 44, 255), width=18 * SS); save(im, "hat_jerk.png")
im, d = canvas(620, 420)                                             # the judge's grey hair: two side puffs, a bald crown between
for x0 in (10, 430):
    d.ellipse(s(x0, 120, x0 + 180, 400), fill=(206, 208, 220, 255), outline=INK, width=12 * SS)
    d.arc(s(x0 + 40, 180, x0 + 140, 330), 60, 300, fill=(160, 164, 182, 255), width=8 * SS)
save(im, "hair_judge.png")
im, d = canvas(520, 200)                                             # round spectacles
for x0 in (40, 290): d.ellipse(s(x0, 20, x0 + 190, 180), outline=INK, width=16 * SS, fill=(210, 234, 246, 70))
d.line(s(230, 90, 290, 90), fill=INK, width=14 * SS); save(im, "specs.png")
im, d = canvas(520, 200)                                             # a walrus moustache
d.chord(s(20, -90, 270, 170), 20, 180, fill=(120, 84, 60, 255), outline=INK, width=10 * SS); d.chord(s(250, -90, 500, 170), 0, 160, fill=(120, 84, 60, 255), outline=INK, width=10 * SS)
save(im, "mustache_walrus.png")
print("coca-cola parts drawn")
