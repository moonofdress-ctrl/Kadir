"""Make the three sounds the library lacks, from nothing but maths: a soft whoosh for a cut, a low boom for a big number, a short tick.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/gen_sfx.py"""
import os, wave
import numpy as np
SR = 44100; OUT = os.path.join("library", "sfx"); rng = np.random.default_rng(3)
def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.8
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
def lowpass(x, k):                                                    # one-pole, k per sample
    y = np.zeros_like(x); a = 0.0
    for i in range(len(x)): a += k[i] * (x[i] - a); y[i] = a
    return y
n = int(SR * 0.34); t = np.arange(n) / SR; u = t / t[-1]
env = np.sin(np.pi * u) ** 2.2; k = 0.02 + 0.22 * np.sin(np.pi * u) ** 2
w = lowpass(rng.normal(0, 1, n), k); w = w - lowpass(w, np.full(n, 0.004))
save("whoosh", w * env)
n = int(SR * 0.9); t = np.arange(n) / SR
f = 46 + 60 * np.exp(-t * 18); ph = 2 * np.pi * np.cumsum(f) / SR
b = np.sin(ph) * np.exp(-t * 5.5) + 0.25 * lowpass(rng.normal(0, 1, n), np.full(n, 0.03)) * np.exp(-t * 22)
save("boom", b * np.minimum(1, t / 0.004))
n = int(SR * 0.05); t = np.arange(n) / SR
save("tick", np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90))
print("sfx written: whoosh, boom, tick")
