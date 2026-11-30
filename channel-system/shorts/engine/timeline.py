"""Resolve an episode's shotlist.json against the voice's word timings -> build/timeline.json.

Pure Python (no Blender). The builder, the mixer and the checker all read the same timeline, so a new
voice take re-times pictures, sound effects and captions together.

Cue syntax (any "at" / "until" field):
  3 (a JSON number) line 3 starts; "325" (a string) is the spoken word 325
            "3:cancel"    the first word "cancel" in line 3
  "3:one#2"    the 2nd "one" in line 3  "money"       the first "money" at/after the shot start
  "+0.6"       0.6 s after the shot start (or after the parent cue)    "end"   the shot's end
"""
import json, os, re, sys

FPS = 30
LEAD = 0.20      # cut this long before the cue word (the eye arrives just before the ear)
POP_LEAD = 0.05  # words and props land just before their word


def norm(w):
    return re.sub(r"[^a-z0-9$]", "", w.lower())


class Clock:
    def __init__(self, words, lines):
        self.words = words
        self.lines = {d["line"]: (d["start"], d["end"]) for d in lines}
        self.end = max(w["e"] for w in words)

    def word_in(self, word, t0, t1=1e9, nth=1):
        n = norm(word); hit = 0
        for w in self.words:
            if w["s"] + 1e-3 >= t0 and w["s"] < t1 and (norm(w["w"]) == n or norm(w["w"]).startswith(n) and len(n) >= 4):
                hit += 1
                if hit == nth:
                    return w["s"]
        raise KeyError(f"cue word '{word}' (#{nth}) not found after {t0:.2f}s")

    def cue(self, spec, base=0.0, shot_end=None):
        if spec is None:
            return None
        if isinstance(spec, (int, float)) and not isinstance(spec, bool):
            return self.lines[int(spec)][0]
        s = str(spec).strip()
        if s == "end":
            return shot_end
        if s.startswith("+"):
            return base + float(s[1:])
        if s.endswith("s") and re.fullmatch(r"[\d.]+s", s):
            return float(s[:-1])
        nth = 1
        if "#" in s:
            s, k = s.split("#"); nth = int(k)
        if ":" in s:
            ln, w = s.split(":", 1); a, b = self.lines[int(ln)]
            return self.word_in(w, a - 0.05, b + 0.05, nth)
        return self.word_in(s, base - 0.05, 1e9, nth)


def F(t):
    return int(round(t * FPS)) + 1


def resolve(ep):
    sl = json.load(open(os.path.join(ep, "shotlist.json"), encoding="utf-8"))
    au = os.path.join(ep, "audio")
    words = json.load(open(os.path.join(au, "words.json"), encoding="utf-8"))
    lines = json.load(open(os.path.join(au, "lines.json"), encoding="utf-8"))
    ck = Clock(words, lines)
    total = ck.end + sl.get("tail", 0.6)
    shots = sl["shots"]
    starts = []
    for i, sh in enumerate(shots):
        t = 0.0 if i == 0 else ck.cue(sh["at"], starts[-1]) - LEAD
        starts.append(max(t, starts[-1] + 0.3) if starts else 0.0)
    out = []
    for i, sh in enumerate(shots):
        t0 = starts[i]; t1 = starts[i + 1] if i + 1 < len(shots) else total
        r = dict(sh); r["t0"] = t0; r["t1"] = t1; r["f0"] = F(t0); r["f1"] = F(t1) - 1
        def c(spec, base=None, lead=POP_LEAD):
            if spec is None: return None
            v = ck.cue(spec, t0 if base is None else base, t1)
            return v if (isinstance(spec, str) and (spec.startswith("+") or spec == "end")) else v - lead
        for key in ("words", "props", "screen", "acts", "sfx", "accents", "steps"):
            items = []
            for it in sh.get(key, []):
                it = dict(it)
                a = c(it.get("at", "+0.25")) if key != "acts" else c(it.get("at"), lead=0.08)
                it["t"] = max(t0, a)
                if "until" in it:
                    it["t_end"] = min(t1, c(it["until"], lead=0.0))
                else:
                    it["t_end"] = t1
                if key == "steps":   # evenly spaced texts between at and until
                    n = len(it["texts"]); span = (it["t_end"] - it["t"]) / n
                    it["items"] = [{"text": tx, "t": it["t"] + k * span, "t_end": it["t"] + (k + 1) * span - 1 / FPS}
                                   for k, tx in enumerate(it["texts"])]
                items.append(it)
            r[key] = items
        out.append(r)
    stress = [w["s"] for w in words if any(ch.isdigit() for ch in w["w"]) or len(norm(w["w"])) >= 7]
    tl = {"fps": FPS, "total": total, "frames": F(total), "shots": out, "stress": stress,
          "words": words, "lines": lines, "meta": {k: v for k, v in sl.items() if k != "shots"}}
    os.makedirs(os.path.join(ep, "build"), exist_ok=True)
    json.dump(tl, open(os.path.join(ep, "build", "timeline.json"), "w", encoding="utf-8"), indent=1)
    return tl


def check(tl, lib):
    """Pacing and asset checks. Returns a list of problems (strings); empty means fine."""
    probs, warn = [], []
    chars = {d: json.load(open(os.path.join(lib, "characters", d, "char.json"), encoding="utf-8"))
             for d in os.listdir(os.path.join(lib, "characters"))}
    sets = json.load(open(os.path.join(lib, "sets", "sets.json"), encoding="utf-8"))
    for i, s in enumerate(tl["shots"]):
        d = s["t1"] - s["t0"]; tag = f"shot {i+1} ({s['t0']:.1f}s)"
        if s["set"] not in sets: probs.append(f"{tag}: unknown set '{s['set']}'")
        if d < 0.9: warn.append(f"{tag}: only {d:.2f}s long")
        if d > 4.5: warn.append(f"{tag}: {d:.1f}s without a cut (aim for 1.5-3.5s)")
        for ch in s.get("chars", []) + ([s["char"]] if "char" in s else []):
            cd = chars.get(ch["who"])
            if not cd: probs.append(f"{tag}: unknown character '{ch['who']}'"); continue
            for a in [ch] + [x for x in s.get("acts", []) if x.get("who", ch["who"]) == ch["who"]]:
                if a.get("pose") and a["pose"] not in cd["poses"]: probs.append(f"{tag}: {ch['who']} has no pose '{a['pose']}'")
                if a.get("face") and a["face"] not in cd["faces"]: probs.append(f"{tag}: {ch['who']} has no face '{a['face']}'")
        first = min([x["t"] for x in s.get("words", []) + s.get("screen", []) + s.get("props", []) + s.get("steps", [])]
                    + [s["t0"] if (s.get("char") or s.get("chars")) else 1e9])
        if first - s["t0"] > (0.3 if i == 0 else 0.6):
            warn.append(f"{tag}: nothing to read or watch for the first {first - s['t0']:.1f}s (empty set; the hook frame must carry text)")
        for w in s.get("words", []) + s.get("screen", []):
            if w["t_end"] - w["t"] < 1.0: warn.append(f"{tag}: text '{w['text'][:20]}' shows only {w['t_end']-w['t']:.2f}s (hold key info 1s)")
    return probs, warn


if __name__ == "__main__":
    ep = sys.argv[1]
    tl = resolve(ep)
    lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "library")
    p, w = check(tl, lib)
    for x in w: print("WARN", x)
    for x in p: print("ERROR", x)
    print(f"TIMELINE {len(tl['shots'])} shots, {tl['total']:.1f}s, avg shot {tl['total']/len(tl['shots']):.2f}s")
    sys.exit(1 if p else 0)
