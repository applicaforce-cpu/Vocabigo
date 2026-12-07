"""Vocabigo eğitim videosu — "Sohbet" formatı: YDS çalışan Can bağlaçları karıştırıyor, Elif VocaBigo ile nasıl kolaylaştığını anlatıyor.
(1080x1920, indigo/turuncu/gök mavisi; uygulamadan gerçek ekran kayıtları telefon çerçevesinde gösterilir)
Kullanım: python3 build.py  →  ses + zaman çizelgesi + klipler + assets/audio/mix.wav + index.html
Sonra: npx hyperframes@0.10.2 render -o vocabigo-sohbet-yds-baglaclar.mp4
Yazım: [[...]] İngilizce okunur ve ekranda vurgulanır · {YDS|Ye De Se} ekranda YDS, seslendirmede "Ye De Se" """
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TTS = os.path.join(HERE, "..", "ortak", "tts_beats.py")
V = {"can": ("tr-TR-Chirp3-HD-Puck", "en-US-Chirp3-HD-Puck"), "elif": ("tr-TR-Chirp3-HD-Leda", "en-US-Chirp3-HD-Leda")}
# clip: (kaynak kayıt, başlangıç sn) — uygulamadan gerçek ekran kaydı
CLIPS = {"c1": ("oyun-part8/assets/gameplay.mp4", 0.4), "c2": ("oyun-part6/assets/gameplay.mp4", 2.8), "c3": ("tuzak-inherent-inherit/assets/gameplay.mp4", 10.0)}

BEATS = [
    dict(id="l01", who="can", tag="", text="Elif, {YDS|Ye De Se} çalışıyorum ama bağlaçları hep karıştırıyorum! [[Although]] mu, [[despite]] mi?"),
    dict(id="l02", who="elif", tag="KURAL", text="Çok normal! Kural basit: [[although]] özne ve fiil alır, [[despite]] ise isim alır. [[Although it rained, we went out.]] [[Despite the rain, we went out.]]"),
    dict(id="l03", who="can", tag="", text="Anladım ama bunları nasıl ezberleyeceğim?"),
    dict(id="l04", who="elif", tag="", clip="c1", text="{VocaBigo|Vocabigo}'da kelime kartlarıyla çalış! Kartı kaydır, öğrendim ya da öğrenmedim diye işaretle."),
    dict(id="l05", who="can", tag="", text="Tek başıma çalışmak sıkıyor ama..."),
    dict(id="l06", who="elif", tag="", clip="c2", text="O zaman arkadaşlarınla yarış! Liglerde puan topla, tekrar etmek oyuna dönüşsün."),
    dict(id="l07", who="can", tag="", text="Peki karıştırdıklarımı nerede toplarım?"),
    dict(id="l08", who="elif", tag="", clip="c3", text="Defterim'e ekle! Karıştırdığın kelimeleri orada topla, istediğin zaman tekrar aç."),
    dict(id="l09", who="elif", tag="TÜYO", text="[[Despite the]] rain diye ezberle. [[Although]] için tam cümle düşün: [[although it rained]]."),
    dict(id="l10", who="can", tag="", text="Şimdi oldu! [[Although it rained, we went out.]] [[Despite the rain, we went out.]]"),
    dict(id="l11", who="elif", tag="", text="Aferin! Şimdi {VocaBigo|Vocabigo}'yu aç, bağlaç çalışmaya başla!"),
]
START, GAP, END_HOLD = 2.7, .5, 2.4

def parts(text, speak):
    t = re.sub(r"\{([^|}]*)\|([^}]*)\}", (lambda m: m.group(2)) if speak else (lambda m: m.group(1)), text)
    return t

for b in BEATS:
    tr, en = V[b["who"]]
    sp = parts(b["text"], True); show = parts(b["text"], False)
    b["segs"] = [{"voice": en if p.startswith("[[") else tr, "text": p.strip("[] ").strip(), **({"rate": .92} if p.startswith("[[") else {})}
                 for p in re.split(r"(\[\[.*?\]\])", sp) if p.strip()]
    b["voice"] = tr; b["rate"] = 1.08
    b["show"] = [{"t": p.strip("[] ").strip() if p.startswith("[[") else p.strip(), "en": p.startswith("[[")} for p in re.split(r"(\[\[.*?\]\])", show) if p.strip()]
    sh = b["show"]   # İngilizce parçadan hemen sonra gelen noktalama ayrı kelime olmasın
    for i in range(1, len(sh)):
        m = re.match(r"^([.,!?;:]+)\s*(.*)$", sh[i]["t"])
        if m and sh[i - 1]["en"] and not sh[i]["en"]:
            sh[i - 1]["t"] += m.group(1); sh[i]["t"] = m.group(2)
    b["show"] = [p for p in sh if p["t"]]
    plain = re.sub(r"\[\[|\]\]", "", show)
    b["h"] = max(150, 56 * math.ceil(len(plain) / 27) + 84 + (34 if b["tag"] else 0))

os.makedirs(os.path.join(HERE, "assets/vo"), exist_ok=True)
json.dump([{"id": b["id"], "voice": b["voice"], "rate": b["rate"], "segs": b["segs"], "text": ""} for b in BEATS], open("/tmp/_yds_beats.json", "w"), ensure_ascii=False)
subprocess.run([sys.executable, "-I", TTS, "/tmp/_yds_beats.json", os.path.join(HERE, "assets/vo")], check=True)
meta = {b["id"]: b for b in json.load(open(os.path.join(HERE, "assets/vo/beats.json")))}

t, out = START, []
for b in BEATS:
    m = meta[b["id"]]
    out.append({k: v for k, v in b.items() if k not in ("voice", "rate", "segs", "text")} | {"start": round(t, 3), "dur": m["dur"], "env": m["env"]})
    t += m["dur"] + GAP
TOTAL = round(t + END_HOLD, 2); print("toplam", TOTAL, "sn")

# gerçek uygulama kayıtları: beat süresi + pay kadar kesilir (sessiz)
for b in out:
    if b.get("clip"):
        src, ss = CLIPS[b["clip"]]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(b["dur"] + 1.2), "-i", os.path.join(ROOT, src), "-an",
                        "-vf", "scale=540:960,fps=30", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p",
                        os.path.join(HERE, "assets/clips", b["clip"] + ".mp4")], check=True)

inputs, filt = [], []
for i, b in enumerate(out):
    inputs += ["-i", os.path.join(HERE, "assets/vo", b["id"] + ".wav")]
    filt.append(f"[{i}:a]adelay={int(b['start'] * 1000)}|{int(b['start'] * 1000)}[a{i}]")
n = len(filt)
fc = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[m]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[m]", "-ar", "44100", "-ac", "1", os.path.join(HERE, "assets/audio/mix.wav")], check=True)

html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
vids = "\n".join(
    f'        <div class="phone" id="ph_{b["clip"]}"><div class="screen"><video id="vd_{b["clip"]}" src="assets/clips/{b["clip"]}.mp4" muted playsinline data-start="{round(b["start"] - .15, 3)}" data-duration="{round(b["dur"] + 1.0, 3)}" data-track-index="{5 + i}"></video></div></div>'
    for i, b in enumerate([x for x in out if x.get("clip")]))
html = html.replace("__BEATS__", json.dumps(out, ensure_ascii=False)).replace("__TOTAL__", str(TOTAL)).replace("__PHONES__", vids)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
print("index.html yazıldı")
