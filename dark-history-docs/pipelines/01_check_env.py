"""Ortam kontrolu. Faturali cagri yapmaz (TTS voices.list ucretsizdir)."""
import json, os, platform, shutil, subprocess, sys, urllib.request
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def ver(*cmd):
    exe = shutil.which(cmd[0])
    if not exe:
        return "YOK"
    r = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True)
    return (r.stdout or r.stderr).strip().splitlines()[0]

print("Sistem:", platform.system(), "| Python", sys.version.split()[0])
for c in (("node", "--version"), ("npm", "--version"), ("ffmpeg", "-version")):
    print(c[0], "->", ver(*c))
for m in ("manim", "faster_whisper", "whisper", "requests", "PIL"):
    print(m, "->", "var" if find_spec(m) else "YOK")
pkg = [p for p in (ROOT / "templates/remotion/node_modules/remotion", ROOT.parent / "youtube/remotion/node_modules/remotion") if p.exists()]
print("remotion ->", f"var ({pkg[0].parents[1].relative_to(ROOT.parent)})" if pkg else "YOK")
try:
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/voices?languageCode=en-GB",
                                 headers={"x-goog-api-key": os.getenv("GOOGLE_TTS_API_KEY", "dummy")})
    voices = sorted(v["name"] for v in json.load(urllib.request.urlopen(req, timeout=30))["voices"])
    groups = {}
    for v in voices:
        groups.setdefault(v.split("-")[2], []).append(v.split("-", 2)[2])
    print("Google Cloud TTS -> erisim var,", len(voices), "en-GB ses")
    for k, v in groups.items():
        print("  ", k, len(v), ":", ", ".join(v[:8]))
except Exception as e:
    print("Google Cloud TTS -> HATA:", e)
