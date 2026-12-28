"""Where would the sea go if Earth's spin stopped but the rock kept its bulge? A first-order model.

Water settles to a sphere; rock keeps the ellipsoid (equator D = 21,385 m higher than the poles, NSSDC radii).
Ocean volume is conserved. Ignores water's own gravity and the slow relaxation of the rock.
Data: NASA Blue Marble GEBCO topography (0-6400 m) and bathymetry (-8000-0 m).
Writes assets/earth/hires/height.npy (metres, today) and prints the result.
"""
from pathlib import Path
import numpy as np
from PIL import Image

HI = Path(__file__).resolve().parents[2] / "assets" / "earth" / "hires"
D = 6378137 - 6356752

topo = np.array(Image.open(HI / "topo.jpg").convert("L"), float)
bath = np.array(Image.open(HI / "bath.jpg").convert("L"), float)
H, W = topo.shape
h = np.where((bath < 250) & (topo < 3), -(255 - bath) / 255 * 8000, topo / 255 * 6400)
np.save(HI / "height.npy", h.astype("f4"))
lat = np.radians(90 - (np.arange(H) + 0.5) / H * 180)
w = np.cos(lat)[:, None]
s2 = (np.sin(lat) ** 2)[:, None]
volume = (np.maximum(-h, 0) * w).sum()
lo, hi = 0.0, 1.0
for _ in range(40):
    s = (lo + hi) / 2
    v = (np.maximum(D * (s2 - s) - h, 0) * w).sum()
    lo, hi = (lo, s) if v < volume else (s, hi)
print(f"shoreline reference latitude {np.degrees(np.arcsin(np.sqrt(s))):.1f} deg, s={s:.4f}")
new_depth = D * (s2 - s) - h
for name, la, lo_ in [("London", 51.5, -0.1), ("Paris", 48.9, 2.35), ("Moscow", 55.75, 37.6), ("Toronto", 43.7, -79.4),
                      ("New York", 40.7, -74), ("Istanbul", 41, 29), ("Rome", 41.9, 12.5), ("Novosibirsk", 55, 82.9),
                      ("Buenos Aires", -34.6, -58.4), ("Cairo", 30, 31.2), ("Delhi", 28.6, 77.2), ("Tokyo", 35.7, 139.7),
                      ("Sydney", -33.9, 151.2), ("Nairobi", -1.3, 36.8), ("Quito", -0.2, -78.5), ("Beijing", 39.9, 116.4)]:
    i, j = int((90 - la) / 180 * H), int((lo_ + 180) / 360 * W)
    d = new_depth[i, j]
    print(f"{name:13} {'under %5.0f m' % d if d > 0 else 'dry, %5.0f m above the new sea' % -d}")
