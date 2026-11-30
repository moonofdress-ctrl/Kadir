"""Lay the paced narration and the character's asides on one track, never shorter than 61.5 s.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/build_audio.py credit-card-money
In : audio/voice.wav, words.json, lines.json (from make.py pace), audio/asides_dylan.wav, asides_words.json
Out: audio/track_voice.wav, audio/timeline.json (line, word and aside times on the final clock)"""
import json, os, subprocess, sys
import numpy as np
ep = sys.argv[1]; au = os.path.join(ep, "audio"); SR = 48000
MIN_DUR = 61.6; LEAD = 0.3; TAIL = 1.5
ASIDES = [tuple(a) for a in json.load(open(os.path.join(au, "asides.json"), encoding="utf-8"))]   # after line, text, first word, last word (in asides_words.json)

def rd(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
def fade(x, n=int(0.012 * SR)):
    if len(x) > 2 * n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x

voice = rd(os.path.join(au, "voice.wav")); aside = rd(os.path.join(au, "asides_dylan.wav"))
words = json.load(open(os.path.join(au, "words.json"))); lines = json.load(open(os.path.join(au, "lines.json")))
aw = json.load(open(os.path.join(au, "asides_words.json")))
aside *= 0.9 * np.abs(voice).max() / max(1e-6, np.abs(aside).max())

def layout(gap):
    t = LEAD; out = []; L = []; W = []; A = []
    for i, ln in enumerate(lines):
        a, b = max(0, ln["start"] - 0.04), min(len(voice) / SR, ln["end"] + 0.1)
        out.append((t, fade(voice[int(a * SR):int(b * SR)].copy())))
        L.append({"line": ln["line"], "start": round(t + ln["start"] - a, 3), "end": round(t + ln["end"] - a, 3)})
        W += [{"w": w["w"], "s": round(t + w["s"] - a, 3), "e": round(t + w["e"] - a, 3), "line": ln["line"]} for w in words if ln["start"] - 0.01 <= w["s"] <= ln["end"]]
        t += b - a
        for after, text, w0, w1 in ASIDES:
            if after == ln["line"]:
                c0, c1 = max(0, aw[w0][1] - 0.06), min(len(aside) / SR, aw[w1][2] + 0.14)
                t += 0.1; out.append((t, fade(aside[int(c0 * SR):int(c1 * SR)].copy())))
                A.append({"after": after, "text": text, "start": round(t, 3), "end": round(t + c1 - c0, 3)}); t += c1 - c0
        t += gap
    return t - gap + TAIL, out, L, W, A

gap = 0.22
dur, out, L, W, A = layout(gap)
while dur < MIN_DUR: gap += 0.02; dur, out, L, W, A = layout(gap)
y = np.zeros(int(dur * SR) + 1, dtype=np.float32)
for t, seg in out: y[int(t * SR):int(t * SR) + len(seg)] += seg
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", os.path.join(au, "track_voice.wav")], input=y.tobytes(), check=True)
json.dump({"dur": round(dur, 3), "gap": round(gap, 2), "lines": L, "asides": A, "words": W}, open(os.path.join(au, "timeline.json"), "w"), indent=1)
print(f"TRACK {dur:.2f}s, gap between lines {gap:.2f}s")
for l in L: print(f"  line {l['line']}: {l['start']:6.2f} - {l['end']:6.2f}")
for a in A: print(f"  aside after {a['after']}: {a['start']:6.2f} - {a['end']:6.2f}  {a['text']}")
