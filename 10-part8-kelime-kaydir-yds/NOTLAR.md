# Part 8 notları

- Ses: Google Cloud TTS **tr-TR-Chirp3-HD-Puck** (düz metin, hız 1,06, `TTS_GAP=0.12`); İngilizce parçalar `{{...}}` ile en-US.
  `TTS_GAP=0.12 python3 tools/tts_google.py 10-part8-kelime-kaydir-yds/data/lines.tsv 10-part8-kelime-kaydir-yds/assets/vo tr-TR-Chirp3-HD-Puck 1.06`
  (uygulamanın telaffuzları `data/pron.tsv`, hız 1.0, aynı komut).
- Seslendirmede "Ye De Se" ve "Vokabigo" fonetik yazılır; ekranda YDS / Vocabigo görünür (`tools/build.py`).
- Cümle sonlarında ünlem yok, `[pause short]` kullanılmaz.
- Yeniden üretim sırası: tts → `node tools/record_gameplay.js <kayıt> assets/vo` (uygulama `python3 -m http.server 8767 --directory uygulama-build-tam`) → `python3 tools/build.py <kayıt>` → `npm run check` → `npm run render`.
- Süre 43,4 sn. Whisper transkripti senaryoyla uyumlu, 0,7 sn üstü sessizlik yok.
