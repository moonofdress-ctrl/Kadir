"""Mix voice + room tone + sound effects tied to the on-screen events of build.py -> audio/mix.wav.
Effects only where something visibly happens; room tone far below the voice; -14 LUFS for YouTube."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
AU = os.path.join(ROOT, "audio"); SFX = os.path.join(AU, "sfx")
L = {d["line"]: (d["start"], d["end"]) for d in json.load(open(os.path.join(AU, "lines.json")))}
fr = lambda line, frames: L[line][0] + frames / 30.0   # same offsets as build.py (in frames)

events = [  # (file, seconds, gain dB, max length s)
    ("pop", fr(1, 15), -14, 0.35),
    ("paper", fr(2, 8), -10, 0.6), ("pop", fr(2, 70), -16, 0.35),
    ("pop", fr(3, 25), -16, 0.35), ("pop", fr(3, 75), -16, 0.35), ("pop", fr(3, 150), -12, 0.35),
    ("pop", fr(4, 10), -16, 0.35),
    ("paper", fr(6, 40), -10, 0.6), ("pop", fr(6, 120), -14, 0.35),
    ("pop", fr(7, 20), -12, 0.35), ("pop", fr(7, 110), -14, 0.35),
    ("cash", fr(8, 10), -12, 2.2), ("pop", fr(8, 20), -16, 0.35),
    ("beep", fr(9, 60), -16, 0.25),
]
a, b = L[5]; step = ((b - a) * 30 - 20) // 5
# countdown: alternate two cuts of the beep and step the level down (Shotcraft S2: no identical repeats)
events += [("beep" if i % 2 == 0 else "beep_b", a + (10 + i * step) / 30.0, -16 - 1.5 * i, 0.18) for i in range(5)]

inputs = ["-i", os.path.join(AU, "voice_sterling.wav"), "-i", os.path.join(SFX, "room.mp3")]
parts = ["[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1[v]",
         "[1:a]aresample=48000,atrim=0:64,volume=-30dB,afade=t=in:d=1,afade=t=out:st=62.5:d=1[r]"]
for i, (f, t, g, mx) in enumerate(events):
    src, off = (f, 0.0) if f != "beep_b" else ("beep", 0.6)   # a second, slightly different slice of the beep file
    inputs += ["-i", os.path.join(SFX, src + ".mp3")]
    parts.append(f"[{i+2}:a]aresample=48000,atrim={off}:{off + mx},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, mx-0.08)}:d=0.08,volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[e{i}]")
mixin = "[v][r]" + "".join(f"[e{i}]" for i in range(len(events)))
parts.append(f"{mixin}amix=inputs={len(events)+2}:normalize=0,atrim=0:63.6,loudnorm=I=-14:TP=-1.5:LRA=9[out]")
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(parts), "-map", "[out]", "-ar", "48000", os.path.join(AU, "mix.wav")]
subprocess.run(cmd, check=True)
print("MIX_OK", len(events), "effects")
