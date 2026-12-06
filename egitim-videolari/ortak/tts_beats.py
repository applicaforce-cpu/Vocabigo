"""Beat listesinden (JSON) seslendirme üretir: Google Cloud TTS -> kırpılmış WAV.
Çıktı: <out>/<id>.wav, <out>/beats.json (id, voice, text, dur, env: ~20 fps ağız zarfı 0..1)
Kullanım: python3 tts_beats.py beats.json <out klasörü>
beats.json: [{"id":"b01","voice":"tr-TR-Wavenet-B","text":"...","rate":1.0,"pitch":0}, ...]  (text "<speak" ile başlarsa SSML)
Ağ: texttospeech.googleapis.com (ortamda x-goog-api-key proxy ile eklenir)."""
import base64, json, os, subprocess, sys, urllib.request
import numpy as np

beats = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
SR = 44100

def synth(b, path):
    ssml = b["text"].startswith("<speak")
    body = {"input": {"ssml": b["text"]} if ssml else {"text": b["text"]},
            "voice": {"languageCode": b["voice"][:5], "name": b["voice"]},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR,
                            "speakingRate": b.get("rate", 1.0), "pitch": b.get("pitch", 0)}}
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
    raw = base64.b64decode(json.load(urllib.request.urlopen(req))["audioContent"])
    tmp = path + ".raw.wav"; open(tmp, "wb").write(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.06",
                    "-ac", "1", "-ar", str(SR), path], check=True)
    os.remove(tmp)

res = []
for b in beats:
    p = os.path.join(out, b["id"] + ".wav")
    if not os.path.exists(p): synth(b, p)
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    step = 800  # 20 fps
    rms = np.array([np.sqrt(np.mean(a[i:i + step] ** 2)) for i in range(0, len(a), step)])
    env = np.clip(rms / (np.percentile(rms, 90) + 1e-9), 0, 1)
    res.append({**b, "dur": round(len(a) / 16000, 3), "env": [round(float(x), 2) for x in env]})
    print(b["id"], res[-1]["dur"], "s")
json.dump(res, open(os.path.join(out, "beats.json"), "w"), ensure_ascii=False)
