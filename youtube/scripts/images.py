"""Her sahneye 3 aday (NASA, Wikimedia Commons, Pexels) + preview.html.
Kullanim: images.py <slug>"""
import base64, html, io, os, sys
from PIL import Image
from common import *

p, s = project(sys.argv[1])
img = p / "img"; img.mkdir(exist_ok=True)
cands = load(p / "candidates.json", {})
strip = lambda t: html.unescape(re.sub("<[^>]+>", "", t or "")).strip()

def nasa(q):
    r = get("https://images-api.nasa.gov/search", params={"q": q, "media_type": "image", "page_size": 12})
    for it in r.json()["collection"]["items"] if r.ok else []:
        d = it["data"][0]
        blob = " ".join(str(d.get(k, "")) for k in ("description", "secondary_creator", "photographer", "title"))
        if re.search(r"©|copyright|courtesy|\bESA\b|getty|reuters|\bAP\b", blob, re.I):
            continue                        # ucuncu taraf hakki olabilir
        base = it["links"][0]["href"].rsplit("~", 1)[0]
        yield {"url": base + "~large.jpg", "thumb": it["links"][0]["href"], "source": "NASA",
               "owner": d.get("secondary_creator") or d.get("photographer") or "NASA/" + d.get("center", ""),
               "license": "Public domain (NASA media guidelines)", "title": d.get("title", ""),
               "link": "https://images.nasa.gov/details/" + requests.utils.quote(d["nasa_id"])}

def commons(q):
    r = get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "format": "json", "generator": "search",
            "gsrnamespace": 6, "gsrsearch": q + " filetype:bitmap", "gsrlimit": 12, "prop": "imageinfo",
            "iiprop": "url|extmetadata|size"})
    if not r.ok: return
    for pg in sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda x: x["index"]):
        i = pg["imageinfo"][0]; m = i["extmetadata"]
        v = lambda k: strip(m.get(k, {}).get("value"))
        lic = v("LicenseShortName")
        if not re.match(r"(public domain|pd\b|cc0|cc by \d)", lic, re.I) or i["width"] < 1280 or i["size"] > 15e6:
            continue
        if v("Restrictions") or (lic.upper().startswith("CC BY") and not v("Artist")):
            continue
        yield {"url": i["url"], "thumb": i["url"], "source": "Wikimedia Commons", "owner": v("Artist") or "Unknown (public domain)",
               "license": lic, "title": pg["title"][5:], "link": i["descriptionurl"]}

def pexels(q):
    h = {"Authorization": os.environ["PEXELS_API_KEY"]} if os.getenv("PEXELS_API_KEY") else {}
    r = get("https://api.pexels.com/v1/search", params={"query": q, "orientation": "landscape", "per_page": 6}, headers=h)
    for x in r.json()["photos"] if r.ok else []:
        yield {"url": x["src"]["large2x"], "thumb": x["src"]["medium"], "source": "Pexels", "owner": x["photographer"],
               "license": "Pexels License", "title": x.get("alt", ""), "link": x["url"]}

used = {c["link"] for v in cands.values() for c in v}
for x in s["scenes"]:
    sid = str(x["id"])
    if x.get("card") or len(cands.get(sid, [])) == 3:
        continue
    pools = []
    for fn in (nasa, commons, pexels):
        try: pools.append(list(fn(x["query"])))
        except Exception as e: print("uyari", fn.__name__, type(e).__name__); pools.append([])
    order = [c for row in range(12) for pool in pools for c in pool[row:row + 1]]
    got = []
    for c in order:
        if len(got) == 3: break
        if c["link"] in used: continue
        try:
            r = get(c["url"], tries=3)
            if not r.ok: r = get(c["thumb"], tries=3)
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
            if im.width < 960: continue
            im.thumbnail((2880, 2880))
            f = img / f"s{x['id']:03d}_{key(c['link'])}.jpg"
            im.save(f, quality=90)
        except Exception:
            continue
        got.append({**c, "file": f.name}); used.add(c["link"])
    cands[sid] = got
    save(p / "candidates.json", cands)
    print("sahne", sid, len(got))

def b64(f):
    im = Image.open(img / f); im.thumbnail((440, 300)); b = io.BytesIO(); im.save(b, "JPEG", quality=72)
    return base64.b64encode(b.getvalue()).decode()

rows = []
for x in s["scenes"]:
    if x.get("card"): continue
    sid = x["id"]
    opts = "".join(f'<label><input type=radio name=s{sid} value={n} {"checked" if n==1 else ""}><img src="data:image/jpeg;base64,{b64(c["file"])}"><small>{n}. {c["source"]} · {html.escape(c["license"])}<br>{html.escape(c["title"][:60])}</small></label>'
                   for n, c in enumerate(cands[str(sid)], 1)) or "<b>ADAY BULUNAMADI</b>"
    rows.append(f'<section><p><b>Sahne {sid}</b> — {html.escape(x["text"])}</p><div>{opts}</div></section>')
(p / "preview.html").write_text(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>{html.escape(s['title'])}</title>
<style>body{{font:15px system-ui;margin:16px;background:#111;color:#eee}}div{{display:flex;gap:10px;flex-wrap:wrap}}label{{width:300px}}img{{width:100%;border:4px solid transparent;border-radius:8px}}input{{display:none}}input:checked+img{{border-color:#fc0}}#bar{{position:sticky;bottom:0;background:#222;padding:10px}}#out{{width:100%;padding:8px}}</style>
<h2>{html.escape(s['title'])}</h2><p>Her sahnede bir görsele dokun, alttaki satırı kopyalayıp sohbete yapıştır.</p>{''.join(rows)}
<div id=bar><input type=text id=out readonly style=display:block onclick=this.select()></div>
<script>function f(){{out.value='secim '+[...document.querySelectorAll('input:checked')].map(i=>i.name.slice(1)+':'+i.value).join(' ')}}document.addEventListener('change',f);f()</script>""")
print("preview:", p / "preview.html")
