"""Vocabigo eğitim videosu — "Defter" formatı: make vs do (1080x1920, krem kâğıt, mavi/kırmızı kalem, el yazısı).
Kullanım: python3 build.py   (ses üretir, süreleri hesaplar, assets/audio/mix.wav ve index.html'i yazar)
Sonra: npx hyperframes@0.10.2 render -o vocabigo-defter-make-do.mp4
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TTS = os.path.join(HERE, "..", "ortak", "tts_beats.py")
TR = EN = "tr-TR-Chirp3-HD-Leda"   # genç, enerjik; İngilizce kelimeler de aynı sesle, cümlenin içinde okunur (tek konuşmacı)

# role: cap = anlatım (altyazılı) · en = İngilizce kalıp, deftere yazılır · trw = Türkçe karşılık, kırmızıyla yazılır · pause = sessiz düşünme
# page: 0 DO · 1 MAKE · 2 TUZAK · 3 TEST · 4 KAPANIŞ
BEATS = [
    dict(id="a01", role="cap", page=0, act="title", voice=TR, text="Selam! İngilizcede en çok karışan fiil çifti: [[make]] ve [[do]]. Hadi defterime not alalım!"),
    dict(id="a02", role="cap", page=0, act="headDo", voice=TR, text="[[Do]], yapılacak iş, görev demek."),
    dict(id="a03", role="en", page=0, ref="i0", voice=EN, text="do homework", rate=0.88),
    dict(id="a03t", role="trw", page=0, ref="i0", voice=TR, text="ödev yapmak"),
    dict(id="a04", role="en", page=0, ref="i1", voice=EN, text="do the dishes", rate=0.88),
    dict(id="a04t", role="trw", page=0, ref="i1", voice=TR, text="bulaşık yıkamak"),
    dict(id="a05", role="en", page=0, ref="i2", voice=EN, text="do a favor", rate=0.88),
    dict(id="a05t", role="trw", page=0, ref="i2", voice=TR, text="iyilik yapmak"),
    dict(id="b01", role="cap", page=1, act="headMake", voice=TR, text="[[Make]], bir şey üretmek, oluşturmak demek."),
    dict(id="b02", role="en", page=1, ref="i3", voice=EN, text="make a cake", rate=0.88),
    dict(id="b02t", role="trw", page=1, ref="i3", voice=TR, text="kek yapmak"),
    dict(id="b03", role="en", page=1, ref="i4", voice=EN, text="make a decision", rate=0.88),
    dict(id="b03t", role="trw", page=1, ref="i4", voice=TR, text="karar vermek"),
    dict(id="b04", role="en", page=1, ref="i5", voice=EN, text="make money", rate=0.88),
    dict(id="b04t", role="trw", page=1, ref="i5", voice=TR, text="para kazanmak"),
    dict(id="c01", role="cap", page=2, act="trap", voice=TR, text="Dikkat! Türkçede hata yapmak deriz, ama İngilizcede şöyle denmez: [[do a mistake]]!"),
    dict(id="c02", role="en", page=2, ref="good", voice=EN, text="make a mistake", rate=0.88),
    dict(id="c02t", role="trw", page=2, ref="good", voice=TR, text="hata yapmak"),
    dict(id="d01", role="cap", page=3, act="quiz", voice=TR, text="Şimdi test: yatağı toplamak. [[Do the bed]]? Yoksa [[make the bed]]?"),
    dict(id="d02", role="pause", page=3, act="think", dur=2.6),
    dict(id="d03", role="en", page=3, ref="ans", act="answer", voice=EN, text="Make the bed.", rate=0.88),
    dict(id="d04", role="cap", page=3, voice=TR, text="Doğru cevap: [[make]]! Kalıpları böyle bütün olarak ezberle."),
    dict(id="e01", role="cap", page=4, act="end", voice=TR, text="Daha fazla kalıp için Vocabigo'da pratik yap!"),
]
import re as _re
def _segs(b):
    return None   # tek ses, tek sentez: İngilizce kısımlar aynı cümlede okunur
    if "[[" not in b["text"]: return None
    out = []
    for part in _re.split(r"(\[\[.*?\]\])", b["text"]):
        if not part.strip(): continue
        en = part.startswith("[[")
        out.append({"voice": EN if en else b["voice"], "text": part.strip("[] ").strip() if en else part.strip(), **({"rate": 0.9} if en else {})})
    return out
for _b in BEATS:
    if _b["role"] != "pause":
        _sg = _segs(_b)
        if _sg: _b["segs"] = _sg
        _b["show"] = _b["text"].replace("[[", "").replace("]]", "")
        _b.setdefault("rate", 1.1) if _b["voice"] == TR else None
GAP = {"cap": .3, "en": .18, "trw": .38, "pause": .1}
PAGE_GAP = .75
END_HOLD = 2.2

# ---- ses ----
os.makedirs(os.path.join(HERE, "assets/vo"), exist_ok=True)
spoken = [b for b in BEATS if b["role"] != "pause"]
json.dump([{k: v for k, v in b.items() if k != "show"} | {"text": b["show"]} for b in spoken], open("/tmp/_defter_beats.json", "w"), ensure_ascii=False)
subprocess.run([sys.executable, "-I", TTS, "/tmp/_defter_beats.json", os.path.join(HERE, "assets/vo")], check=True)
meta = {b["id"]: b for b in json.load(open(os.path.join(HERE, "assets/vo/beats.json")))}

# ---- zaman çizelgesi ----
t, prev_page, out = .5, 0, []
for b in BEATS:
    if b["page"] != prev_page: t += PAGE_GAP
    prev_page = b["page"]
    dur = b.get("dur") or meta[b["id"]]["dur"]
    out.append({k: v for k, v in b.items() if k not in ("voice", "rate", "segs", "text")} | {"text": b.get("show", b.get("text")), "start": round(t, 3), "dur": round(dur, 3), "env": meta[b["id"]]["env"] if b["role"] != "pause" else []})
    t += dur + GAP[b["role"]]
TOTAL = round(t + END_HOLD, 2)
print("toplam", TOTAL, "sn")

# ---- ses karışımı ----
inputs, filt = [], []
for i, b in enumerate([x for x in out if x["role"] != "pause"]):
    inputs += ["-i", os.path.join(HERE, "assets/vo", b["id"] + ".wav")]
    filt.append(f"[{i}:a]adelay={int(b['start'] * 1000)}|{int(b['start'] * 1000)}[a{i}]")
n = len(filt)
fc = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={TOTAL},atrim=0:{TOTAL},volume=1.0[m]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[m]", "-ar", "44100", "-ac", "1",
                os.path.join(HERE, "assets/audio/mix.wav")], check=True)

# ---- sayfa ----
html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = html.replace("__AVATAR_JS__", open(os.path.join(HERE, "..", "ortak", "avatar.js"), encoding="utf-8").read()).replace("__BEATS__", json.dumps(out, ensure_ascii=False)).replace("__TOTAL__", str(TOTAL))
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
print("index.html yazıldı")
