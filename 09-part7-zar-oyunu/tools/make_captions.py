"""Seslendirme kelime zamanlarından (tools/tts_google.py -> data/zNN.align.json) kelime kelime altyazı.
Çıktı: data/captions.js  ->  window.CAPTIONS = [{start, end, words: [{t, s, e}]}]
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# okunuş için yazıyla/Türkçe harflerle yazılanlar ekranda doğru yazımla gösterilir
DISPLAY = {"yedi": "7", "Whereas": "whereas", "whereas": "whereas", "while": "while", "Similarly": "similarly",
           "sekiz'de": "8'de", "Vokabigo'da": "Vocabigo'da", "Vokabigo'dan": "Vocabigo'dan"}
DISPLAY_BY_LINE = {"z02": {"Bi": "B2", "iki": ""},
                   "z06p": {"whereas": "🔊 whereas"},
                   "z08": {"Beşte": "5'te", "beş,": "5,"}}
LETTERS = "z07"
place = json.load(open(os.path.join(ROOT, "data", "place.json")))
chunks = []
for k in sorted(place):
    at = place[k]
    words = json.load(open(os.path.join(ROOT, "data", f"{k}.align.json")))["words"]
    cur = []
    if k == "z01":  # kanca cümlesi ekranda büyük yazı olarak var; altyazı "Part"tan başlar
        words = words[next(i for i, w in enumerate(words) if w["text"].startswith("Part")):]
    if k == "z08":  # "Part 8'de görüşürüz" kapanış kartında yazıyor
        words = words[:next(i for i, w in enumerate(words) if w["text"].startswith("Part"))]
    for i, w in enumerate(words):
        raw = w["text"].strip()
        base = raw.rstrip(".,!?…:"); tail = raw[len(base):]
        txt = DISPLAY_BY_LINE.get(k, {}).get(raw) or DISPLAY_BY_LINE.get(k, {}).get(base)
        if txt is None: txt = DISPLAY.get(base, base) + tail
        elif txt != "": txt = txt + (tail if not txt.endswith(tuple(".,!?")) else "")
        if k == "z02" and base == "iki": txt = ""
        if txt == "":
            continue
        cur.append({"t": txt, "s": round(at + w["start"], 3), "e": round(at + w["end"], 3)})
        is_letter = k == LETTERS and len(txt) == 1
        joined = " ".join(x["t"] for x in cur)
        brk = (not is_letter) and (txt.endswith((".", "!", "?", ",", "…", ":")) or len(cur) >= 3 or len(joined) >= 14)
        if is_letter and len(cur) >= 7:
            brk = True
        if brk or i == len(words) - 1:
            chunks.append(cur); cur = []
chunks.sort(key=lambda c: c[0]["s"])
out = []
for i, c in enumerate(chunks):
    start = c[0]["s"] - 0.05
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.8
    out.append({"start": round(start, 3), "end": round(min(c[-1]["e"] + 0.6, nxt), 3), "words": c})
open(os.path.join(ROOT, "data", "captions.js"), "w", encoding="utf-8").write("window.CAPTIONS = " + json.dumps(out, ensure_ascii=False) + ";\n")
print(len(out), "satır;", " | ".join(" ".join(w["t"] for w in c["words"]) for c in out))
