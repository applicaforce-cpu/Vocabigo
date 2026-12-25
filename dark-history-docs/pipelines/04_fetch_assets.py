"""Wikimedia Commons'tan lisansi net (PD/CC0/CC BY) gorsel ve muzik indirir, 02_sources.json'a isler."""
import html, json, re, time
import requests
from textlib import EP

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "generic-video-tool/1.0"}
WANTED = {"cannon": ("image", ["File:Great Turkish Bombard at Fort Nelson.JPG", "Dardanelles Gun", "Dardanelles cannon engraving"]),
          "mehmed": ("image", ["File:Gentile Bellini 003.jpg", "Gentile Bellini Mehmed II portrait 1480 National Gallery"]),
          "music": ("audio", ["File:Placid Ambient by MusicLFiles.ogg"])}

def get(url, **kw):
    for i in range(6):
        r = requests.get(url, headers=UA, timeout=90, **kw)
        if r.status_code not in (429, 500, 502, 503):
            break
        time.sleep(20 * (i + 1))
    r.raise_for_status()
    return r

def candidates(q, kind):
    p = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata|size"}
    if q.startswith("File:"):
        p["titles"] = q
    else:
        p.update(generator="search", gsrnamespace=6, gsrlimit=20, gsrsearch=f"{q} filetype:{'bitmap' if kind == 'image' else 'audio'}")
    pages = get(API, params=p).json().get("query", {}).get("pages", {}).values()
    for pg in sorted(pages, key=lambda x: x.get("index", 0)):
        if "imageinfo" not in pg:
            continue
        i = pg["imageinfo"][0]
        v = lambda k: html.unescape(re.sub("<[^>]+>", "", i["extmetadata"].get(k, {}).get("value", ""))).strip()
        lic = v("LicenseShortName")
        if not re.match(r"(public domain|pd\b|cc0|cc by \d)", lic, re.I) or v("Restrictions"):
            continue
        if lic.upper().startswith("CC BY") and not v("Artist"):
            continue
        if kind == "image" and (i["width"] < 1200 or i["size"] > 25e6):
            continue
        yield {"title": pg["title"][5:], "owner": v("Artist") or "Unknown", "license": lic, "link": i["descriptionurl"], "url": i["url"]}

src = EP / "02_sources.json"
data = json.loads(src.read_text(encoding="utf-8"))
have = {a["id"] for a in data["assets"] if (EP / a["file"]).exists()}
for aid, (kind, queries) in sorted(WANTED.items(), key=lambda x: x[0] != "music"):
    if aid in have:
        continue
    try:
        found = next((c for q in queries for c in candidates(q, kind)), None)
        content = get(found["url"]).content if found else b""
    except requests.HTTPError as e:
        print(aid, "indirilemedi", e.response.status_code); continue
    if not found:
        print(aid, "BULUNAMADI"); continue
    ext = found["url"].split("?")[0].rsplit(".", 1)[-1].lower()
    f = EP / "assets" / f"{aid}.{ext}"
    found.pop("url")
    if len(content) < 50_000:
        print(aid, "indirme bozuk"); continue
    f.write_bytes(content)
    data["assets"] = [a for a in data["assets"] if a["id"] != aid] + [{"id": aid, "file": f"assets/{f.name}", **found}]
    src.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(aid, "|", found["license"], "|", found["title"][:70], "|", found["owner"][:40])
