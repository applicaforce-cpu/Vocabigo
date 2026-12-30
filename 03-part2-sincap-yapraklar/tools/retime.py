"""Yeni (Google TTS) ses sürelerine göre oyun kaydını yeniden zamanlar (kaydı yeniden çekmeden).

Eski kayıt (events_old) ses satırlarına göre canlı çekilmişti. Yeni sesin süreleri/çapa kelimeleri farklı olduğu için:
  1) yeni sahne akışı hesaplanır (satır başlangıçları + dokunuş zamanları) -> data/place.json, data/events.json
  2) eski kayıttaki dokunuşlar arası STATİK bekleme kısımları kesilir (animasyon başları korunur) -> assets/gameplay.mp4
Kullanım: python3 tools/retime.py   (data/events_old.json, data/place_old.json ve assets/gameplay_old.mp4 gerekir)
"""
import json, os, subprocess

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda p: json.load(open(os.path.join(R, p)))
ev_old = J("data/events_old.json")
OLD = {n: t for t, n in ev_old}
dur = {}
W = {}
for k in [f"p{i:02d}" for i in range(1, 18)]:
    dur[k] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{R}/assets/vo/{k}.wav"]))
    W[k] = [w for w in J(f"data/{k}.align.json")["words"] if w["text"].strip()]


def aend(k, word):
    base = word.lower().rstrip(".")
    ws = [w for w in W[k] if w["text"].lower().strip(".,?!").startswith(base)]
    return (ws[-1] if word.endswith(".") else ws[0])["end"]


place, ev = {}, []
end = lambda k: place[k] + dur[k]
T = {}  # yeni dokunuş zamanları
# giriş: birebir
place["p01"] = 0.3
for n in ("tap:sincap", "tap:intermediate", "scroll"):
    T[n] = OLD[n]
def line(k, start, tap=None, anchor=None, extra=0.0):
    place[k] = round(start, 3)
    if tap:
        T[tap] = round(place[k] + aend(k, anchor) + extra, 3)
S = 0.65   # normal dokunuştan sonra bir sonraki aşama hazır olana kadar
J3 = 2.35  # 3. aşama (zıpla) sonrası yeni kelime hazır olana kadar
line("p02", 7.71, "tap:attract1", "cezbetmek", 0.12)
line("p03", max(end("p02") + 0.12, T["tap:attract1"] + S), "tap:attract2", "draw", 0.12)
line("p04", max(end("p03") + 0.12, T["tap:attract2"] + S), "tap:attract3", "repel", 0.12)
line("p05", max(end("p04") + 0.1, T["tap:attract3"] + 0.9))
line("p06", max(end("p05") + 0.15, T["tap:attract3"] + J3), "tap:protect1", "korumak", 0.12)
line("p07", max(end("p06") + 0.12, T["tap:protect1"] + S), "tap:protect2", "defend", 0.12)
line("p08", max(end("p07") + 0.12, T["tap:protect2"] + S), "tap:protect3", "attack", 0.12)
line("p09", max(end("p08") + 0.1, T["tap:protect3"] + 0.03))
line("p10", max(end("p09") + 0.15, T["tap:protect3"] + J3), "tap:mature1", "olgun", 0.12)
line("p11", max(end("p10") + 0.12, T["tap:mature1"] + S), "tap:mature2", "finest.", 0.12)
T["fall"] = round(T["tap:mature2"] + (OLD["fall"] - OLD["tap:mature2"]), 3)
line("p12", T["fall"] + 0.35)
line("p13", end("p12") + 0.25, "tap:sudan_cik", "çıkarıyorum", 0.1)
line("p14", max(end("p13") + 0.1, T["tap:sudan_cik"] + 0.27), "tap:majority1", "çoğunluk", 0.12)
line("p15", max(end("p14") + 0.12, T["tap:majority1"] + S), "tap:majority2", "bulk", 0.12)
line("p16", max(end("p15") + 0.12, T["tap:majority2"] + S), "tap:majority3", "minority", 0.12)
line("p17", max(end("p16") + 0.12, T["tap:majority3"] + 1.74))
T["end"] = round(end("p17") + 1.2, 3)

# eski olay sırası -> (eski, yeni)
pairs = [(t, T[n], n) for t, n in ev_old]
# yeni videoyu parçalara böl
SETTLE = {"fall": 1.5, "tap:mature2": 0.1}
def settle(n):
    if n.endswith("3"): return 3.0
    if n == "scroll": return 1.2
    return SETTLE.get(n, 1.0)
TAIL = 0.15
segs = [(0.0, pairs[0][0])]  # (eski başlangıç, eski bitiş) + donma
frz = []
for i in range(len(pairs) - 1):
    (To, Tn_, n), (Tn, Tnn, _) = pairs[i], pairs[i + 1]
    L, Lp = Tn - To, Tnn - Tn_
    if Lp >= L - 1e-6:
        segs.append((To, Tn)); frz.append(round(Lp - L, 3))
    else:
        a = min(settle(n), Lp - TAIL)
        b = Lp - a
        segs.append((To, To + a)); frz.append(0.0)
        segs.append((Tn - b, Tn)); frz.append(0.0)
        if Lp < settle(n) + TAIL: print("UYARI: kısa aralık", n, round(Lp, 2), "eski", round(L, 2))
    # donma süresi son parçaya eklenir
# yeni video süresi
tot = sum(e - s for s, e in segs) + sum(frz)
vf, cat = [], []
fi = 0
si = 0
segspec = []
# segs ve frz'yi sıraya göre birleştir: frz yalnızca "tam" aralıklara ait; yeniden eşle
i2 = 0
fz = iter(frz)
parts = []
for i in range(len(pairs) - 1):
    pass
# basit yol: aralık başına parça listesi kur
parts = [(0.0, pairs[0][0], 0.0)]
for i in range(len(pairs) - 1):
    (To, Tn_, n), (Tn, Tnn, _) = pairs[i], pairs[i + 1]
    L, Lp = Tn - To, Tnn - Tn_
    if Lp >= L - 1e-6:
        parts.append((To, Tn, Lp - L))
    else:
        a = min(settle(n), Lp - TAIL); b = Lp - a
        parts.append((To, To + a, 0.0)); parts.append((Tn - b, Tn, 0.0))
flt = []
for i, (s, e, f) in enumerate(parts):
    x = f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS,fps=30"
    if f > 0.001: x += f",tpad=stop_mode=clone:stop_duration={f:.3f}"
    flt.append(x + f"[v{i}]")
flt.append("".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[o]")
src = f"{R}/assets/gameplay_old.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(flt), "-map", "[o]", "-r", "30",
                "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{R}/assets/gameplay.mp4"], check=True)
json.dump(place, open(f"{R}/data/place.json", "w"), indent=1)
json.dump([[T[n], n] for _, n in ev_old], open(f"{R}/data/events.json", "w"), indent=1)
print("video süresi", round(sum(e - s + f for s, e, f in parts), 2), "end", T["end"])
print(place)
print({k: v for k, v in T.items()})
