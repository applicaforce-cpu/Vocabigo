"""Seslendirme: 5-8 parca (test icin daha az). Var olan parca atlanir.
Kullanim: tts.py <slug>"""
import base64, os, sys, wave
import requests
from common import *

p, s = project(sys.argv[1])
out = p / "audio"; out.mkdir(exist_ok=True)
MODEL = os.getenv("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
STYLE = "Read as a warm, curious popular-science narrator, at a natural pace:\n"

def parts(scenes):
    total = sum(len(x["text"].split()) for x in scenes)
    n = max(1, min(8, round(total / 230)))
    target, groups, cur, count = total / n, [], [], 0
    for x in scenes:
        cur.append(x["id"]); count += len(x["text"].split())
        if count >= target and len(groups) < n - 1:
            groups.append(cur); cur, count = [], 0
    if cur: groups.append(cur)
    return groups

byid = {x["id"]: x for x in s["scenes"]}
plan = []
for i, ids in enumerate(parts(s["scenes"]), 1):
    text = " ".join(byid[j]["text"] for j in ids)
    f = out / f"part{i:02d}_{key(text, s.get('voice'), MODEL)}.wav"
    plan.append({"file": f.name, "scenes": ids})
    if f.exists():
        continue
    body = {"contents": [{"parts": [{"text": STYLE + text}]}], "generationConfig": {"responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": s.get("voice", "Charon")}}}}}
    for attempt in range(3):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                          headers={"x-goog-api-key": os.getenv("GEMINI_API_KEY", "dummy")}, json=body, timeout=600)
        if r.status_code == 429:
            sys.exit(f"KOTA: parca {i} bekliyor. Yarin ayni komutu calistir, kalan yerden devam eder.")
        if r.ok:
            break
        time.sleep(15)
    if not r.ok:
        sys.exit(f"HATA parca {i}: {r.status_code} {r.text[:400]}")
    pcm = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    print("parca", i, "tamam")
save(out / "parts.json", plan)
print(len(plan), "parca hazir")
