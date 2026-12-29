"""Ortak Shadowly video motoru.  Kullanım (shadowly/ içinde): python3 engine/build.py <video klasörü>
<klasör>/script.json -> seslendirme (Google TTS + whisper zamanları), ses karışımı, index.html.
Sahne türleri: hook, screen (gerçek uygulama ekranı), talk (konuşma balonları), shadow (model + 0,5 sn geriden sen)."""
import json, os, shutil, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.join(HERE, "..")
ROOT = os.path.abspath(sys.argv[1]); SR = 44100; rng = np.random.default_rng(9)
S = json.load(open(f"{ROOT}/script.json"))
for d in ("assets/vo", "assets/fonts", "assets/audio", "assets/cta", "data"):
    os.makedirs(f"{ROOT}/{d}", exist_ok=True)
ref = f"{TOP}/06-not-enough-words"
shutil.copy(f"{ref}/hyperframes.json", ROOT); shutil.copy(f"{ref}/assets/gsap.min.js", f"{ROOT}/assets/")
for f in os.listdir(f"{ref}/assets/fonts"): shutil.copy(f"{ref}/assets/fonts/{f}", f"{ROOT}/assets/fonts/")
for f in ("cta.js", "appstore.svg", "googleplay.png"): shutil.copy(f"{TOP}/cta/{f}", f"{ROOT}/assets/cta/")
for ext in ("wav", "align.json") if S.get("cta") else (): shutil.copy(f"{TOP}/cta/vo/{S.get("ctavoice", S["cta"])}.{ext}", f"{ROOT}/assets/vo/cta.{ext}")
if S.get("cta"):   # kapanış sloganı da yavaş okunsun
    c = f"{ROOT}/assets/vo/cta.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", c, "-af", "atempo=0.9", "-ar", str(SR), "-ac", "1", c + ".tmp.wav"], check=True); os.replace(c + ".tmp.wav", c)
# seslendirme (yalnız eksik olanlar).  Satır: [ses, hız, ekranda görünen metin, (isteğe bağlı) sese okutulan yazım]
# Ses: "J" -> en-US-Neural2-J; tam ad da verilebilir. tr-TR sesi + Türkçe okunuşla yazım = gerçek acemi aksanı.
groups = {}
for k, (voice, rate, text, *spoken) in S["lines"].items():
    if not os.path.exists(f"{ROOT}/assets/vo/{k}.wav"): groups.setdefault((voice, rate), []).append((k, text, spoken[0] if spoken else text))
for (voice, rate), rows in groups.items():
    tsv = f"{ROOT}/data/_tts.tsv"; open(tsv, "w").writelines(f"{k}\t{said}\n" for k, _, said in rows)
    name = voice if "-" in voice else f"en-US-Neural2-{voice}"
    subprocess.run(["python3", f"{TOP}/../tools/tts_google.py", tsv, f"{ROOT}/assets/vo", name, str(rate)], check=True, stdout=subprocess.DEVNULL, env={**os.environ, "TTS_LANG": "en"}); os.remove(tsv)
    for k, text, said in rows:
        if said == text: continue
        f = f"{ROOT}/assets/vo/{k}.align.json"; w = json.load(open(f))["words"]; toks = text.split()
        a0, a1 = w[0]["start"], w[-1]["end"]; L = [len(x) + 1 for x in toks]; acc = [sum(L[:i]) / sum(L) for i in range(len(L) + 1)]
        json.dump({"words": [{"text": x, "start": round(a0 + (a1 - a0) * acc[i], 3), "end": round(a0 + (a1 - a0) * acc[i + 1], 3)} for i, x in enumerate(toks)]}, open(f, "w"))

def read(k):
    with wave.open(f"{ROOT}/assets/vo/{k}.wav") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
def dur(k): return len(read(k)) / SR
def words(k, at): return [[w["text"], round(at + w["start"], 3), round(at + w["end"], 3)] for w in json.load(open(f"{ROOT}/assets/vo/{k}.align.json"))["words"]]

t, voices, scenes = 0.15, [], []
def say(k, gap=0.2, gain=1.0):
    global t
    at = round(t, 3); voices.append((k, at, gain)); t = at + dur(k) + gap; return {"k": k, "at": at, "words": words(k, at)}
for sc in S["scenes"]:
    sc = dict(sc); sc["start"] = 0 if not scenes else round(t, 3); t += 0.12
    if sc["type"] == "shadow":
        sc["intro"] = say(sc["say"], 0.2) if sc.get("say") else None
        at = say(sc["model"], 0, 0.95); voices.append((sc["you"], round(at["at"] + 0.5, 3), sc.get("youGain", 0.42)))
        def env(k, n=44):   # gerçek sesin dalga biçimi
            a = np.abs(read(k)); v = np.array([x.max() if len(x) else 0 for x in np.array_split(a, n)]); return [round(float(x), 2) for x in v / (v.max() or 1)]
        sc["env"], sc["envy"] = env(sc["model"]), env(sc["you"])
        sc["m"] = at; sc["y"] = [round(at["at"] + 0.5, 3), round(dur(sc["you"]), 3)]; t = at["at"] + 0.5 + dur(sc["you"]) + 0.3
    else:
        sc["voice"] = [say(k, sc.get("gap", 0.25)) for k in sc["say"]]
        if sc["type"] == "drill":
            a = np.abs(read(sc["say"][-1])); v = np.array([x.max() if len(x) else 0 for x in np.array_split(a, 44)]); sc["env"] = [round(float(x), 2) for x in v / (v.max() or 1)]
    t += sc.get("hold", 0); sc["end"] = round(t, 3); scenes.append(sc)
cta_at = round(t, 3)
if S.get("cta"): t += 0.15; say("cta", 0.3)
DUR = round(max(t, cta_at + 3.4), 2) if S.get("cta") else cta_at

N = int(SR * DUR)
def add(buf, s, at, g=1.0):
    i = min(int(at * SR), len(buf)); e = min(len(buf), i + len(s)); buf[i:e] += s[: e - i] * g
def tone(f, d, decay):
    x = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * f * x) * np.exp(-x / decay) * np.minimum(1, x / 0.005)
def whoosh(d=0.35):
    n = int(SR * d); y = np.convolve(rng.uniform(-1, 1, n), np.ones(24) / 24, mode="same"); return y * np.sin(np.pi * np.arange(n) / n) ** 2
voice, sfx, music = np.zeros(N), np.zeros(N), np.zeros(N)
for k, at, g in voices: add(voice, read(k), at, g)
for sc in scenes[1:] + ([{"start": cta_at}] if S.get("cta") else []): add(sfx, whoosh(), sc["start"] - 0.08, 0.4)
for sc in scenes:
    if sc.get("sfx") == "wrong": add(sfx, tone(220, 0.3, 0.1), sc["start"] + 0.15, 0.35)
    if sc.get("sfx") == "right":
        for i, f in enumerate((660, 880, 1320)): add(sfx, tone(f, 0.3, 0.1), sc["start"] + 0.1 + i * 0.09, 0.25)
for sc in scenes:                                     # ritim tiki (geri sayım) ve onay sesi
    if sc["type"] == "echo":
        x = sc["voice"][-1]["words"][-1][2] + 0.15
        while x < sc["end"] - 0.3: add(sfx, tone(1500, 0.05, 0.012), x, 0.35); x += 0.5
    if sc.get("chime"):
        for i, f in enumerate((880, 1320)): add(sfx, tone(f, 0.35, 0.12), sc["end"] - 0.42 + i * 0.09, 0.28)
M = S["music"]; BEAT = 60 / M["bpm"]                                  # özgün sentez müzik (telifsiz)
for bar in range(int(DUR / (4 * BEAT)) + 1):
    ch = M["chords"][bar % len(M["chords"])]
    for f in ch: add(music, tone(f / 2, 4 * BEAT, 1.7), bar * 4 * BEAT, 0.08)
    for k in range(8): add(music, tone(ch[M["arp"][k]] * 2, 0.4, 0.11), bar * 4 * BEAT + k * BEAT / 2, 0.11)
env = np.convolve(np.abs(voice), np.ones(SR // 4) / (SR // 4), mode="same")
music *= 1 - 0.65 * np.clip(env / 0.04, 0, 1); music[-SR:] *= np.linspace(1, 0, SR)
raw = f"{ROOT}/assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice + sfx * 0.5 + music * 0.7, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=60,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", f"{ROOT}/assets/audio/mix.wav"], check=True)
os.remove(raw)
data = {"duration": DUR, "cta": cta_at, "theme": S["cta"], "slogan": S.get("slogan"), "scenes": scenes, "colors": S["colors"]}
json.dump(data, open(f"{ROOT}/data/timing.json", "w"))
open(f"{ROOT}/data/timing.js", "w").write("window.T=" + json.dumps(data) + ";")
sty = lambda sc: f' data-accent="{sc["accent"]}" style="background:{sc["bg"]};color:{sc["fg"]}"' if "bg" in sc else ""
clips = "".join(f'<div id="c{i}" class="clip {sc["type"]} {sc.get("tone", "")}" data-start="{sc["start"]}" data-duration="{round(sc["end"] - sc["start"], 3)}" data-track-index="1"{sty(sc)}></div>\n  ' for i, sc in enumerate(scenes))
h = open(f"{HERE}/template.html").read()
if not S.get("cta"):
    h = h.replace('<div id="s5" class="clip" data-start="{{CTA}}" data-duration="{{CTA_D}}" data-track-index="1"></div>', "").replace("window.CTA(tl, T.cta, T.theme, T.slogan);", "")
if S.get("bg"):   # videoya özel sahne: hafif kaydırmalı görsel + okunurluk için renk perdesi
    shutil.copy(next(f for f in (f"{HERE}/bgphoto/{S['bg']}.jpg", f"{HERE}/bg/{S['bg']}.jpg") if os.path.exists(f)), f"{ROOT}/assets/bg.jpg")
    h = h.replace('  {{CLIPS}}', '  <img id="bg" src="assets/bg.jpg" alt="" style="position:absolute;left:0;top:0;width:1080px;height:1920px">\n  {{CLIPS}}')
    h = h.replace("</style>", ".clip:not(#s5){background:linear-gradient(rgba(8,12,30,.38),rgba(8,12,30,.62))}\n.clip.light:not(#s5){background:rgba(248,243,233,.62)}\n.title,.tag{text-shadow:0 3px 14px rgba(0,0,0,.45)}\n.clip.light .title,.clip.light .tag{text-shadow:none}\n</style>")
    # konuşma sahneleri: kullanıcının dalga görselleri (videoya göre altın / mercan)
    talk = [c for c in scenes if c["type"] in ("talk", "shadow", "echo", "drill")]
    if talk:
        wave = ("gold", "coral")[int(os.path.basename(os.path.normpath(ROOT))[:2]) % 2]
        shutil.copy(f"{HERE}/wave/{wave}.jpg", f"{ROOT}/assets/wave.jpg")
        h = h.replace('  {{CLIPS}}', '  <img id="wave" src="assets/wave.jpg" alt="" style="position:absolute;left:0;top:0;width:1080px;height:1920px;opacity:0">\n  {{CLIPS}}')
        h = h.replace("</style>", "".join(f"#c{scenes.index(c)}.clip{{background:rgba(8,12,30,.15)!important;color:#fff}}#c{scenes.index(c)} .pbar{{background:rgba(255,255,255,.25)!important}}#c{scenes.index(c)} .pbar i{{background:#ffd479!important}}" for c in talk) + "</style>", 1)
        for c in talk:
            h = h.replace("window.__timelines = ", f'tl.set("#wave", {{ opacity: 1 }}, {c["start"]}); tl.set("#wave", {{ opacity: 0 }}, {c["end"]});\nwindow.__timelines = ')
    z = 1 if sum(map(ord, S["bg"])) % 2 else -1
    h = h.replace("window.__timelines = ", f'tl.fromTo("#bg", {{ scale: 1.02, x: {-18 * z} }}, {{ scale: 1.12, x: {18 * z}, duration: T.duration, ease: "none" }}, 0);\nwindow.__timelines = ')
for k, v in {"DUR": DUR, "CTA": cta_at, "CTA_D": round(DUR - cta_at, 3), "CLIPS": clips, "BG": S["colors"]["dark"], **{c.upper(): v for c, v in S["colors"].items()}}.items():
    h = h.replace("{{" + k + "}}", str(v))
open(f"{ROOT}/index.html", "w").write(h)
print("ok", DUR)
