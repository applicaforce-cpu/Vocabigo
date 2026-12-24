import re
from pathlib import Path
d = Path(__file__).parent
acts, scenes, meta = {}, [], None
for line in (d / "source.txt").read_text().splitlines():
    if line.startswith("## "): act = line[3:]
    elif line.startswith("@ "): meta = [x.strip() for x in line[2:].split("|")]
    elif line.strip(): scenes.append((act, meta, line.strip()))
W = sum(len(t.split()) for *_, t in scenes); WPM = 142
mmss = lambda s: f"{int(s)//60}:{int(s)%60:02d}"
tag = {"F": "Documented fact", "I": "Reasonable interpretation", "S": "Speculative scenario"}
narr, brk, t, last = [], [], 0, None
for i, (act, m, text) in enumerate(scenes, 1):
    sec = len(text.split()) / WPM * 60 + 1.2
    if act != last: narr.append(f"\n**{act}** ({mmss(t)})\n"); brk.append(f"\n### {act}\n"); last = act
    narr.append(text + "\n")
    brk.append(f"#### Scene {i} · {mmss(t)} · {sec:.0f} s · {tag[m[6]]}\n- **Narration:** {text}\n- **Visual:** {m[0]}\n- **Camera:** {m[1]}\n- **Lighting/atmosphere:** {m[2]}\n- **SFX:** {m[3]}\n- **Music:** {m[4]}\n- **Transition:** {m[5]}\n")
    t += sec
doc = (d / "extra.md").read_text()
(d / "plan.md").write_text(doc.replace("{{NARRATION}}", "\n".join(narr)).replace("{{SCENES}}", "\n".join(brk))
                           .replace("{{WORDS}}", str(W)).replace("{{LEN}}", mmss(t)))
print(W, "kelime,", len(scenes), "sahne, tahmini", mmss(t))
