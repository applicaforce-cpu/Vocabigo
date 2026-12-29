"""Burns the narration into a finished film as subtitles (no re-render needed).

    python -m engine.subtitles projects/<slug>/film.json projects/<slug>/videos/film-vN.mp4

Lines move to the top of the frame while a graphic or title occupies the bottom.
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path


LIMIT = "alimiter=limit=0.72:level=false,aresample=48000"


def stamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def build(film_path):
    film = json.loads(Path(film_path).read_text())
    project = Path(film_path).parent
    sentences = json.loads((project / "timing.json").read_text())["sentences"]
    busy = [(w["in"], w["out"]) for w in film["overlays"]
            if w["kind"] in ("stat", "lower", "question", "ledger") or (w["kind"] == "bars" and not w.get("top"))]
    busy += [(t["in"], t["out"]) for t in film["titles"]]
    events = []
    plain = lambda x: "".join(c for c in x.upper() if c.isalnum())
    shown = {plain(w["text"]) for w in film["overlays"] if w["kind"] == "question"}
    for s in sentences:
        if plain(s["text"]) in shown:
            continue
        lines = textwrap.wrap(s["text"], 46)
        if len(lines) > 2:                           # spread long sentences evenly, no two-word last page
            room = 2 * -(-len(lines) // 2)
            for width in range(max(len(s["text"]) // room, 12), 47):
                even = textwrap.wrap(s["text"], width)
                if len(even) <= room and all(len(x) <= 46 for x in even):
                    lines = even
                    break
        pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        total = sum(len(" ".join(p)) for p in pages)
        a = s["start"]
        for page in pages:
            if len(page) == 2:                       # balance the two lines, no lonely last word
                joined = " ".join(page)
                for width in range(len(joined) // 2, 47):
                    even = textwrap.wrap(joined, width)
                    if len(even) == 2:
                        page = even
                        break
            b = a + (s["end"] - s["start"]) * len(" ".join(page)) / total
            top = any(a < y and b > x for x, y in busy)
            events.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},S,,0,0,0,,{'{' + chr(92) + 'an8}' if top else ''}"
                          + "\\N".join(page))
            a = b
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Inter,48,&H00F2F6F8,&H18100A08,&H60000000,0,1,3.6,1.8,2,240,240,48

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = project / "cache" / "subtitles.ass"
    out.write_text(head + "\n".join(events) + "\n")
    return out


def main(film_path, video):
    ass, video = build(film_path), Path(video)
    vf = f"ass={ass}:fontsdir={Path(__file__).parent.parent / 'assets' / 'fonts'}"
    master = video.with_name(video.stem + "-altyazili.mp4")
    small = video.with_name(video.stem + "-altyazili-onizleme.mp4")
    if master.exists() or small.exists():
        sys.exit("output exists; finished videos are never overwritten")
    base = ["ffmpeg", "-n", "-loglevel", "error", "-i", str(video)]
    subprocess.run(base + ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-af", LIMIT, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(master)], check=True)
    log = str(ass.parent / "x264pass")
    rate = ["-vf", "hqdn3d=2:2:3:3," + vf, "-c:v", "libx264", "-preset", "slow", "-b:v", "1150k", "-passlogfile", log]
    subprocess.run(base + rate + ["-pass", "1", "-an", "-f", "null", "-"], check=True)
    subprocess.run(base + rate + ["-pass", "2", "-maxrate", "4M", "-bufsize", "8M", "-pix_fmt", "yuv420p",
                                  "-af", LIMIT, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(small)], check=True)
    print(master, small)


if __name__ == "__main__":
    main(*sys.argv[1:3])
