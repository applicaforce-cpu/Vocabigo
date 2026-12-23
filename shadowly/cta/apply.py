"""Bir videonun kapanışını seçilen temayla yeni bir sürüm olarak kurar (eski sürüme dokunmaz).
Kullanım (shadowly/ içinde): python3 cta/apply.py <kaynak klasör> <yeni klasör> <night|zipper|echo|chat|daily>"""
import json, os, re, shutil, subprocess, sys
src, dst, theme = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.mp4", ".hyperframes"))
os.makedirs(f"{dst}/assets/cta")
for f in ("cta.js", "appstore.svg", "googleplay.png"):
    shutil.copy(f"{here}/{f}", f"{dst}/assets/cta/{f}")
for ext in ("wav", "align.json"):
    shutil.copy(f"{here}/vo/{theme}.{ext}", f"{dst}/assets/vo/n6.{ext}")
b = open(f"{dst}/tools/build.py").read()
b = b.replace('DUR = round(PLACE["n6"] + vodur("n6") + 0.3, 2)', 'DUR = round(max(PLACE["n6"] + vodur("n6") + 0.3, END + 3.4), 2)')
open(f"{dst}/tools/build.py", "w").write(b)
subprocess.run(["python3", f"{dst}/tools/build.py"], check=True)
T = json.load(open(f"{dst}/data/timing.json"))
h = open(f"{dst}/index.html").read()
h = re.sub(r'(data-composition-id="main" data-start="0" data-duration=")[\d.]+', rf'\g<1>{T["duration"]}', h)
h = re.sub(r'(id="mix" [^>]*data-duration=")[\d.]+', rf'\g<1>{T["duration"]}', h)
h = re.sub(r'(id="s5" class="clip \w+" data-start="[\d.]+" data-duration=")[\d.]+', rf'\g<1>{round(T["duration"] - T["end"], 3)}', h)
h = h.replace('<script src="data/timing.js"></script>', '<script src="data/timing.js"></script>\n<script src="assets/cta/cta.js"></script>')
# eski kapanış animasyonunu çıkar, temayı çağır
a = h.index("[70, 120, 180"); z = h.index("window.__timelines = window.__timelines")
h = h[:a] + f'window.CTA(tl, {T["end"]}, "{theme}");\n' + h[z:]
open(f"{dst}/index.html", "w").write(h)
