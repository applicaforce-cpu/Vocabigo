"""Shot list: What If the Sun Went Dark for 24 Hours?  Shots start at narration times (seconds, see timing.json).
python projects/sun-dark-24-hours/storyboard.py  ->  film.json
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
T = json.loads((HERE / "timing.json").read_text())
S = T["sentences"]
FPS = 30
DURATION = round((S[-1]["end"] + 10.5) * FPS) / FPS          # room for the YouTube end screen


def find(phrase):
    return next(x for x in S if phrase in x["text"])


def clip(name, start=0.0, **kw):
    return "footage", dict(clip=str(name), start=start, **kw)


def night(name, start=0.0, **kw):
    """The same place without the Sun."""
    return clip(name, start, **{"light": 0.0, **kw})


def sun(cam, **kw):
    return "sun", dict(cam=cam, **kw)


def planet(cam, **kw):
    return "planet", dict(cam=cam, **kw)


def cosmos(cam, **kw):
    return "cosmos", dict(cam=cam, **kw)


SAT_A = [[0, 0.62, 0.10, 3.1, 0.42, 0.35, 0.62, 0.2], [1, 0.30, 0.06, 2.7, 0.42, 0.28, 0.80, 0.15]]
SAT_GEO = [[0, -0.86, 0.12, 2.9, 0.44, 0.15, -0.60, -0.12], [1, -0.72, 0.10, 2.8, 0.44, 0.20, -0.66, -0.08]]
SAT_B = [[0, -0.70, 0.20, 2.9, 0.44, 0.10, -0.75, -0.12], [1, -0.30, 0.16, 2.5, 0.44, 0.18, -0.95, -0.05]]
shots = [
    # ---- 1: the last sunrise
    (0.0, planet([[0, 42, 8, 0.06, 0.80, 0.05], [1, 42.5, 9.6, 0.06, 0.80, 0]], heading=100, sun=[-5, 107], drift=7, sunsize=0.012, fov=56, lamps=1, expo=1.25), "cut"),
    (4.25, sun([[0, 0.62, 0.10, -0.03, 0], [1, 0.40, 0.0, 0.05, 0.06]], fade_at=[0.7, 4.6], embers=0.22, spin=0.10), "dip"),
    (11.9, clip(7101175, 0.5), "dip"),
    (15.55, clip(34506423, 0.9, speed=1.6, warm=0.6), "cut"),
    (17.0, clip(5330915, 4.2, warm=0.6), "cut"),
    (18.5, clip(6516822, 0.3, warm=0.6), "cut"),
    (24.7, clip(5487156, 1.0, warm=0.65, exposure=0.8), "cut"),
    (27.9, sun([[0, 1.15, -0.75, -0.25, 0.3], [1, 1.02, -0.62, -0.2, 0.36]], spin=0.05), "dip"),
    (31.1, sun([[0, 0.36, 0.0, 0.0, 0], [1, 0.31, 0.0, 0.0, 0]], view="white", spin=0.06), "cut"),
    (35.0, clip(4514373, 1.0, warm=0.6), "dip"),
    (38.7, cosmos([[0, -7, 5.5, 18, 2, 0, 0, 40], [1, -4, 4.6, 16.5, 2.6, 0, 0, 40]], earth=[0.55, 0.95], off_at=[6.2, 8.4], earth_off_at=[90, 91]), "dip"),
    (47.3, clip(3992460, 0.5, warm=0.62, exposure=0.85), "dip"),
    # ---- 2: the last eight minutes
    (51.05, cosmos([[0, -1.0, 0.7, 1.9, 10, 2.5, -0.3, 40], [0.3, 1.6, 0.72, 1.9, 10, 2.1, -0.5, 40], [0.55, 4.4, 0.75, 1.9, 10, 0.1, -0.7, 40], [1, 7.5, 0.55, 1.6, 10, 0.05, -0.75, 40]], earth=[0, 0.02], sr=1.5), "dip"),
    (60.0, clip(26986481, 5.0, warm=0.6), "dip"),
    (63.55, clip(5183601, 1.0, warm=0.68), "cut"),
    (68.6, clip(2954002, 3.0, warm=0.55), "cut"),
    (71.0, clip(7304300, 3.0, warm=0.6), "cut"),
    (77.2, cosmos([[0, 3, 10, 18, 4.5, 0, 3, 42], [1, 3, 12, 22, 4.5, 0, 5.5, 42]], earth=[0.10, 1.45], off_at=[1.5, 1.6], earth_off_at=[2.9, 3.1], orbit=1.3, escape_at=3.0, er=0.95), "dip"),
    (85.9, planet([[0, 18, 60, 2.7, 0.1, 0.1], [1, 20, 42, 2.45, 0.08, 0.05]], sun=[12, 100], starry=0.35), "dip"),
    (90.0, clip(4870890, 0.2, warm=0.6, speed=0.9), "cut"),
    (92.6, sun([[0, 0.95, 0.42, -0.12, 0.1], [1, 0.86, 0.34, -0.10, 0.14]], spin=0.12), "dip"),
    (97.2, sun([[0, 0.27, 0.0, 0.0, 0], [1, 0.30, 0.0, 0.0, 0]], view="white"), "dip"),
    (104.15, sun([[0, 0.32, 0.0, 0.0, 0], [1, 0.36, 0.0, 0.0, 0]], view="white", spot_at=[0.4, 6.5]), "cut"),
    (112.0, clip(3195294, 9.0, exposure=0.30, warm=0.45, sat=0.7), "cut"),
    # ---- 3: a world without daylight
    (118.3, clip(7101175, 5.6, off_at=0.35, dim=0.62), "dip"),
    (122.2, planet([[0, 18, 10, 2.35, 0.0, 0], [1, 24, 18, 2.05, 0.0, 0]], sun=[8, 5], off_at=0.7, lamps_at=[2.4, 5.2], expo=0.72), "cut"),
    (127.75, clip(3621230, 0.5, sat=0.8), "cut"),
    (129.8, clip(854127, 3.0), "cut"),
    (131.3, clip(11861875, 0.5, sat=0.7), "cut"),
    (136.5, clip(5338469, 1.0, sat=0.8, exposure=1.3), "cut"),
    (138.75, clip(4173415, 0.5, sat=0.6), "cut"),
    (143.3, clip(15432968, 0.3, out_at=[4.9, 7.2], push=[1.1, 1.2]), "dip"),
    (150.9, clip(13382270, 2.0, sat=0.6), "dip"),
    (157.2, clip(12182831, 2.0, point=[0.62, 0.66, 0.9], exposure=1.3, push=[1.0, 1.0001]), "cut"),
    (162.1, clip(16542902, 5.0, point=[0.22, 0.70, 1.2], exposure=0.38, sat=0.45, warm=0.35, push=[1.0, 1.0001]), "dip"),
    (167.5, clip(3569286, 5.0, exposure=1.2), "dip"),
    (169.65, clip(6183991, 15.4), "cut"),
    (172.3, planet([[0, 24, 78, 2.2, 0.0, 0], [1, 28, 100, 2.0, 0.0, 0]], light=0.0, sun=[0, 90], lamps=1), "dip"),
    # ---- 4: the planet begins to cool
    (178.1, night(19302786, 2.0), "dip"),
    (183.3, planet([[0, 4, -62, 0.55, 0.45, 0], [1, 6, -50, 0.55, 0.45, 0]], sun=[22, -98], heading=60, fov=46, expo=0.72), "dip"),
    (191.6, planet([[0, 14, -10, 2.5, 0, 0], [1, 18, 15, 2.35, 0, 0]], sun=[10, 15], thermal=1, cool=[0, 0]), "dip"),
    (199.95, night(8774553, 1.0, exposure=5.5), "dip"),
    (206.6, planet([[0, 26, 30, 2.45, 0.22, -1.5708], [1, 30, 75, 2.35, 0.22, -1.5708]], heading=270, sun=[10, 45], thermal=1, cool=[0, 0.8]), "dip"),
    (216.85, night(7895581, 1.0, exposure=1.8, stars=1.0, sky=[0.62, 0.15]), "dip"),
    (222.6, night(14869897, 4.0, exposure=2.0, sat=0.45), "cut"),
    (229.05, night(5562983, 1.0, exposure=0.55, contrast=1.7), "dip"),
    (234.0, clip(6193979, 2.0, exposure=0.8), "dip"),
    (241.6, clip(855697, 3.0, exposure=0.5, sat=0.5, warm=0.2), "cut"),
    (243.6, clip(29473220, 0.1, exposure=0.5, sat=0.55, warm=0.25), "cut"),
    (247.35, night(14189694, 2.0), "cut"),
    (249.4, night("4035240-crop", 0.0, exposure=2.6), "cut"),
    (254.4, planet([[0, 48, 10, 0.5, 0.35, 0], [1, 52, 22, 0.5, 0.35, 0]], light=0.0, sun=[0, 90], lamps=1, heading=40, fov=46), "dip"),
    (257.95, night(1985825, 1.0, exposure=0.8), "dip"),
    (266.0, night(9306244, 1.0, exposure=2.8), "cut"),
    (270.3, night(5563080, 4.0, exposure=2.1), "dip"),
    # ---- 5: nature
    (278.5, clip(10421034, 0.9, push=[1.0, 1.02], exposure=0.66), "dip"),
    (281.6, clip(10421034, 4.0, off_at=3.4, exposure=0.66), "cut"),
    (288.95, night(3116952, 0.5), "dip"),
    (291.0, clip(4310050, 4.0, exposure=1.2, sat=0.6, warm=0.2), "cut"),
    (296.9, clip(20660754, 2.6, exposure=0.9, sat=0.45, warm=0.05, contrast=0.72, gain=1.0), "cut"),
    (300.0, clip(5692323, 2.0, on_at=0.3, warm=0.65), "cut"),
    (304.45, clip(17981111, 1.0), "dip"),
    (308.6, clip(16590272, 1.0, off_at=1.2), "cut"),
    (312.45, clip(13382270, 16.0, sat=0.6, push=[1.18, 1.10]), "dip"),
    (319.65, clip(2558530, 1.0, sat=0.8), "dip"),
    (325.4, clip(856882, 20.0, sat=0.75, exposure=0.8), "cut"),
    (330.15, clip(2397239, 3.0, exposure=0.6), "cut"),
    (336.45, clip(2519222, 0.5, off_at=1.4, push=[1.12, 1.16]), "dip"),
    (341.2, night(4814492, 3.0, exposure=1.2), "cut"),
    (350.3, night(4064718, 25.4, exposure=1.6), "cut"),
    (356.0, night(6857389, 1.0, exposure=1.2), "dip"),
    (358.6, night(4377026, 3.0, exposure=3.4), "cut"),
    (362.45, night(6344301, 1.0, exposure=1.1), "dip"),
    (365.1, clip(3108018, 0.5, sat=0.45, exposure=0.55), "dip"),
    # ---- 6: humanity
    (368.25, planet([[0, 58, 16, 1.35, 0.82, 0], [0.42, 61, 16, 1.3, 0.76, 0], [0.75, 69, 16, 1.2, 0.24, 0], [1, 71, 16, 1.12, 0.14, 0]], sun=[-20, 10], lamps=1, expo=1.6, starry=0.6), "dip"),
    (374.5, clip(11860943, 0.5), "cut"),
    (378.5, clip(6554025, 22.0), "cut"),
    (381.85, clip(9921131, 1.0, exposure=1.7), "dip"),
    (388.15, clip(8851164, 1.0, warm=0.6, exposure=0.85), "dip"),
    (394.65, clip(12858696, 1.0, off_at=0.8), "cut"),
    (401.45, night(5053182, 2.0, exposure=1.2), "cut"),
    (403.3, night(4805275, 2.0, exposure=1.3), "cut"),
    (405.2, clip(5809540, 0.0, out_at=[1.7, 2.1], exposure=1.3), "cut"),
    (408.4, planet([[0, 12, -60, 0.30, 0.5, 0], [1, 13, -56, 0.30, 0.5, 0]], sun=[14, -10], fov=44, sat=SAT_A), "dip"),
    (412.4, planet([[0, 0, -75, 5.6, 0.0, 0], [1, 0, -75, 5.6, 0.0, 0]], sun=[8, 45], drift=-40, expo=1.5, fov=44, sat=SAT_GEO, lamps=1), "cut"),
    (421.2, planet([[0, 40, 0, 0.4, 0.5, 0], [1, 42, 12, 0.4, 0.5, 0]], heading=50, light=0.14, sun=[20, -30], lamps=1, fov=44, sat=SAT_A, silent_at=5.4), "dip"),
    (428.6, night(2954002, 14.0, exposure=1.3), "cut"),
    (433.1, clip(8381601, 1.0, exposure=0.45, warm=0.35), "dip"),
    (436.6, clip(29639924, 3.0, exposure=0.8), "cut"),
    (438.15, clip(7675225, 1.0), "cut"),
    (441.1, clip(5930354, 2.0, exposure=0.30, warm=0.75), "cut"),
    (447.0, clip(38779108, 6.0, exposure=0.42, sat=0.6, warm=0.4, push=[1.10, 1.15]), "dip"),
    (450.25, clip(5203510, 2.0, exposure=0.45), "cut"),
    (451.6, night(27114631, 6.0, exposure=1.6), "cut"),
    (453.0, night(4514373, 8.0, exposure=1.2), "cut"),
    (458.1, clip(10312216, 5.0), "dip"),
    (462.6, clip(7668952, 3.0), "cut"),
    (466.25, clip(9685496, 1.0, exposure=0.8, warm=0.4), "dip"),
    (470.4, clip(5102418, 12.9, exposure=1.7, warm=0.6, contrast=0.9), "cut"),
    # ---- 7: the Sun returns
    (475.9, cosmos([[0, 9, 4.5, 13, 5, 0, 1, 42], [1, 3, 5.5, 16, 4, 0, 2, 42]], earth=[0.45, 1.05], sun=0.03, orbit=1.3, er=0.7), "dip"),
    (483.9, sun([[0, 0.44, 0.0, 0.0, 0], [1, 0.70, -0.15, -0.05, 0.08]], kindle_at=[0.8, 6.5], spin=0.08), "dip"),
    (492.2, clip(11839819, 1.0), "dip"),
    (494.4, clip(9121282, 0.0, speed=0.95, exposure=1.9), "cut"),
    (501.0, ("disc", sun([[0, 0.24, 0.0, 0.0, 0], [1, 0.30, 0.0, 0.0, 0]], view="white", spark_at=[0.4, 3.0, 4.7])[1]), "cut"),
    (505.9, planet([[0, 42, 8, 0.06, 0.80, 0.02], [1, 42.5, 9.6, 0.06, 0.80, 0]], heading=100, sun=[-6, 109], sunsize=0.012, fov=56, on_at=0.3, lamps=1, expo=1.1), "cut"),
    (509.4, clip(7101175, 10.0, on_at=0.1), "cut"),
    (511.0, clip(2711140, 4.0, warm=0.6), "cut"),
    (512.95, clip(4334551, 9.0, warm=0.6), "cut"),
    (517.3, clip(18309548, 4.0, warm=0.6), "dip"),
    (522.3, planet([[0, 24, -70, 0.35, 0.5, 0], [1, 26, -64, 0.35, 0.5, 0]], heading=20, sun=[14, -20], fov=44, sat=SAT_B), "dip"),
    (526.55, clip(5809540, 12.0, speed=6.0), "dip"),
    (531.4, clip(5692316, 2.0, warm=0.65), "dip"),
    (536.7, clip(6516822, 14.0, warm=0.65), "dip"),
    (539.4, clip(5587009, 3.0, warm=0.68, exposure=0.52), "cut"),
    (542.1, clip(6507616, 270.0, speed=6.0), "dip"),
    (545.45, planet([[0, 28, -6, 2.6, -0.05, 0.05], [1, 32, 6, 3.3, -0.12, 0.0]], sun=[10, 75]), "dip"),
]

starts = [round(s[0] * FPS) / FPS for s in shots]
ends = starts[1:] + [DURATION]
scenes = [{"id": f"s{i:02}", "type": k, "start": a, "end": b, "transition": tr, "params": p}
          for i, ((_, (k, p), tr), a, b) in enumerate(zip(shots, starts, ends))]
scenes[0]["fade_in"] = 1.4
scenes[-1]["fade_out"] = 2.0
assert all(b > a + 1.3 for a, b in zip(starts, ends)), [(a, b) for a, b in zip(starts, ends) if b <= a + 1.3]

overlays = []


def add(kind, a, b, **kw):
    overlays.append(dict(kind=kind, **{"in": round(a, 3), "out": round(b, 3)}, **kw))


def stat(first, last, lead=0.5, tail=0.6, **kw):
    add("stat", find(first)["start"] + lead, find(last)["end"] + tail, **kw)


for n, name in enumerate(["THE LAST EIGHT MINUTES", "A WORLD WITHOUT DAYLIGHT", "THE PLANET BEGINS TO COOL", "WHAT HAPPENS TO NATURE?",
                          "CAN HUMANITY ADAPT?", "THE SUN RETURNS"], 2):
    first = next(x for x in S if x["part"] == n)
    add("chapter", first["start"] - 1.85, first["start"] + 0.75, number=f"CHAPTER {n}", title=name)

stat("Sunlight needs about", "Sunlight needs about", lead=1.6, tail=0.2, value=8, suffix=" min 20 s", label="for light to cross 150 million km", source="NASA")
stat("Averaged over the whole planet", "Averaged over the whole planet", lead=1.0, tail=0.1, value=340, suffix=" W/m²", label="average sunlight at the top of the atmosphere", source="NASA Earth Observatory")
stat("As a rough estimate, one day", "As a rough estimate, one day", lead=2.6, value=2, prefix="≈ ", suffix=" °C", label="average atmospheric cooling", source="Rough estimate · illustrative colours")
stat("Dry land gives up its heat", "Dry land gives up its heat", lead=3.6, tail=0.0, value=20, prefix="10 to ", suffix=" °C", label="colder in some dry, inland places", source="Estimate for clear skies, below a normal morning")
stat("Of fifty-two bird species", "Of fifty-two bird species", lead=0.4, tail=0.1, value=29, suffix=" of 52", label="species changed their calling", source="Science, 2025 · Bloomington, Indiana")
stat("They store starch by day", "They store starch by day", lead=4.6, tail=0.3, value=95, prefix="≈ ", suffix="%", label="of the night's starch store used by dawn", source="Studies of Arabidopsis thaliana")
stat("In 2025, solar power", "In 2025, solar power", lead=1.0, tail=0.4, value=9, prefix="almost ", suffix="%", label="of the world's electricity came from the Sun", source="Calculated from Ember, Global Electricity Review 2026")
stat("weather satellites, high above", "weather satellites, high above", lead=3.0, tail=0.4, value=72, prefix="up to ", suffix=" min", label="a day on batteries, in Earth's shadow", source="NOAA")
stat("In those twenty-four hours, Earth", "In those twenty-four hours, Earth", lead=2.6, tail=0.2, value=2.5, decimals=1, prefix="> ", suffix=" million km", label="travelled in one day, exactly on course", source="From Earth's orbital speed, 29.8 km/s")

s = find("How long before we freeze")
add("question", s["start"] - 1.0, s["end"] + 0.05, text="HOW LONG BEFORE WE FREEZE?")
s = find("Who decides which one goes dark")
add("question", s["start"], s["end"] + 1.6, text="WHO DECIDES|WHICH ONE GOES DARK?")
add("question", find("What else is keeping you alive")["start"] + 0.2, DURATION - 0.8,
    text="WHAT ELSE IS KEEPING YOU ALIVE|THAT YOU HAVE NEVER THOUGHT|TO PROTECT?")

# fact / scenario badges follow the tags in the script: at most 6 s at the start of a run, never on a chapter card or in the two climaxes
CARDS = [(o["in"], o["out"]) for o in overlays if o["kind"] == "chapter"]
CLEAR = [(4.0, 12.0), (103.5, 122.3), (499.0, 517.3), (DURATION - 14, DURATION)]
run = None
for x in S + [{"tag": "", "start": DURATION, "end": DURATION}]:
    if run and x["tag"] != run[0]:
        if run[0] in ("F", "S"):
            a = max([run[1]] + [y for q, y in CARDS if q <= run[1] < y])
            b = min(run[2] + 0.25, a + 6.0)
            b = min([b] + [q for q, y in CARDS if a < q < b])
            if b - a >= 2.6 and not any(a < y and b > q for q, y in CLEAR):
                add("badge", a, b, fact=run[0] == "F")
        run = None
    if run:
        run[2] = x["end"]
    elif x["tag"]:
        run = [x["tag"], x["start"], x["end"]]

s = find("And stays that way")
titles = [{"text": "WHAT IF THE SUN WENT DARK", "pos": [960, 830], "size": 70, "in": s["start"] - 0.2, "out": 11.75},
          {"text": "FOR 24 HOURS?", "pos": [960, 925], "size": 70, "in": s["start"] + 0.4, "out": 11.75, "color": [255, 171, 92]}]

# ---- sound
CHORDS = [[43.65, 87.3, 130.8, 174.6, 220], [36.7, 73.4, 110, 146.8, 174.6], [32.7, 65.4, 98, 116.5], [36.7, 73.4, 110, 130.8],
          [41.2, 82.4, 123.5, 164.8, 196], [32.7, 65.4, 98, 155.6], [43.65, 87.3, 130.8, 220, 261.6]]
audio = []
bounds = [0.0] + [next(x for x in S if x["part"] == n)["start"] - 1.6 for n in range(2, 8)] + [DURATION]
for n in range(7):
    a, b = bounds[n], bounds[n + 1]
    audio.append(dict(fx="pad", at=a, dur=b - a + 2.5, freqs=CHORDS[n], gain=0.27 if n in (2, 3, 5) else 0.30, attack=3.0, release=3.0,
                      bright=[1000, 850, 520, 620, 800, 600, 1200][n]))
    audio.append(dict(fx="melody", at=a + 5, dur=b - a - 8, freqs=[f * 4 for f in CHORDS[n][1:]], gain=0.08 if n in (2, 5) else 0.10, seed=n + 3))
    if n:
        audio.append(dict(fx="boom", at=a, gain=0.28))


def cue(fx, a, b=None, **kw):
    audio.append(dict(fx=fx, at=round(a, 3), **({"dur": round(b - a, 3)} if b else {}), **kw))


cue("boom", 5.0, gain=0.7)
cue("ambience", 12.0, 24.7, gain=0.07)
cue("ambience", 60.0, 68.6, gain=0.06)
cue("riser", 99.0, 104.4, lo=80, hi=1800, gain=0.10)
cue("silence", 110.4, 113.6, fall=0.05, rise=4.0)              # the moment of darkness
cue("silence", 117.9, 119.6, fall=0.5, rise=2.5)
cue("boom", 122.9, gain=0.6)
cue("ambience", 127.7, 131.3, gain=0.07)
cue("silence", 148.3, 149.8, fall=0.3, rise=2.0)
cue("wind", 178.1, 183.3, gain=0.10)
cue("wind", 200.0, 206.6, gain=0.09)
cue("wind", 216.8, 234.0, gain=0.10)
cue("wind", 234.0, 254.4, gain=0.12)
cue("wind", 258.0, 277.5, gain=0.12)
cue("wind", 285.0, 300.0, gain=0.07)
cue("wind", 350.3, 365.0, gain=0.08)
cue("wind", 369.8, 388.0, gain=0.09)
cue("hum", 388.2, 395.4, gain=0.018)
cue("boom", 395.5, gain=0.5)
cue("boom", 406.9, gain=0.5)
cue("silence", 426.5, 428.4, fall=0.4, rise=2.5)
cue("hum", 433.1, 436.6, gain=0.030)
cue("train", 436.4, 438.4, gain=0.22)
cue("wind", 466.2, 475.0, gain=0.05)
cue("silence", 499.2, 501.2, fall=0.8, rise=0.5)
cue("shimmer", 501.4, gain=0.7)
cue("riser", 502.0, 506.1, lo=150, hi=6000, gain=0.16)
cue("boom", 506.1, gain=0.7)
cue("shimmer", 509.6, gain=0.5)
cue("ambience", 526.5, 542.0, gain=0.05)
for i, sc in enumerate(scenes[1:]):
    if sc["transition"] == "dip" and i % 2:
        cue("whoosh", sc["start"] - 0.65, gain=0.06, pan=0.4 if i % 4 else -0.4)

film = dict(fps=FPS, width=1920, height=1080, duration=DURATION, scenes=scenes, titles=titles, overlays=overlays,
            narration_wav="cache/narration.wav", music_gain=0.42, spans=[[x["start"], x["end"]] for x in S], audio=audio)
if __name__ == "__main__":
    (HERE / "film.json").write_text(json.dumps(film, indent=1, ensure_ascii=False))
    lengths = [b - a for a, b in zip(starts, ends)]
    print(len(scenes), "shots,", len(overlays), "graphics,", round(DURATION / 60, 2), "min; longest", round(max(lengths), 1), "s")
    space = sum(b - a for a, b, s in zip(starts, ends, shots) if s[1][0] != "footage")
    print("real footage", round(100 * (1 - space / DURATION)), "%")
    import subprocess
    for sc in scenes:
        if sc["type"] == "footage":
            p = sc["params"]
            f = HERE / "footage" / f"{p['clip']}.mp4"
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
            need = p["start"] + (sc["end"] - sc["start"]) * p.get("speed", 1) + 0.1
            if need > d:
                print("TOO SHORT", sc["id"], p["clip"], round(need, 1), ">", round(d, 1))
