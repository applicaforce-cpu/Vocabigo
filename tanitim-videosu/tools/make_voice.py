"""VocaBigo tanıtım videosu için Türkçe seslendirme üretir (Piper TTS, tr_TR-dfki-medium).

Gerekenler: pip install piper-tts numpy; ffmpeg
Ses modeli: https://huggingface.co/rhasspy/piper-voices/tree/main/tr/tr_TR/dfki/medium
Kullanım: python3 tools/make_voice.py <model.onnx>
Çıktılar: assets/audio/voice.wav ve assets/audio/music_ducked.wav (konuşma sırasında kısılan müzik)
"""
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "..", "assets", "audio")
SR = 44100
DUR = 24.0

# (başlangıç sn, konuşma hızı (küçük = hızlı), metin) — sahne zamanlarına göre
LINES = [
    (0.10, 0.88, "İngilizce kelime öğrenmeye başladın... ve yine yarım mı kaldı?"),
    (3.40, 0.84, "Sorun sende değildi. Yöntemdeydi."),
    (6.00, 1.00, "Tanış: VokaBigo!"),
    (8.30, 0.95, "A birden C ikiye, tam altı bin dokuz yüz doksan altı kelime."),
    (12.60, 1.00, "Otuz soruda seviyeni öğren."),
    (16.00, 1.00, "Neyi bildiğini, tek bakışta gör."),
    (19.05, 1.00, "Liglerde yarış, düello yap!"),
    (21.30, 0.95, "Günde sadece beş dakika. Hemen dene!"),
]


def read_mono(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768


def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.02 * SR))
    b = min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:b]


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main(model):
    track = np.zeros(int(SR * DUR), dtype=np.float32)
    with tempfile.TemporaryDirectory() as tmp:
        for i, (start, scale, text) in enumerate(LINES):
            out = os.path.join(tmp, f"l{i}.wav")
            subprocess.run(
                [sys.executable, "-m", "piper", "-m", model, "--length-scale", str(scale), "-f", out],
                input=text.encode("utf-8"), check=True, capture_output=True,
            )
            x = trim(read_mono(out))
            s = int(start * SR)
            end = s + len(x)
            nxt = int(LINES[i + 1][0] * SR) if i + 1 < len(LINES) else len(track)
            if end > nxt:
                print(f"UYARI: satır {i + 1} {(end - nxt) / SR:.2f} sn taşıyor: {text}")
            x = x[: len(track) - s]
            track[s : s + len(x)] += x
            print(f"satır {i + 1}: {start:5.2f} → {start + len(x) / SR:5.2f} sn")
        raw = os.path.join(tmp, "voice_raw.wav")
        write_wav(raw, track)
        voice = os.path.join(AUDIO, "voice.wav")
        # sesi toparla: alçak frekansları kes, hafif sıkıştır, -16 LUFS'a getir
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
             "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
             "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "2", voice],
            check=True,
        )
        # konuşma sırasında müziği kıs (sidechain)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUDIO, "music.wav"), "-i", voice,
             "-filter_complex",
             "[1:a]asplit=1[sc];[0:a][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350:makeup=1[m]",
             "-map", "[m]", "-ar", str(SR), os.path.join(AUDIO, "music_ducked.wav")],
            check=True,
        )
    print("ok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
