"""One contact sheet of stills. Usage: python -I sheet.py <stills_dir> <out.jpg> [tile_width] [columns] [first] [count]"""
import os, sys
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]; tw = int(sys.argv[3]) if len(sys.argv) > 3 else 330
fs = sorted(f for f in os.listdir(src) if f.endswith(".png"))
if len(sys.argv) > 5: fs = fs[int(sys.argv[5]):int(sys.argv[5]) + int(sys.argv[6])]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else len(fs); rows = -(-len(fs) // cols)
th = tw * 16 // 9; sh = Image.new("RGB", (tw * cols, th * rows), (0, 0, 0)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    x, y = (i % cols) * tw, (i // cols) * th
    sh.paste(Image.open(os.path.join(src, f)).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
    d.rectangle((x, y, x + 46, y + 13), fill=(0, 0, 0)); d.text((x + 3, y + 1), f[1:-4], fill=(255, 255, 0))
sh.save(out, quality=88); print(out, sh.size)
