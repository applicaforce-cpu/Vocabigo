"""Moon texture from NASA's CGI Moon Kit (LRO): colour in RGB, laser-altimeter elevation in A.

  python v3/moonmap.py    # download once into assets/moon/
"""
import urllib.request
from PIL import Image
from core import ROOT

DIR = ROOT / "assets" / "moon"
BASE = "https://assets.science.nasa.gov/dynamicimage/assets/science/cds/svs/a000000/a004700/a004720"
FILES = ("lroc_color_poles_4k", "ldem_16_uint")


def fetch():
    DIR.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        out = DIR / f"{name}.jpg"
        if not out.exists():
            urllib.request.urlretrieve(f"{BASE}/{name}.tif?w=4096&q=95", out)


def texture(ctx):
    import moderngl
    fetch()
    im = Image.open(DIR / f"{FILES[0]}.jpg").convert("RGB")
    im.putalpha(Image.open(DIR / f"{FILES[1]}.jpg").convert("L").resize(im.size))
    t = ctx.texture(im.size, 4, im.tobytes())
    t.build_mipmaps()
    t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    return t


if __name__ == "__main__":
    fetch()
