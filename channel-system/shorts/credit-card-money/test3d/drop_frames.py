"""Delete the rendered frames of some shots so they render again. Usage: python -I drop_frames.py <episode> <shot-name-part> [...]"""
import json, os, sys
ep = sys.argv[1]; B = os.path.join(ep, "build", "test3d"); ev = json.load(open(os.path.join(B, "events.json"))); n = 0
for name, t0, t1 in ev["shots"]:
    if any(k in name for k in sys.argv[2:]):
        for fr in range(int(t0 * 30) - 1, int(t1 * 30) + 2):
            p = os.path.join(B, "film", "frames", f"f{fr:04d}.png")
            if os.path.exists(p): os.remove(p); n += 1
print("dropped", n, "frames")
