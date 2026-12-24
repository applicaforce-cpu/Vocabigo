"""Manifestteki sesleri Whisper'dan gecirir; kelime zaman damgalari (alignment.json) ve orijinal yazimli .srt uretir.
Kullanim: 03_align_whisper.py <ses klasoru>"""
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

d = Path(sys.argv[1]).resolve()
manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
model = WhisperModel("small", device="cpu", compute_type="int8")
def load16k(f):
    a, sr = sf.read(str(f), dtype="float32")
    n = int(len(a) * 16000 / sr)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")

ts = lambda t: f"{int(t)//3600:02}:{int(t)//60%60:02}:{int(t)%60:02},{int(t*1000)%1000:03}"
result, srt, offset = [], [], 0.0
for n, item in enumerate(manifest, 1):
    result_files = {}
    for kind in ("plain", "fixed"):
        f = d / f"{item['id']}_{kind}.wav"
        if f.exists():
            segs, _ = model.transcribe(load16k(f), language="en", word_timestamps=True, condition_on_previous_text=False)
            result_files[kind] = [{"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)} for s in segs for w in s.words]
    length = sf.info(str(d / f"{item['id']}_fixed.wav")).duration
    result.append({**item, "offset": round(offset, 2), "heard": result_files})
    srt.append(f"{n}\n{ts(offset)} --> {ts(offset + length)}\n{item['display_text']}\n")
    offset += length + 0.6
(d / "alignment.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
(d / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
print("tamam:", len(result), "cumle")
