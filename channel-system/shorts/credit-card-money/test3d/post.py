"""Finish the test frames: a soft vignette, one small caption low in the frame, then an MP4.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/post.py
Caption times are estimates at about 3.2 words a second: there is no voice in this test."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
SRC = os.path.join(EP, "build", "test3d", "frames"); DST = os.path.join(EP, "build", "test3d", "post")
OUT = os.path.join(EP, "renders", "credit-card-test3d.mp4")
os.makedirs(DST, exist_ok=True); os.makedirs(os.path.dirname(OUT), exist_ok=True)
FPS = 30; W, H = 1080, 1920
CAPS = [(0.05, "A BANK HANDS YOU"), (0.95, "A CREDIT CARD"), (1.75, "FOR FREE."), (2.7, "THEN IT PAYS YOU"), (3.7, "TO USE IT."),
        (4.7, "BANKS DON'T GIVE"), (5.5, "MONEY AWAY..."), (6.4, "SO WHO'S PAYING?"), (7.55, "YOU SEE, IT STARTS"), (8.5, "AT A REGISTER."),
        (9.3, "YOU TAP FOR A"), (10.0, "HUNDRED-DOLLAR JACKET.")]
FONT = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 58)

def vignette():
    m = Image.new("L", (W // 8, H // 8), 0); d = ImageDraw.Draw(m)
    d.ellipse((-W // 40, -H // 60, W // 8 + W // 40, H // 8 + H // 60), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR)
    dark = Image.new("RGB", (W, H), (4, 6, 16))
    return dark, m.point(lambda v: int(150 + v * 105 / 255))
DARK, VMASK = vignette()

def caption(t):
    cur = None
    for i, (t0, s) in enumerate(CAPS):
        t1 = CAPS[i + 1][0] if i + 1 < len(CAPS) else 11.0
        if t0 <= t < t1: cur = (t0, s)
    return cur

frames = sorted(f for f in os.listdir(SRC) if f.endswith(".png"))
for f in frames:
    n = int(f[1:5]); t = n / FPS
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    im = Image.composite(im, DARK, VMASK)
    c = caption(t)
    if c:
        t0, s = c; d = ImageDraw.Draw(im)
        pop = min(1.0, (t - t0) / 0.1); y = 1410 + int(14 * (1 - pop))
        d.text((W // 2, y), s, font=FONT, anchor="mm", fill=(255, 255, 255), stroke_width=9, stroke_fill=(10, 12, 30))
    im.save(os.path.join(DST, f), compress_level=1)
print("frames:", len(frames))
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(int(frames[0][1:5])),
                       "-i", os.path.join(DST, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", OUT])
print(OUT)
