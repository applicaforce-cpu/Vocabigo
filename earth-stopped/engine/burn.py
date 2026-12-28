"""Burned-in subtitles: one line per narrated sentence, moved to the top while a graphic fills the bottom."""
import json, re
from engine.core import ROOT


def stamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


NUMERALS = {"one thousand six hundred and seventy": "1,670", "twenty-one kilometres": "21 kilometres",
            "twenty-four hour": "24-hour"}
LINE = 52


def two_lines(words):
    """Most even split into two lines, preferring to break after punctuation."""
    text = " ".join(words)
    if len(text) <= LINE:
        return [text]
    def cost(i):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        return max(len(a), len(b)) - (9 if re.search(r"[,.:;?]$", a) else 0)
    i = min(range(1, len(words)), key=cost)
    return [" ".join(words[:i]), " ".join(words[i:])]


def pages(text):
    """Screen-sized pieces of at most two lines, split at punctuation where possible."""
    words = text.split()
    if len(text) <= 2 * LINE - 6:
        return [two_lines(words)]
    def cost(i):
        a = " ".join(words[:i])
        return abs(len(a) - len(text) / 2) - (22 if re.search(r"[,.:;?]$", a) else 0)
    i = min(range(2, len(words) - 1), key=cost)
    return pages(" ".join(words[:i])) + pages(" ".join(words[i:]))


def build(film):
    sentences = json.loads((ROOT / "timing.json").read_text())["sentences"]
    busy = [(t["in"], t["out"]) for t in film["titles"] if t["pos"][1] > 620]
    high = [(t["in"], t["out"]) for t in film["titles"] if t["pos"][1] < 300 and t["pos"][0] > 600]
    maps = [(s["start"], s["end"]) for s in film["scenes"] if s["type"] == "map"]
    events = []
    for s in sentences[:-1]:                          # the closing question is already on screen as a title
        text = s["text"]
        for spoken, shown in NUMERALS.items():
            text = text.replace(spoken, shown)
        screens = pages(text)
        total = sum(len(" ".join(p)) for p in screens)
        a = s["start"]
        for page in screens:
            b = a + (s["end"] - s["start"]) * len(" ".join(page)) / total
            over = lambda spans: any(a < y and b > x for x, y in spans)
            top, margin = "", 0
            if over(maps):                            # the map carries labels top and bottom: sit just above them
                margin = 230 if over(high) else 100 if over(busy) else 170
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
