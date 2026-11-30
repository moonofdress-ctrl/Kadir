"""Code-drawn bits for the Netflix Short: the cliff and the dangling figure on the TV, seated legs, sofa pattern.
Usage: python -I draw_parts.py <tex_dir>"""
import os, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SS = 3
INK = (14, 18, 40, 255); WHITE = (250, 249, 253, 255)
def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def s(*v): return [x * SS for x in v]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, n))

im, d = canvas(800, 600)                                            # a cliff edge, drawn dark against the screen
d.polygon(s(0, 150, 430, 150, 470, 190, 440, 260, 470, 330, 430, 420, 450, 600, 0, 600), fill=INK)
d.polygon(s(0, 168, 420, 168, 448, 194, 420, 262, 448, 332, 410, 424, 428, 600, 0, 600), fill=(70, 56, 92, 255))
for x, y in ((80, 260), (220, 340), (120, 460), (300, 500), (340, 250)): d.line(s(x, y, x + 60, y + 14), fill=(50, 38, 70, 255), width=8 * SS)
for x in range(20, 400, 46): d.polygon(s(x, 168, x + 14, 132, x + 28, 168), fill=(60, 150, 90, 255))
save(im, "cliff.png")

im, d = canvas(300, 520)                                            # the cliffhanger: one arm up, legs kicking
d.line(s(150, 40, 150, 170), fill=INK, width=20 * SS); d.ellipse(s(124, 14, 176, 66), fill=INK); d.ellipse(s(133, 23, 167, 57), fill=WHITE)
d.ellipse(s(90, 150, 210, 270), fill=INK); d.ellipse(s(104, 164, 196, 256), fill=WHITE)
d.ellipse(s(124, 196, 142, 220), fill=INK); d.ellipse(s(160, 196, 178, 220), fill=INK); d.ellipse(s(138, 226, 164, 248), fill=INK)
d.rounded_rectangle(s(104, 262, 196, 370), radius=30 * SS, fill=INK); d.rounded_rectangle(s(116, 272, 184, 360), radius=22 * SS, fill=(230, 180, 50, 255))
d.line(s(196, 290, 250, 350), fill=INK, width=18 * SS); d.ellipse(s(232, 334, 272, 374), fill=INK); d.ellipse(s(241, 343, 263, 365), fill=WHITE)
d.line(s(130, 366, 96, 470), fill=INK, width=18 * SS); d.line(s(170, 366, 214, 456), fill=INK, width=18 * SS)
d.rounded_rectangle(s(60, 456, 120, 490), radius=14 * SS, fill=INK); d.rounded_rectangle(s(196, 442, 256, 476), radius=14 * SS, fill=INK)
save(im, "hanger.png")

im, d = canvas(360, 420)                                            # lower legs of someone sitting on the sofa
for x in (110, 250):
    d.line(s(x, 0, x, 340), fill=INK, width=34 * SS)
    d.rounded_rectangle(s(x - 60, 330, x + 70, 400), radius=30 * SS, fill=INK); d.rounded_rectangle(s(x - 48, 342, x + 58, 380), radius=18 * SS, fill=WHITE)
    d.rounded_rectangle(s(x - 48, 372, x + 58, 388), radius=6 * SS, fill=(200, 60, 60, 255))
save(im, "sit_legs.png")
print("netflix parts drawn")
