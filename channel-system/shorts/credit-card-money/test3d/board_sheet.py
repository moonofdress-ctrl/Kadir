"""The storyboard page: every board still with its script line under it. Usage: python -I board_sheet.py (from channel-system/shorts)"""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
SRC = os.path.join(EP, "build", "test3d", "board"); OUT = os.path.join(EP, "storyboard.jpg")
ROWS = [("1", "1  A bank hands you a credit card for free. Then it pays you to use it... so who's paying?"),
        ("2", "2  It starts at a register. You tap for a hundred-dollar jacket. Beep."),
        ("3", "3  The shop owner checks her screen. A hundred went in... about ninety-eight came out."),
        ("4", "4  Two dollars just slipped out the back door. That's the swipe fee."),
        ("5a", "5  They're not alone. American stores paid about $158 billion this way in 2025."),
        ("5b", "5  So she builds it into every price."),
        ("6", "6  The bank tosses a few cents back as points. Mystery solved... right? Wrong."),
        ("7", "7  One month, you don't pay the full bill. About twenty-two percent a year... on a jacket."),
        ("8", "8  That's who's paying. A trickle from every store... a flood from everyone carrying a balance."),
        ("9", "9  Next time you tap, watch the register. Somebody just paid.")]
TW, TH, CAP, COLS = 432, 768, 132, 5
B = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 21)
sh = Image.new("RGB", (TW * COLS, (TH + CAP) * 2), (16, 18, 28)); d = ImageDraw.Draw(sh)
for i, (fid, line) in enumerate(ROWS):
    x, y = (i % COLS) * TW, (i // COLS) * (TH + CAP)
    sh.paste(Image.open(os.path.join(SRC, fid + ".png")).convert("RGB").resize((TW - 8, TH - 8), Image.LANCZOS), (x + 4, y + 4))
    d.multiline_text((x + 14, y + TH + 8), "\n".join(textwrap.wrap(line, 36)), font=B, fill=(240, 240, 248), spacing=5)
sh.save(OUT, quality=90); print(OUT, sh.size)
