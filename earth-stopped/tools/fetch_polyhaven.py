"""Download the CC0 textures and skies used by the city shots (polyhaven.com) into assets/hires/polyhaven/."""
import json, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "hires" / "polyhaven"
TEXTURES = ["asphalt_02", "concrete_pavement", "red_brick_03", "brick_wall_001", "concrete_wall_008", "beige_wall_001",
            "grey_plaster_02", "bark_brown_02", "rock_face_03", "coast_sand_rocks_02", "cracked_concrete"]
SKIES = ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_overcast_puresky", "qwantani_dusk_2_puresky"]


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=300).read()


def save(url, path):
    if not path.exists():
        path.write_bytes(get(url))


for name in TEXTURES + SKIES:
    try:
        files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        if name in SKIES:
            save(files["hdri"]["2k"]["hdr"]["url"], OUT / f"{name}.hdr")
        else:
            for key, short in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
                save(files[key]["2k"]["jpg"]["url"], OUT / f"{name}_{short}.jpg")
        print("ok", name)
    except Exception as e:
        print("FAIL", name, e)
