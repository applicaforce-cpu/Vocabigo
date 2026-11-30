# VocaBigo

İngilizce kelime öğrenme uygulaması — *Easy to Learn. Fast to Grow. Fun to Play.*

## Klasörler

- `uygulama-build/` — claude.ai artifact'ında yayınlanan uygulamanın derlenmiş (build) dosyaları. Kaynak kod değildir. Yerelde çalıştırmak için: `python3 -m http.server --directory uygulama-build` ve tarayıcıda `http://localhost:8000`.
  - Not: Yayınlanan sürümde Test, Defterim listesi, Oyunlar, Ligler, Arkadaşlar ve Tamamlama ekranlarının kod parçaları (`QuizScreen-CC_QBkmg.js` vb.) eksik; bu ekranlar açılmaz. `fonts/` klasörü sonradan eklendi (Plus Jakarta Sans, @fontsource).
- `tanitim-videosu/` — [HyperFrames](https://hyperframes.heygen.com) ile hazırlanan dikey (1080x1920, 24 sn) Reels tanıtım videosu.
  - Hazır video: `tanitim-videosu/vocabigo-reels.mp4`
  - Yeniden render: `cd tanitim-videosu && npx hyperframes render -o vocabigo-reels.mp4`
