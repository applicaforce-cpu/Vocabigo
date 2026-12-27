"""Ses ayarlari referans daldaki popsci filmiyle ayni: bm_lewis, hiz 1.0, 70 Hz ustu, tepe 0.9.
Kokoro (Apache-2.0) + faster-whisper (MIT) kelime hizalama -> out/vo, out/timing.json, out/alignment.json"""
import difflib, json, re
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
from scipy.signal import butter, sosfilt, resample_poly
from script import SCENES, SAY

R = Path(__file__).parent
(R / "out/vo").mkdir(parents=True, exist_ok=True)
k = Kokoro(str(R / "models/kokoro-v1.0.onnx"), str(R / "models/voices-v1.0.bin"))
w = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=str(R / "models/whisper"))


def speak(text):
    for a, b in SAY.items():
        text = text.replace(a, b)
    parts = re.split(r"(\|\||\|)", text)
    out = []
    for p in parts:
        if p in ("|", "||"):
            out.append(np.zeros(int(48000 * (0.45 if p == "|" else 0.85))))
        elif p.strip():
            a, sr = k.create(p.strip(), voice="bm_lewis", speed=1.0, lang="en-gb")
            a = sosfilt(butter(2, 70, "high", fs=48000, output="sos"), resample_poly(a.astype(float), 48000, sr))
            out.append(a / np.abs(a).max() * 0.9)
    return np.concatenate(out)


def plain(s):
    return " ".join(s.replace("|", " ").split())


def key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


timing, align, report = {}, {}, []
for name, lead, tail, lines in SCENES:
    t, items, words = lead, [], []
    for i, (en, tr) in enumerate(lines):
        a = speak(en)
        f = R / f"out/vo/{name}_{i}.wav"
        sf.write(f, a, 48000, subtype="PCM_24")
        segs, _ = w.transcribe(resample_poly(a, 1, 3).astype(np.float32), word_timestamps=True, language="en", beam_size=5)
        got = [x for s in segs for x in s.words]
        words += [{"w": key(x.word), "s": round(t + x.start, 2), "e": round(t + x.end, 2)} for x in got]
        want = [key(x) for x in plain(en).split()]
        ratio = difflib.SequenceMatcher(None, "".join(want), "".join(key(x.word) for x in got)).ratio()
        report.append((name, i, round(ratio, 2), "".join(x.word for x in got).strip()))
        items.append({"file": f.name, "start": round(t, 2), "end": round(t + len(a) / 48000, 2), "en": plain(en), "tr": tr})
        t += len(a) / 48000 + 0.28
    timing[name] = {"dur": round((t - 0.28 + tail) * 30) / 30, "lines": items}
    align[name] = words
for n, v in (("timing", timing), ("alignment", align)):
    (R / f"out/{n}.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
for n, v in timing.items():
    print(f"{n:11s} {v['dur']:6.2f}")
print("toplam", round(sum(v["dur"] for v in timing.values()), 1))
print("esleme < 1.00:")
for r in report:
    if r[2] < 1:
        print("  ", r)
