"""Shot list for 'What If Earth Stopped Spinning?'. Every shot and graphic is anchored to the narration:
  python projects/earth-stops/storyboard.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
T = json.loads((HERE / "timing.json").read_text())
S = T["sentences"]
FPS = 30
DURATION = round((T["duration"] + 10) * FPS) / FPS          # YouTube end screen


def sent(phrase):
    return next(x for x in S if phrase in x["text"])


def at(phrase, part_of=0.0):
    s = sent(phrase)
    return s["start"] + (s["end"] - s["start"]) * part_of


def photo(image, gain=1.05, pan=0.045, push=0.09, dust=0.25, **kw):
    return "photo", dict(image=image, gain=gain, pan=pan, push=push, dust=dust, **kw)


def globe(cam, **kw):
    return "globe", dict(cam=cam, **kw)


def orbit(y0, y1, **kw):
    return "orbit", dict(year=[y0, y1], **kw)


def clip(name, start, speed=1.0):
    return "footage", dict(clip=name, start=start, speed=speed, zoom=1.04)


def move(a, b):
    return [[0] + a, [1] + b]


HYP, IMG = "HYPOTHETICAL SCENARIO", "IMAGINED FUTURE"
# (phrase that starts the shot, scene, transition, label shown top left)
shots = [
    # cold open
    (None, photo("01_city_dawn", push=0.12), "cut", None),
    ("Someone is running", photo("02_bus_runner", push=0.12), "cut", None),
    ("A baker lifts", photo("03_baker", gain=1.2), "cut", None),
    ("Now imagine", globe(move([0, 18, 4.4, 0, 0], [20, 18, 3.6, 0, 0]), spin=[[0, -50], [0.55, -4], [0.75, 0], [1, 0]]), "dip", HYP),
    ("The bus, the baker", globe(move([-40, 8, 3.2, 0, 0], [-10, 12, 3.6, 0, 0]), wind=move([0.2], [1.0])), "cut", HYP),
    # part one: the ride
    ("You are moving now", globe(move([10, 20, 3.9, 0, 0], [30, 14, 3.5, 0, 0]), spin=move([-25], [20])), "dip", None),
    ("At the equator, the surface", globe(move([20, 12, 3.4, 0.28, 0], [30, 12, 3.3, 0.28, 0]), ring=[[0, 0, 0], [0.25, 0, 1], [1, 0, 1]], spin=move([0], [30])), "cut", None),
    ("Head towards the poles", globe(move([10, 28, 3.3, 0.28, 0], [10, 55, 3.3, 0.28, 0]), ring=[[0, 0, 1], [0.3, 0, 1], [0.8, 51.5, 1], [1, 51.5, 1]], spin=move([0], [40])), "cut", None),
    ("At the pole itself", globe(move([0, 78, 3.2, 0, 0], [20, 86, 3.0, 0, 0]), spin=move([0], [35])), "cut", None),
    ("We feel none of it", photo("01_city_dawn", pan=-0.05, push=0.06), "dip", None),
    ("What you would feel", photo("04_coffee_train", gain=1.15, push=0.14), "cut", None),
    ("So suppose something impossible", globe(move([30, 20, 3.8, 0, 0], [50, 15, 3.4, 0, 0]), spin=[[0, -40], [0.45, -4], [0.62, 0], [1, 0]]), "dip", HYP),
    ("And physics has a question", photo("02_bus_runner", pan=-0.04, push=0.16), "cut", HYP),
    # part two: the first minutes
    ("Nothing does", photo("05_wind_city", push=0.04), "dip", HYP),
    ("At the equator, the air", globe(move([-55, 5, 3.4, 0, 0], [-35, 8, 3.2, 0, 0]), wind=move([0.6], [1.0])), "cut", HYP),
    ("No hurricane ever measured", clip("hurricane", 128, 2.0), "cut", "NASA · HURRICANE ERIN FROM THE SPACE STATION"),
    ("Buildings are designed", photo("05_wind_city", pan=-0.05, push=0.18), "cut", HYP),
    ("And the passengers", globe(move([-78, 2, 2.7, 0, 0], [37, 0, 2.7, 0, 0]), wind=move([0.8], [0.8])), "dip", HYP),
    ("Then comes the water", photo("06_harbour_wave", push=0.10), "dip", HYP),
    ("Across lowlands", photo("06_harbour_wave", pan=-0.06, push=0.2), "cut", HYP),
    ("The violence is not equal", globe(move([-20, 20, 3.4, 0, 0], [-20, 35, 3.4, 0, 0]), wind=move([1.0], [1.0])), "dip", HYP),
    ("Near the poles", globe(move([0, -72, 2.9, 0, 0], [30, -82, 2.7, 0, 0]), wind=move([0.8], [0.5]), sun=move([20, -35], [40, -35])), "cut", HYP),
    ("Friction would slowly", globe(move([60, 15, 3.5, 0, 0], [80, 10, 3.7, 0, 0]), wind=move([0.8], [0.0])), "cut", HYP),
    ("But suppose the air falls still", globe(move([70, 20, 3.7, 0, 0], [50, 25, 3.3, 0, 0])), "dip", HYP),
    # part three: water goes downhill
    ("Earth is not a perfect sphere", globe(move([15, 8, 3.7, 0, 0], [25, 5, 3.5, 0, 0]), flat=[[0, 0.0034], [0.4, 0.0034], [0.9, 0.13], [1, 0.13]], spin=move([-20], [25])), "dip", "BULGE EXAGGERATED"),
    ("A point on the equator", globe(move([25, 3, 3.4, 0.25, 0], [35, 3, 3.3, 0.25, 0]), flat=move([0.13], [0.13]), ring=move([0, 1], [0, 1])), "cut", "BULGE EXAGGERATED"),
    ("We never notice this hill", globe(move([80, 5, 3.4, 0, 0], [95, 2, 3.2, 0, 0]), spin=move([-15], [15])), "cut", None),
    ("Take the rotation away", globe(move([20, 10, 3.6, 0, 0], [20, 30, 3.3, 0, 0]), drain=[[0, 0], [0.45, 0], [1, 0.12]]), "dip", "SIMPLE MODEL · ROCK KEEPS ITS SHAPE"),
    ("In a mapping study", globe(move([15, 35, 3.5, 0, 0], [30, 30, 3.3, 0, 0]), drain=move([0.12], [0.55])), "cut", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("Land rises out of the sea", globe(move([90, 2, 3.4, 0, 0], [150, 0, 3.6, 0, 0]), drain=move([0.55], [1.0])), "cut", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("To the north and south", globe(move([0, 70, 3.6, 0, 0], [10, -65, 3.6, 0, 0]), drain=move([1], [1])), "cut", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("Much of northern Europe", globe(move([10, 52, 3.0, 0, 0], [60, 58, 2.8, 0, 0]), drain=move([1], [1])), "cut", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("This would not happen", globe(move([-90, 25, 3.5, 0, 0], [-60, 10, 3.3, 0, 0]), drain=move([1], [1])), "dip", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("So the map in every classroom", globe(move([30, 8, 3.2, 0, 0], [70, 5, 4.2, 0, 0]), drain=move([1], [1])), "cut", "SIMPLE MODEL · NASA ELEVATION DATA"),
    ("Yet the strangest change", photo("n1_orbital_sunrise", gain=1.3, push=0.14, dust=0.0), "dip", "NASA · EARTH FROM THE SPACE STATION"),
    # part four: one sunrise a year
    ("The Earth may have stopped", orbit(0.02, 0.22), "dip", "SCHEMATIC · NOT TO SCALE"),
    ("And that journey alone", orbit(0.22, 0.62), "cut", "SCHEMATIC · THE RED PIN ALWAYS FACES THE SAME STARS"),
    ("It would rise in the west", orbit(0.62, 0.92, tilt_cam=58), "cut", "SCHEMATIC · NOT TO SCALE"),
    ("Almost everywhere", globe(move([0, 10, 3.6, 0, 0], [0, 10, 3.5, 0, 0]), sun=[[0, -100, 5], [0.5, 40, 0], [1, 140, -5]]), "dip", "ONE YEAR IN A FEW SECONDS"),
    ("This is not a planet", globe(move([40, 15, 3.4, 0, 0], [40, 15, 3.2, 0, 0]), sun=[[0, -90, 0], [1, 180, 0]]), "cut", "ONE YEAR IN A FEW SECONDS"),
    ("Picture a woman", photo("07_balcony_sun", push=0.08), "dip", "ILLUSTRATION"),
    ("Then one month", photo("07_balcony_sun", gain=0.75, pan=-0.04, push=0.14), "cut", "ILLUSTRATION"),
    ("Weeks of unbroken sunlight", photo("08_parched_field", gain=1.0), "dip", HYP),
    ("Months without it", photo("09_frozen_dark", gain=1.3), "cut", HYP),
    ("Air would rise", globe(move([20, 15, 3.4, 0, 0], [50, 20, 3.3, 0, 0]), sun=move([5, 10], [25, 10]), wind=move([0.35], [0.5])), "dip", HYP),
    ("For a farmer", photo("08_parched_field", pan=-0.05, push=0.16), "cut", HYP),
    ("Even the sea", globe(move([-140, 0, 3.4, 0, 0], [-115, 5, 3.2, 0, 0]), sun=move([-100, 10], [-80, 8])), "dip", None),
    ("High water would now come", photo("06_harbour_wave", gain=0.8, pan=0.03, push=0.04), "cut", HYP),
    ("All this can be calculated", photo("09_frozen_dark", gain=1.3, pan=-0.05, push=0.16), "dip", HYP),
    # part five: walking with the evening
    ("First, there would have to be", photo("10b_bunker_door"), "dip", IMG),
    ("They might go underground", photo("10_underground", gain=1.3, push=0.14), "cut", IMG),
    ("They might grow food", photo("11_grow_hall", gain=1.15, pan=0.02, push=0.08), "cut", IMG),
    ("Some would settle", photo("13_evening_camp", pan=-0.04, push=0.05), "dip", IMG),
    ("And some might do", photo("12_caravan", gain=1.15, push=0.06), "cut", IMG),
    ("The edge of night", globe(move([30, 5, 3.3, 0.25, 0], [45, 5, 3.2, 0.25, 0]), sun=[[0, -20, 0], [1, 130, 0]], ring=move([0, 1], [0, 1])), "dip", "ONE YEAR IN A FEW SECONDS"),
    ("In principle", photo("12_caravan", gain=1.15, pan=-0.05, push=0.16), "dip", IMG),
    ("But imagine towns", photo("13_evening_camp", gain=1.1, push=0.14), "cut", IMG),
    ("A civilisation that has no", photo("12_caravan", gain=1.0, pan=0.05, push=0.2), "cut", IMG),
    ("What would such people", photo("13_evening_camp", gain=0.9, pan=0.05, push=0.22), "cut", IMG),
    ("When no one can survive", photo("10_underground", gain=1.2, pan=-0.05, push=0.2), "cut", IMG),
    # part six: many years later
    ("Now travel forward", globe(move([75, 0, 5.0, 0, 0], [75, 0, 3.6, 0, 0]), drain=move([1], [1])), "dip", IMG),
    ("No science can tell us", globe(move([75, 0, 3.6, 0, 0], [80, -8, 2.6, 0, 0]), drain=move([1], [1])), "cut", IMG),
    ("There are roads across", photo("14_new_continent", gain=1.05, push=0.14), "cut", IMG),
    ("There are songs", photo("15_ceremony", gain=1.2, pan=0.03, push=0.12), "dip", IMG),
    ("A child asks", photo("16_child_globe", gain=1.2, pan=0.03, push=0.12), "cut", IMG),
    ("It meant, she explains", photo("09_frozen_dark", gain=1.2, pan=0.04, push=0.1), "cut", IMG),
    ("The child does not quite", photo("16_child_globe", gain=1.05, pan=-0.04, push=0.2), "cut", IMG),
    # ending
    ("Come back to that city", photo("01_city_dawn", gain=1.15, push=0.1), "dip", None),
    ("The bus is pulling", photo("02_bus_runner", gain=1.15, pan=-0.03, push=0.05), "cut", None),
    ("The bread is still warm", photo("03_baker", gain=1.25, pan=-0.04, push=0.15), "cut", None),
    ("And the Sun is rising", photo("n1_orbital_sunrise", gain=1.3, pan=0.03, push=0.05, dust=0.0), "cut", "NASA · EARTH FROM THE SPACE STATION"),
    ("In truth, the ground", globe(move([0, 20, 3.0, 0, 0], [0, 20, 3.6, 0, 0]), sun=move([75, 10], [75, 10]), spin=move([-40], [30])), "dip", None),
    ("It gives us our mornings", photo("01_city_dawn", gain=1.15, pan=0.05, push=0.18), "dip", None),
    ("So tomorrow", photo("17_window_morning", gain=1.1, pan=0.035, push=0.12, dust=0.5), "dip", None),
    (("So tomorrow", 0.6), globe(move([0, 15, 3.6, 0, 0], [15, 12, 5.0, 0, 0.12]), sun=move([70, 8], [70, 8]), spin=move([-20], [25])), "dip", None),
]

starts = [0.0] + [round(max(at(*s[0]) - 0.3, 0) * FPS) / FPS if isinstance(s[0], tuple)
                  else round(max(at(s[0]) - 0.3, 0) * FPS) / FPS for s in shots[1:]]
ends = starts[1:] + [DURATION]
scenes, overlays = [], []


def add(kind, a, b, **kw):
    overlays.append(dict(kind=kind, **{"in": round(a, 3), "out": round(b, 3)}, **kw))


for i, ((_, (kind, params), trans, label), a, b) in enumerate(zip(shots, starts, ends)):
    scenes.append({"id": f"s{i:02}", "type": kind, "start": a, "end": b, "transition": trans, "params": params})
    if label:
        add("note", a + 0.25, b - 0.1, text=label)
scenes[0]["fade_in"] = 1.6
scenes[-1]["fade_out"] = 2.0
assert all(b > a + 1.2 for a, b in zip(starts, ends)), [(s[0], a, b) for s, a, b in zip(shots, starts, ends) if b <= a + 1.2]

names = ["THE RIDE YOU NEVER NOTICE", "THE FIRST MINUTES", "WATER GOES DOWNHILL", "ONE SUNRISE A YEAR",
         "WALKING WITH THE EVENING", "MANY YEARS LATER"]
for n, name in enumerate(names, 2):
    first = next(x for x in S if x["part"] == n)
    add("chapter", first["start"] - 1.5, first["start"] + 1.6, number=f"PART {n - 1}", title=name)


def stat(phrase, tail=1.0, **kw):
    add("stat", at(phrase) + 0.3, sent(phrase)["end"] + tail, **kw)


stat("At the equator, the surface", value=1670, prefix="≈ ", suffix=" km/h", label="Earth's surface at the equator", source="From NASA: 12,756 km diameter, 23.9 h rotation")
stat("In London", value=1000, prefix="≈ ", suffix=" km/h", label="at the latitude of London", source="Equatorial speed × cos 51.5°")
stat("A point on the equator", tail=3.0, value=21, prefix="≈ ", suffix=" km", label="farther from Earth's centre than the poles", source="NASA NSSDC: radii 6,378 and 6,357 km")
stat("That is about one hundred and ten", tail=0.2, value=110, prefix="≈ ", suffix=" km a day", label="the edge of night at the equator", source="40,075 km ÷ 365 days")
add("lower", at("Under five kilometres") + 0.2, sent("Under five kilometres")["end"] + 2.0, text="Under 5 km/h · a walking pace")
add("question", at("So tomorrow") + 3.5, DURATION - 0.8, text="DID THE SUN COME UP,|OR DID YOU COME ROUND TO MEET IT?")

a = at("Now imagine") + 2.0
titles = [{"text": "WHAT IF EARTH", "pos": [960, 830], "size": 70, "in": a, "out": a + 5.5},
          {"text": "STOPPED SPINNING?", "pos": [960, 925], "size": 70, "in": a + 0.5, "out": a + 5.5, "color": [255, 171, 92]}]

CHORDS = [[36.7, 73.4, 110, 146.8], [43.65, 87.3, 130.8, 174.6], [32.7, 65.4, 98, 155.6], [49, 98, 146.8, 233.1],
          [43.65, 87.3, 174.6, 220, 261.6], [36.7, 73.4, 110, 174.6], [32.7, 65.4, 130.8, 196]]
bounds = [0.0] + [next(x for x in S if x["part"] == n)["start"] - 1.6 for n in range(2, 8)] + [DURATION]
audio = []
for n in range(7):
    a, b = bounds[n], bounds[n + 1]
    audio.append(dict(fx="pad", at=a, dur=b - a + 2.5, freqs=CHORDS[n], gain=0.28, attack=3.0, release=3.0, bright=800))
    audio.append(dict(fx="melody", at=a + 4, dur=max(b - a - 6, 6), freqs=[f * 4 for f in CHORDS[n][1:]], gain=0.09, seed=n))
    audio.append(dict(fx="boom", at=max(a, 0.6), gain=0.5))
audio.append(dict(fx="ambience", at=0.0, dur=at("Now imagine") + 2.0, gain=0.07))
audio.append(dict(fx="boom", at=at("Now imagine") + 2.6, gain=0.8))
for sc in scenes[1:]:
    if sc["transition"] == "dip":
        audio.append(dict(fx="whoosh", at=sc["start"] - 0.65, gain=0.09, pan=0.4 if len(audio) % 2 else -0.4))
    if sc["params"].get("image", "").startswith(("05", "06")) or sc["params"].get("wind"):
        audio.append(dict(fx="ambience", at=sc["start"], dur=sc["end"] - sc["start"], gain=0.09))
for w in overlays:
    if w["kind"] == "stat":
        audio.append(dict(fx="pings", at=w["in"] + 0.2, count=4, gain=0.035))

film = dict(fps=FPS, width=1920, height=1080, duration=DURATION, scenes=scenes, titles=titles, overlays=overlays,
            narration_wav="cache/narration.wav", spans=[[x["start"], x["end"]] for x in S], audio=audio)
(HERE / "film.json").write_text(json.dumps(film, indent=1, ensure_ascii=False))
print(len(scenes), "shots,", len(overlays), "graphics,", round(DURATION / 60, 2), "min; longest shot",
      round(max(b - a for a, b in zip(starts, ends)), 1), "s")
