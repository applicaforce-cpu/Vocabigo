"""Burned-in subtitles: one line per narrated sentence, moved to the top while a graphic fills the bottom."""
import json, textwrap
from engine.core import ROOT


def stamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def build(film):
    sentences = json.loads((ROOT / "timing.json").read_text())["sentences"]
    busy = [(t["in"], t["out"]) for t in film["titles"] if t["pos"][1] > 620]
    high = [(t["in"], t["out"]) for t in film["titles"] if t["pos"][1] < 300 and t["pos"][0] > 600]
    maps = [(s["start"], s["end"]) for s in film["scenes"] if s["type"] == "map"]
    events = []
    for s in sentences[:-1]:                          # the closing question is already on screen as a title
        lines = textwrap.wrap(s["text"], 46)
        pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        total = sum(len(" ".join(p)) for p in pages)
        a = s["start"]
        for page in pages:
            b = a + (s["end"] - s["start"]) * len(" ".join(page)) / total
            over = lambda spans: any(a < y and b > x for x, y in spans)
            top, margin = "", 0
            if over(maps):                            # the map carries labels top and bottom: sit just above them
                margin = 230 if over(high) else 100
            elif over(busy) and not over(high):
                top = "{\\an8}"
            elif over(busy):
                margin = 280
            events.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},S,,0,0,{margin},,{top}" + "\\N".join(page))
            a = b
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Inter,46,&H00F2F6F8,&H30100A08,&H80000000,0,1,3.2,1.4,2,240,240,48

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = ROOT / "cache" / "subtitles.ass"
    out.parent.mkdir(exist_ok=True)
    out.write_text(head + "\n".join(events) + "\n")
    return f"ass={out}:fontsdir={ROOT / 'assets' / 'fonts'}"
