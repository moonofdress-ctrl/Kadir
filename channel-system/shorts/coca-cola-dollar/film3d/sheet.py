"""Contact sheets of the stills film.py wrote, with each still's time. Usage: python -I coca-cola-dollar/film3d/sheet.py coca-cola-dollar [per_sheet=21]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ep = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 21
d = os.path.join(ep, "build", "test3d", "film", "stills"); fs = sorted(f for f in os.listdir(d) if f.startswith("t") and f.endswith(".png"))
F = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22); W, H, C = 252, 448, 7
for k in range(0, len(fs), n):
    part = fs[k:k + n]; sh = Image.new("RGB", (C * W, -(-len(part) // C) * H), (20, 20, 30))
    for i, f in enumerate(part):
        im = Image.open(os.path.join(d, f)).convert("RGB").resize((W - 4, H - 4)); sh.paste(im, (i % C * W + 2, i // C * H + 2))
        ImageDraw.Draw(sh).text((i % C * W + 8, i // C * H + 6), f[1:-4], fill=(255, 255, 0), font=F, stroke_width=3, stroke_fill=(0, 0, 0))
    out = os.path.join(ep, "build", f"sheet_{k // n + 1}.jpg"); sh.save(out, quality=82); print(out)
