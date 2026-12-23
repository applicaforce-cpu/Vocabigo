# Shadowly videoları

Shorts / Reels / TikTok için dikey (1080x1920) tanıtım videoları. Anlatım yalnızca sade (A1) İngilizce; Türkçe sürüm üretilmez.

## KORUMA KURALI
`shadowly-videos.zip` **hiçbir koşulda silinmez**. Her videonun güncel hali zip'e eklenir: `shadowly/zip.sh`

## Videolar
| Dosya | Konu | Süre |
|---|---|---|
| `01-say-it-out-loud/shadowly-01-say-it-out-loud.mp4` | Anlıyorsun ama konuşabiliyor musun? (fermuar metaforu + gerçek uygulama ekranı) | 19,8 sn |
| `01-say-it-out-loud-v2/shadowly-01-say-it-out-loud-v2.mp4` | 6 satırlık restoran diyaloğu, kısa beklemeler | 29 sn |
| `01-say-it-out-loud-v4/shadowly-01-say-it-out-loud-v4.mp4` | Güncel sürüm: fermuar temalı kapanış + mağaza rozetleri | 30 sn |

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

## Kapanış (CTA) temaları – sırayla döner
Her videoda bir sonraki tema kullanılır (`cta/temalar.png`): `python3 cta/apply.py <kaynak> <yeni> <tema>`

| Sıra | Tema | Slogan | Kullanıldığı video |
|---|---|---|---|
| 1 | night | Speak English out loud. | |
| 2 | zipper | Unzip your English. | 01 (v4) |
| 3 | echo | Hear it. Say it. | sıradaki (02) |
| 4 | chat | Your turn to talk. | |
| 5 | daily | One line a day. | |

Rozetler gösterildiği için video, uygulama iki mağazada da yayındayken paylaşılır.
