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
| `02-what-is-shadowing/shadowly-02-what-is-shadowing.mp4` | What is shadowing? (dinle → gölgele → tek başına, iki dalga formu) | 41 sn |
| `03-nervous-in-meetings/shadowly-03-nervous-in-meetings.mp4` | Toplantıda neden heyecanlanıyorsun? (hata → uygulama geri bildirimi → tekrar; ücretsiz diyalog b-b1-1) | 29 sn |
| `03-nervous-in-meetings-v2/shadowly-03-nervous-in-meetings-v2.mp4` | 03'ün güncel sürümü (puan notu kaldırıldı) | 29 sn |
| `04-think-in-english/shadowly-04-think-in-english.mp4` | Neden İngilizce düşünemiyorsun? (kelime kelime çeviri hatası; ücretsiz alışveriş diyaloğu) | 28 sn |
| `05-grammar-mistakes/shadowly-05-grammar-mistakes.mp4` | Gramer hatalarına mı takılıyorsun? (havalimanı; ücretsiz diyalog g-b1-2) | 34 sn |
| `06-not-enough-words/shadowly-06-not-enough-words.mp4` | Yeterince kelime bilmediğini mi düşünüyorsun? (kafe; ücretsiz diyalog g-a2-6) | 32 sn |
| `07-app-tour/shadowly-07-app-tour.mp4` | Çok çalıştın ama konuşamıyorsun: uygulama turu (7 adım) | 39 sn |
| `08-ielts/shadowly-08-ielts.mp4` | IELTS için shadowing (ilk sürüm, basit cümle) | 47 sn |
| `08-ielts-v2/shadowly-08-ielts-v2.mp4` | IELTS Part 3, sınava uygun cümle (Pro diyalog a-c1-6) · **yayınlanacak sürüm** | 51 sn |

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
| 1 | night | Think in English. Speak in English. | 05 |
| 2 | zipper | Unzip your English. | 01 (v4) |
| 3 | echo | Hear it. Say it. | 02 |
| 4 | chat | Your turn to talk. | 03 |
| 5 | daily | One line a day. | 04 |

07: tema 3 (echo), 08: tema 4 (chat); 09'da sıra tema 5 (daily).

Rozetler gösterildiği için video, uygulama iki mağazada da yayındayken paylaşılır.

## İçerik kuralları (her video)
- Ücret, abonelik, Pro ya da deneme süresinden bahsedilmez.
- Araya kısa bir shadowing bilgisi sıkıştırılır.
- 03. videodan itibaren: diyalogda kişi bir hata yapar, uygulamanın gerçek geri bildirim ekranı hatayı gösterir, sonra doğrusu söylenir (`03-nervous-in-meetings/tools/capture_result.js`). Puan telaffuz puanı olarak anlatılmaz. Ekrandaki "telaffuz puanı değildir" notu videoda gizlenir; anlatımda telaffuzdan söz edilmez.
- Tercihen ücretsiz diyalog kullanılır.
- Neden-sonuç iddiası kesin söylenmez: soru, "maybe" veya "can help" kullanılır.

## Kanca bankası
| Kanca | Shadowing bağlantısı | Kullanıldı |
|---|---|---|
| Why can't you speak English? | Maybe you don't say the words out loud enough. | 02 |
| Why are you nervous in meetings? | Maybe the sentences are new to your mouth. Repeat them until they come easily. | 03 |
| Why can't you think in English? | Repeating full sentences can help them come faster. | 04 |
| Always stuck on grammar mistakes? | Practice whole sentences, not only rules. | 05 |
| Think you don't know enough words? | Maybe words are not the problem. Say the ones you know. | 06 |

## Döngü yapısı (story-loop, tüm videolar)

Risk → büyük soru → ters köşe → yeniden kanca. 01–06'nın yayınlanacak sürümü `*-loop.mp4` dosyalarıdır
(kapanıştan önce, sonraki videoya bağlayan kart eklendi; eskiler duruyor). 07 ve 08 bu yapıyla yazıldı.

Yayın sırası kancalara göre: 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09.
08'in son kancası "examiner asks something new" diyor: 09 bu soruyu cevaplamalı.

## Üretim ve kontrol döngüsü (07'den itibaren)

```bash
python3 engine/build.py 09-klasor            # 09-klasor/script.json -> ses + index.html
cd 09-klasor && npx --yes hyperframes@0.10.2 check && npx --yes hyperframes@0.10.2 render -o shadowly-09-klasor.mp4
cd .. && python3 engine/verify.py 09-klasor/shadowly-09-klasor.mp4   # whisper ile sözcük, süre, ses seviyesi
```
Kanca kartları: `python3 engine/build.py loop-cards`, render `cards.mp4`, `python3 loop-cards/splice.py`.

08 açıklamasına "Not affiliated with IELTS." yazılmalı (IELTS tescilli bir marka).

## Yayın sürümleri (güncel): `final/shadowly-final-01…08-*.mp4`

Yayınlanacak olanlar yalnız bunlar; yukarıdaki dosyalar arşivdir. Kural: **en fazla 35 sn** (30–35).
Slogan her videoda yeni üretilmez; sade havuzdan döner (cta/cta.js):
night "Speak fluently." · zipper "Speak without thinking." · echo "Talk like a native." ·
chat "More practice. More fluency." · daily "Practice daily. Speak fluently."
Kuruluş: `python3 final/make.py`. 08'de "Do you think…" ek sorusu kaldırıldı.

## 09 ve sonrası: ses ve seri

- `final/shadowly-final-09-ielts-surprise.mp4` (IELTS, beklenmedik soru) ve `-10-why-shadowing.mp4` (neden shadowing?).
- **Seri teması (10'dan itibaren):** "Çok çalıştın ama konuşamıyorsun, çünkü yanlış çalıştın. Yanlış çalışmayı bırak, shadowing dene."
  10'un son kancası "how do you shadow the right way?": 11 bunu anlatmalı.
- **Sesler (Google Chirp3-HD):** anlatıcı Orus 1.08 (enerjik, otoriter; cümleler ünlemli), model Kore, sınav görevlisi Charon.
  Acemi konuşan ayrı ses: tr-TR-Chirp3-HD-Zephyr, İngilizceyi Türkçe okunuşla yazarak (script.json'da 4. alan). 01–08 eski seslerle.
- Kapanış sesleri (cta/vo) artık Orus. Sıradaki kapanış teması: 11'de zipper.

**Zip notu:** `shadowly-videos.zip` 100 MB'ı geçtiği için GitHub'a güncellenemiyor; depodaki kopya 09–10 öncesi haldir.
Tam zip `./zip.sh` ile depodaki videolardan yeniden kurulur. Yayın videoları: `shadowly-yayin.zip`.

## 11 ve favori slogan

- `final/shadowly-final-11-how-to-shadow.mp4`: doğru shadowing 4 adımda (dinle, hemen arkasından söyle, ritmi kopyala, döngüye al).
- **Favori slogan, sık kullan:** "Stop studying the wrong way. Try shadowing." (cta/vo/wrongway; script.json'da
  `"ctavoice": "wrongway"` ve `"slogan"` alanı). 11'in son kancası "How many minutes a day?": 12 bunu cevaplamalı.

## 12 ve slogan

- `final/shadowly-final-12-minutes-a-day.mp4`: günde kaç dakika? (2 dk dinle, 5 dk gölgele, 3 dk rol; öneri, bilimsel iddia değil).
- **Ana slogan: "Speak fluently."** (night teması; `"cta":"night"`). Sık kullan.
- 11'in yayın sürümü artık "Speak fluently." ile bitiyor (`11-how-to-shadow-v2`).
- 12'nin son kancası "What should you shadow first?": 13 bunu cevaplamalı.
