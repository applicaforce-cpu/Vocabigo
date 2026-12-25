"""Manifestteki sesleri Whisper'dan gecirir; kelime zaman damgalari (alignment.json) ve orijinal yazimli .srt uretir.
Kullanim: 03_align_whisper.py <ses klasoru>"""
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

d = Path(sys.argv[1]).resolve()
def load16k(f):
    a, sr = sf.read(str(f), dtype="float32")
    n = int(len(a) * 16000 / sr)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")

ts = lambda t: f"{int(t)//3600:02}:{int(t)//60%60:02}:{int(t)%60:02},{int(t*1000)%1000:03}"

def narration_mode():
    """Tek anlatim dosyasi: orijinal kelimeleri Whisper zamanlariyla eslestirir -> alignment.json + narration.srt"""
    import difflib, re
    from textlib import config, normalize
    cfg = config()
    scenes = json.loads((d / "narration_manifest.json").read_text(encoding="utf-8"))
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(load16k(d / "narration.wav"), language="en", word_timestamps=True, condition_on_previous_text=False)
    heard = [(w.word, w.start, w.end) for s in segs for w in s.words]
    key = lambda w: re.sub(r"[^a-z0-9]", "", normalize(w, cfg).lower())
    words = [{"w": w, "scene": s["id"]} for s in scenes for w in s["display_text"].split()]
    m = difflib.SequenceMatcher(a=[key(w["w"]) for w in words], b=[key(h[0]) for h in heard], autojunk=False)
    hit = 0
    for a, b, n in m.get_matching_blocks():
        for k in range(n):
            words[a + k].update(start=heard[b + k][1], end=heard[b + k][2]); hit += 1
    total = sf.info(str(d / "narration.wav")).duration
    i = 0
    while i < len(words):
        if "start" in words[i]:
            i += 1; continue
        j = i
        while j < len(words) and "start" not in words[j]:
            j += 1
        t0 = words[i - 1]["end"] if i else 0.0
        t1 = words[j]["start"] if j < len(words) else total
        step = max(t1 - t0, 0) / (j - i)
        for k in range(i, j):
            words[k].update(start=t0 + step * (k - i), end=t0 + step * (k - i + 1))
        i = j
    starts = [next(w["start"] for w in words if w["scene"] == s["id"]) for s in scenes]
    starts[0] = 0.0
    bounds = starts + [total]
    out = {"match": round(hit / len(words), 3), "duration": round(total, 3),
           "scenes": [{"id": s["id"], "start": round(bounds[i], 3), "end": round(bounds[i + 1], 3)} for i, s in enumerate(scenes)],
           "words": [{"w": w["w"], "scene": w["scene"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in words]}
    (d / "alignment.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    cues, cur = [], []
    for w in out["words"]:
        cur.append(w)
        n = len(" ".join(c["w"] for c in cur))
        if re.search(r"[.?!]$", w["w"]) or n > 70 or (n > 40 and w["w"].endswith((",", ";", ":"))):
            cues.append(cur); cur = []
    cues += [cur] if cur else []
    srt = []
    for i, c in enumerate(cues):
        end = c[-1]["end"] + 0.25
        if i + 1 < len(cues):
            end = min(end, cues[i + 1][0]["start"])
        srt.append(f"{i+1}\n{ts(c[0]['start'])} --> {ts(end)}\n{' '.join(x['w'] for x in c)}\n")
    (d / "narration.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"hizalama %{100*hit/len(words):.0f}, sure {total:.1f} sn, {len(cues)} altyazi")

if (d / "narration_manifest.json").exists():
    narration_mode()
    sys.exit()
manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
model = WhisperModel("small", device="cpu", compute_type="int8")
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
