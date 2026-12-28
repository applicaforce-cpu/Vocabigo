"""NASA image library search: python nasa.py "query" image|video  (NASA media is generally public domain)."""
import json, sys, urllib.parse, urllib.request

def get(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "documentary-research/1.0"}), timeout=60).read())

q = dict(q=sys.argv[1], media_type=sys.argv[2], page_size=8)
for it in get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode(q))["collection"]["items"][:8]:
    d = it["data"][0]
    thumb = next((l["href"] for l in it.get("links", []) if l.get("rel") == "preview"), "")
    print(d["nasa_id"], "|", d.get("center"), "|", d["title"][:80], "|", thumb)
