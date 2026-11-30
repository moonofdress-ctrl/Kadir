"""Make captions.ass from audio/words.json: short chunks (max 3 words), timed to the spoken words,
placed in the lower third, clear of the face, small but readable on a phone."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
words = json.load(open(os.path.join(ROOT, "audio", "words.json")))
# the aligner wrote numbers as digits; show them as the script does
fix = {"It's": "Its", "$1": "$1.5B", ".5": "", "billion.": "", "$17": "$17", "$45": "$45"}
merged = []
for w in words:  # the aligner splits "$1.5" into "$1" + ".5"
    if merged and w["w"].startswith(".") and merged[-1]["w"][-1:].isdigit():
        merged[-1] = {"w": merged[-1]["w"] + w["w"], "s": merged[-1]["s"], "e": w["e"]}
    else:
        merged.append(dict(w))
words = merged
chunks, cur = [], []
for w in words:
    t = w["w"]
    cur.append(w)
    end_sentence = t.endswith((".", "?", ","))
    if len(cur) == 3 or end_sentence:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

def ts(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,96,&H00FFFFFF,&H00FFFFFF,&H00201010,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
out = [head]
for i, c in enumerate(chunks):
    st = c[0]["s"]; en = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.3
    en = min(en, c[-1]["e"] + 0.35)
    txt = " ".join(w["w"] for w in c).replace("$1 .5 billion", "$1.5 billion").upper()
    out.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{txt}\n")
open(os.path.join(ROOT, "captions.ass"), "w", encoding="utf-8").write("".join(out))
print("chunks", len(chunks))
