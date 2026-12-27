"""Kokoro (Apache-2.0) ile yerel seslendirme -> out/vo/*.wav + out/timing.json"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script import SCENES

R = Path(__file__).parent
k = Kokoro(str(R / "models/kokoro-v1.0.onnx"), str(R / "models/voices-v1.0.bin"))
(R / "out/vo").mkdir(parents=True, exist_ok=True)
timing = {}
for name, mind, lead, lines in SCENES:
    t, items = lead, []
    for i, (en, tr) in enumerate(lines):
        a, sr = k.create(en, voice="bm_lewis", speed=0.95, lang="en-gb")
        sf.write(R / f"out/vo/{name}_{i}.wav", a, sr)
        items.append({"file": f"{name}_{i}.wav", "start": round(t, 2), "end": round(t + len(a) / sr, 2), "en": en, "tr": tr})
        t += len(a) / sr + 0.35
    timing[name] = {"dur": round(max(mind, t + 0.9), 2), "lines": items}
(R / "out/timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=1))
for n, v in timing.items():
    print(n, v["dur"], [(l["start"], l["end"]) for l in v["lines"]])
print("toplam", sum(v["dur"] for v in timing.values()))
