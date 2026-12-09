"""Tanıtım (avatar) videosu sesi: avatar konuşması + sakin lo-fi altlık (konuşmada kısılır) + geçiş efektleri.
Enstrümanlar 01-tanitim-videosu/tools/make_audio.py'den alınır. Çıktı: assets/audio/mix.wav
"""
import os, subprocess, wave
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(R), "01-tanitim-videosu", "tools", "make_audio.py")).read().split("# ---------------- müzik")[0]
g = {"__file__": "/dev/null/x"}; exec(src.replace("os.makedirs(OUT, exist_ok=True)", ""), g)
SR, add, pad, pluck, bass, kick, hat, whoosh, pop, chime = (g[k] for k in "SR add pad pluck bass kick hat whoosh pop chime".split())
DUR = 34.4; N = int(SR * DUR); BEAT = 60 / 92

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

voice = load(f"{R}/assets/audio/avatar.wav")
voice = voice / (np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) + 1e-9) * 0.16
vbuf = np.zeros(N); vbuf[: len(voice)] = voice[:N]

music = np.zeros((N, 2))
prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
t0, bar = 0.0, 0
while t0 < DUR:
    root, ch = prog[bar % 4]
    add(music, pad(ch, 4 * BEAT + 0.1), t0, 0.22)
    for k in range(8):
        at = t0 + k * BEAT / 2
        add(music, pluck(ch[[0, 2, 1, 2, 0, 1, 2, 1][k]] + 12), at, 0.16, pan=-0.3 if k % 2 else 0.3)
    for k in range(4):
        at = t0 + k * BEAT
        add(music, kick(), at, 0.38 if k in (0, 2) else 0.0)
        add(music, hat(), at + BEAT / 2, 0.08, pan=0.4)
    add(music, bass(root, 2 * BEAT * 0.95), t0, 0.22); add(music, bass(root, 2 * BEAT * 0.95), t0 + 2 * BEAT, 0.18)
    t0 += 4 * BEAT; bar += 1

# konuşma varken müziği kıs (yumuşak zarf)
envv = np.abs(vbuf); win = int(0.25 * SR)
envv = np.convolve(envv, np.ones(win) / win, mode="same")
duck = 1 - 0.55 * np.clip(envv / 0.04, 0, 1)
music *= duck[:, None]
fade = np.ones(N); fs = int(33.3 * SR); fade[fs:] = np.linspace(1, 0, N - fs); music *= fade[:, None]

sfx = np.zeros((N, 2))
for at in (7.45, 21.0, 22.3, 27.75):           # PiP giriş/çıkış
    add(sfx, whoosh(0.4), at - 0.15, 0.32)
for at in (9.05, 11.10, 13.10, 16.00, 17.40, 19.35, 24.80):  # klip değişimleri
    add(sfx, whoosh(0.25, up=False), at - 0.1, 0.16)
for i, at in enumerate((7.6, 9.1, 11.15, 13.15, 16.05, 17.45, 19.4, 22.6)):  # özellik listesi
    add(sfx, pop(700 + i * 60), at, 0.35)
add(sfx, pop(900), 0.15, 0.4); add(sfx, chime([523.25, 659.25, 783.99, 1046.5]), 2.75, 0.45)
add(sfx, chime([587.33, 783.99, 987.77, 1174.66], step=0.09, last=0.45), 29.05, 0.45)
add(sfx, chime([523.25, 783.99, 1046.5], step=0.1, last=0.8), 31.15, 0.5)

mix = music * 0.55 + sfx * 0.6 + np.stack([vbuf, vbuf], 1)
tmp = f"{R}/assets/audio/_mix_raw.wav"
pcm = (np.clip(mix / max(1.0, np.max(np.abs(mix)) / 0.95), -1, 1) * 32767).astype("<i2")
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), f"{R}/assets/audio/mix.wav"], check=True)
os.remove(tmp); print("ok")
