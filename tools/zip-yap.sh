#!/bin/bash
# Tüm klasörlerdeki mp4'leri tek zip'e toplar: tools/zip-yap.sh [çıktı.zip]
# (Tek dosya GitHub'da 100 MB sınırını aşacağı için zip depoda tutulmaz; bu betik her an üretir.)
cd "$(dirname "$0")/.." || exit 1
OUT="${1:-Vocabigo-tum-videolar.zip}"
rm -f "$OUT"
zip -q -0 -j "$OUT" [0-9][0-9]-*/*.mp4 && echo "$OUT: $(unzip -l "$OUT" | tail -1)"
