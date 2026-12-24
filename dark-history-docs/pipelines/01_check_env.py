"""Ortam taramasi (Windows/Linux). Hicbir sey kurmaz, ucretli cagri yapmaz."""
import json, platform, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKGS = ["pip", "faster-whisper", "openai-whisper", "ctranslate2", "torch", "manim", "kokoro", "misaki"]

def run(*cmd):
    exe = shutil.which(str(cmd[0]))
    if not exe:
        return "YOK"
    r = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = (r.stdout or r.stderr).strip().splitlines()
    return lines[0] if lines else "?"

def packages(python):
    code = ("import json,sys,importlib.metadata as m\n"
            "def v(p):\n"
            "  try: return m.version(p)\n"
            "  except m.PackageNotFoundError: return None\n"
            f"print(json.dumps([sys.version.split()[0],{{p:v(p) for p in {PKGS!r}}}]))")
    r = subprocess.run([str(python), "-c", code], capture_output=True, text=True, encoding="utf-8")
    ver, found = json.loads(r.stdout)
    return f"Python {ver} | " + ", ".join(f"{k} {v}" for k, v in found.items() if v)

print("Sistem:", platform.system(), platform.release())
print("global:", packages(sys.executable))
for env in (".venv", ".venv-kokoro"):
    py = next((p for p in (ROOT / env / "Scripts/python.exe", ROOT / env / "bin/python") if p.exists()), None)
    print(f"{env}:", packages(py) if py else "YOK")
for tool, flag in (("ffmpeg", "-version"), ("ffprobe", "-version"), ("node", "--version"), ("npm", "--version")):
    print(f"{tool}:", run(tool, flag))
print("GPU:", run("nvidia-smi", "-L"))
print("hyperframes (PATH):", shutil.which("hyperframes") or "YOK")
print("hyperframes (npm -g):", "var" if "hyperframes@" in subprocess.run([shutil.which("npm") or "npm", "ls", "-g", "--depth=0"],
      capture_output=True, text=True, encoding="utf-8").stdout else "YOK")
for pj in ROOT.parent.glob("*/package.json"):
    if "hyperframes" in pj.read_text(encoding="utf-8"):
        print("hyperframes (proje):", pj.relative_to(ROOT.parent), "| node_modules:", (pj.parent / "node_modules/hyperframes").exists())
for pj in ROOT.parent.glob("*/remotion/package.json"):
    print("remotion:", pj.relative_to(ROOT.parent), "| node_modules:", (pj.parent / "node_modules/remotion").exists())
tests = [p for p in ROOT.glob("episodes/*/audio/voice_tests/**/*") if p.suffix in (".mp3", ".wav")]
print("voice_tests ses dosyasi:", len(tests))
