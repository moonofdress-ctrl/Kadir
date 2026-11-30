"""Delete rendered frames in time ranges so the next `anim` run draws them again.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/drop_ranges.py <episode> 9.7-12.2 40-55.6 ..."""
import os, sys
d = os.path.join(sys.argv[1], "build", "test3d", "film", "frames"); n = 0
for r in sys.argv[2:]:
    a, b = (float(x) for x in r.split("-"))
    for fr in range(int(a * 30), int(b * 30) + 1):
        p = os.path.join(d, f"f{fr:04d}.png")
        if os.path.exists(p): os.remove(p); n += 1
print("dropped", n, "frames")
