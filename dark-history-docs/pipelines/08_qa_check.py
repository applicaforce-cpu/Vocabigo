"""Telaffuz denetimi: display_text ile Whisper ciktisini karsilastirir.
Kullanim: 08_qa_check.py <ses klasoru>  -> renders/pronunciation_report.json + .md"""
import difflib, json, re, sys, unicodedata
from pathlib import Path
from textlib import EP, config, normalize

cfg = config()
d = Path(sys.argv[1]).resolve()
if d.suffix == ".mp4":
    from video_qa import check
    check(d)
    sys.exit()
data = json.loads((d / "alignment.json").read_text(encoding="utf-8"))
rare = {w.lower() for k in cfg["pronunciation_map"] for w in k.split()}
HOMOGRAPHS = "lead live living read close wind minute project record tear bow present second learned dynasty route routes neither patronage often harbour".split()

def toks(text):
    out = []
    for raw in normalize(text, cfg).replace("-", " ").split():
        t = unicodedata.normalize("NFKD", raw.replace("ı", "i")).encode("ascii", "ignore").decode().lower()
        t = re.sub(r"[^a-z0-9]", "", t)
        t = {"ii": "thesecond", "iii": "thethird", "xi": "theeleventh", "root": "route"}.get(t, t)
        if t:
            out.append((t, raw.strip(".,;:?!—")))
    return out

report = {"suspects": [], "homographs": []}
for item in data:
    exp = toks(item["display_text"])
    report["homographs"] += [{"word": w, "id": item["id"], "sentence": item["display_text"]} for w, _ in exp if w in HOMOGRAPHS]
    for kind, words in item["heard"].items():
        heard = [(t, r, w["start"]) for w in words for t, r in toks(w["w"])]
        exp_t = "".join(t for t, _ in exp)
        m = difflib.SequenceMatcher(a=[t for t, _ in exp], b=[h[0] for h in heard], autojunk=False)
        for tag, i1, i2, j1, j2 in m.get_opcodes():
            if "".join(x[0] for x in heard) == exp_t:
                break
            if tag == "equal":
                continue
            e, h = "".join(t for t, _ in exp[i1:i2]), "".join(x[0] for x in heard[j1:j2])
            ratio = difflib.SequenceMatcher(a=e, b=h).ratio()
            if e == h:
                continue
            start = heard[j1][2] if j1 < len(heard) else (words[-1]["end"] if words else 0)
            name = any(t in rare for t, _ in exp[i1:i2])
            spelled = sum(len(x[0]) == 1 for x in heard[j1:j2]) >= 2
            if tag in ("delete", "insert") or spelled:
                kind_, advice = "gercek suphe", "yutulma/tekrar/harf harf: dinle, sozlugu duzelt"
            elif name and ratio >= 0.7:
                kind_, advice = "muhtemel yazim farki", "buyuk olasilikla Whisper yazimi"
            else:
                kind_, advice = "kulakla kontrol", "IPA degerini gozden gecir" if name else "dinleyip karar ver"
            report["suspects"].append({"id": item["id"], "version": kind, "time": round(start, 2),
                "expected": " ".join(r for _, r in exp[i1:i2]), "heard": " ".join(x[1] for x in heard[j1:j2]),
                "similarity": round(ratio, 2), "class": kind_, "advice": advice})
(EP / "renders").mkdir(exist_ok=True)
(EP / "renders/pronunciation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
rows = ["| cumle · zaman | surum | beklenen | Whisper'in duydugu | sinif | oneri |", "|---|---|---|---|---|---|"]
rows += [f"| {s['id']} · {s['time']} | {s['version']} | {s['expected']} | {s['heard']} | {s['class']} | {s['advice']} |" for s in report["suspects"]]
(EP / "renders/pronunciation_report.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
for k in ("plain", "fixed"):
    s = [x for x in report["suspects"] if x["version"] == k]
    print(k, len(s), "fark;", sum(x["class"] != "muhtemel yazim farki" for x in s), "tanesi kontrol gerektiriyor")
