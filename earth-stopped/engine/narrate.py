"""Script markdown -> narration.wav + timing.json + subtitles (.srt), sentence by sentence.

  python -m engine.narrate projects/<slug>
Lines start with [F] fact, [I] interpretation or [S] speculation; untagged prose is narration too.
"""
import hashlib, json, re, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from engine.core import ROOT
from engine.audio import SR, filt, load_voice

VOICE, SPEED = "bm_george", 0.965
SAY = {"Witold Fraczek": "Veetold Frahnchek"}   # spoken form only
# deliberate silences after these sentences (seconds added)
PAUSE = {"Not slows.": 0.6, "Stops.": 2.2, "You.": 1.6, "They won't.": 1.8, "Look up.": 1.6, "A walking pace.": 1.4}


def parse(md):
    out, part, para = [], 0, 0
    for line in md.splitlines():
        if line.startswith("## "):
            part += 1
            continue
        if part == 0 or not line.strip() or line.startswith("#"):
            continue
        m = re.match(r"\[([FHS])\]\s*(.*)", line)
        tag, text = (m.group(1), m.group(2)) if m else ("", line.strip())
        para += 1
        for s in re.split(r"(?<=[.?!])\s+(?=[A-Z])", text):
            out.append({"part": part, "para": para, "tag": tag, "text": s})
    return out


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main(project):
    project = Path(project)
    cache = project / "cache" / "tts"
    cache.mkdir(parents=True, exist_ok=True)
    sents = parse((project / "docs" / "script.md").read_text())
    voice = None
    t, chunks = 1.2, []
    for i, s in enumerate(sents):
        spoken = s["text"]
        for k, v in SAY.items():
            spoken = spoken.replace(k, v)
        f = cache / (hashlib.sha1(f"{VOICE}{SPEED}{spoken}".encode()).hexdigest()[:16] + ".wav")
        if not f.exists():
            voice = voice or load_voice()
            a, sr = voice.create(spoken, voice=VOICE, speed=SPEED, lang="en-gb")
            a = filt(resample_poly(a.astype(float), SR, sr), 70, "high")
            sf.write(f, a / np.abs(a).max() * 0.9, SR, subtype="PCM_24")
        a = sf.read(f)[0]
        if i:
            p = sents[i - 1]
            t += 2.2 if s["part"] != p["part"] else 0.8 if s["para"] != p["para"] else 0.35
            t += PAUSE.get(p["text"], 0.0)
        s["start"], s["end"] = round(t, 3), round(t + len(a) / SR, 3)
        chunks.append((t, a))
        t = s["end"]
    total = round(t + 4.0, 2)
    track = np.zeros(int(total * SR))
    for at, a in chunks:
        k = int(at * SR)
        track[k:k + len(a)] += a
    sf.write(project / "cache" / "narration.wav", track, SR, subtype="PCM_24")
    (project / "timing.json").write_text(json.dumps({"duration": total, "sentences": sents}, indent=1))
    (project / "docs" / "subtitles_en.srt").write_text("".join(
        f"{i}\n{stamp(s['start'])} --> {stamp(s['end'])}\n{s['text']}\n\n" for i, s in enumerate(sents, 1)))
    print(f"{len(sents)} sentences, {total / 60:.2f} min")


if __name__ == "__main__":
    main(sys.argv[1])
