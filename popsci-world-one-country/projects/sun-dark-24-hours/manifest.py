"""Writes asset_manifest.csv and sources.md from film.json + credits.txt, and sorts the clips into scene folders."""
import csv, json, os, sys
from pathlib import Path

HERE = Path(__file__).parent
FILM = json.loads((HERE / "film.json").read_text())
CRED = {l.split("|")[0]: l.strip().split("|") for l in (HERE / "credits.txt").read_text().splitlines() if l.strip()}
BOUNDS = [0, 52, 115.7, 177.8, 276.1, 368.3, 473.4, 1e9]
CH = ["01-the-last-sunrise", "02-the-last-eight-minutes", "03-a-world-without-daylight", "04-the-planet-begins-to-cool",
      "05-what-happens-to-nature", "06-can-humanity-adapt", "07-the-sun-returns"]
PEXELS = "Pexels License (https://www.pexels.com/license/)"
DATE = "2026-12-28"
LATER = dict.fromkeys(["20660754", "38779108", "34506423", "5330915", "26986481", "3569286", "29473220", "4310050", "4334551", "4805275", "29639924", "27114631", "7668952", "5102418", "6554025"], "2026-12-29")
folder = lambda t: CH[next(i for i in range(7) if t < BOUNDS[i + 1])]
used, types = {}, {}
for s in FILM["scenes"]:
    mid = (s["start"] + s["end"]) / 2
    if s["type"] == "footage":
        used.setdefault(s["params"]["clip"].split("-")[0], []).append((mid, s["id"]))
    else:
        types.setdefault(s["type"], []).append(s["id"])
rows, missing = [], []
for c, uses in used.items():
    k = CRED.get(c)
    if not k:
        missing.append(c)
        k = [c, "", "Pexels contributor (page not read)", ""]
    f = folder(uses[0][0])
    rows.append([f"{f}/{c}.mp4", " ".join(f"{i} ({folder(m)[:2]})" for m, i in uses), f"https://www.pexels.com/video/video-{c}/", k[2], PEXELS, "no",
                 "allowed (monetised video)", LATER.get(c, DATE)])
NASA = "NASA media, not copyrighted (https://www.nasa.gov/nasa-brand-center/images-and-media/)"
sun, earth = " ".join(types.get("sun", []) + types.get("disc", []) + types.get("cosmos", [])), " ".join(types.get("planet", []) + types.get("cosmos", []))
for n in ("0171", "0304", "0193", "HMIIF"):
    rows.append([f"shared-nasa/{ {'0171': 'aia171', '0304': 'aia304', '0193': 'aia193', 'HMIIF': 'hmi'}[n] }.jpg", sun,
                 f"https://sdo.gsfc.nasa.gov/assets/img/latest/latest_4096_{n}.jpg", "NASA/SDO and the AIA, EVE, and HMI science teams",
                 "SDO: not copyrighted unless noted (https://sdo.gsfc.nasa.gov/data/rules.php)", "credit requested",
                 "allowed: not copyrighted, credit given, no logo or endorsement (evidence in licence_records.txt)", DATE])
rows += [
    ["shared-nasa/clouds_nasa.jpg", earth, "https://science.nasa.gov/svs/high-resolution-layers-from-monsoons-wet-dry-repeat-3/", "NASA's Scientific Visualization Studio", NASA, "credit requested", "allowed, no logo or endorsement", DATE],
    ["shared-nasa/day_16k.jpg", earth, "https://assets.science.nasa.gov/ (Blue Marble Next Generation)", "NASA Earth Observatory", NASA, "credit requested", "allowed, no logo or endorsement", DATE],
    ["shared-nasa/BlackMarble_2016_3km.jpg", earth, "https://assets.science.nasa.gov/ (Black Marble 2016)", "NASA Earth Observatory / Joshua Stevens, Miguel Roman", NASA, "credit requested", "allowed, no logo or endorsement", DATE],
    ["shared-nasa/water_16k.png", earth, "https://www.naturalearthdata.com/", "Natural Earth", "Public domain", "no", "allowed", DATE],
    ["narration.wav", "all", "https://github.com/thewh1teagle/kokoro-onnx", "Kokoro-82M, voice bm_lewis (generated locally)", "Apache-2.0 model", "no", "allowed", DATE],
    ["score and sound design (film audio)", "all", "engine/audio.py", "Synthesised for this film by the project's own code", "Own work", "no", "allowed", DATE],
    ["fonts Inter / Inter Display", "titles, subtitles", "https://github.com/rsms/inter", "The Inter Project Authors", "SIL OFL 1.1", "no", "allowed", DATE],
]
with open(HERE / "asset_manifest.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("filename scene source_url creator licence attribution_required commercial_use_status download_date".split())
    w.writerows(rows)
print(len(rows), "assets;", "creator not read:", " ".join(missing) or "none")
if len(sys.argv) > 1:                       # sort the clips into <target>/<chapter>/
    import shutil
    for r in rows:
        if r[0].endswith(".mp4"):
            d = Path(sys.argv[1]) / r[0]
            d.parent.mkdir(parents=True, exist_ok=True)
            if not d.exists():
                shutil.copy(HERE / "footage" / d.name, d)
