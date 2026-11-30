"""Look for what the eye would catch, without watching: frozen stretches, sudden jumps inside a shot, long shots,
the picture's brightness per shot, and how loud the bed is against the voice.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/audit.py <episode> <mp4> [sheet.jpg]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
ep, mp4 = sys.argv[1], sys.argv[2]
ev = json.load(open(os.path.join(ep, "build", "test3d", "events.json")))
W, H = 90, 160
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16); n = len(fr)
top = fr[:, :int(H * 0.68)]                                           # leave the caption band out of the motion measure
d = np.abs(top[1:] - top[:-1]).mean(axis=(1, 2, 3)); lum = fr.mean(axis=(1, 2, 3))
print(f"frames {n}  ({n / 30:.2f} s)")
print("\nshots (length, mean motion, brightness, share of near-black pixels):")
for name, a, b in ev["shots"]:
    i, j = int(a * 30), min(n - 1, int(b * 30)); m = d[i + 1:j - 1].mean() if j - i > 3 else 0
    dark = (fr[i:j].max(axis=3) < 40).mean()
    flag = ("  LONG" if b - a > 4.5 else "") + ("  STILL" if m < 0.9 else "") + ("  DARK" if dark > 0.45 else "")
    print(f"  {name:14s} {b - a:5.2f}s  motion {m:5.2f}  lum {lum[i:j].mean():5.1f}  dark {dark:4.2f}{flag}")
print("\nfrozen stretches (motion < 0.35 for 0.8 s or more):")
run = 0
for k in range(len(d) + 1):
    if k < len(d) and d[k] < 0.35: run += 1
    else:
        if run >= 24: print(f"  {(k - run) / 30:6.2f} - {k / 30:6.2f}  ({run / 30:.1f} s)")
        run = 0
cuts = [int(round(c * 30)) for c in ev["cuts"]]
cs = [0] + sorted(ev["cuts"]) + [ev["dur"]]
print("\nlongest stretches without a cut:", ", ".join(f"{a:.1f}-{b:.1f} ({b - a:.1f}s)" for a, b in sorted(zip(cs, cs[1:]), key=lambda p: p[0] - p[1])[:5]))
print("\njumps inside a shot (motion 6x the neighbours, not at a cut):")
for k in range(3, len(d) - 3):
    if min(abs(k + 1 - c) for c in cuts) <= 2: continue
    nb = np.median(np.r_[d[k - 3:k], d[k + 1:k + 4]])
    if d[k] > 9 and d[k] > 6 * max(nb, 0.6): print(f"  {(k + 1) / 30:6.2f}  jump {d[k]:.1f} (around {nb:.1f})")
a = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(a, np.int16).astype(np.float32) / 32768
tl = json.load(open(os.path.join(ep, "audio", "timeline.json")))
sp = np.zeros(len(x), bool)
for l in tl["lines"]: sp[int(l["start"] * 16000):int(l["end"] * 16000)] = True
for s in tl.get("asides", []):
    if "start" in s: sp[int(s["start"] * 16000):int(s["end"] * 16000)] = True
db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)
print(f"\naudio: while speaking {db(x[sp]):.1f} dB, between lines {db(x[~sp]):.1f} dB, peak {20 * np.log10(np.abs(x).max()):.1f} dB")
if len(sys.argv) > 3:
    sh = ev["shots"]; cols = 6; rows = (len(sh) + cols - 1) // cols; tw = 300; th = tw * 16 // 9
    out = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0)); dr = ImageDraw.Draw(out)
    for q, (name, a, b) in enumerate(sh):
        t = a + (b - a) * 0.55
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-vf", f"scale={tw}:{th}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        import io
        out.paste(Image.open(io.BytesIO(p)), ((q % cols) * tw, (q // cols) * th)); dr.text(((q % cols) * tw + 6, (q // cols) * th + 6), f"{name} {b - a:.1f}s", fill=(255, 255, 0))
    out.save(sys.argv[3], quality=86)
