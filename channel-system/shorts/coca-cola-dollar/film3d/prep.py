"""Everything film.py needs before Blender starts: the drawn textures, the painted art, and a timeline.
Usage (from channel-system/shorts): python -I coca-cola-dollar/film3d/prep.py [--draft]
- textures: the shared heads, limbs and hero (credit-card-money/test3d/draw_*.py), the painted art in assets/art
  (compose_art.py), then this Short's own stand-ins (draw_parts.py)
- audio/timeline.json: the real one comes from build_audio.py once the voice exists. Until then (or with --draft)
  a DRAFT is written from the script at the pace of the other two Shorts, marked "draft": true, so shots can be blocked."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE); SHORTS = os.path.dirname(EP)
CC = os.path.join(SHORTS, "credit-card-money", "test3d"); TEX = os.path.join(EP, "build", "test3d", "tex")
os.makedirs(TEX, exist_ok=True)
def run(*a): subprocess.check_call([sys.executable, "-I", *a], cwd=SHORTS)
for f in ("draw_parts.py", "draw_board_parts.py", "draw_heads.py", "draw_hero.py"): run(os.path.join(CC, f), TEX)
run(os.path.join(CC, "compose_art.py"), EP)
run(os.path.join(HERE, "draw_parts.py"), TEX)

tl = os.path.join(EP, "audio", "timeline.json")
old = json.load(open(tl, encoding="utf-8")) if os.path.exists(tl) else None
if old is None or (old.get("draft") and True) or "--draft" in sys.argv:
    if old is not None and not old.get("draft") and "--draft" not in sys.argv: sys.exit(0)
    if old is not None and not old.get("draft"): print("a real timeline exists: not overwritten"); sys.exit(0)
    txt = open(os.path.join(EP, "script.md"), encoding="utf-8").read()
    lines = re.findall(r"^\d\. (.+)$", txt, re.M)[:9]
    WPS, GAP, LEAD, TAIL = 3.05, 0.3, 0.3, 1.5                         # the other two Shorts: about 3 words a second after pacing
    t = LEAD; L = []; W = []; A = []
    for i, ln in enumerate(lines, 1):
        aside = re.findall(r"\[(.*?)\]", ln); words = re.sub(r"\s*\[.*?\]", "", ln).split(); t0 = t
        for w in words:
            d = (0.16 + 0.045 * len(re.sub(r"\W", "", w))) * (3.3 / WPS) * 0.6
            W.append({"w": w, "s": round(t, 3), "e": round(t + d, 3), "line": i}); t += d
            if w.endswith("..."): t += 0.3
            elif w[-1] in ".?!": t += 0.22
            elif w[-1] == ",": t += 0.1
        L.append({"line": i, "start": round(t0, 3), "end": round(t, 3)})
        for a in aside:
            d = 0.5 + 0.2 * len(a.split()); A.append({"after": i, "text": a, "start": round(t + 0.1, 3), "end": round(t + 0.1 + d, 3)}); t += 0.1 + d
        t += GAP
    dur = max(61.6, t - GAP + TAIL)
    os.makedirs(os.path.dirname(tl), exist_ok=True)
    json.dump({"draft": True, "dur": round(dur, 3), "gap": GAP, "lines": L, "asides": A, "words": W}, open(tl, "w", encoding="utf-8"), indent=1)
    print(f"DRAFT timeline {dur:.1f}s: replace it with build_audio.py when the voice is in audio/")
print("prep done:", len(os.listdir(TEX)), "textures")
