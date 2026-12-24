import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "generic-video-tool/1.0"}
W, H, FPS = 1920, 1080, 30
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

def project(slug):
    p = ROOT / "videos" / slug
    if not (p / "scenes.json").exists():
        sys.exit(f"yok: {p}/scenes.json")
    return p, json.loads((p / "scenes.json").read_text())

def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default

def save(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False))

def run(cmd, log):
    """Komutu calistir; cikti log dosyasina, hatada son 30 satir."""
    with open(log, "a") as f:
        r = subprocess.run([str(c) for c in cmd], stdout=f, stderr=f)
    if r.returncode:
        sys.exit("HATA:\n" + "\n".join(Path(log).read_text(errors="replace").splitlines()[-30:]))

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))

def get(url, tries=5, **kw):
    """429/5xx icin bekleyip tekrar dener."""
    kw.setdefault("headers", {}).update(UA)
    for i in range(tries):
        r = requests.get(url, timeout=60, **kw)
        if r.status_code not in (429, 500, 502, 503):
            return r
        time.sleep(min(int(r.headers.get("retry-after", 0) or 0) or 10 * (i + 1), 90))
    return r

def key(*parts):
    return hashlib.sha1(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:12]
