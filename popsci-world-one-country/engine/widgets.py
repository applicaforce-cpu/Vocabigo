"""On-screen data graphics. Each overlay is a dict with "kind", "in", "out" and its own fields."""
import numpy as np
from engine.core import ease

AMBER, WHITE, DIM = (255, 176, 96), (245, 238, 228), (170, 184, 212)


def box(frame, x0, y0, x1, y1, color, alpha):
    x0, y0, x1, y1 = max(int(x0), 0), max(int(y0), 0), min(int(x1), frame.shape[1]), min(int(y1), frame.shape[0])
    if x1 > x0 and y1 > y0 and alpha > 0:
        roi = frame[y0:y1, x0:x1].astype(np.float32)
        frame[y0:y1, x0:x1] = (roi * (1 - alpha) + np.array(color, np.float32) * alpha).astype(np.uint8)


def scrim(frame, strength):
    """Darkens the lower third so type always reads."""
    h = frame.shape[0]
    y = int(h * 0.62)
    k = (np.linspace(0, 1, h - y) ** 1.4 * strength)[:, None, None]
    frame[y:] = (frame[y:] * (1 - k)).astype(np.uint8)


def left(text, frame, s, x, y, size, t, a, b, weight="InterDisplay-Bold", color=WHITE, track=1.0):
    lay, _ = text.layer(s, size, weight, tuple(color), float(track))
    text.draw(frame, s, (x + lay.shape[1] / 2 - 40, y), size, t, a, b, weight=weight, color=tuple(color),
              track=track, breathe=False)


def draw(text, frame, w, t):
    a, b = w["in"], w["out"]
    if not a <= t <= b:
        return
    k = ease(t, a, a + 0.6) * (1 - ease(t, b - 0.5, b))
    kind = w["kind"]
    if kind == "chapter":                        # section card
        text.draw(frame, w["number"], (960, 470), 30, t, a, b, weight="Inter-SemiBold", color=AMBER, track=12)
        text.draw(frame, w["title"], (960, 560), 92, t, a + 0.15, b, track=8)
        box(frame, 960 - 130 * ease(t, a, a + 1.0), 632, 960 + 130 * ease(t, a, a + 1.0), 635, AMBER, k)
    elif kind == "stat":                         # big counting number
        scrim(frame, 0.55 * k)
        value = w["value"] * ease(t, a + 0.2, a + 1.9)
        if w["value"] == int(value):
            value = w["value"]
        number = w.get("prefix", "") + f"{value:,.{w.get('decimals', 0)}f}" + w.get("suffix", "")
        left(text, frame, number, 130, 830, 132, t, a, b, color=AMBER, track=0)
        left(text, frame, w["label"], 134, 930, 36, t, a + 0.3, b, weight="Inter-SemiBold", track=1)
        if "source" in w:
            left(text, frame, w["source"], 134, 985, 22, t, a + 0.6, b, weight="Inter-Regular", color=DIM, track=1)
    elif kind == "bars":                         # labelled horizontal bars
        scrim(frame, 0.0 if w.get("top") else 0.45 * k)
        x, y = 130, 200 if w.get("top") else 700 - (len(w["rows"]) - 3) * 60
        box(frame, x - 40, y - 90, x + 800, y + len(w["rows"]) * 74 + 50, (4, 8, 20), 0.62 * k)
        left(text, frame, w["title"], x, y - 45, 30, t, a, b, weight="Inter-SemiBold", track=1)
        top = max(r[1] for r in w["rows"])
        for i, (label, val, shown) in enumerate(w["rows"]):
            g = ease(t, a + 0.3 + i * 0.25, a + 1.6 + i * 0.25)
            yy = y + 20 + i * 74
            left(text, frame, label, x, yy, 27, t, a + i * 0.2, b, weight="Inter-Regular", color=DIM, track=0)
            box(frame, x + 280, yy - 13, x + 280 + 340 * val / top * g, yy + 13, AMBER, 0.95 * k)
            left(text, frame, shown, x + 298 + 340 * val / top * g, yy, 30, t, a + 0.6 + i * 0.25, b, track=0)
        if "source" in w:
            left(text, frame, w["source"], x, y + len(w["rows"]) * 74 + 20, 20, t, a + 0.8, b,
                 weight="Inter-Regular", color=DIM, track=1)
    elif kind == "ledger":                       # a list that builds line by line with the narration
        x, y = 130, 1000 - len(w["rows"]) * 66
        box(frame, x - 40, y - 100, x + 720, y + len(w["rows"]) * 66 - 6, (4, 8, 20), 0.66 * k)
        left(text, frame, w["title"], x, y - 58, 26, t, a, b, weight="Inter-SemiBold", color=DIM, track=2)
        for i, (label, value, at) in enumerate(w["rows"]):
            yy = y + 12 + i * 66
            left(text, frame, label, x, yy, 32, t, at, b, weight="Inter-SemiBold", track=0)
            left(text, frame, value, x + 400, yy, 32, t, at + 0.2, b, color=AMBER, track=0)
        if "source" in w:
            left(text, frame, w["source"], x, y + len(w["rows"]) * 66 - 22, 18, t, a + 0.8, b,
                 weight="Inter-Regular", color=DIM, track=1)
    elif kind == "lower":                        # one-line caption
        scrim(frame, 0.5 * k)
        box(frame, 130, 884, 136, 884 + 70 * ease(t, a, a + 0.6), AMBER, k)
        left(text, frame, w["text"], 164, 920, 46, t, a, b, track=1)
    elif kind == "question":                     # the next question, centred
        scrim(frame, 0.65 * k)
        lines = w["text"].split("|")
        for i, s in enumerate(lines):
            text.draw(frame, s, (960, 900 - (len(lines) - 1) * 40 + i * 80), 58, t, a + i * 0.25, b, track=3,
                      color=AMBER if i == len(lines) - 1 else WHITE)
    elif kind == "badge":                        # fact / scenario marker
        colour = (110, 222, 190) if w["fact"] else (255, 176, 96)
        label = "REAL DATA" if w["fact"] else "HYPOTHETICAL SCENARIO"
        lay, _ = text.layer(label, 21, "Inter-SemiBold", colour, 3.0)
        x = 1920 - 64 - (lay.shape[1] - 80)
        box(frame, x - 28, 62, x - 16, 74, colour, k)
        left(text, frame, label, x, 68, 21, t, a, b, weight="Inter-SemiBold", color=colour, track=3)
    elif kind == "note":                         # small provenance line, top left
        box(frame, 48, 50, 62 + text.layer(w["text"], 20, "Inter-SemiBold", DIM, 2.5)[0].shape[1] - 62, 88, (4, 8, 20), 0.45 * k)
        left(text, frame, w["text"], 64, 68, 20, t, a, b, weight="Inter-SemiBold", color=DIM, track=2.5)
