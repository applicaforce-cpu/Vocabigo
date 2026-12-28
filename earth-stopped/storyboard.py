"""Builds film.json from the narration timing: every shot is anchored to a sentence of the script.

  python storyboard.py        (run after engine.narrate)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT / "timing.json").read_text())
T = [s["start"] for s in S["sentences"]]
END = round(T[-1] + 8.8, 2)         # the closing question stays up as a ~9 s end screen; film stays under 11 min

shots, titles = [], []


def at(i, lead=0.35):
    return max(T[i] - lead, 0.0)


def shot(sentence, kind, params, lead=0.35, **kw):
    shots.append(dict(type=kind, start=round(at(sentence, lead), 3), params=params, **kw))


def title(text, i, j=None, pos=(960, 800), size=44, weight="Inter-SemiBold", color=(245, 238, 228), track=4, dt=0.0, hold=0.0):
    t0 = T[i] + dt
    t1 = (S["sentences"][j if j is not None else i]["end"]) + hold
    titles.append({"text": text, "pos": list(pos), "size": size, "in": round(t0, 2), "out": round(t1, 2),
                   "weight": weight, "color": list(color), "track": track})


def figure(big, small, i, j, x=330, y=755, dt=0.0, hold=0.0):
    title(big, i, j, (x, y), 110, "InterDisplay-Bold", (255, 190, 100), 0, dt, hold)
    title(small, i, j, (x, y + 90), 30, dt=dt + 0.3, hold=hold, track=2)


def k(*pairs):
    """[u, value] keys."""
    return [list(p) for p in pairs]


AMBER, BLUE = (255, 190, 100), (140, 200, 255)

# ---- cold open
def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def trees(*boxes, **kw):
    return dict(leaves=[box(*q) for q in boxes], **kw)


STREET = trees((0.16, 0.02, 0.38, 0.52), (0.26, 0.34, 0.41, 0.62), (0.50, 0.28, 0.69, 0.62), (0.69, 0.07, 1.0, 0.61))
STORM = trees((0.19, 0.05, 0.42, 0.57), (0.50, 0.28, 0.69, 0.62), (0.68, 0.04, 1.0, 0.63), gb=0.02, gr=0.78)
CALM = dict(sway=0.0036, drift=0.006, birds=1.0)
LIFE = {
    "1": dict(CALM, areas=STREET),
    "2": dict(CALM, areas=trees((0.17, 0.44, 0.43, 0.87), (0.54, 0.40, 0.81, 0.86), (0.86, 0.70, 1.0, 1.0), (0.0, 0.74, 0.07, 1.0))),
    "3": dict(CALM, steam=0.95, cup=(0.214, 0.752),
              areas=trees((0.22, 0.0, 0.57, 0.60), (0.53, 0.28, 0.72, 0.60), (0.70, 0.08, 1.0, 0.62))),
    "4": dict(CALM, areas=trees((0.04, 0.10, 0.34, 0.52), (0.30, 0.0, 0.62, 0.40), (0.62, 0.0, 0.92, 0.42))),
    "5": dict(sway=0.0055, drift=0.010, debris=0.8, haze=0.55, shake=0.5, areas=STORM),
    "5b": dict(sway=0.0070, drift=0.012, debris=1.0, haze=0.8, shake=1.0,
               areas=dict(STORM, still=[[(0.32, 0.82), (0.36, 0.55), (0.41, 0.12), (0.52, 0.14), (0.52, 0.27), (0.45, 0.25),
                                        (0.40, 0.62), (0.37, 0.82)]])),
    "6": dict(flow=1.0, sway=0.005, drift=0.008, birds=0.8,
              areas=dict(horizon=0.22, leaves=trees((0.02, 0.45, 0.22, 0.60), (0.29, 0.51, 0.55, 0.62), (0.21, 0.68, 0.31, 0.80),
                                                    (0.66, 0.73, 0.72, 0.85), (0.73, 0.75, 0.82, 0.90), (0.88, 0.56, 1.0, 0.68))["leaves"],
                         water=[[(0.23, 0.90), (0.27, 0.78), (0.33, 0.68), (0.36, 0.62), (0.41, 0.70), (0.55, 0.70), (0.64, 0.66),
                                 (0.68, 0.79), (0.64, 0.86), (0.53, 0.79), (0.42, 0.83), (0.31, 0.93)],
                                [(0.66, 0.36), (0.99, 0.36), (0.99, 0.45), (0.83, 0.45), (0.75, 0.51), (0.70, 0.51), (0.66, 0.46)]])),
    "7": dict(flow=0.55, sway=0.004, drift=0.006, birds=1.0,
              areas=dict(water=[[(0.50, 0.57), (0.66, 0.55), (0.80, 0.57), (0.78, 0.66), (0.63, 0.67), (0.52, 0.62)],
                                [(0.45, 0.80), (0.62, 0.75), (0.74, 0.86), (0.72, 0.95), (0.55, 0.93), (0.44, 0.86)]])),
    "8": dict(sway=0.004, drift=0.006, haze=0.22, birds=0.7, areas=dict(horizon=0.4)),
    "9": dict(sway=0.004, drift=0.006, haze=0.35, birds=0.6),
}


def photo(n, **kw):
    life = dict(LIFE.get(str(n), {}))
    kw["pan"] = kw.get("pan", 0.045) * 1.6              # a clearly visible camera move
    kw["push"] = kw.get("push", 0.10) * 1.5
    return dict(image=f"assets/reference/ai/{n}.jpg", dust=0.25, **dict(life, **kw))


shot(0, "photo", photo(3, pan=0.035, push=0.09), lead=2.0, fade_in=1.6)
shot(2, "photo", photo(1, pan=-0.04, push=0.10), id="s00b")
title("07:58", 0, 0, (210, 150), 58, "InterDisplay-Bold", track=8)
shot(4, "globe", {"lon": k((0, -52), (1, -34)), "lat": k((0, 22), (1, 14)), "dist": k((0, 4.6), (0.68, 3.35), (1, 3.05)),
                  "sun_lon": -62, "spin": k((0, -30), (0.5, -8), (0.68, 0), (1, 0)), "cloud": k((0, -20), (0.68, 0), (1, 11)),
                  "roll": k((0, -8), (1, -4))}, transition="dip", events={"stop": T[6]})
title("08:00", 6, 6, (210, 150), 58, "InterDisplay-Bold", AMBER, 8, hold=1.8)
shot(7, "globe", {"lon": k((0, -34), (1, -12)), "lat": k((0, 6), (1, 10)), "dist": k((0, 2.25), (1, 2.6)), "tx": k((0, 0.25), (1, 0.05)),
                  "sun_lon": -62, "cloud": k((0, 11), (1, 40)), "wind": k((0, 0), (0.35, 0.3), (1, 1.0))})
shot(9, "photo", photo(5, pan=0.05, push=0.14), lead=0.2, transition="rush")
shot(12, "globe", {"lon": k((0, -70), (1, 10)), "lat": k((0, 30), (1, 12)), "dist": k((0, 5.2), (0.2, 3.9), (1, 2.9)),
                   "sun_lon": k((0, -40), (1, 30)), "spin": k((0, -100), (1, 0)), "cloud": k((0, -100), (1, 4)),
                   "tx": k((0, 0), (0.2, 0), (0.35, 0.34), (1, 0.34))}, lead=2.4, transition="dip")
titles.append({"text": "WHAT IF EARTH STOPPED SPINNING?", "pos": [960, 870], "size": 66, "in": round(T[12] - 2.4, 2),
               "out": round(T[12] + 0.6, 2), "weight": "InterDisplay-Bold", "color": [245, 238, 228], "track": 9})
title("WEST  →  EAST", 13, 13, (390, 560), 44, color=BLUE, track=10)
figure("1,670 km/h", "ground speed at the equator", 13, 15, 470, 660, dt=4.5)

# ---- inertia
shot(14, "photo", photo(4, pan=0.03, push=0.11), transition="dip")
shot(16, "inertia", {"stop": round((T[19] - at(16)) / (at(20) - at(16)), 4)}, transition="dip", events={"halt": T[19]})
title("INERTIA", 16, 17, (960, 170), 76, "InterDisplay-Bold", track=22)
title("the ground stops", 19, 19, (960, 845), 46, color=AMBER)

# ---- latitude
shot(20, "globe", {"lon": k((0, 25), (1, 35)), "lat": k((0, 4), (1, 6)), "dist": k((0, 2.4), (1, 2.85)), "sun_lon": 40,
                   "wind": 0.8, "cloud": k((0, 0), (1, 20))})
title("faster than sound at sea level (about 1,225 km/h)", 20, 20, (960, 845), 34, color=AMBER)
shot(21, "globe", {"lon": k((0, 8), (1, -4)), "lat": k((0, 8), (0.3, 42), (0.6, 56), (0.85, 74), (1, 60)),
                   "dist": k((0, 3.2), (0.35, 2.35), (0.85, 2.5), (1, 3.4)), "sun_lon": 25, "bands": k((0, 0), (0.12, 1), (1, 1)),
                   "tx": 0.22, "cloud": k((0, 0), (1, 6))})
figure("~1,040 km/h", "London · 51.5° N", 23, 23, 440)
figure("~840 km/h", "Oslo · 60° N", 24, 24, 440)
figure("~0 km/h", "the poles", 25, 25, 440)
figure("speed × cos(latitude)", "where you stand decides what hits you", 26, 26, 680)
shot(27, "globe", {"lon": k((0, 70), (1, 96)), "lat": 8, "dist": k((0, 2.7), (0.5, 4.4), (1, 3.6)), "sun_lon": 40,
                   "wind": k((0, 0.5), (1, 0.9)), "fov": 40, "ty": k((0, -0.3), (1, 0.05)), "cloud": k((0, 5), (1, 20))})
figure("0.46 km/s", "speed at the equator", 27, 29, 390, 755, dt=1.0)
figure("11.2 km/s", "needed to escape Earth", 28, 29, 1530, 755)

# ---- first minutes
shot(30, "globe", {"lon": k((0, -95), (1, -60)), "lat": k((0, 30), (1, 20)), "dist": k((0, 1.75), (1, 2.1)), "ty": k((0, -0.35), (1, -0.1)),
                   "sun_lon": -45, "wind": k((0, 0.5), (1, 1.0)), "cloud": k((0, 0), (1, 45))}, transition="rush")
shot(34, "photo", dict(photo("5b", pan=0.055, push=0.16), dust=0.9), transition="rush")
shot(38, "globe", {"lon": k((0, -20), (1, 50)), "lat": k((0, 46), (1, 26)), "dist": k((0, 3.5), (1, 2.6)), "sun_lon": k((0, -10), (1, 10)),
                   "wind": 1.0, "cloud": k((0, 0), (1, 75)), "roll": k((0, 10), (1, 2))})
title("friction slows the wind: how fast is not precisely known", 40, 41, (960, 845), 34)
shot(42, "globe", {"lon": k((0, -150), (0.45, -105), (0.62, -40), (1, -8)), "lat": k((0, 10), (1, 25)), "dist": k((0, 3.0), (0.4, 2.35), (0.65, 3.1), (1, 2.3)),
                   "sun_lon": k((0, -130), (1, -30)), "westcoast": k((0, 0), (0.2, 1), (1, 1)), "wind": k((0, 0.7), (0.3, 0.2), (1, 0.15))})
title("WEST-FACING COASTS TAKE THE SEA FIRST", 44, 44, (960, 845), 40, color=BLUE, track=6)
shot(45, "photo", photo(6, pan=-0.035, push=0.11), transition="rush")
shot(48, "globe", {"lon": k((0, 20), (1, 70)), "lat": k((0, -72), (1, -62)), "dist": k((0, 2.2), (1, 3.2)), "sun_lon": 80, "sun_lat": -18,
                   "cloud": k((0, 0), (1, 25)), "wind": 0.25}, transition="dip")
title("near the poles the ground was barely moving", 48, 49, (960, 845), 36)
shot(50, "globe", {"lon": k((0, -30), (1, -5)), "lat": k((0, 25), (1, 18)), "dist": k((0, 4.6), (1, 3.3)), "sun_lon": k((0, -95), (1, -75)),
                   "cloud": k((0, 0), (1, 8))})

# ---- the oceans
shot(55, "globe", {"lon": 0, "lat": 0, "dist": 4.0, "fov": 34, "sun_lon": -35, "sun_lat": 8, "bulge": k((0, 0), (0.18, 0), (0.45, 0.10), (1, 0.10)),
                   "refcircle": k((0, 0), (0.12, 1), (1, 1)), "cloud": k((0, 0), (1, 14))}, transition="dip")
figure("+21 km", "equatorial radius minus polar radius", 57, 59, 390, 755, dt=1.5)
title("bulge exaggerated for visibility", 56, 60, (1600, 130), 26, track=1)
shot(61, "map", {"flood": k((0, 0), (0.08, 0), (0.62, 1), (1, 1)), "tilt": k((0, 12), (0.5, 36), (1, 26)), "zoom": k((0, 0.9), (0.4, 1.0), (1, 1.12))},
     transition="dip")
title("NORTHERN OCEAN", 63, 64, (960, 150), 44, color=BLUE, track=14)
title("SOUTHERN OCEAN", 63, 64, (960, 865), 44, color=BLUE, track=14)
title("ONE EQUATORIAL CONTINENT", 64, 64, (960, 530), 48, "InterDisplay-Bold", track=12)
title("model after W. Fraczek, Esri (2010) · rigid Earth, today's water volume", 62, 67, (500, 66), 26, track=1)
shot(68, "globe", {"lon": k((0, -110), (1, 40)), "lat": k((0, 48), (1, 24)), "dist": k((0, 3.4), (0.5, 2.55), (1, 3.1)), "flood": 1.0,
                   "sun_lon": k((0, -80), (1, 40)), "cloud": k((0, 0), (1, 10))})
title("former sea floor", 69, 69, (960, 845), 38, color=AMBER)
shot(70, "globe", {"lon": k((0, 20), (1, 34)), "lat": 14, "dist": k((0, 5.6), (1, 4.8)), "flood": 1.0, "sun_lon": -30, "moon": 1.0,
                   "moon_lon": k((0, 78), (1, 56)), "cloud": k((0, 0), (1, 6))})
title("solar tide ≈ half the lunar tide", 71, 72, (960, 845), 36)
shot(73, "globe", {"lon": k((0, 0), (1, 0)), "lat": k((0, 6), (1, -4)), "dist": 3.3, "flood": 1.0, "fov": 46,
                   "sun_lon": k((0, 150), (1, 163)), "sun_lat": k((0, 8), (1, 22)), "ty": k((0, 0), (0.3, -0.05), (1, -0.75))})

# ---- a day that lasts a year
shot(75, "orbit", {"year": k((0, -0.06), (1, 0.16)), "elev": k((0, 62), (1, 34)), "dist": k((0, 10.5), (1, 14))}, transition="dip")
title("it spins · and it orbits", 76, 76, (960, 845), 40)
title("ONLY THE SPIN STOPS", 77, 77, (960, 845), 46, "InterDisplay-Bold", AMBER, 10)
shot(78, "sky", {"day": k((0, -0.035), (0.3, 0.0), (0.45, 0.04), (0.7, 0.25), (1, 0.53)), "pan": k((0, 0.35), (0.45, 0.25), (1, -0.2))},
     transition="dip")
title("WEST", 80, 82, (1700, 845), 40, track=12)
title("EAST", 80, 82, (220, 845), 40, track=12)
figure("1 year", "from one sunrise to the next", 82, 84, 960, 755)
shot(85, "orbit", {"year": k((0, 0.16), (1, 1.16)), "elev": k((0, 30), (1, 52)), "dist": 12.5, "az": k((0, -10), (1, 14))})
title("the marked city faces the same stars all year: day, then night", 86, 87, (960, 130), 34)
shot(88, "globe", {"lon": k((0, 10), (1, 50)), "lat": 16, "dist": k((0, 3.4), (1, 2.7)), "sun_lon": k((0, 20), (1, 65)),
                   "heat": k((0, 0), (0.2, 1), (1, 1)), "cloud": k((0, 0), (1, 8))})
shot(90, "sky", {"day": k((0, 0.47), (0.25, 0.52), (1, 0.82)), "pan": k((0, -0.3), (1, 0.25))})
title("schematic, not a climate simulation", 88, 89, (1600, 130), 26, track=1)
shot(92, "globe", {"lon": k((0, 75), (1, 130)), "lat": k((0, 20), (1, 8)), "dist": k((0, 3.2), (1, 3.9)), "sun_lon": k((0, 30), (1, 45)),
                   "flow": k((0, 0), (0.25, 0), (0.5, 1), (1, 1)), "cloud": k((0, 0), (1, 5))})
title("possible circulation: day side to night side", 95, 95, (960, 845), 34)
shot(96, "globe", {"lon": k((0, -10), (1, 150)), "lat": k((0, 26), (1, 18)), "dist": 3.7, "path": k((0, 0), (0.08, 1), (1, 1)),
                   "path_draw": k((0, 0), (0.45, 1), (1, 1)), "node": -90, "sun_lon": k((0, -90), (1, 222)),
                   "sun_lat": k((0, 0), (0.29, 23.4), (0.58, 0), (0.86, -23.4), (1, -14))})
title("the yearly track of the overhead Sun", 98, 100, (960, 845), 34, color=AMBER)

# ---- survival
shot(101, "sky", {"day": k((0, 0.62), (0.6, 0.9), (1, 1.02)), "pan": k((0, 0.2), (1, 0.45))}, transition="dip")
shot(104, "globe", {"lon": k((0, -20), (1, 75)), "lat": k((0, 18), (1, 38)), "dist": k((0, 3.6), (1, 2.25)), "flood": 1.0,
                    "sun_lon": k((0, -75), (1, -5)), "cloud": k((0, 0), (1, 12))})
title("underground  ·  near the new coasts  ·  middle latitudes", 104, 106, (960, 845), 36)
shot(107, "photo", photo(8, pan=0.035, push=0.08), transition="dip")
shot(109, "photo", photo(8, pan=-0.03, push=0.10, zoom=1.55, centre=(-0.05, 0.05)), id="s31b")
shot(111, "globe", {"lon": k((0, 28), (1, 14)), "lat": k((0, 6), (1, 2)), "dist": k((0, 2.5), (1, 1.75)), "sun_lon": k((0, 92), (1, 104)),
                    "sun_lat": 0, "bands": 0, "cloud": k((0, 0), (1, 3))})
figure("4.6 km/h", "speed of the sunset line at the equator: 40,075 km in one year", 111, 112, 640, 755, dt=1.5, hold=0.6)
shot(113, "photo", photo(9, pan=0.035, push=0.09), transition="dip")
shot(115, "photo", photo(9, pan=-0.03, push=0.08, zoom=1.5, centre=(-0.11, 0.02)), id="s33b")

# ---- thousands of years later
shot(117, "globe", {"lon": k((0, -60), (1, 60)), "lat": k((0, 30), (1, 8)), "dist": k((0, 5.0), (0.4, 3.0), (1, 2.4)), "flood": 1.0,
                    "green": 1.0, "sun_lon": k((0, -40), (1, 30)), "cloud": k((0, 0), (1, 20))}, transition="dip")
title("THOUSANDS OF YEARS LATER", 118, 120, (960, 845), 56, "InterDisplay-Bold", track=14)
shot(121, "sky", {"day": k((0, 0.0), (1, 2.05)), "pan": k((0, -0.4), (1, 0.4))}, transition="dip")
shot(125, "globe", {"lon": 0, "lat": 0, "dist": 4.0, "flood": 1.0, "green": 1.0, "sun_lon": -30, "bulge": 0.09,
                    "refcircle": 1.0, "cloud": k((0, 0), (1, 10))})
title("the mantle flows: land under vanished ice sheets is still rising", 126, 127, (960, 845), 34)
shot(128, "globe", {"lon": k((0, 0), (1, 30)), "lat": k((0, 0), (1, 18)), "dist": k((0, 4.0), (1, 3.2)), "green": 1.0,
                    "flood": k((0, 1), (0.3, 1), (0.95, 0.12), (1, 0.12)), "bulge": k((0, 0.09), (0.7, 0.0), (1, 0.0)),
                    "refcircle": k((0, 1), (0.7, 0.6), (0.9, 0)), "sun_lon": -30, "cloud": k((0, 10), (1, 24))})
title("timescale unknown", 131, 131, (960, 845), 34, color=AMBER)
shot(132, "photo", photo(7, pan=0.04, push=0.10), transition="dip")

# ---- home
shot(133, "photo", photo(3, pan=-0.03, push=0.07), lead=0.8, transition="dip")
shot(136, "photo", photo(2, pan=0.035, push=0.09), id="s39b")
title("08:00", 134, 134, (210, 150), 58, "InterDisplay-Bold", track=8)
shot(139, "orbit", {"year": k((0, 0.05), (1, 0.2)), "elev": k((0, 24), (1, 40)), "dist": k((0, 9), (1, 30)), "galaxy": k((0, 0), (0.45, 0), (0.8, 1))})
shot(140, "globe", {"lon": k((0, -20), (1, 20)), "lat": k((0, 20), (1, 12)), "dist": k((0, 2.3), (1, 3.3)), "sun_lon": k((0, -75), (1, -45)),
                    "spin": k((0, -20), (1, 14)), "cloud": k((0, -17), (1, 17))}, transition="dip")
shot(143, "globe", {"lon": 0, "lat": k((0, 2), (1, 6)), "dist": k((0, 2.2), (0.6, 3.4), (1, 4.6)), "fov": 40,
                    "sun_lon": k((0, 137), (0.5, 122), (1, 100)), "sun_lat": k((0, 14), (1, 10)), "spin": k((0, 0), (1, 16)),
                    "cloud": k((0, 0), (1, 16)), "ty": k((0, -0.5), (0.6, 0.12), (1, 0.18))}, fade_out=1.2)
title("IF YOU ONLY HAD ONE SUNRISE A YEAR,", 146, 146, (960, 850), 54, "InterDisplay-Bold", track=7, hold=END - S["sentences"][146]["end"])
title("WHO WOULD YOU WANT BESIDE YOU?", 146, 146, (960, 930), 54, "InterDisplay-Bold", AMBER, 7, dt=1.2, hold=END - S["sentences"][146]["end"])

# one extra angle on the greenhouses so the settlement never sits for more than 15 s
shot(110, "photo", photo(8, pan=0.03, push=0.08, zoom=1.3, centre=(0.10, 0.02)), id="s31c")
shots.sort(key=lambda s: s["start"])

n = 0
for i, s in enumerate(shots):
    s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else round(END, 3)
    if "id" not in s:                     # inserted shots carry their own id, so cached neighbours keep theirs
        s["id"] = f"s{n:02d}"
        n += 1



def scaled(v, f=1.0, add=0.0):
    return [[u, x * f + add] for u, x in v] if isinstance(v, list) else v * f + add


def cut(sentence, lead=0.35, **change):
    """Hard cut to a new framing inside a long shot. key=(factor, offset)."""
    t = round(at(sentence, lead), 3)
    i = next(j for j, s in enumerate(shots) if s["start"] < t < s["end"])
    a = shots[i]
    b = dict(a, start=t, id=a["id"] + "b", params=dict(a["params"]))
    b.pop("transition", None)
    b.pop("fade_in", None)
    a.pop("fade_out", None)
    a.setdefault("t0", a["start"])
    a.setdefault("t1", a["end"])
    b["t0"], b["t1"] = a["t0"], a["t1"]
    a["end"] = t
    for key, (f, add) in change.items():
        default = {"dist": 3.2, "zoom": 1.0}.get(key, 0.0)
        b["params"][key] = scaled(b["params"].get(key, default), f, add)
    shots.insert(i + 1, b)


def give(shot_id, **params):
    for s in shots:
        if s["id"] == shot_id:
            s["params"] = dict(s["params"], **params)


# a planet that no longer turns cannot keep drawing cyclones
for s in shots:
    if s["type"] == "globe" and T[68] - 1 <= s["start"] <= T[128]:
        s["params"]["calm"] = 1.0
give("s16", calm=k((0, 0), (0.25, 0), (0.8, 1), (1, 1)))     # "the winds die down"
give("s27", calm=k((0, 0), (0.15, 0), (0.55, 1), (1, 1)))    # "hurricanes could not form"

cut(13, dist=(0.74, 0), lon=(1, 14))
cut(23, dist=(0.82, 0), lon=(1, 8))
cut(26, dist=(1.25, 0))
cut(33, dist=(1.35, 0), lon=(1, 16))
cut(40, dist=(0.76, 0), lon=(1, -18))
cut(44, dist=(0.8, 0))
cut(53, dist=(0.72, 0), lon=(1, 14))
cut(58, dist=(1.22, 0))
cut(62, zoom=(1.22, 0))
cut(63, zoom=(0.82, 0))
cut(65, zoom=(1.2, 0))
cut(82, pan=(1, 0.45))
cut(89, dist=(1.3, 0), lon=(1, -12))
cut(95, dist=(0.76, 0))
cut(99, dist=(0.75, 0))
cut(106, dist=(0.8, 0), lon=(1, -10))
cut(123, pan=(1, 0.5))
cut(127, dist=(0.78, 0), lon=(1, 14))
cut(130, lead=-0.1, dist=(0.8, 0))
cut(142, dist=(0.72, 0), lon=(1, 12))
cut(145, dist=(1.0, 0), lon=(1, 0))

LABEL = {"F": ["ESTABLISHED SCIENCE", [110, 215, 190]], "H": ["HYPOTHETICAL PHYSICS", [255, 180, 90]],
         "S": ["SPECULATIVE RECONSTRUCTION", [205, 150, 255]]}
tags = []
for n, s in enumerate(S["sentences"]):
    tag = s["tag"] or (tags[-1]["tag"] if tags else "")
    if not tag or n < 4 or 133 <= n <= 137 or n >= 143:
        continue
    end = S["sentences"][n]["end"] + 0.6
    if tags and tags[-1]["tag"] == tag and s["start"] - tags[-1]["out"] < 3.0:
        tags[-1]["out"] = round(end, 2)
    else:
        tags.append({"tag": tag, "text": LABEL[tag][0], "color": LABEL[tag][1], "in": round(s["start"], 2), "out": round(end, 2)})

film = {"width": 1920, "height": 1080, "fps": 30, "duration": round(END, 3), "scenes": shots, "titles": titles, "tags": tags}
(ROOT / "film.json").write_text(json.dumps(film, indent=1))
print(len(shots), "shots, longest", round(max(s["end"] - s["start"] for s in shots), 1), "s")
