"""Google Cloud TTS ile bölüm seslendirmesi + kelime zamanları.

Her satır için: Google TTS (varsayılan tr-TR-Wavenet-E) -> sessizlik kırpılmış WAV,
whisper ile kelime zamanları -> metindeki kelimelerle eşleştirilmiş <id>.align.json
(ElevenLabs forced-alignment biçimi: {"words": [{"text", "start", "end"}]}).

Kullanım: python3 tools/tts_google.py <lines.tsv> <çıktı klasörü> [ses adı] [hız]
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


def synth(text, path):
    if "Chirp3" in voice:  # Chirp3-HD SSML desteklemez: etiketleri at, düz metin gönder (hız speakingRate ile)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
        plain = re.sub(r"\s+([,.:;!?])", r"\1", plain)
        body = {"input": {"text": plain}, "voice": {"languageCode": voice[:5], "name": voice},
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


def norm(w):
    return re.sub(r"[^\wçğıöşü]", "", w.lower().replace("İ", "i").replace("I", "ı"))


from faster_whisper import WhisperModel  # noqa: E402

model = WhisperModel("small", device="cpu", compute_type="int8")


def align(text, wav):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    segs, _ = model.transcribe(a, language=voice[:2], word_timestamps=True)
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


for line in open(lines_path, encoding="utf-8"):
    if not line.strip():
        continue
    k, text = line.rstrip("\n").split("\t", 1)
    wav = os.path.join(out, k + ".wav")
    if not os.environ.get("TTS_ALIGN_ONLY"):
        synth(text, wav)
    al = align(text, wav)
    json.dump(al, open(os.path.join(out, k + ".align.json"), "w"), ensure_ascii=False, indent=0)
    print(k, " ".join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]" for w in al["words"]))
