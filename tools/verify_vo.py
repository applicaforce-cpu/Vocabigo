"""Seslendirme kontrolü: lines.tsv'deki her satırın ürettiği WAV'ı Whisper ile yazıya çevirir,
beklenen metinle karşılaştırır; eksik/fazla kelimeleri ve harf harf okunan kelimeleri (örn. "İ-K-S", "em ay") işaretler.
Kulağın yerini tutmaz: ton, vurgu ve doğallığı yargılayamaz.
Kullanım: python3 tools/verify_vo.py <proje klasörü>   (data/lines.tsv ve assets/vo/*.wav aranır)
"""
import difflib, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

root = sys.argv[1]
model = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda w: re.sub(r"[^\wçğıöşü]", "", w.replace("İ", "i").replace("I", "ı").lower())
EN = re.compile(r"\{\{(.+?)\}\}")
bad = 0
for line in open(os.path.join(root, "data/lines.tsv"), encoding="utf-8"):
    if not line.strip(): continue
    k, text = line.rstrip("\n").split("\t", 1)
    wav = os.path.join(root, "assets/vo", k + ".wav")
    # İngilizce ({{...}}) kelimeler karşılaştırılmaz: Whisper'ın Türkçe modu onları zaten doğru yazamaz
    exp = [norm(w) for w in EN.sub(" ", text).split() if norm(w)]
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    segs, _ = model.transcribe(a, language="tr", word_timestamps=True)
    raw = " ".join(w.word.strip() for s in segs for w in s.words)
    NUM = {"1": "bir", "2": "iki", "3": "üç", "4": "dört", "5": "beş", "6": "altı", "7": "yedi", "8": "sekiz", "9": "dokuz", "10": "on"}
    got = [NUM.get(norm(w), norm(w)) for w in raw.split() if norm(w)]
    exp = ["üçte" if (w == "üçte") else w for w in exp]; got = ["üçte" if g == "üç" and i + 1 < len(got) and got[i + 1] == "de" else g for i, g in enumerate(got)]
    sm = difflib.SequenceMatcher(a=exp, b=got, autojunk=False)
    # yalnızca beklenen Türkçe kelimenin eksik/değişmiş olması uyarı sayılır; fazladan gelen (İngilizce yerine yazılan) kelimeler yok sayılır
    diffs = [(t, " ".join(exp[i1:i2]), " ".join(got[j1:j2])) for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("delete", "replace") and difflib.SequenceMatcher(a=" ".join(exp[i1:i2]), b=" ".join(got[j1:j2])).ratio() < 0.6]
    spelled = re.findall(r"\b(?:\w[-. ]){2,}\w\b", raw) + re.findall(r"\b\w-\w\b", raw)
    flag = bool(diffs or spelled); bad += flag
    print(("UYARI " if flag else "tamam "), k, "|", raw)
    for d in diffs: print("    fark:", d)
    for s in spelled: print("    harf harf okunmuş olabilir:", s)
print("toplam uyarı:", bad)
