"""Wikimedia Commons'tan PD/CC0/CC BY muzik indirir. Kullanim: music.py "File:Ad.ogg" [...]
Argumansiz: aday listeler."""
import html, sys
from common import *

d = ROOT / "music"
lib = load(d / "music.json", [])
params = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime"}
if len(sys.argv) > 1: params["titles"] = "|".join(sys.argv[1:])
else: params.update(generator="search", gsrnamespace=6, gsrlimit=40, gsrsearch="ambient instrumental filetype:audio")
r = get("https://commons.wikimedia.org/w/api.php", params=params)
if not r.ok: sys.exit(f"Commons {r.status_code}, biraz sonra tekrar dene")
for pg in r.json().get("query", {}).get("pages", {}).values():
    i = pg["imageinfo"][0]; m = i["extmetadata"]
    v = lambda k: html.unescape(re.sub("<[^>]+>", "", m.get(k, {}).get("value", ""))).strip()
    lic = v("LicenseShortName")
    if not re.match(r"(public domain|pd\b|cc0|cc by \d)", lic, re.I) or i.get("duration", 0) < 60: continue
    if lic.upper().startswith("CC BY") and not v("Artist"): continue
    if len(sys.argv) == 1:
        print(lic, "|", int(i["duration"]), "sn |", pg["title"]); continue
    f = d / (key(pg["title"]) + "." + i["url"].split("?")[0].rsplit(".", 1)[-1])
    a = get(i["url"], tries=6)
    if not a.ok or len(a.content) < 100_000: sys.exit(f"indirilemedi ({a.status_code}), biraz sonra tekrar dene")
    f.write_bytes(a.content)
    lib = [x for x in lib if x["file"] != f.name] + [{"file": f.name, "title": pg["title"][5:], "owner": v("Artist") or "Unknown",
           "license": lic, "link": i["descriptionurl"]}]
    save(d / "music.json", lib); print("indirildi", pg["title"])
