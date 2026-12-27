"""Simplified redistribution of today's ocean on a non-rotating Earth.

Assumptions (stated on screen): rigid solid Earth, today's ocean volume, only the rotational
after Fraczek (2010): the whole equator-pole difference D = 21.4 km is taken out of the sea surface:
and sea level S is solved so the water volume is unchanged. Keeping the gravity of the solid bulge
gives D ~ 11 km instead, which leaves deep tropical basins filled (stated in the narration and sources).
The effect is applied as a fraction f in 0..1 for the animation.
Writes assets/hires/sea_levels.npy (f, S) and a land-fraction summary.
"""
import json
from pathlib import Path
import numpy as np

HI = Path(__file__).resolve().parents[1] / "assets" / "hires"
OMEGA, A, G = 7.2921159e-5, 6378137.0, 9.80665
D = 21385.0                    # full equator-pole radius difference, as in Fraczek (2010)


def main():
    z = np.load(HI / "elevation.npy")[::2, ::2].astype(np.float64)
    h, w = z.shape
    lat = np.radians(90 - (np.arange(h) + 0.5) * 180 / h)
    area = np.cos(lat)[:, None] * np.ones((1, w))
    total = area.sum()
    ocean_volume = (np.clip(-z, 0, None) * area).sum()          # metres x cells
    c2 = (np.cos(lat) ** 2)[:, None]
    table = []
    for f in np.linspace(0, 1, 101):
        ground = z + f * D * c2
        lo, hi = -15000.0, 15000.0
        for _ in range(40):
            s = (lo + hi) / 2
            v = (np.clip(s - ground, 0, None) * area).sum()
            lo, hi = (s, hi) if v < ocean_volume else (lo, s)
        table.append((f, s, float((area * (ground > s)).sum() / total)))
    np.save(HI / "sea_levels.npy", np.array(table))
    print(json.dumps({"D_m": D, "S_today": table[0][1], "S_final": table[-1][1],
                      "land_today": table[0][2], "land_final": table[-1][2]}))


if __name__ == "__main__":
    main()
