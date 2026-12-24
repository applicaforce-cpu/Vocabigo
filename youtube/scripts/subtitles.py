"""Sesi birlestirir, whisper ile hizalar, timings.json ve subtitles.srt yazar.
Kullanim: subtitles.py <slug>"""
import difflib, sys
from common import *

p, s = project(sys.argv[1])
plan = load(p / "audio/parts.json", None) or sys.exit("once tts.py")
narr = p / "audio/narration.wav"
(p / "audio/list.txt").write_text("".join(f"file '{x['file']}'\n" for x in plan))
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", p / "audio/list.txt", "-ar", "48000", "-ac", "1", narr], p / "build.log")

from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(str(narr), language="en", word_timestamps=True, condition_on_previous_text=False)
heard = [(w.word, w.start, w.end) for g in segs for w in g.words]
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
words = [{"w": w, "scene": x["id"]} for x in s["scenes"] for w in x["text"].split()]
m = difflib.SequenceMatcher(a=[norm(w["w"]) for w in words], b=[norm(h[0]) for h in heard], autojunk=False)
hit = 0
for a, b, n in m.get_matching_blocks():
    for k in range(n):
        words[a + k]["t"] = heard[b + k][1:]; hit += 1
total = duration(narr)
i = 0
while i < len(words):                      # eslesmeyenleri komsular arasina yay
    if "t" in words[i]: i += 1; continue
    j = i
    while j < len(words) and "t" not in words[j]: j += 1
    t0 = words[i - 1]["t"][1] if i else 0
    t1 = words[j]["t"][0] if j < len(words) else total
    step = max(t1 - t0, 0) / (j - i)
    for k in range(i, j): words[k]["t"] = (t0 + step * (k - i), t0 + step * (k - i + 1))
    i = j
starts = [next(w["t"][0] for w in words if w["scene"] == x["id"]) for x in s["scenes"]]
starts[0] = 0
bounds = starts + [total + 0.8]
save(p / "timings.json", {"match": round(hit / len(words), 3), "total": total,
     "scenes": [{"id": x["id"], "start": bounds[i], "end": bounds[i + 1]} for i, x in enumerate(s["scenes"])]})

def ts(t):
    ms = int(t * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
cues, cur = [], []
for w in words:
    cur.append(w)
    n = len(" ".join(c["w"] for c in cur))
    if re.search(r"[.?!]$", w["w"]) or n > 60 or (n > 35 and w["w"].endswith((",", ";", ":"))):
        cues.append(cur); cur = []
if cur: cues.append(cur)
with open(p / "subtitles.srt", "w") as f:
    for i, c in enumerate(cues):
        end = c[-1]["t"][1] + 0.25
        if i + 1 < len(cues): end = min(end, cues[i + 1][0]["t"][0])
        f.write(f"{i+1}\n{ts(c[0]['t'][0])} --> {ts(end)}\n{' '.join(x['w'] for x in c)}\n\n")
print(f"hizalama %{100*hit/len(words):.0f}, sure {total:.1f} sn, {len(cues)} altyazi")
