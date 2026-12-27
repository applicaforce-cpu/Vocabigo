"""python tools/still.py out.jpg '{"lon":0}' [...]  -> contact sheet of globe frames."""
import json, sys, time
from PIL import Image
sys.path.insert(0, ".")
from engine.core import Renderer
from scenes.globe import Scene

r = Renderer(960, 540)
s = Scene(r)
ims = []
for spec in sys.argv[2:]:
    t0 = time.time()
    s.render(3.0, json.loads(spec), 6.0)
    ims.append(Image.fromarray(r.post(3.0)))
    print(f"{time.time() - t0:.2f}s")
sheet = Image.new("RGB", (1920, 540 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    sheet.paste(im, (960 * (i % 2), 540 * (i // 2)))
sheet.save(sys.argv[1], quality=92)
