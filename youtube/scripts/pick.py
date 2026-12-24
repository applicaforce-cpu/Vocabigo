"""Secimi kaydeder. Kullanim: pick.py <slug> "1:2 2:1 ..." (yazilmayan sahne = 1)"""
import sys
from common import *

p, s = project(sys.argv[1])
c = load(p / "candidates.json", {})
chosen = {k: int(v) for k, v in re.findall(r"(\d+):(\d)", " ".join(sys.argv[2:]))}
sel = {}
for x in s["scenes"]:
    if x.get("card"): continue
    opts = c.get(str(x["id"]), [])
    n = chosen.get(str(x["id"]), 1)
    if not 1 <= n <= len(opts): sys.exit(f"sahne {x['id']}: secenek {n} yok")
    sel[str(x["id"])] = opts[n - 1]
save(p / "selection.json", sel)
print(len(sel), "gorsel secildi")
