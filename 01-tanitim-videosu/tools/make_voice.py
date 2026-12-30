"""VocaBigo tanıtım videosu seslendirmesi: Google Cloud TTS Chirp3-HD Puck (diğer seriyle aynı ses).

1) Satırları üret (data/lines.tsv -> assets/vo/lNN.wav + .align.json), repo kökünden:
   TTS_GAP=0.12 python3 tools/tts_google.py 01-tanitim-videosu/data/lines.tsv 01-tanitim-videosu/assets/vo tr-TR-Chirp3-HD-Puck 1.06
2) Bu betik (klasörün içinden): python3 tools/make_voice.py
   Satırları sahne zamanlarına yerleştirir, assets/audio/voice.wav ve music_ducked.wav (konuşmada kısılan müzik) üretir.
   Müzik/efekt: python3 tools/make_audio.py (önce çalıştırılır). Sahne zamanları index.html ve make_audio.py ile aynı olmalı.
"""
import json
import os
import subprocess
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
AUDIO = os.path.join(ROOT, "assets", "audio")
SR = 44100
DUR = 25.4

# satır başlangıçları (sn): her satır kendi sahnesiyle hizalı (sahne başı = başlangıç - 0.1)
PLACE = {"l01": 0.10, "l02": 3.87, "l03": 6.57, "l04": 8.55, "l05": 13.63,
         "l06": 15.50, "l07": 18.16, "l08": 20.64, "l09": 22.64}


def read_mono(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768


def main():
    track = np.zeros(int(SR * DUR), dtype=np.float32)
    keys = sorted(PLACE)
    for i, k in enumerate(keys):
        x = read_mono(os.path.join(ROOT, "assets", "vo", k + ".wav"))
        s = int(PLACE[k] * SR)
        end = PLACE[k] + len(x) / SR
        nxt = PLACE[keys[i + 1]] if i + 1 < len(keys) else DUR
        print(f"{k}: {PLACE[k]:5.2f} → {end:5.2f} sn" + ("  UYARI: sonrakine taşıyor" if end > nxt else ""))
        track[s:s + len(x)] += x[: len(track) - s]
    json.dump(PLACE, open(os.path.join(ROOT, "data", "place.json"), "w"), indent=1)
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "raw.wav")
        with wave.open(raw, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(track, -1, 1) * 32767).astype("<i2").tobytes())
        voice = os.path.join(AUDIO, "voice.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
                        "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "2", voice], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUDIO, "music.wav"), "-i", voice,
                        "-filter_complex",
                        "[1:a]asplit=1[sc];[0:a][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350:makeup=1[m]",
                        "-map", "[m]", "-ar", str(SR), os.path.join(AUDIO, "music_ducked.wav")], check=True)
    print("ok")


if __name__ == "__main__":
    main()
