"""Burned-in subtitles: one line per narrated sentence, always at the bottom; titles keep clear of them."""
import json, re
from engine.core import ROOT


def stamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


NUMERALS = {"one thousand six hundred and seventy": "1,670", "twenty-one kilometres": "21~kilometres",
            "twenty-four hour": "24-hour"}
LINE = 52
WEAK = {"a", "an", "the", "of", "from", "to", "and", "or", "in", "on", "at", "that", "than", "is"}


def weak(a):
    return 14 if a.split()[-1].lower() in WEAK else 0


def two_lines(words):
    """Most even split into two lines, preferring to break after punctuation."""
    text = " ".join(words)
    if len(text) <= LINE:
        return [text]
    def cost(i):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        return max(len(a), len(b)) + weak(a) - (9 if re.search(r"[,.:;?]$", a) else 0)
    i = min(range(1, len(words)), key=cost)
    return [" ".join(words[:i]), " ".join(words[i:])]


def pages(text):
    """Screen-sized pieces of at most two lines, split at punctuation where possible."""
    words = text.split()
    if len(text) <= 2 * LINE - 6:
        return [two_lines(words)]
    def cost(i):
        a = " ".join(words[:i])
        return abs(len(a) - len(text) / 2) + weak(a) - (22 if re.search(r"[,.:;?]$", a) else 0)
    i = min(range(2, len(words) - 1), key=cost)
    return pages(" ".join(words[:i])) + pages(" ".join(words[i:]))


def build(film):
    sentences = json.loads((ROOT / "timing.json").read_text())["sentences"]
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
            line = "\\N".join(page).replace("~", " ")
            events.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},S,,0,0,0,,{line}")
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
