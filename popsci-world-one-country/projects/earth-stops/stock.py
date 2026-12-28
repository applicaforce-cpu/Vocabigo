"""Licence-filtered stock search (Wikimedia Commons: PD, CC0, CC BY only).

  python stock.py search           # candidates/<need>.json + thumbnails
  python stock.py sheet            # candidates/sheet_N.jpg for review by eye
Requests are sequential and slow; a 429 is obeyed (Retry-After).
"""
import io, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
C = HERE / "candidates"
UA = {"User-Agent": "documentary-research/1.0"}
OK = re.compile(r"^(cc0|public domain|pd|cc by \d|cc-by-\d)", re.I)

NEEDS = {
    "city_dawn": ("city skyline sunrise morning clouds", "bitmap"),
    "bus_street": ("people bus stop city morning", "bitmap"),
    "baker": ("baker bread oven bakery", "bitmap"),
    "harbour": ("harbour city aerial ships", "bitmap"),
    "coffee_train": ("coffee cup train table window", "bitmap"),
    "train_speed": ("high speed train motion blur", "bitmap"),
    "storm_wind": ("hurricane wind damage palm trees storm", "bitmap"),
    "dust_storm": ("haboob dust storm city", "bitmap"),
    "wave_crash": ("huge storm wave crashing breakwater lighthouse", "bitmap"),
    "flood": ("flooded city streets aerial flood", "bitmap"),
    "quito_nairobi": ("Nairobi skyline", "bitmap"),
    "polar_station": ("Antarctica research station", "bitmap"),
    "ruins": ("tornado damage aerial destroyed neighbourhood", "bitmap"),
    "seabed": ("dry lake bed cracked landscape mountains", "bitmap"),
    "arctic_sea": ("arctic ocean sea ice aerial", "bitmap"),
    "balcony": ("woman balcony looking sunset hills", "bitmap"),
    "sun_hills": ("sun low over hills golden", "bitmap"),
    "drought": ("drought cracked field scorched crops", "bitmap"),
    "frost": ("frozen field frost night landscape", "bitmap"),
    "wheat": ("farmer wheat field harvest evening", "bitmap"),
    "tide": ("low tide beach wet sand reflection dusk", "bitmap"),
    "tunnel": ("underground city tunnel people", "bitmap"),
    "greenhouse": ("vertical farm LED grow lights lettuce", "bitmap"),
    "geothermal": ("geothermal power station steam dusk", "bitmap"),
    "caravan": ("camel caravan desert sunset", "bitmap"),
    "walkers": ("people walking silhouette dusk field", "bitmap"),
    "tents": ("yurt camp steppe evening", "bitmap"),
    "old_globe": ("antique globe old map room", "bitmap"),
    "grandmother": ("grandmother and child reading", "bitmap"),
    "lantern": ("festival lanterns night people", "bitmap"),
    "window_light": ("morning sunlight through window bedroom", "bitmap"),
    "v_clouds": ("time lapse clouds city", "video"),
    "v_traffic": ("city traffic morning street", "video"),
    "v_waves": ("waves crashing coast", "video"),
    "v_sunrise": ("sunrise time lapse", "video"),
}


def get(url):
    while True:
        try:
            time.sleep(2.5)
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = int(e.headers.get("Retry-After") or 600)
            print("429, waiting", wait, flush=True)
            time.sleep(wait + 5)


def search(need, query, kind):
    out = C / f"{need}.json"
    if out.exists():
        return
    q = dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=30,
             gsrsearch=f"{query} filetype:{kind} filew:>1900", prop="imageinfo",
             iiprop="url|size|extmetadata|mime", iiurlwidth=500)
    pages = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q))).get("query", {}).get("pages", {})
    rows = []
    for p in sorted(pages.values(), key=lambda p: p["index"]):
        i = p["imageinfo"][0]
        m = i.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not OK.match(lic) or "sa" in lic.lower().split("-") or " sa" in lic.lower() or i["width"] < i["height"] * 1.2:
            continue
        rows.append(dict(title=p["title"], page=i["descriptionurl"], url=i["url"], thumb=i.get("thumburl"), w=i["width"], h=i["height"],
                         size=i["size"], licence=lic, author=re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()[:80]))
        if len(rows) == 6:
            break
    for k, r in enumerate(rows):
        try:
            Image.open(io.BytesIO(get(r["thumb"]))).convert("RGB").save(C / f"{need}_{k}.jpg")
        except Exception as e:
            print("thumb failed", need, k, e)
    out.write_text(json.dumps(rows, indent=1))
    print(need, len(rows), flush=True)


def sheet():
    names = [n for n in NEEDS if (C / f"{n}.json").exists()]
    for s in range(0, len(names), 9):
        part = names[s:s + 9]
        im = Image.new("RGB", (6 * 320, len(part) * 200), (20, 20, 20))
        d = ImageDraw.Draw(im)
        for y, n in enumerate(part):
            for k in range(6):
                f = C / f"{n}_{k}.jpg"
                if f.exists():
                    t = Image.open(f); t.thumbnail((316, 196)); im.paste(t, (k * 320, y * 200))
                d.text((k * 320 + 4, y * 200 + 4), f"{n} {k}", fill=(255, 255, 0))
        im.save(C / f"sheet_{s // 9}.jpg", quality=85)
    print(len(names), "needs")


if __name__ == "__main__":
    C.mkdir(exist_ok=True)
    if sys.argv[1] == "search":
        for n, (q, kind) in NEEDS.items():
            try:
                search(n, q, kind)
            except Exception as e:
                print(n, "FAILED", e, flush=True)
    else:
        sheet()
