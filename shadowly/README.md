# Shadowly videoları

Shorts / Reels / TikTok için dikey (1080x1920) tanıtım videoları. Anlatım yalnızca sade (A1) İngilizce; Türkçe sürüm üretilmez.

## KORUMA KURALI
`shadowly-videos.zip` **hiçbir koşulda silinmez**. Her videonun güncel hali zip'e eklenir: `shadowly/zip.sh`

## Videolar
| Dosya | Konu | Süre |
|---|---|---|
| `01-say-it-out-loud/shadowly-01-say-it-out-loud.mp4` | Anlıyorsun ama konuşabiliyor musun? (fermuar metaforu + gerçek uygulama ekranı) | 19,8 sn |
| `01-say-it-out-loud-v2/shadowly-01-say-it-out-loud-v2.mp4` | Güncel sürüm: 6 satırlık restoran diyaloğu, kısa beklemeler | 29 sn |

## Yeniden üretim
1. `node 01-say-it-out-loud/tools/capture.js` – uygulama ekranları (`app/index.html`, İngilizce arayüz)
2. `python3 ../tools/tts_google.py data/lines.tsv assets/vo en-US-Neural2-J 0.92` (model cümle: `data/model.tsv`, `en-US-Neural2-F 0.9`)
3. `python3 tools/build.py` – zamanlama ve ses karışımı
4. `npx hyperframes@0.10.2 render -o <dosya>.mp4`

## Yayın kontrol listesi
- Yüklerken yapay ses kullanıldığını belirt (TikTok "AI-generated content" etiketi; YouTube'da değiştirilmiş/sentetik içerik sorusu).
- Her platforma bu ana dosyayı yükle; başka platformdan indirilmiş, filigranlı kopya yükleme.
- Sonraki videolarda farklı sahne, akış ve görsel kullan (şablon tekrarı yok).
- Doğrulanamayan iddia ("30 günde akıcı konuş" gibi) kullanma.
- Müzik ve efektler `tools/build.py` içinde sentezlenir; platform kütüphanesinden ek müzik gerekmez.
