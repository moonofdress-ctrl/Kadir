"""Split the one-take voice into the script's lines by matching each line's last word, not by pause length.
Usage (from channel-system/shorts): python -I credit-card-money/test3d/fix_lines.py credit-card-money"""
import json, os, re, sys
ep = sys.argv[1]; au = os.path.join(ep, "audio")
txt = open(os.path.join(ep, "script.md"), encoding="utf-8").read()
lines = [re.sub(r"\[[^\]]*\]", "", m.group(1)).strip() for m in re.finditer(r"^\d+\.\s+(.+)$", txt, re.M)]
words = json.load(open(os.path.join(au, "words_raw.json"), encoding="utf-8"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
out, a = [], 0
for k, line in enumerate(lines):
    toks = line.split(); last = norm(toks[-1]); lo = a + max(1, int(len(toks) * 0.6))
    c = next((i for i in range(lo, len(words)) if norm(words[i]["w"]) == last), None)
    if c is None or k == len(lines) - 1: c = len(words) - 1 if k == len(lines) - 1 else lo + len(toks) - 1
    out.append({"line": k + 1, "start": words[a]["s"], "end": words[c]["e"]})
    print(f"line {k + 1}: {words[a]['s']:6.2f}-{words[c]['e']:6.2f}  {' '.join(w['w'] for w in words[a:c + 1])[:90]}")
    a = c + 1
json.dump(out, open(os.path.join(au, "lines_raw.json"), "w", encoding="utf-8"), indent=1)
