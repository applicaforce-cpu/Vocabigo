"""Google Cloud TTS ile bölüm seslendirmesi + kelime zamanları.

Her satır için: Google TTS (varsayılan tr-TR-Wavenet-E) -> sessizlik kırpılmış WAV,
whisper ile kelime zamanları -> metindeki kelimelerle eşleştirilmiş <id>.align.json
(ElevenLabs forced-alignment biçimi: {"words": [{"text", "start", "end"}]}).

Kullanım: python3 tools/tts_google.py <lines.tsv> <çıktı klasörü> [ses adı] [hız]
Parçalı satır: {{english}} = en-US (aynı konuşmacı, doğru İngilizce telaffuz), ((vurgulu)) = yavaş + yüksek + ince perde.
Genç ses denemesi: ses adı tr-TR-Chirp3-HD-Puck (SSML yok, etiketler silinir).
Satır metni "<speak>" ile başlarsa SSML olarak gönderilir (prosody/break kullanılabilir).
Ağ: texttospeech.googleapis.com için ortamda ağ gizli anahtarı (x-goog-api-key) gerekir.
"""
import base64
import difflib
import json
import os
import re
import subprocess
import sys
import urllib.request

import numpy as np

lines_path, out = sys.argv[1], sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "tr-TR-Wavenet-E"
rate = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
os.makedirs(out, exist_ok=True)
SR = 44100


def synth(text, path, voice=voice, rate=rate, gain_db=0.0, pitch=1.0):
    if "Chirp3" in voice:  # Chirp3-HD SSML desteklemez: etiketleri at, düz metin gönder (hız speakingRate ile)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
        plain = re.sub(r"\s+([,.:;!?])", r"\1", plain)
        inp = {"text": plain}
        if os.environ.get("TTS_PAUSE"):  # Chirp3 markup: cümle sonlarına doğal nefes boşluğu ([pause short] / [pause])
            pk = os.environ.get("TTS_PAUSE_TAG", "[pause short]")
            inp = {"markup": re.sub(r"([.?])\s+(?=\S)", lambda m: m.group(1) + " " + pk + " ", plain)}
        body = {"input": inp, "voice": {"languageCode": voice[:5], "name": voice},
                "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR, "speakingRate": rate}}
    else:
        body = {"input": {"ssml": text} if text.startswith("<speak") else {"text": text}, "voice": {"languageCode": voice[:5], "name": voice},
                "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR, "speakingRate": rate}}
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
    raw = base64.b64decode(json.load(urllib.request.urlopen(req))["audioContent"])
    tmp = path + ".raw.wav"
    open(tmp, "wb").write(raw)
    # baştaki/sondaki sessizliği kırp, sona 80 ms bırak
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.08",
                    "-ac", "1", "-ar", str(SR), path], check=True)
    os.remove(tmp)
    if gain_db or pitch != 1.0:  # vurgulu parça: biraz yüksek ses ve ince perde
        t2 = path + ".fx.wav"
        af = f"volume={gain_db}dB" + (f",asetrate={int(SR * pitch)},aresample={SR},atempo={1 / pitch:.4f}" if pitch != 1.0 else "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", af, "-ar", str(SR), t2], check=True)
        os.replace(t2, path)


def norm(w):
    return re.sub(r"[^\wçğıöşü]", "", w.lower().replace("İ", "i").replace("I", "ı"))


from faster_whisper import WhisperModel  # noqa: E402

model = WhisperModel("small", device="cpu", compute_type="int8")


def align(text, wav, lang=None):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    segs, _ = model.transcribe(a, language=lang or voice[:2], word_timestamps=True)
    hw = [w for s in segs for w in s.words]
    dur = len(a) / 16000
    toks = re.sub(r"<[^>]+>", " ", text).split()  # SSML etiketleri hizalamada yok sayılır
    times = [None] * len(toks)
    sm = difflib.SequenceMatcher(a=[norm(t) for t in toks], b=[norm(w.word) for w in hw], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace"):
            if j2 - j1 == i2 - i1:  # aynı sayıda kelime: birebir eşle
                for k in range(i2 - i1):
                    times[i1 + k] = (hw[j1 + k].start, hw[j1 + k].end)
            elif j2 > j1:
                s0, e0 = hw[j1].start, hw[j2 - 1].end
                n = i2 - i1
                for k in range(n):  # eşleşen aralığı metin kelimelerine paylaştır
                    times[i1 + k] = (s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n)
    # eşleşmeyenleri komşulardan doldur
    for i in range(len(toks)):
        if times[i] is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(i + 1, len(toks)) if times[j]), dur)
            times[i] = (prev, max(prev + 0.05, nxt))
    return {"words": [{"text": t, "start": round(s, 3), "end": round(e, 3)} for t, (s, e) in zip(toks, times)]}



def sib_ratio(path):
    """İlk 180 ms'de 4-10 kHz (ıslık sesi, "s") enerji oranı; kelime başındaki "s" zayıf/yok ise düşük çıkar."""
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    i0 = int(np.argmax(np.abs(a) > 0.004)); seg = a[i0:i0 + int(0.18 * 44100)]
    if len(seg) < 1000: return 1.0
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / 44100)
    return float(sp[(f > 4000) & (f < 10000)].sum() / (sp.sum() + 1e-9))


SEG = re.compile(r"\{\{(.+?)\}\}|\(\((.+?)\)\)")


def segmented(k, text, wav):
    """{{english}} parçaları en-US Chirp3 (aynı konuşmacı), ((vurgulu)) parçalar yavaş + yüksek, kalanı tr-TR."""
    plain = re.sub(r"<[^>]+>", " ", text)
    parts, pos = [], 0
    for m in SEG.finditer(plain):
        if m.start() > pos: parts.append(("tr", plain[pos:m.start()]))
        parts.append(("en", m.group(1)) if m.group(1) else ("emph", m.group(2)))
        pos = m.end()
    if pos < len(plain): parts.append(("tr", plain[pos:]))
    spk = voice.split("-")[-1]
    segs = []  # (wav yolu, [(kelime, başlangıç, bitiş)])
    kinds = []
    for i, (kind, t) in enumerate(parts):
        t = re.sub(r"\s+", " ", t).strip()
        if not t: continue
        lead = re.match(r"^[:,.;!?]+", t)
        if lead and segs:  # baştaki noktalama önceki kelimeye yapışır
            pw = segs[-1][1]; pw[-1] = (pw[-1][0] + lead.group(0), pw[-1][1], pw[-1][2]); t = t[lead.end():].strip()
            if not t: continue
        p = f"{wav}.{i}.wav"
        if kind == "en":
            for attempt in range(7):  # "st" ile başlayan kelimede başlangıç "s" sesi zayıfsa (TTS bazen yutuyor) yeniden üret
                synth(t, p, voice=f"en-US-Chirp3-HD-{spk}", rate=rate)
                if not t.lower().startswith("st") or sib_ratio(p) >= 0.4: break
                print("  (s sesi zayıf, yeniden üretiliyor:", t, ")", file=sys.stderr)
        elif kind == "emph":
            synth(t, p, rate=rate * 0.97, gain_db=2, pitch=1.015)
        else:
            synth(t, p)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
        if kind == "en":
            ws = t.split(); tot = sum(len(w) for w in ws); acc = 0.0; ww = []
            for w in ws:
                d = dur * len(w) / tot; ww.append((w, acc, acc + d)); acc += d
        else:
            ww = [(x["text"], x["start"], x["end"]) for x in align(t, p, voice[:2])["words"]]
        segs.append((p, ww)); kinds.append(kind)
    # birleştir: parçalar arası 30 ms boşluk
    cat = [];  off = 0.0; words = []
    base_gap = float(os.environ.get("TTS_GAP", "0.03"))  # parçalar arası boşluk (sn)
    en_gap = float(os.environ.get("TTS_EN_GAP", str(base_gap)))  # art arda iki İngilizce parça arası (kelimeler arası kısa duraklama)
    lst = os.path.join(out, k + ".list.txt")
    with open(lst, "w") as f:
        for idx, (p, ww) in enumerate(segs):
            gap = en_gap if kinds[idx] == "en" and idx + 1 < len(kinds) and kinds[idx + 1] == "en" else base_gap
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
            for w, a, b in ww: words.append({"text": w, "start": round(off + a, 3), "end": round(off + b, 3)})
            f.write(f"file '{os.path.abspath(p)}'\n"); off += dur + gap
            sil = p + ".sil.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(gap), sil], check=True)
            f.write(f"file '{os.path.abspath(sil)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "1", "-ar", str(SR), wav], check=True)
    for p, _ in segs:
        for q in (p, p + ".sil.wav"):
            if os.path.exists(q): os.remove(q)
    os.remove(lst)
    return {"words": words}


for line in open(lines_path, encoding="utf-8"):
    if not line.strip():
        continue
    k, text = line.rstrip("\n").split("\t", 1)
    wav = os.path.join(out, k + ".wav")
    if SEG.search(text):
        al = segmented(k, text, wav)
    else:
        if not os.environ.get("TTS_ALIGN_ONLY"):
            synth(text, wav)
        al = align(text, wav)
    json.dump(al, open(os.path.join(out, k + ".align.json"), "w"), ensure_ascii=False, indent=0)
    print(k, " ".join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]" for w in al["words"]))
