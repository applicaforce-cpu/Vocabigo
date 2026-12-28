"""Downloads source data (NASA imagery, AWS/Mapzen terrain tiles) into assets/hires (not committed).

  python tools/fetch_assets.py
"""
import concurrent.futures as cf
import io, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None          # trusted NASA sources are very large
HI = Path(__file__).resolve().parents[1] / "assets" / "hires"
NASA = "https://assets.science.nasa.gov/content/dam/science/esd/eo/images"
FILES = {
    "BlackMarble_2016_3km.jpg": f"{NASA}/imagerecords/144000/144898/BlackMarble_2016_3km.jpg",
    "world.topo.bathy.200407.3x21600x10800.jpg":
        f"{NASA}/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x10800.jpg",
}
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


def tile(z, x, y):
    with urllib.request.urlopen(TILES.format(z=z, x=x, y=y), timeout=60) as r:
        a = np.asarray(Image.open(io.BytesIO(r.read())).convert("RGB"), np.float32)
    return x, y, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def elevation(z=4, w=4096, h=2048):
    n = 2 ** z
    merc = np.zeros((256 * n, 256 * n), np.float32)
    with cf.ThreadPoolExecutor(8) as ex:
        for x, y, a in ex.map(lambda xy: tile(z, *xy), [(x, y) for x in range(n) for y in range(n)]):
            merc[y * 256:(y + 1) * 256, x * 256:(x + 1) * 256] = a
    lat = np.radians(90 - (np.arange(h) + 0.5) * 180 / h)          # web mercator -> equirectangular
    lat = np.clip(lat, -np.radians(85.05), np.radians(85.05))
    row = ((1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / np.pi) / 2 * merc.shape[0]).astype(int)
    col = ((np.arange(w) + 0.5) / w * merc.shape[1]).astype(int)
    return merc[np.clip(row, 0, merc.shape[0] - 1)][:, col]


def main():
    HI.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if not (HI / name).exists():
            urllib.request.urlretrieve(url, HI / name)
    if not (HI / "day_8k.jpg").exists():
        Image.open(HI / "world.topo.bathy.200407.3x21600x10800.jpg").resize((8192, 4096), Image.LANCZOS) \
            .save(HI / "day_8k.jpg", quality=93)
    if not (HI / "elevation.npy").exists():
        np.save(HI / "elevation.npy", elevation())
    print("assets ready")


if __name__ == "__main__":
    main()


# Cloud cover: Solar System Scope, CC BY 4.0 (attribution required)
CLOUDS = "https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg"
_out = Path(__file__).resolve().parent.parent / "assets" / "hires" / "clouds_8k.jpg"
if not _out.exists():
    urllib.request.urlretrieve(CLOUDS, _out)
