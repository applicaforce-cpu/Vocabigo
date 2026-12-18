"""Seslendirme hizalamasından (ElevenLabs forced-alignment) kelime kelime altyazı üretir.
Çıktı: data/captions.js  ->  window.CAPTIONS = [{start, end, words: [{t, s, e}]}]
Kullanım: python3 tools/make_captions.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# ekranda farklı yazılacak kelimeler (seslendirmede okunuşu için yazıyla yazıldı)
DISPLAY = {"üç!": "3!", "dört'te": "4'te", "Ye": "YDS", "De": "", "Se": ""}
place = json.load(open(os.path.join(ROOT, "data", "place.json")))

chunks = []
for k in sorted(place):
    at = place[k]
    words = [w for w in json.load(open(os.path.join(ROOT, "data", f"{k}.align.json")))["words"] if w["text"].strip()]
    cur = []
    for i, w in enumerate(words):
        txt = DISPLAY.get(w["text"].strip(), w["text"].strip())
        if txt == "":
            continue
        cur.append({"t": txt, "s": round(at + w["start"], 3), "e": round(at + w["end"], 3)})
        brk = txt.endswith((".", "!", "?", ",", "…")) or len(cur) >= 3
        if brk or i == len(words) - 1:
            chunks.append(cur)
            cur = []

out = []
for i, c in enumerate(chunks):
    start = c[0]["s"] - 0.05
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.8
    end = min(c[-1]["e"] + 0.6, nxt)
    out.append({"start": round(start, 3), "end": round(end, 3), "words": c})

with open(os.path.join(ROOT, "data", "captions.js"), "w", encoding="utf-8") as f:
    f.write("window.CAPTIONS = " + json.dumps(out, ensure_ascii=False) + ";\n")
print(len(out), "satır;", " | ".join(" ".join(w["t"] for w in c["words"]) for c in out))
