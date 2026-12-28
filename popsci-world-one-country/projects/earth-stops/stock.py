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
    "city_dawn": ("skyline sunrise", "bitmap"),
    "bus_street": ("bus stop morning", "bitmap"),
    "baker": ("baker oven bread", "bitmap"),
    "harbour": ("harbour aerial", "bitmap"),
    "coffee_train": ("coffee train table", "bitmap"),
    "train_speed": ("train motion blur", "bitmap"),
    "storm_wind": ("hurricane palm wind", "bitmap"),
    "dust_storm": ("haboob", "bitmap"),
    "wave_crash": ("storm waves lighthouse", "bitmap"),
    "flood": ("flood aerial street", "bitmap"),
    "quito_nairobi": ("Nairobi skyline", "bitmap"),
    "polar_station": ("Antarctica station", "bitmap"),
    "ruins": ("tornado damage aerial", "bitmap"),
    "seabed": ("dry lake bed", "bitmap"),
    "arctic_sea": ("arctic sea ice aerial", "bitmap"),
    "balcony": ("woman balcony sunset", "bitmap"),
    "sun_hills": ("sunset hills", "bitmap"),
    "drought": ("drought field", "bitmap"),
    "frost": ("frosty field night", "bitmap"),
    "wheat": ("farmer wheat field", "bitmap"),
    "tide": ("low tide beach", "bitmap"),
    "tunnel": ("underground city tunnel", "bitmap"),
    "greenhouse": ("vertical farming", "bitmap"),
    "geothermal": ("geothermal power station", "bitmap"),
    "caravan": ("camel caravan", "bitmap"),
    "walkers": ("silhouette walking sunset", "bitmap"),
    "tents": ("yurt steppe", "bitmap"),
    "old_globe": ("antique globe", "bitmap"),
    "grandmother": ("grandmother reading child", "bitmap"),
    "lantern": ("lantern festival night", "bitmap"),
    "window_light": ("sunlight window bedroom", "bitmap"),
    "v_clouds": ("clouds timelapse", "video"),
    "v_traffic": ("street traffic", "video"),
    "v_waves": ("waves coast", "video"),
    "v_sunrise": ("sunrise timelapse", "video"),
}


def get(url):
    while True:
        try:
            time.sleep(45)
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
    q = dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=50,
             gsrsearch=f"{query} filetype:{kind}", prop="imageinfo",
             iiprop="url|size|extmetadata|mime", iiurlwidth=500)
    pages = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q))).get("query", {}).get("pages", {})
    rows = []
    for p in sorted(pages.values(), key=lambda p: p["index"]):
        i = p["imageinfo"][0]
        m = i.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not OK.match(lic) or "sa" in lic.lower().split("-") or " sa" in lic.lower() or i["width"] < max(i["height"] * 1.2, 1280 if kind == "video" else 1920):
            continue
        rows.append(dict(title=p["title"], page=i["descriptionurl"], url=i["url"], thumb=i.get("thumburl"), w=i["width"], h=i["height"],
                         size=i["size"], licence=lic, author=re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()[:80]))
        if len(rows) == 3:
            break
    for k, r in enumerate(rows):
        try:
            Image.open(io.BytesIO(get(r["thumb"]))).convert("RGB").save(C / f"{need}_{k}.jpg")
        except Exception as e:
            print("thumb failed", need, k, e)
    out.write_text(json.dumps(rows, indent=1))
    if not rows:
        print("nothing usable for", need, flush=True)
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
