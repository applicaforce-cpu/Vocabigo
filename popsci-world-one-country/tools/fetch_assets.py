"""Downloads the large public-domain source images and prepares GPU-sized textures.

  python tools/fetch_assets.py        # safe to re-run; skips what already exists
"""
import json, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
HI = Path(__file__).resolve().parents[1] / "assets" / "earth" / "hires"
NASA = "https://assets.science.nasa.gov/content/dam/science/esd/eo/images"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
FILES = {
    "BlackMarble_2016_3km.jpg": f"{NASA}/imagerecords/144000/144898/BlackMarble_2016_3km.jpg",
    "world.topo.bathy.200407.3x21600x10800.jpg":
        f"{NASA}/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x10800.jpg",
    "ne_10m_land.geojson": NE + "ne_10m_land.geojson",
    "ne_10m_lakes.geojson": NE + "ne_10m_lakes.geojson",
}


def rings(name):
    for f in json.loads((HI / name).read_text())["features"]:
        g = f["geometry"]
        yield from ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"])


def main():
    HI.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if not (HI / name).exists():
            print("downloading", name, flush=True)
            urllib.request.urlretrieve(url, HI / (name + ".part"))
            (HI / (name + ".part")).rename(HI / name)
    if not (HI / "day_16k.jpg").exists():
        Image.open(HI / "world.topo.bathy.200407.3x21600x10800.jpg").resize((16384, 8192), Image.LANCZOS) \
            .save(HI / "day_16k.jpg", quality=92)
    if not (HI / "water_16k.png").exists():          # crisp coastlines from vector data
        W, H = 16384, 8192
        im = Image.new("L", (W, H), 255)
        d = ImageDraw.Draw(im)
        px = lambda ring: [((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y, *_ in ring]
        for name, outer, hole in (("ne_10m_land.geojson", 0, 255), ("ne_10m_lakes.geojson", 255, 0)):
            for poly in rings(name):
                d.polygon(px(poly[0]), fill=outer)
                for inner in poly[1:]:
                    d.polygon(px(inner), fill=hole)
        im.save(HI / "water_16k.png")
    print("assets ready")


if __name__ == "__main__":
    main()
