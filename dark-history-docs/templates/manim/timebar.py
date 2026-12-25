import json, os
from pathlib import Path
from manim import *

BRAND = json.loads((Path(__file__).resolve().parents[2] / "config/brand_style.json").read_text(encoding="utf-8"))
T = float(os.environ.get("SCENE_SECONDS", "7"))
config.background_color = BRAND["background"]

class TimeBar(Scene):
    def construct(self):
        amber, teal, fg = BRAND["historical"], BRAND["alternate"], BRAND["text"]
        title = Text("Slow to cool and reload", color=fg, font="DejaVu Sans").scale(0.9).to_edge(UP, buff=1.1)
        steps = [("FIRE", amber, 0.9), ("COOL", teal, 3.4), ("RELOAD", "#3b5566", 4.2), ("FIRE", amber, 0.9)]
        unit = 12 / sum(w for _, _, w in steps)
        x, blocks = -6.0, []
        for name, color, w in steps:
            r = Rectangle(width=w * unit - 0.06, height=1.3, fill_color=color, fill_opacity=1, stroke_width=0).move_to([x + w * unit / 2, 0, 0])
            label = Text(name, color=fg, font="DejaVu Sans").scale(0.5).next_to(r, DOWN, buff=0.3)
            blocks.append((r, label)); x += w * unit
        note = Text("Illustrative rhythm, not to scale", color=fg, font="DejaVu Sans").scale(0.35).set_opacity(0.6).to_edge(DOWN)
        self.add(note)
        self.play(FadeIn(title), run_time=0.6)
        each = max((T - 1.4) / len(blocks), 0.4)
        for r, label in blocks:
            self.play(GrowFromEdge(r, LEFT), FadeIn(label), run_time=each, rate_func=linear)
        self.wait(1.0)
