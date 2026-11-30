"""Finish the film: vignette, dips at the hidden cuts, one small caption, sound mix, MP4.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/film_post.py credit-card-money [frames_dir_name] [out_name]
Needs build/test3d/events.json (film.py -- events) and audio/timeline.json + track_voice.wav (build_audio.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
ep = sys.argv[1]; B = os.path.join(ep, "build", "test3d"); frames_name = sys.argv[2] if len(sys.argv) > 2 else "frames"
SRC = os.path.join(B, "film", frames_name); DST = os.path.join(B, "film", "post_" + frames_name); os.makedirs(DST, exist_ok=True)
OUT = os.path.join(ep, "renders", (sys.argv[3] if len(sys.argv) > 3 else "credit-card-money") + ".mp4"); os.makedirs(os.path.dirname(OUT), exist_ok=True)
LIB = os.path.join(os.path.dirname(os.path.abspath(ep)), "library", "sfx")
TL = json.load(open(os.path.join(ep, "audio", "timeline.json"))); EV = json.load(open(os.path.join(B, "events.json")))
FPS = 30; DUR = TL["dur"]

# ---------------- captions ----------------
def chunks():
    out = []
    for ln in TL["lines"]:
        ws = []
        for w in [w for w in TL["words"] if w["line"] == ln["line"]]:
            if w["w"].startswith("-") and ws: ws[-1] = dict(ws[-1], w=ws[-1]["w"] + w["w"], e=w["e"])
            else: ws.append(dict(w))
        cur = []
        for w in ws:
            cur.append(w); txt = " ".join(x["w"] for x in cur)
            if len(cur) >= 4 or len(txt) >= 15 or re.search(r"[.?!,]$|\.\.\.$", w["w"]):
                out.append([cur[0]["s"], cur[-1]["e"], txt.upper(), "n"]); cur = []
        if cur: out.append([cur[0]["s"], cur[-1]["e"], " ".join(x["w"] for x in cur).upper(), "n"])
    for a in TL["asides"]:
        ws = a["text"].split(); n = -(-len(ws) // 3); d = (a["end"] - a["start"]) / n
        for i in range(n): out.append([a["start"] + i * d, a["start"] + (i + 1) * d, " ".join(ws[i * 3:(i + 1) * 3]).upper(), "a"])
    merged = []                                                         # no one-word orphan such as "FEE," on its own
    for c in out:
        p = merged[-1] if merged else None
        if p and c[3] == p[3] == "n" and " " not in c[2] and c[0] - p[1] < 0.5 and len(p[2]) + len(c[2]) <= 23 and not re.search(r"[.?!]$", p[2]): p[1] = c[1]; p[2] += " " + c[2]
        else: merged.append(c)
    out = merged; out.sort(key=lambda c: c[0])
    for c, nx in zip(out, out[1:] + [[DUR, 0, "", ""]]):
        c[1] = min(max(c[1] + 0.25, c[0] + 0.45), nx[0])
        cut = next((x for x in EV["cuts"] if c[0] + 0.3 < x < c[1]), None)   # an aside does not hang over into the next scene
        if cut and c[3] == "a": c[1] = cut
    return out
CAPS = chunks()
KEY = re.compile(os.environ.get("FILM_KEYWORDS") or r"\d|BILLION|MILLION|HUNDRED|DOLLAR|PERCENT|NINETY|EIGHT|TWENTY|FIFTY|SIXTY|SEVENTEEN|CENTS|FREE")   # another Short sets FILM_KEYWORDS
PUNCH = [ts for name, ts in EV["sfx"] if name in ("pop", "boom")]
FONT = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 60)
def scale_im(im):
    return im if im.size == (1080, 1920) else im.resize((1080, 1920), Image.LANCZOS)
W, H = 1080, 1920
m = Image.new("L", (W // 8, H // 8), 0); ImageDraw.Draw(m).ellipse((-W // 40, -H // 60, W // 8 + W // 40, H // 8 + H // 60), fill=255)
VMASK = m.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR).point(lambda v: int(140 + v * 115 / 255)); DARK = Image.new("RGB", (W, H), (4, 6, 16))
BLACK = Image.new("RGB", (W, H), (0, 0, 0))
_rng = np.random.default_rng(7); GRAIN = [(_rng.normal(0, 3.2, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)[:, :, None]).astype(np.int16) for _ in range(6)]
def grade(im, n):
    """The film look: a glow round the bright things, a little more contrast and colour, cool shadows, fine grain."""
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    glow = small.point(lambda v: 0 if v < 178 else min(255, int((v - 178) * 3.0))).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    im = ImageChops.screen(im, glow.point(lambda v: int(v * 0.5)))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.1)
    a = np.asarray(im, dtype=np.int16); lum = a.mean(axis=2, keepdims=True)
    cool = ((255 - lum) / 255.0) ** 2                                   # shadows lean blue, highlights stay warm
    a = a + GRAIN[n % len(GRAIN)] + (cool * np.array([-5, 0, 9])).astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")

frames = sorted(f for f in os.listdir(SRC) if f.endswith(".png"))
n0 = int(frames[0][1:5])
for f in frames:
    dst = os.path.join(DST, f[:-4] + ".jpg")
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(os.path.join(SRC, f)): continue
    t = int(f[1:5]) / FPS; im = scale_im(Image.open(os.path.join(SRC, f)).convert("RGB")); im = grade(im, int(f[1:5])); im = Image.composite(im, DARK, VMASK)
    for cut in EV["dips"]:                                              # a quick dip to black hides the set change
        d = abs(t + 0.5 / FPS - cut)
        if d < 0.14: im = Image.blend(BLACK, im, min(1.0, d / 0.14) ** 1.5)
    z = 1 + 0.035 * max([math.exp(-(t - tp) / 0.1) for tp in PUNCH if 0 <= t - tp < 0.45] or [0])   # a small push-in on the money word
    if z > 1.002:
        cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    c = next((c for c in CAPS if c[0] <= t < c[1]), None)
    if c:
        pop = min(1.0, (t - c[0]) / 0.09); d = ImageDraw.Draw(im); y = 1420 + int(12 * (1 - pop))
        d.text((W // 2, y), c[2], font=FONT, anchor="mm", fill=(255, 255, 255) if c[3] == "n" else (255, 214, 64), stroke_width=9, stroke_fill=(10, 12, 30))
        if c[3] == "n":                                                 # the number in the line is green
            x0 = W / 2 - FONT.getlength(c[2]) / 2; ws = c[2].split(" ")
            for i, w in enumerate(ws):
                if KEY.search(w): d.text((x0 + FONT.getlength(" ".join(ws[:i]) + (" " if i else "")), y), w, font=FONT, anchor="lm", fill=(130, 255, 150), stroke_width=9, stroke_fill=(10, 12, 30))
    im.save(dst, quality=95, subsampling=0)
print("frames:", len(frames), "captions:", len(CAPS))

# ---------------- sound ----------------
t0 = n0 / FPS; dur = len(frames) / FPS
inputs = ["-i", os.path.join(ep, "audio", "track_voice.wav"), "-stream_loop", "-1", "-i", os.path.join(LIB, "room.mp3")]
parts = [f"[1:a]atrim=start={t0}:duration={dur},asetpts=PTS-STARTPTS,volume=1.0,asplit=2[v][vk]", f"[2:a]atrim=duration={dur},volume=0.10[r]"]; mix = "[v][r]"; n = 3   # input 0 is the picture
BED = os.path.join(os.path.dirname(LIB), "music", "bed.wav")      # optional music bed, well under the voice
if os.path.exists(BED) and "--no-music" not in sys.argv:
    inputs += ["-stream_loop", "-1", "-i", BED]; parts.append(f"[{n}:a]atrim=duration={dur},volume=0.12,afade=t=in:d=0.6,afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5[m0]"); parts.append("[m0][vk]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=450[m]"); mix += "[m]"; n += 1
else: parts.append("[vk]anullsink")
VOL = {"beep": 0.5, "cash": 0.45, "pop": 0.4, "paper": 0.5, "whoosh": 0.22, "boom": 0.6}
SFX = list(EV["sfx"]) + [["whoosh", c - 0.12] for c in EV["cuts"] if all(abs(c - d) > 0.2 for d in EV["dips"])]   # every plain cut gets a soft whoosh
for name, ts in SFX:
    p = next((q for q in (os.path.join(LIB, name + e) for e in (".mp3", ".wav")) if os.path.exists(q)), None)
    if not p or not (t0 <= ts < t0 + dur): continue
    inputs += ["-i", p]; parts.append(f"[{n}:a]volume={VOL.get(name, 0.4)},adelay={int((ts - t0) * 1000)}:all=1[s{n}]"); mix += f"[s{n}]"; n += 1
parts.append(f"{mix}amix=inputs={n - 1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(n0), "-i", os.path.join(DST, "f%04d.jpg")] + inputs +
                      ["-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow",
                       "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", OUT])
print(OUT)
