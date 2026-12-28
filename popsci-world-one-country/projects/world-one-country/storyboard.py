"""Shot list for the full film. Every shot and graphic is anchored to words in the narration,
so re-recording the voice re-times the whole film:  python projects/world-one-country/storyboard.py
"""
import json, math
from pathlib import Path

HERE = Path(__file__).parent
T = json.loads((HERE / "timing.json").read_text())
S = T["sentences"]
FPS = 30
DURATION = round((T["duration"] + 6) * FPS) / FPS          # room for the YouTube end screen


def at(phrase, part_of=0.0):
    s = next(x for x in S if phrase in x["text"])
    return s["start"] + (s["end"] - s["start"]) * part_of


def riverx(z):
    return 7.0 * math.sin(z * 0.018) + 3.0


def earth(cam, **kw):
    return "earth", dict(cam=cam, **kw)


def atlas(mode, cam, **kw):
    return "atlas", dict(mode=mode, cam=cam, **kw)


def crowd(steps, cam=None, **kw):
    p = dict(steps=steps, **kw)
    if cam:
        p["cam"] = cam
    return "particles", p


def chamber(cam, fill=(-1, -1, -1, -1), **kw):
    return "chamber", dict(cam=cam, fill_at=list(fill), **kw)


def city(cam, **kw):
    return "city", dict(cam=cam, **kw)


def photo(image, fallback, **kw):
    """Uses projects/<p>/images/<image>.* when supplied; otherwise the procedural fallback."""
    if list((HERE / "images").glob(f"{image}.*")) if (HERE / "images").exists() else []:
        return "photo", dict(image=image, **kw)
    return fallback


def rail_follow(seconds, start=12.0):
    """Camera rides beside the west-bank train (head z = 12 - 13 t)."""
    rows = []
    for i in range(6):
        u = i / 5
        z = start - 13.0 * seconds * u
        rows.append([u, riverx(z) - 4.5, 6.2, z + 11, riverx(z - 9) - 11.5, 3.6, z - 9, 52])
    return rows


F = [-4, -8, 27, 0, 0]
shots = [
    # ---- Part 1: one planet, no lines
    (None, earth([[0, 6, -70, 2.6, 0.0, -0.2], [1, 12, -30, 1.7, 0.08, -0.05]], borders="none", heat=0.15, sun=-150), "cut"),
    ("Rivers, you can see", earth([[0, 44, -5, 0.62, 0.22, 0.1], [1, 32, 34, 0.55, 0.25, -0.02]], borders="none", heat=0.2), "dip"),
    ("But the borders that decide", earth([[0, 47, 12, 0.75, 0.05, 0], [1, 30, 44, 0.95, 0.0, 0.08]], borders="ignite", ignite_at=[0.02, 0.6]), "cut"),
    ("So suppose we withdrew", earth([[0, 20, 60, 2.0, 0.05, 0], [1, 24, 30, 1.35, 0.05, 0]], borders="dissolve", dissolve_at=[0.35, 0.95], unity_at=[0.6, 1.0]), "cut"),
    ("Today there are one hundred", earth([[0, 5, 10, 2.3, 0.0, 0.0], [1, 12, -5, 1.9, 0.0, -0.08]], borders="static", heat=0.6), "dip"),
    ("Tonight, there is one country", earth([[0, 30, 15, 1.5, 0.1, 0], [1, 25, 45, 1.9, 0.12, 0.08]], borders="gone", unity=1.0, arcs_at=[0.1, 0.9], heat=0.7), "cut"),
    ("It sounds like the end", atlas("unify", [[0, -2, -3, 25, 0, 0], [1, 2, -7, 24, 0, -0.3]], morph=[1, 1], unify_at=[0.05, 0.7]), "dip"),
    ("Who is in charge", chamber([[0, 0, 3.2, 9, 1.4, -8], [1, 0, 12, 17, 0, -8]], dim=0.36), "dip"),
    # ---- Part 2: the thousand seats
    ("Build a world parliament", chamber([[0, -20, 15, 8, 0, -7], [1, -5, 17, 13, 0, -8]], dim=0.42), "dip"),
    ("India, with about", atlas("seats", [[0, 4, -6, 25, 2, 0], [1, 7, -4, 19, 5, 1]], morph=[1, 1]), "cut"),
    ("In your new chamber", chamber([[0, -13, 13, 10, 0, -8], [1, 9, 14, 9, 0, -9]], fill=(0.1, 0.6, -1, -1)), "cut"),
    ("Africa, taken together", atlas("seats", [[0, -1.0, -3.5, 16.5, -1.5, 0.1], [1, -1.6, -2.4, 14.5, -1.4, 0]], morph=[1, 1], india_at=-1, china_at=-1, africa_at=[0.02, 0.42], union_at=[0.45, 0.66]), "cut"),
    ("Entire nations", chamber([[0, 2, 21, 4, 0, -8], [1, -2, 25, 1, 0, -9]], fill=(-2, -2, -2, 0.2)), "cut"),
    ("Is that unfair", crowd([[0, "crowd", "slate"], [0.45, "scales", "amber"]], [[0, -5, 9, 20, 2.5], [1, 3, 5, 17, 3.5]]), "dip"),
    ("One person, one vote sounds", photo("p06_village", crowd([[0, "crowd", "blue"], [0.55, "ballot", "white"]], [[0, 6, 6, 18, 3], [1, -3, 5, 16, 3.5]])), "cut"),
    ("So the new state would face", photo("p08_debate", chamber([[0, 0, 8, 14, 1, -9], [1, 0, 16, 12, 0, -9]], fill=(-2, -2, -2, -2), dispute=True)), "dip"),
    ("Federations from the United", atlas("unify", [[0, -9, -4, 17, -8, 2], [1, -3, -3, 16, 0, 4]], morph=[1, 1], unify_at=[2, 3]), "cut"),
    ("Then comes the quieter fight", crowd([[0, "text:HELLO", "amber"], [0.36, "text:HOLA", "teal"], [0.66, "text:ПРИВЕТ", "white"], [0.9, "crowd", "slate"]], [[0, -2, 4.5, 18, 3.8], [1, 2, 5, 17.5, 3.8]], morph_time=1.1, jitter=0.03), "cut"),
    ("Suppose they manage it", photo("p01_parliament", chamber([[0, 0, 4, 13, 2, -8], [1, 0, 2.6, 6, 2, -8]], fill=(-2, -2, -2, -2))), "cut"),
    # ---- Part 3: an army with no enemy
    ("In 2025, the world spent", photo("p09_fleet", crowd([[0, "formation", "slate"]], [[0, -14, 3.2, 13, 1.0], [1, -2, 9, 17, 0.5]], jitter=0.015)), "dip"),
    ("A single state could", photo("p04_soldiers", crowd([[0, "formation", "slate"], [0.32, "hospital", "teal"], [0.7, "school", "amber"]], [[0, -4, 9, 20, 2], [1, 4, 5, 18, 3.5]])), "cut"),
    ("But here is the twist", crowd([[0, "two_sides", "split"], [0.35, "clash", "split"]], [[0, -8, 7, 18, 1], [1, 6, 4, 15, 1]], jitter=0.12, glow=[0.05, 0.010, 0.006]), "dip"),
    ("A province stops paying", earth([[0, 30, 50, 0.85, 0.1, 0], [1, 14, 25, 0.75, 0.12, 0.1]], borders="none", unity=1.0, flares=True, heat=0.25), "cut"),
    ("And what happens to the weapons", crowd([[0, "formation", "red"], [0.45, "two_sides", "split"]], [[0, 10, 4, 14, 1], [1, -8, 10, 19, 2]]), "cut"),
    ("The most dangerous month", city([[0, -30, 26, -30, -12, 4, -110, 52], [1, -14, 16, -64, -20, 8, -165, 50]], alarm=0.35), "dip"),
    ("In our world, people fleeing", earth([[0, 36, 20, 1.1, 0.05, 0], [1, 25, -20, 2.4, 0.0, -0.1]], borders="gone", unity=1.0, heat=0.3, sun=-70), "dip"),
    # ---- Part 4: one treasury
    ("According to the World Inequality", ("wealth", {"split_at": [0.25, 0.75]}), "dip"),
    ("Inside a single country", ("wealth", {"split_at": [-2, -1], "cam": [[0, 14, 6, 14, 2.5], [1, -2, 11, 19, 2]]}), "cut"),
    ("A world tax is proposed", atlas("tax", [[0, -6, -10, 24, 0, 2], [1, 5, -7, 21, 2, 1]], morph=[1, 1]), "dip"),
    ("Richer regions would pay", photo("p14_powerplant", atlas("tax", [[0, -6, -10, 24, 0, 2], [1, 5, -7, 21, 2, 1]], morph=[1, 1])), "cut"),
    ("In the old North", atlas("tax", [[0, -6, -10, 24, 0, 2], [1, 5, -7, 21, 2, 1]], morph=[1, 1]), "cut"),
    ("There is a real promise", photo("p05_queue", city([[0, 10, 7, -20, 1, 5, -70, 50], [0.5, 5, 9, -48, -8, 6, -110, 50], [1, -2, 13, -74, -16, 8, -140, 50]])), "cut"),
    ("And then people start to move", atlas("migration", [[0, 0, -3, 28, 0, 0], [1, -3, -9, 23, 0, 0]], morph=[0, 1], morph_at=[0.05, 0.45], flow_at=[0.4, 0.95]), "dip"),
    ("Now remove every border", earth([[0, 8, 20, 1.6, 0.0, 0], [1, 40, 8, 0.8, 0.08, 0.06]], borders="gone", unity=1.0, arcs_at=[0.1, 0.8], heat=0.8), "cut"),
    ("Probably not all at once", atlas("cities", [[0, -3, -14, 19, 3, 2], [1, 8, -12, 17, 7, 1]], morph=[1, 1]), "dip"),
    ("A young engineer boards", photo("p02_train_woman", "RAIL"), "dip"),
    ("Her cousin does the same", photo("p03_station", atlas("migration", [[0, -2, -6, 15, 0, 3], [1, 2, -5, 13, 1, 2]], morph=[1, 1], flow_at=[0.0, 0.5])), "cut"),
    ("For the family already waiting", city([[0, 16, 4.5, -8, 4, 5, -50, 48], [1, 13, 9, -26, -6, 6, -80, 50]]), "cut"),
    # ---- Part 5: the same roads, a different owner
    ("More than eighty per cent", atlas("routes", [[0, 0, -4, 27, 0, 0], [1, 6, -11, 22, 3, 1]], morph=[0, 1], morph_at=[0.0, 0.3], flow_at=[0.25, 0.95]), "dip"),
    ("Under one government", photo("p15_ship", atlas("routes", [[0, 10, -9, 13, 8, 2], [1, -1, -8, 14, 2, 2]], morph=[1, 1], flow_at=[-1, -0.5])), "cut"),
    ("Picture the capital", city([[0, 5, 30, 46, -6, 6, -60, 56], [0.3, 3, 14, 6, -6, 5, -75, 53], [0.6, 0, 7.5, -36, -11, 9, -130, 50], [1, -5, 17, -96, -20, 16, -165, 48]], rise=True, roll=0.07), "rush"),
    ("It might be the richest", photo("p17_greencity", city([[0, 22, 17, -118, -20, 12, -165, 50], [1, -2, 21, -122, -22, 10, -170, 50]])), "cut"),
    ("A single currency has a catch", atlas("capital", [[0, 0, -10, 24, 1, 1], [1, 4, -8, 20, 3, 2]], morph=[1, 1]), "dip"),
    ("So when a drought hits", photo("p16_weatherlab", atlas("drought", [[0, 9, -9, 19, 5, 2], [1, 7, -7, 13, 6, 3]], morph=[1, 1])), "cut"),
    ("It can only ask", atlas("drought", [[0, 9, -9, 19, 5, 2], [1, 7, -7, 13, 6, 3]], morph=[1, 1]), "cut"),
    # ---- Part 6: the switch
    ("In 1795", photo("p10_study", crowd([[0, "scatter", "slate"], [0.46, "text:1795", "amber"], [0.9, "crowd", "blue"]], [[0, -2, 4, 19, 3.8], [1, 2, 6, 17, 3.2]], jitter=0.02)), "dip"),
    ("Here is the darker version", city([[0, 6, 26, 20, -6, 6, -80, 52], [1, 1, 8, -40, -14, 10, -140, 50]], alarm_at=[0.15, 0.7]), "dip"),
    ("There is one network", photo("p11_control", crowd([[0, "crowd", "slate"], [0.3, "enclosed", "ring"]], [[0, -4, 14, 17, 0], [1, 4, 10, 14, 0]], glow=[0.05, 0.008, 0.005])), "cut"),
    ("No neighbouring state", photo("p07_dystopia", city([[0, 2, 5, -30, -8, 6, -110, 50], [1, -3, 9, -74, -20, 9, -165, 48]], alarm=1.0, blackout_at=[0.05, 0.9])), "cut"),
    ("That is the uncomfortable heart", earth([[0, 34, 30, 0.9, 0.05, 0], [1, 30, 18, 1.5, 0.02, 0]], borders="ignite", ignite_at=[0.15, 0.8]), "dip"),
    ("The brighter version is real", photo("p12_observatory", city([[0, -8, 12, 30, -4, 8, -60, 54], [1, 4, 34, -10, -16, 10, -150, 52]])), "dip"),
    ("anywhere as a failure", photo("p13_seedvault", city([[0, -8, 12, 30, -4, 8, -60, 54], [1, 4, 34, -10, -16, 10, -150, 52]])), "cut"),
    ("Which one you get", chamber([[0, 8, 7, 10, 1, -8], [1, -8, 11, 12, 0, -9]], fill=(-2, -2, -2, -2)), "cut"),
    ("Today, if you cannot live", earth([[0, 30, 5, 1.7, 0.05, 0], [1, 34, 30, 1.25, 0.06, 0]], borders="static", arcs_at=[0.15, 0.85], heat=0.5), "dip"),
    ("In a world with one country, you could", earth([[0, 20, 40, 1.3, 0.06, 0], [1, 10, -5, 1.8, 0.03, 0]], borders="gone", unity=1.0, arcs_at=[0.05, 0.6], heat=0.7), "cut"),
    ("So a well-meaning government", city([[0, 14, 19, -108, -20, 12, -165, 50], [1, -8, 13, -124, -20, 14, -168, 48]], alarm_at=[0.45, 0.95]), "dip"),
    ("If humanity became one country", earth([[0, 10, -25, 3.0, 0.0, -0.16], [1, 8, -48, 4.4, 0.0, -0.26]], borders="gone", unity=1.0, heat=0.35, sun=-140), "dip"),
]

starts = [0.0] + [round(max(at(s[0]) - 0.3, 0) * FPS) / FPS for s in shots[1:]]
ends = starts[1:] + [DURATION]
scenes = []
for i, ((phrase, spec, trans), a, b) in enumerate(zip(shots, starts, ends)):
    kind, params = city(rail_follow(b - a)) if spec == "RAIL" else spec
    scenes.append({"id": f"s{i:02}", "type": kind, "start": a, "end": b, "transition": trans, "params": params})

scenes[0]["fade_in"] = 1.6
scenes[-1]["fade_out"] = 2.0
assert all(b > a + 1.5 for a, b in zip(starts, ends)), [(s[0], a, b) for s, a, b in zip(shots, starts, ends) if b <= a + 1.5]

overlays = []
def add(kind, a, b, **kw):
    overlays.append(dict(kind=kind, **{"in": round(a, 3), "out": round(b, 3)}, **kw))

# chapter cards sit in the pause before each part
names = ["ONE PLANET, NO LINES", "THE THOUSAND SEATS", "AN ARMY WITH NO ENEMY", "ONE TREASURY", "THE SAME ROADS", "THE SWITCH"]
for n, name in enumerate(names[1:], 2):
    first = next(x for x in S if x["part"] == n)
    add("chapter", first["start"] - 1.9, first["start"] + 0.25, number=f"PART {n}", title=name)

# fact / scenario badges follow the tags in the script
run = None
for x in S + [{"tag": "", "start": DURATION, "end": DURATION}]:
    if run and x["tag"] != run[0]:
        if run[0] in "FS" and run[0]:
            add("badge", run[1], run[2] + 0.25, fact=run[0] == "F")
        run = None
    if run:
        run[2] = x["end"]
    elif x["tag"]:
        run = [x["tag"], x["start"], x["end"]]

def span(first, last=None, lead=0.0, tail=0.6):
    s = next(x for x in S if (last or first) in x["text"])
    return at(first) + lead, s["end"] + tail

def stat(first, last=None, lead=0.3, **kw):
    add("stat", *span(first, last, max(lead, 0.6)), **kw)

stat("Today there are one hundred", "Eight point two billion", value=195, label="states: 193 UN members and 2 observers", source="United Nations")
stat("India, with about", value=1.45, decimals=2, suffix=" bn", label="India, the most populous country", source="UN World Population Prospects 2024")
stat("China has about", value=1.41, decimals=2, suffix=" bn", label="China", source="UN World Population Prospects 2024", lead=0.1)
add("ledger", at("In your new chamber") + 0.6, at("Entire nations") + 4.5, title="WORLD PARLIAMENT · 1,000 SEATS",
    rows=[["India", "177 seats", round(at("In your new chamber") + 1.8, 3)],
          ["China", "172 seats", round(at("The former China") + 0.6, 3)],
          ["African countries, total", "186 seats", round(at("Africa, taken together") + 2.6, 3)],
          ["Other regions", "the remaining 465", round(at("Those three blocs alone") + 0.6, 3)]],
    source="Calculated from UN World Population Prospects 2024")
stat("In 2025, the world spent", "eleventh annual rise", value=2.887, decimals=3, prefix="$", suffix=" tn", label="world military spending, 2025", source="SIPRI, April 2026")
stat("It comes to roughly", value=350, prefix="≈ $", label="for every person alive", source="$2.887 tn ÷ 8.2 bn people")
add("bars", *span("According to the World Inequality", "Inside a single country", 1.5), top=True, title="SHARE OF GLOBAL WEALTH",
    rows=[["Richest 10%", 75, "≈ 75%"], ["Middle 40%", 23, "≈ 23%"], ["Poorest 50%", 2, "≈ 2%"]], source="World Inequality Report 2026")
stat("Already, about three hundred", "under four per cent", value=304, suffix=" m", label="international migrants: about 3.7% of humanity", source="United Nations, mid-2024 estimate")
stat("More than eighty per cent", value=80, prefix="> ", suffix="%", label="of world trade by volume travels by sea", source="UNCTAD · routes shown are illustrative")
add("lower", *span("In 1795", lead=1.0), text="Immanuel Kant, Perpetual Peace, 1795")

for phrase in ("Who is in charge", "Is that unfair", "where exactly would they go", "So what holds this country", "What happens when the capital"):
    s = next(x for x in S if phrase in x["text"])
    text = {"Who is in charge": "WHO IS IN CHARGE?", "Is that unfair": "UNFAIR, OR EXACTLY FAIR?",
            "where exactly would they go": "WHERE WOULD THEY GO?", "So what holds this country": "WHAT HOLDS IT TOGETHER?",
            "What happens when the capital": "AND IF THE CAPITAL SAYS NO?"}[phrase]
    add("question", s["start"] + (s["end"] - s["start"]) * 0.35, s["end"] + 1.2, text=text)
add("question", at("If humanity became one country") + 0.2, DURATION - 0.6,
    text="IF HUMANITY BECAME ONE COUNTRY,|WHERE WOULD YOU GO IF YOU|DISAGREED WITH THE GOVERNMENT?")

# the opening title
a, b = span("Tonight, there is one country", "Tonight, there is one country", 0.0, 3.2)
titles = [{"text": "WHAT IF THE ENTIRE WORLD", "pos": [960, 860], "size": 66, "in": a, "out": b},
          {"text": "WAS ONE COUNTRY?", "pos": [960, 950], "size": 66, "in": a + 0.6, "out": b, "color": [255, 171, 92]}]

# sound: one harmony per part, hits on chapters, movement on cuts, ambience under the city
CHORDS = [[36.7, 73.4, 110, 146.8], [43.65, 87.3, 130.8, 174.6], [32.7, 65.4, 98, 155.6],
          [49, 98, 146.8, 233.1], [43.65, 87.3, 174.6, 220, 261.6], [36.7, 73.4, 110, 174.6]]
audio = []
bounds = [0.0] + [next(x for x in S if x["part"] == n)["start"] - 1.6 for n in range(2, 7)] + [DURATION]
for n in range(6):
    a, b = bounds[n], bounds[n + 1]
    audio.append(dict(fx="pad", at=a, dur=b - a + 2.5, freqs=CHORDS[n], gain=0.30, attack=3.0, release=3.0, bright=800))
    audio.append(dict(fx="melody", at=a + 4, dur=b - a - 6, freqs=[f * 4 for f in CHORDS[n][1:]], gain=0.10, seed=n))
    audio.append(dict(fx="boom", at=max(a, 0.6), gain=0.55))
for sc in scenes[1:]:
    if sc["transition"] == "rush":
        audio += [dict(fx="riser", at=sc["start"] - 2.0, dur=2.0, hi=7000, gain=0.3), dict(fx="boom", at=sc["start"], gain=0.7)]
    elif sc["transition"] == "dip":
        audio.append(dict(fx="whoosh", at=sc["start"] - 0.65, gain=0.10, pan=0.4 if len(audio) % 2 else -0.4))
    if sc["type"] == "city":
        audio.append(dict(fx="ambience", at=sc["start"], dur=sc["end"] - sc["start"], gain=0.05))
    if sc["params"].get("cam") and sc["type"] == "city" and len(sc["params"]["cam"]) == 6:
        audio.append(dict(fx="train", at=sc["start"], dur=sc["end"] - sc["start"], gain=0.30))
    if sc["params"].get("borders") == "dissolve":
        audio.append(dict(fx="shimmer", at=sc["start"] + 0.45 * (sc["end"] - sc["start"]), gain=0.8))
for w in overlays:
    if w["kind"] in ("stat", "bars", "ledger"):
        audio.append(dict(fx="pings", at=w["in"] + 0.2, count=4, gain=0.04))

film = dict(fps=FPS, width=1920, height=1080, duration=DURATION, scenes=scenes, titles=titles, overlays=overlays,
            narration_wav="cache/narration.wav", spans=[[x["start"], x["end"]] for x in S], audio=audio)
(HERE / "film.json").write_text(json.dumps(film, indent=1, ensure_ascii=False))
print(len(scenes), "shots,", len(overlays), "graphics,", round(DURATION / 60, 2), "min; longest shot",
      round(max(b - a for a, b in zip(starts, ends)), 1), "s")
