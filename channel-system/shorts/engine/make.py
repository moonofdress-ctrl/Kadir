"""One command for a Cutout Billions Short.

  python -I engine/make.py <episode_dir> [steps] [--start S --end S]

Steps (default: all, in this order):
  align    faster_whisper word timings of the raw voice -> audio/words_raw.json, lines_raw.json
  pace     tighten pauses and speed the voice (shotlist "pace") -> audio/voice.wav, words.json, lines.json
  plan     resolve shotlist.json cues -> build/timeline.json, pacing and asset checks
  build    Blender scene from the timeline -> build/scene.blend
  sheet    one still per shot -> build/sheet.jpg (look at this before rendering)
  render   every frame (or --start/--end seconds) -> build/raw/
  finish   film finish (grade, halation, vignette, grain) -> build/frames/
  mix      voice + room tone + effects tied to the timeline -> audio/mix.wav
  captions word-timed captions -> build/captions.ass
  encode   -> renders/<slug>.mp4 (1080x1920, 30 fps)
The voice itself is made before this (Higgsfield, see the skill) and saved as the shotlist's "voice".
"""
import json, os, subprocess, sys, glob, re, shutil, time
import numpy as np

ENGINE = os.path.dirname(os.path.abspath(__file__)); LIB = None   # set from the episode: shorts/<slug> -> shorts/library
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
sys.path.insert(0, ENGINE)
import timeline as TLM

STEPS = ["align", "pace", "plan", "build", "sheet", "render", "finish", "mix", "captions", "encode"]


def sh(cmd, **kw):
    print(">", " ".join(str(c) for c in cmd)[:200]); subprocess.run(cmd, check=True, **kw)

def meta(ep): return json.load(open(os.path.join(ep, "shotlist.json"), encoding="utf-8"))
def jload(p): return json.load(open(p, encoding="utf-8"))
def jsave(o, p): json.dump(o, open(p, "w", encoding="utf-8"), indent=1)

def read_wav(path, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def write_wav(path, x, sr=48000, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-i", "-"]
    if af: cmd += ["-af", af]
    subprocess.run(cmd + ["-c:a", "pcm_s16le", path], input=x.astype(np.float32).tobytes(), check=True)


# ---------------- align ----------------
def script_lines(ep):
    t = open(os.path.join(ep, "script.md"), encoding="utf-8").read()
    return [m.group(1).strip() for m in re.finditer(r"^\d+\.\s+(.+)$", t, re.M)]

def step_align(ep):
    au = os.path.join(ep, "audio"); out = os.path.join(au, "words_raw.json")
    if os.path.exists(out) and "--force" not in sys.argv:
        print("align: words_raw.json exists (use --force to redo)"); return
    from faster_whisper import WhisperModel
    voice = os.path.join(ep, meta(ep)["voice"])
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    voice = read_wav(voice, 16000)   # decode with ffmpeg ourselves: faster_whisper's own decoder breaks on newer PyAV
    segs, _ = model.transcribe(voice, word_timestamps=True, initial_prompt=" ".join(script_lines(ep))[:800])
    words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
    jsave(words, out)
    # lines: the script has N numbered lines; split the words at the N-1 longest pauses after a sentence end
    n = len(script_lines(ep))
    gaps = [(words[i + 1]["s"] - words[i]["e"] + (1.0 if words[i]["w"][-1:] in ".?!" else 0), i) for i in range(len(words) - 1)]
    cut = sorted(i for _, i in sorted(gaps, reverse=True)[:n - 1])
    lines, a = [], 0
    for k, c in enumerate(cut + [len(words) - 1]):
        lines.append({"line": k + 1, "start": words[a]["s"], "end": words[c]["e"]}); a = c + 1
    jsave(lines, os.path.join(au, "lines_raw.json"))
    for L, txt in zip(lines, script_lines(ep)):
        got = " ".join(w["w"] for w in words if L["start"] <= w["s"] <= L["end"])
        print(f"  line {L['line']}: {got[:70]}  |  script: {txt[:40]}")


# ---------------- pace ----------------
def step_pace(ep):
    m = meta(ep); p = m.get("pace", {}); speed = p.get("speed", 1.0); gap = p.get("max_gap", 0.3)
    au = os.path.join(ep, "audio")
    for a, b in (("words.json", "words_raw.json"), ("lines.json", "lines_raw.json")):
        if not os.path.exists(os.path.join(au, b)): shutil.copy(os.path.join(au, a), os.path.join(au, b))
    words = jload(os.path.join(au, "words_raw.json")); lines = jload(os.path.join(au, "lines_raw.json"))
    sr = 48000; x = read_wav(os.path.join(ep, m["voice"]), sr)
    cuts = []   # (start, end) seconds removed from the raw voice
    if words[0]["s"] > 0.15: cuts.append((0.0, words[0]["s"] - 0.1))
    for a, b in zip(words, words[1:]):
        g = b["s"] - a["e"]
        if g > gap: cuts.append((a["e"] + gap * 0.55, b["s"] - gap * 0.45))
    keep, pos, xf = [], 0, int(0.012 * sr)
    for c0, c1 in cuts:
        i0, i1 = int(c0 * sr), int(c1 * sr)
        keep.append(x[pos:i0]); pos = i1
    keep.append(x[pos:])
    y = keep[0]
    for seg in keep[1:]:   # short crossfade at each join, no clicks
        if len(y) > xf and len(seg) > xf:
            r = np.linspace(0, 1, xf, dtype=np.float32)
            y = np.concatenate([y[:-xf], y[-xf:] * (1 - r) + seg[:xf] * r, seg[xf:]])
        else:
            y = np.concatenate([y, seg])
    def T(t):
        rem = sum(min(c1, max(c0, t)) - c0 for c0, c1 in cuts)
        return round((t - rem) / speed, 3)
    write_wav(os.path.join(au, "voice.wav"), y, sr, af=f"atempo={speed}" if speed != 1 else None)
    jsave([{"w": w["w"], "s": T(w["s"]), "e": T(w["e"])} for w in words], os.path.join(au, "words.json"))
    jsave([{"line": l["line"], "start": T(l["start"]), "end": T(l["end"])} for l in lines], os.path.join(au, "lines.json"))
    n = len(words); dur = len(y) / sr / speed
    print(f"PACE {len(x)/sr:.1f}s -> {dur:.1f}s ({n / (words[-1]['e'] - words[0]['s']):.2f} -> {n / dur:.2f} words/s), {len(cuts)} pauses trimmed")


# ---------------- plan / build / stills / render ----------------
def step_plan(ep):
    tl = TLM.resolve(ep); probs, warns = TLM.check(tl, LIB)
    for w in warns: print("WARN", w)
    for p in probs: print("ERROR", p)
    print(f"PLAN {len(tl['shots'])} shots, {tl['total']:.1f}s, average shot {tl['total']/len(tl['shots']):.2f}s")
    if probs: sys.exit(1)

def blender(*args):
    r = subprocess.run([BLENDER, "--background", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = r.stdout + r.stderr
    errs = [l for l in out.splitlines() if "Error" in l or "Traceback" in l or l.startswith("  File")]
    if errs: print("\n".join(errs[-15:]))
    return out

def step_build(ep):
    out = blender("--factory-startup", "--python", os.path.join(ENGINE, "build.py"), "--", ep)
    ok = [l for l in out.splitlines() if l.startswith("BUILD_OK")]
    print(ok[0] if ok else out[-3000:]);
    if not ok: sys.exit(1)

def step_sheet(ep, times=None):
    tl = jload(os.path.join(ep, "build", "timeline.json"))
    if times is None:
        times = [s["t0"] + 0.62 * (s["t1"] - s["t0"]) for s in tl["shots"]]
    d = os.path.join(ep, "build", "stills"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    frames = ",".join(str(TLM.F(t)) for t in times)
    blender(os.path.join(ep, "build", "scene.blend"), "--python", os.path.join(ENGINE, "stills.py"), "--", d, frames, "50")
    from PIL import Image, ImageDraw
    ims = sorted(glob.glob(os.path.join(d, "*.jpg")))
    W, H = 270, 480; cols = 8; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * (H + 22)), (20, 20, 24)); dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(ims):
        im = Image.open(p).resize((W, H)); x, y = i % cols * W, i // cols * (H + 22)
        sheet.paste(im, (x, y)); f = int(os.path.basename(p)[2:6])
        dr.text((x + 4, y + H + 4), f"#{i+1}  {(f-1)/30:.1f}s", fill=(255, 255, 255))
    out = os.path.join(ep, "build", "sheet.jpg"); sheet.save(out, quality=85); print("SHEET", out)

def step_render(ep, start=None, end=None):
    tl = jload(os.path.join(ep, "build", "timeline.json"))
    f0 = TLM.F(start) if start is not None else 1; f1 = TLM.F(end) if end is not None else tl["frames"]
    raw = os.path.join(ep, "build", "raw"); os.makedirs(raw, exist_ok=True)
    t = time.time()
    blender(os.path.join(ep, "build", "scene.blend"), "--render-output", os.path.join(raw, "f_####"),
            "--render-format", "JPEG", "-s", str(f0), "-e", str(f1), "-a")
    print(f"RENDER frames {f0}-{f1} in {time.time()-t:.0f}s")

def step_finish(ep):
    sh([sys.executable, "-I", os.path.join(ENGINE, "finish.py"), os.path.join(ep, "build", "raw"), os.path.join(ep, "build", "frames")])


# ---------------- mix ----------------
def sfx_path(ep, name):
    for p in (os.path.join(ep, "audio", "sfx", name + ".mp3"), os.path.join(LIB, "sfx", name + ".mp3")):
        if os.path.exists(p): return p
    return None

def step_mix(ep):
    tl = jload(os.path.join(ep, "build", "timeline.json")); m = tl["meta"]
    ev = []   # (name, t, gain, len, offset)
    for s in tl["shots"]:
        if s.get("in") == "whip" and sfx_path(ep, "whoosh"): ev.append(("whoosh", s["t0"] - 0.08, -15, 0.5, 0))
        for p in s.get("props", []): ev.append((p.get("sfx", "pop"), p["t"], p.get("gain", -14), p.get("len", 0.35), 0))
        for w in s.get("words", []) + s.get("screen", []): ev.append((w.get("sfx", "pop"), w["t"], -17, 0.3, 0))
        for st in s.get("steps", []):
            for k, x in enumerate(st["items"]): ev.append((st.get("sfx", "beep"), x["t"], -16 - 1.2 * k, 0.18, 0.6 * (k % 2)))
        for a in s.get("accents", []):
            if a.get("sfx"): ev.append((a["sfx"], a["t"], a.get("gain", -14), a.get("len", 0.4), 0))
        for x in s.get("sfx", []): ev.append((x["file"], x["t"], x.get("gain", -12), x.get("len", 1.0), x.get("offset", 0)))
    ev.sort(key=lambda e: e[1]); kept = []
    for e in ev:   # no machine-gun pops: drop an automatic pop that lands within 0.22 s of another effect
        if kept and e[0] == "pop" and e[1] - kept[-1][1] < 0.22: continue
        if sfx_path(ep, e[0]): kept.append(e)
    total = tl["total"]
    voice = os.path.join(ep, "audio", "voice.wav")
    inputs = ["-i", voice]; parts = ["[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1[v]"]; mixin = "[v]"; n = 1
    bed = sfx_path(ep, m.get("bed", "room"))
    if bed:
        inputs += ["-stream_loop", "-1", "-i", bed]
        parts.append(f"[1:a]aresample=48000,atrim=0:{total+1},volume=-30dB,afade=t=in:d=1,afade=t=out:st={total-1}:d=1[r]"); mixin += "[r]"; n = 2
    for i, (f, t, g, ln, off) in enumerate(kept):
        g = g + ((i * 7) % 5 - 2) * 0.6   # slight level variety: no identical repeats
        inputs += ["-i", sfx_path(ep, f)]
        parts.append(f"[{n}:a]aresample=48000,atrim={off}:{off+ln},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, ln-0.08)}:d=0.08,"
                     f"volume={g:.1f}dB,adelay={int(max(0,t)*1000)}|{int(max(0,t)*1000)}[e{i}]")
        mixin += f"[e{i}]"; n += 1
    parts.append(f"{mixin}amix=inputs={n}:normalize=0,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
    fc = os.path.join(ep, "build", "mix_filter.txt"); open(fc, "w").write(";".join(parts))
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", fc, "-map", "[out]", "-ar", "48000", os.path.join(ep, "audio", "mix.wav")])
    print("MIX", len(kept), "effects")


# ---------------- captions ----------------
def step_captions(ep):
    tl = jload(os.path.join(ep, "build", "timeline.json")); fix = tl["meta"].get("caption_fix", {})
    merged = []
    for w in tl["words"]:   # the aligner splits "$1.5" into "$1" + ".5"
        if merged and w["w"].startswith(".") and merged[-1]["w"][-1:].isdigit():
            merged[-1] = {"w": merged[-1]["w"] + w["w"], "s": merged[-1]["s"], "e": w["e"]}
        else:
            merged.append(dict(w))
    chunks, cur = [], []
    for w in merged:
        cur.append(w)
        if len(cur) == 3 or w["w"].endswith((".", "?", ",", "!")) or sum(len(x["w"]) for x in cur) > 14:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    def ts(s): return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
    out = ["""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,96,&H00FFFFFF,&H00FFFFFF,&H00201010,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""]
    for i, c in enumerate(chunks):
        st = c[0]["s"]; en = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.3
        en = min(en, c[-1]["e"] + 0.35)
        txt = " ".join(w["w"] for w in c)
        for a, b in fix.items(): txt = txt.replace(a, b)
        txt = txt.upper().strip(" ,")
        if txt: out.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,{{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}}{txt}\n")
    open(os.path.join(ep, "build", "captions.ass"), "w", encoding="utf-8").write("".join(out).replace(",Cap,,0,0,0,{", ",Cap,,0,0,0,,{"))
    print("CAPTIONS", len(chunks), "chunks")


def step_encode(ep):
    slug = os.path.basename(os.path.normpath(ep)); os.makedirs(os.path.join(ep, "renders"), exist_ok=True)
    out = os.path.join("renders", slug + ".mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", "build/frames/f_%04d.jpg", "-i", "audio/mix.wav",
        "-vf", "ass=build/captions.ass", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], cwd=ep)
    print("ENCODED", os.path.join(ep, out))


if __name__ == "__main__":
    a = sys.argv[1:]; ep = os.path.abspath(a[0])
    LIB = os.environ.get("SHORTS_LIBRARY") or os.path.join(os.path.dirname(ep), "library")
    opt = lambda k: float(a[a.index(k) + 1]) if k in a else None
    steps = [s for s in a[1:] if s in STEPS] or STEPS
    for s in steps:
        print(f"== {s}")
        if s == "render": step_render(ep, opt("--start"), opt("--end"))
        elif s == "sheet" and "--t" in a: step_sheet(ep, [float(x) for x in a[a.index("--t") + 1].split(",")])
        else: globals()["step_" + s](ep)
    print("MAKE_DONE", " ".join(steps))
