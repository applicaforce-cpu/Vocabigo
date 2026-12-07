"""Vocabigo eğitim videosu — "Sohbet" formatı: iki avatar kafede sipariş veriyor (1080x1920, koyu yeşil/mint/mercan).
Kullanım: python3 build.py  →  ses + zaman çizelgesi + assets/audio/mix.wav + index.html
Sonra: npx hyperframes@0.10.2 render -o vocabigo-sohbet-kafe.mp4"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TTS = os.path.join(HERE, "..", "ortak", "tts_beats.py")
NARR, EMMA, CAN = "tr-TR-Wavenet-E", "en-US-Wavenet-F", "en-US-Wavenet-D"

BEATS = [
    dict(id="n01", role="cap", act="intro", voice=NARR, text="Kafede sipariş vermek mi istiyorsun? Dinle, tekrar et."),
    dict(id="s01", role="say", who="emma", voice=EMMA, rate=.92, text="Hi! What can I get for you?", tr="Merhaba! Size ne getirebilirim?"),
    dict(id="s02", role="say", who="can", voice=CAN, rate=.92, text="Hi! Could I have a latte, please?", tr="Merhaba! Bir latte alabilir miyim, lütfen?", item="cup", itemw=5),
    dict(id="s03", role="say", who="emma", voice=EMMA, rate=.92, text="Sure. Would you like anything else?", tr="Tabii. Başka bir şey ister misiniz?"),
    dict(id="s04", role="say", who="can", voice=CAN, rate=.92, text="Yes, I'd like a slice of cake.", tr="Evet, bir dilim kek istiyorum.", item="cake", itemw=6),
    dict(id="s05", role="say", who="emma", voice=EMMA, rate=.92, text="That's six dollars.", tr="Toplam altı dolar.", item="price", itemw=2),
    dict(id="s06", role="say", who="can", voice=CAN, rate=.92, text="Here you go. Thank you!", tr="Buyurun. Teşekkürler!"),
    dict(id="s07", role="say", who="emma", voice=EMMA, rate=.92, text="Enjoy your drink!", tr="Afiyet olsun!"),
    dict(id="n02", role="cap", act="recap", voice=NARR, text="Sipariş verirken iki kalıp yeter:"),
    dict(id="r01", role="rec", row=0, voice=EMMA, rate=.85, text="Could I have a latte?", tr="Bir latte alabilir miyim?", tag="nazik rica"),
    dict(id="r02", role="rec", row=1, voice=EMMA, rate=.85, text="I'd like a latte.", tr="Bir latte istiyorum.", tag="kibar istek"),
    dict(id="n03", role="cap", act="end", voice=NARR, text="Daha fazla diyalog için VocaBigo'da pratik yap."),
]
GAP = {"cap": .35, "say": .55, "rec": .5}
END_HOLD = 2.2

os.makedirs(os.path.join(HERE, "assets/vo"), exist_ok=True)
json.dump(BEATS, open("/tmp/_sohbet_beats.json", "w"), ensure_ascii=False)
subprocess.run([sys.executable, "-I", TTS, "/tmp/_sohbet_beats.json", os.path.join(HERE, "assets/vo")], check=True)
meta = {b["id"]: b for b in json.load(open(os.path.join(HERE, "assets/vo/beats.json")))}

t, out = .6, []
for b in BEATS:
    m = meta[b["id"]]
    out.append({k: v for k, v in b.items() if k not in ("voice", "rate")} | {"start": round(t, 3), "dur": m["dur"], "env": m["env"] if b["role"] == "say" else []})
    t += m["dur"] + GAP[b["role"]]
TOTAL = round(t + END_HOLD, 2); print("toplam", TOTAL, "sn")

inputs, filt = [], []
for i, b in enumerate(out):
    inputs += ["-i", os.path.join(HERE, "assets/vo", b["id"] + ".wav")]
    filt.append(f"[{i}:a]adelay={int(b['start'] * 1000)}|{int(b['start'] * 1000)}[a{i}]")
n = len(filt)
fc = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[m]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[m]", "-ar", "44100", "-ac", "1", os.path.join(HERE, "assets/audio/mix.wav")], check=True)

html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = html.replace("__AVATAR_JS__", open(os.path.join(HERE, "..", "ortak", "avatar.js"), encoding="utf-8").read()).replace("__BEATS__", json.dumps(out, ensure_ascii=False)).replace("__TOTAL__", str(TOTAL))
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
print("index.html yazıldı")
