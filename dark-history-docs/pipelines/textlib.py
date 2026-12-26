"""display_text -> tts_text katmani. Senaryo, ekran yazisi ve SRT hep display_text kullanir."""
import os as _os
TAG = _os.environ.get("TAG", "mini_pilot")  # mini_pilot | full
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EP = ROOT / "episodes/ep001_constantinople_what_if"
CFG = ROOT / "config/voice_config.json"

def config():
    return json.loads(CFG.read_text(encoding="utf-8"))

def sentences():
    """03_script.md'deki seslendirilecek cumleler (basliklar haric)."""
    body = (EP / "03_script.md").read_text(encoding="utf-8").split("\n## ")[1:]
    out = []
    for si, block in enumerate(body, 1):
        text = block.split("\n", 1)[1].strip()
        out += [(si, s) for s in re.split(r"(?<=[.?!])\s+", text)]
    return out

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()

def two(n):
    return ONES[n] if n < 20 else TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])

def year(y, plural):
    a, b = divmod(y, 100)
    tail = "hundred" if b == 0 else ("oh " + ONES[b] if b < 10 else two(b))
    s = f"{two(a)} {tail}"
    if plural:
        s = s[:-1] + "ies" if s.endswith("y") else s + "s"
    return s

def normalize(text, cfg):
    n = cfg["text_normalizer"]
    for old, new in n["replacements"]:
        text = re.sub(rf"\b{re.escape(old)}(?!\w)", new, text)
    if n.get("years"):
        text = re.sub(r"\b(1[0-9]{3})(s?)\b", lambda m: year(int(m[1]), bool(m[2])), text)
    return text

def leftovers(text):
    """Sessizce donusturulmeyen, elle bakilmasi gereken rakam/kisaltmalar."""
    return re.findall(r"\b[IVXL]{2,}\b|\d+\S*|\b(?:c|est|ca|approx|St|Dr)\.", text)

def apply_map(text, cfg):
    for word, rule in cfg["pronunciation_map"].items():
        ipa = rule.get("ipa")
        new = f"[{word}](/{ipa}/)" if ipa else rule.get("respell")
        if new:
            text = re.sub(rf"(?<![\w\[]){re.escape(word)}(?!\w)", lambda _: new, text)
    return text

def tts_text(display, cfg):
    return apply_map(normalize(display, cfg), cfg)
