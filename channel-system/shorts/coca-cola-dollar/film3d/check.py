"""Render check stills at named moments of the film and put them on contact sheets (look first, never render "to see").
Usage (from channel-system/shorts): python -I coca-cola-dollar/film3d/check.py [scale%=30] [extra times, comma separated]
Moments are words of the voice track, so the same check works for the draft timeline and the real one."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE); SHORTS = os.path.dirname(EP)
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
W = json.load(open(os.path.join(EP, "audio", "timeline.json"), encoding="utf-8"))["words"]
def w(line, sub, d=0.0):
    hit = [x["s"] for x in W if x["line"] == line and sub.lower() in x["w"].lower()]
    return round((hit[0] if hit else 0) + d, 2)
MOMENTS = [0.6, 1.6, w(1, "one", 0.4), w(2, "pulled", 0.3), w(2, "drank", 0.5), w(3, "signed", -0.5), w(3, "end", 0.4), w(4, "slices", 0.9), w(4, "thousand", 0.6), w(5, "Best", 0.2), w(5, "Wrong", 0.25),
           w(6, "fixed", 0.6), w(6, "shot", 1.0), w(6, "court", 0.1), w(7, "read", 1.2), w(7, "Permanent", 0.3), w(8, "2010", -0.3), w(8, "twelve", 0.6), w(9, "Forever", 0.6), w(9, "door", 0.1), w(9, "truck", 1.0)]
scale = sys.argv[1] if len(sys.argv) > 1 else "30"
times = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else MOMENTS
d = os.path.join(EP, "build", "test3d", "film", "stills")
if os.path.isdir(d):
    for f in os.listdir(d): os.remove(os.path.join(d, f))
env = dict(os.environ, SHORT_EP=EP, FILM_RT="0", FILM_SAMPLES="8")
r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python", os.path.join(HERE, "film.py"), "--", "stills", ",".join(f"{t:.2f}" for t in times), scale],
                   cwd=SHORTS, env=env, capture_output=True, text=True, errors="replace")
bad = [l for l in (r.stdout + r.stderr).splitlines() if any(k in l for k in ("Error", "Traceback", "  File ", "FILM_DONE"))]
print("\n".join(bad[-12:]))
subprocess.run([sys.executable, "-I", os.path.join(HERE, "sheet.py"), EP], cwd=SHORTS)
