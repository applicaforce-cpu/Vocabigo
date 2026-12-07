"""Beat listesinden (JSON) seslendirme üretir: Google Cloud TTS -> kırpılmış WAV.
Çıktı: <out>/<id>.wav, <out>/beats.json (id, voice, text, dur, env: ~20 fps ağız zarfı 0..1)
Kullanım: python3 tts_beats.py beats.json <out klasörü>
beats.json: [{"id":"b01","voice":"tr-TR-Wavenet-B","text":"...","rate":1.0,"pitch":0}, ...]  (text "<speak" ile başlarsa SSML)
Ağ: texttospeech.googleapis.com (ortamda x-goog-api-key proxy ile eklenir)."""
import base64, json, os, subprocess, sys, urllib.request
import numpy as np

beats = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
SR = 44100

def synth_one(seg, rate, pitch, path):
    ssml = seg["text"].startswith("<speak")
    cfg = {"audioEncoding": "LINEAR16", "sampleRateHertz": SR, "speakingRate": seg.get("rate", rate)}
    if "Chirp" not in seg["voice"]: cfg["pitch"] = pitch  # Chirp3-HD pitch desteklemez
    body = {"input": {"ssml": seg["text"]} if ssml else {"text": seg["text"]},
            "voice": {"languageCode": seg["voice"][:5], "name": seg["voice"]}, "audioConfig": cfg}
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
    raw = base64.b64decode(json.load(urllib.request.urlopen(req))["audioContent"])
    open(path, "wb").write(raw)

def synth(b, path):
    """b["segs"] = [{"voice","text"}, ...] verilirse parçalar (TR/EN karışık) arka arkaya birleştirilir."""
    segs = b.get("segs") or [{"voice": b["voice"], "text": b["text"]}]
    parts = []
    for i, sg in enumerate(segs):
        pp = f"{path}.seg{i}.wav"; synth_one(sg, b.get("rate", 1.0), b.get("pitch", 0), pp); parts.append(pp)
    tmp = path + ".raw.wav"
    if len(parts) == 1: os.replace(parts[0], tmp)
    else:
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for pp in parts: cmd += ["-i", pp]
        cmd += ["-filter_complex", "".join(f"[{i}:a]aresample={SR},aformat=sample_fmts=s16:channel_layouts=mono,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05[s{i}];" for i in range(len(parts))) + "".join(f"[s{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]", "-map", "[o]", tmp]
        subprocess.run(cmd, check=True)
        for pp in parts: os.remove(pp)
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
