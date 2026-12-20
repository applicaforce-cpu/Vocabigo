"""Bir satırı Whisper kontrolünden geçene kadar yeniden seslendirir (en çok N deneme).
Kullanım: python3 tools/retry_line.py <proje klasörü> <anahtar> [deneme] [rate] [zorunlu metin]
Ortam değişkenleri (TTS_GAP, TTS_EN_GAP) tts_google.py'ye aynen geçer."""
import os, shutil, subprocess, sys, tempfile
proj, key = sys.argv[1], sys.argv[2]
tries = int(sys.argv[3]) if len(sys.argv) > 3 else 5
rate = sys.argv[4] if len(sys.argv) > 4 else "1.15"
need = sys.argv[5].lower() if len(sys.argv) > 5 else ""  # çıktıda geçmesi zorunlu metin (örn. vokabigo)
here = os.path.dirname(os.path.abspath(__file__))
line = [l for l in open(os.path.join(proj, "data/lines.tsv"), encoding="utf-8") if l.startswith(key + "\t")][0]
for i in range(tries):
    tmp = tempfile.mkdtemp()
    os.makedirs(tmp + "/data")
    open(tmp + "/data/lines.tsv", "w", encoding="utf-8").write(line)
    subprocess.run([sys.executable, os.path.join(here, "tts_google.py"), tmp + "/data/lines.tsv", tmp + "/assets/vo", "tr-TR-Chirp3-HD-Puck", rate], capture_output=True)
    out = subprocess.run([sys.executable, os.path.join(here, "verify_vo.py"), tmp], capture_output=True, text=True).stdout
    ok = "toplam uyarı: 0" in out and need in out.lower()
    print(f"deneme {i+1}:", "tamam" if ok else "uyarı", "|", out.splitlines()[0][:120] if out else "")
    if ok:
        for ext in ("wav", "align.json"):
            shutil.copy(f"{tmp}/assets/vo/{key}.{ext}", f"{proj}/assets/vo/{key}.{ext}")
        sys.exit(0)
print("hiçbir deneme geçmedi, mevcut dosya korundu"); sys.exit(1)
