# VocaBigo

İngilizce kelime öğrenme uygulaması — *Easy to Learn. Fast to Grow. Fun to Play.*

## Klasörler

Hazır videoların dosya adları üretim sırasına göre numaralıdır (01 Tanıtım, 02–08 Part 1–6 + avatarlı tanıtım, 09–10 Part 7–8, 11 Tüyo, 12 Hata Avcısı, 13 Kafa karıştıran kelimeler, 14 Yanıltan kelimeler, 15 Give phrasal verb, 16 Run üç anlam).

- `uygulama-build/` — claude.ai artifact'ında yayınlanan uygulamanın derlenmiş (build) dosyaları. Kaynak kod değildir. Yerelde çalıştırmak için: `python3 -m http.server --directory uygulama-build` ve tarayıcıda `http://localhost:8000`.
  - Not: Yayınlanan sürümde Test, Defterim listesi, Oyunlar, Ligler, Arkadaşlar ve Tamamlama ekranlarının kod parçaları (`QuizScreen-CC_QBkmg.js` vb.) eksik; bu ekranlar açılmaz. `fonts/` klasörü sonradan eklendi (Plus Jakarta Sans, @fontsource).
- `01-tanitim-videosu/` — [HyperFrames](https://hyperframes.heygen.com) ile hazırlanan dikey (1080x1920, 24 sn) Reels tanıtım videosu.
  - Hazır video: `01-tanitim-videosu/01 - Tanıtım videosu.mp4`
  - Yeniden render: `cd 01-tanitim-videosu && npx hyperframes render -o "01 - Tanıtım videosu.mp4"`
- `02-part1-kart-dagitim-oyunu/` — "Vocabigo ile kelime ezberliyoruz • Part 1": Kart Dağıtım Oyunu'nun gerçek oynanış kaydı (40 sn, 1080x1920), ElevenLabs seslendirmesi (yapay ses) ve kelime kelime altyazı.
  - Hazır video: `02-part1-kart-dagitim-oyunu/02 - Vocabigo ile kelime ezberliyoruz Part 1.mp4`
  - Oynanış kaydı: `02-part1-kart-dagitim-oyunu/tools/record_gameplay.js`, ses karışımı: `tools/make_mix.py`, altyazı: `tools/make_captions.py`
- `03-part2-sincap-yapraklar/` — "Vocabigo ile kelime ezberliyoruz • Part 2": Sincap ve Yapraklar oyununun gerçek oynanışı (59,7 sn), sincabın suya düşüp kurtarıldığı bölüm. Yapı Part 1 ile aynı (`tools/record_gameplay.js`, `tools/make_mix.py`, `tools/make_captions.py`).
  - Hazır video: `03-part2-sincap-yapraklar/03 - Vocabigo ile kelime ezberliyoruz Part 2.mp4`
- Oyun videolarının sonunda 3,2 sn'lik kapanış kartı var (`assets/endcard/`): logo, Vocabigo yazısı, App Store ve Google Play rozetleri. Rozet dosyalarını değiştirmek için `assets/endcard/appstore.svg` ve `assets/endcard/googleplay.png` dosyalarını resmî yeni sürümleriyle değiştirip yeniden render etmek yeterli.
- `04-part3-sincap-yapraklar-advanced/` — "Vocabigo ile kelime ezberliyoruz • Part 3": Sincap ve Yapraklar, Advanced (C1–C2) seviye; sincap bu kez düşmüyor (55,6 sn). Hazır video: `04-part3-sincap-yapraklar-advanced/04 - Vocabigo ile kelime ezberliyoruz Part 3.mp4`
- `05-part4-yds-kelime-testi/` — "Vocabigo ile kelime ezberliyoruz • Part 4": YDS / YÖKDİL kelime testi (1881 kelime, karıştırılmış), altı kelimede beş doğru (69 sn). Seslendirmede "YDS" Türkçe okunsun diye "Ye De Se" yazılır.
- `06-part5-gerund-infinitive/` — "Vocabigo ile kelime ezberliyoruz • Part 5": Gerund / Infinitive, anlamı değişen fiiller (remember, forget, try, stop…). Farklı tarz: "Sen de dene" 3-2-1 sayacı, kutulu altyazı, eğik çıkartma başlık, sonuçta konfeti, ortalanmış koyu kapanış kartı. 10 soruda 9 doğru (78 sn).
- `07-part6-lig-turnuvasi/` — "Vocabigo ile kelime ezberliyoruz • Part 6": Lig turnuvası (Bilgi Yarışması, 10 kelime). Bronz ligde 11. sıradan (sonuncu) başlayıp 9 doğruyla 5. sıraya çıkış. Farklı tarz: yarış göstergesi (kronometre, doğru/yanlış sayacı), lime altyazı kutusu, soldan kayan başlık, "#11 → #5" çıkartması, üstten inen kapanış kartı (60 sn). Rakipler uygulamada "Bot" etiketli; seslendirmede gerçek kişi gibi anlatılmaz.
- `09-part7-zar-oyunu/` — "Vocabigo ile kelime ezberliyoruz • Part 7": Zar Atma Oyunu (Tam Zar, A1–C2). Zarlar Bağlaç · B2 getirir, "whereas" için 5 aşama (anlam, eş anlam, zıt anlam, sesli söyleme, yazma) 5/5 (45 sn). Açılışta kanca: "Zar hangi kelimeyi seçerse, 5 aşamada ezberlemek zorundayım!" (seslendirmede Vocabigo da geçer). Yeni avatarsız tarz: yeşil oyun masası zemini, telefon çerçevesinde kayıt, sağda zarlar + aşama listesi + puan, beyaz konturlu altyazı. Ses: Google TTS Wavenet-E (`tools/tts_google.py`).
- `10-part8-kelime-kaydir-yds/` — "Vocabigo ile kelime ezberliyoruz • Part 8": Kelime Kaydır → Sınava Göre Listeler → YDS / YÖKDİL. Uygulamadaki ilk 6 kart (subject to, adversely affect, arise, comprehensive, absorb, accordingly): her kartta 🔊 telaffuz butonu, sonra sağa (Öğrenildi) / sola (Öğrenilmedi) kaydırma (37 sn). Lacivert-turuncu tema, sağda YDS sayacı + kelime listesi, sağ altta çerçeveli dikdörtgen kartta (telefonun köşesine binen) ağzı seslendirmeyle senkron çizgi avatar (`assets/avatar/m0–m3`, `tools/make_mouths.py`, eller `assets/avatar/hand.svg`; ağız ve el zamanlaması `tools/build.py`). Ses: Wavenet-E + SSML (rate 115%, pitch +1.5st; kancada +3st/120%).
- `11-tuyo-adverse-averse/` — Tüyo videosu (seri dışı, 30 sn): "adverse / averse" karıştırma tüyosu; referans: Gemini taslak videosu. Telefon ekranında başlık → Adverse kartı (D halkası, D = Düşman) → Averse kartı (+TO) → kural kartı; beyaz kartta dekupe avatar (`tools/cutout.py`), ağız/el senkronu Part 8 yöntemiyle (`tools/build.py`).
- `12-tuzak-inherent-inherit/` — "Hata Avcısı" tuzak videosu (seri dışı, 32.5 sn): çizgili sınav kâğıdı teması; özgün örnek soru (YDS tarzı, "video için hazırlanmış örnek soru" ibareli) yanlış işaretli + TUZAK damgası → gerçek uygulama kaydı (Defterim'de "inher" araması, 🔊 telaffuz, sonda ikisi de Listeme Ekle) + yapışkan notlar + dizin kartında örnek cümleler (İngilizce örnekler en-US sesiyle) → soruya dönüş, doğru şık. Avatar polaroid içinde, ağız/el senkronu.
- `13-kafa-karistiran-kelimeler/` — "Kafa karıştıran kelimeler" videosu (seri dışı, 44,5 sn): dört çift (eminent/imminent, sensible/sensitive, principal/principle, complement/compliment), her biri için akılda tutma ipucu ve örnek. Yeni tarz: mor-lacivert zemin, üst üste VS kartları (camgöbeği / pembe), harf vurguları, sonda özet; avatar ve ağız/el senkronu tuyo ile aynı. Ses: Wavenet-E, okunuşlar Türkçe yazımla (altyazıda doğru yazımla gösterilir; `tools/build.py` içinde ezmeler). Hazır video: `13-kafa-karistiran-kelimeler/13 - Kafa karıştıran kelimeler.mp4`
- `14-yaniltan-kelimeler/` — "Yanıltan kelimeler" (false friends) videosu (seri dışı, 27,5 sn): Türkçeye benzeyip yanıltan dört kelime (actually/aktüel, eventually/eventüel, sympathetic/sempatik, fabric/fabrika). Yeni tarz: çizgili defter kâğıdı, kalın konturlu beyaz kartlar, "Sandığın" (üstü çizilir) → "Aslında", TUZAK damgası, sonda özet. Avatar ve ağız/el senkronu 13 ile aynı. Hazır video: `14-yaniltan-kelimeler/14 - Yanıltan kelimeler.mp4`
- `15-give-phrasal-verb/` — "give" phrasal verb videosu (seri dışı, 32 sn; kanca: "Başımızın belası phrasal verb'ler"; ses: Google Chirp3-HD Puck, genç erkek, `python3 tools/tts_google.py <tsv> <klasör> tr-TR-Chirp3-HD-Puck 1.08`; SSML kullanılmaz): give up / give in / give away / give back. Yeni tarz: koyu yeşil zemin, neon limon "slot makinesi" makarası (give kelimesinin yanında parça dönüp durur), emoji + akılda tutma ipucu + örnek cümle, sonda özet. Avatar ve ağız/el senkronu diğerleriyle aynı. Hazır video: `15-give-phrasal-verb/15 - Give phrasal verb.mp4`
- `16-run-uc-anlam/` — "Tek kelime, üç anlam: run" videosu (seri dışı, 30,5 sn): koşmak / işletmek, yönetmek / akmak. Yeni tarz: poster gibi renk blokları (sarı → mavi → pembe, daire açılımıyla geçiş), dev "run" yazısı, hareketli emoji, anlam hapı, örnek cümle, sonda özet. Ses: Chirp3-HD Puck; İngilizce kısımlar en-US ile, vurgulu parçalar `((...))` ile (`tools/tts_google.py`). Hazır video: `16-run-uc-anlam/16 - Run üç anlam.mp4`
- `17-bir-harf-farki/` — "Bir harf, bambaşka anlam" videosu (günlük plan 1. gün, 50 sn): accept/except, lose/loose, later/latter, proceed/precede. Tarz: mantar pano + yapışkan notlar, kırmızı marker ile daire içine alınan harfler, sonda özet notu, yorum çağrısı ve indirme kapanışı. Hazır video: `17-bir-harf-farki/17 - Bir harf farkı.mp4`
- `18-odunc-al-ver/` — "Borrow/lend, bring/take, say/tell, learn/teach" videosu (günlük plan 2. gün, 37,6 sn). Tarz: gazete/dergi küpürü (kâğıt zemin, yırtık kenarlı küpürler, serif manşetler, sarı fosforlu kalem, MANŞET/damga). Ses: Chirp3-HD Puck. Hazır video: `18-odunc-al-ver/18 - Ödünç al ver.mp4`
- `27-kelime-carki/` — "Kelime Çarkı" oyun videosu (günlük plan dışı bonus, 35,8 sn): uygulamadaki gerçek ekrana uygun telefon arayüzü HTML/GSAP ile sıfırdan çizildi (ekran kaydı yok; başlıkta VocaBigo / Kelime Çarkı). Oyun A harfinden sırayla 5 harf (A–E) ilerler; yalnızca oyuncunun işaretlediği şık seslendirilir, C harfinde yanlış cevap (kırmızı) ve düzeltme vardır. Avatar köşede küçük. Kanca ve yorum çağrısı kelimede takılmaya dayanır. Ses: Chirp3-HD Puck. Hazır video: `27-kelime-carki/27 - Kelime çarkı.mp4`
- `28-kelime-carki-devam/` — "Kelime Çarkı" devam bölümü (bonus, 30,4 sn): açılış "Vokabigo ile Kelime Çarkına devam"; F–K harfleri (F✓ G✓ H✗ I pas J✓ K✓), önceki oyunun durumundan (A–E çözülmüş, 4 doğru 1 yanlış, 5/26) devam eder. Yalnızca işaretlenen şık seslendirilir. Renkler 27'den ayrı: koyu yeşil-turkuaz zemin, nane yeşili avatar çerçevesi, sarı altyazı vurgusu (telefon içi uygulama görünümünde aynı). Kapanış: "Vokabigo'yu indir, sen de oyna". Hazır video: `28-kelime-carki-devam/28 - Kelime çarkı devam.mp4`
- `29-kelime-carki-devam-2/` — "Kelime Çarkı" 3. bölüm (bonus, 32,5 sn): L–Q harfleri (L✓ M✗ N✓ O✓ P pas Q✓), önceki durumdan (A–K çözülmüş, 8 doğru 2 yanlış 1 pas, 11/26) devam eder. Renk: koyu mor (plum) zemin, pembe avatar çerçevesi, camgöbeği altyazı vurgusu. Kapanış: "Vokabigo'yu indir, sen de oyna". Hazır video: `29-kelime-carki-devam-2/29 - Kelime çarkı devam 2.mp4`
- `30-kelime-carki-r-v/` — "Kelime Çarkı" 4. bölüm (bonus, 36,6 sn): R–V harfleri (R✓ S✓ T✗ U pas V✓), A–Q çözülmüş durumdan devam (12 doğru 3 yanlış 2 pas, 17/26). Metin story-loop yapısıyla: Risk ("Süre akıyor, sıra R harfinde ve kelime tanıdık geliyor ama anlamı yok") → Büyük soru ("Neden böyle oluyor?") → Ters köşe (T'de yanlış sonrası "Zor olan kelimeyi bilmek değil, benzerini ayırmak") → Yeniden kanca ("Çarkta son dört harf kaldı") → "Vokabigo'yu indir, sen de oyna". Önceki bölümlerden farklı: kobalt mavi zemin, çark üstte / başlık altta açılış kapağı, avatar solda. Hazır video: `30-kelime-carki-r-v/30 - Kelime çarkı R-V.mp4`
- `31-kelime-carki-w-z/` — "Kelime Çarkı" 5. bölüm, son dört harf (bonus, 34,7 sn): W✓ X✗ Y pas Z✓; çark 26/26 ile biter (17 doğru, 5 yanlış, 4 pas). Story-loop: Risk ("Çarkta son dört harf kaldı ve süre bitiyor") → Büyük soru ("Hepsini yetiştirebilecek miyim?") → Ters köşe (X'te yanlış sonrası "Zor sanılan harf değil, benzeyen şık yanıltıyor") → Yeniden kanca ("Aynı çarkta sen kaç doğru yaptın?") → "Vokabigo'yu indir, sen de oyna". Tema: kömür grisi zemin, altın avatar çerçevesi, pembe altyazı vurgusu. Harf adları seslendirmede "Çift-ve, X, Ye, Ze" diye yazıldı (altyazıda W, X, Y, Z); "İks" TTS'te harf harf okunup "ikese" oluyor, "X" kısa okunuyor. Hazır video: `31-kelime-carki-w-z/31 - Kelime çarkı W-Z.mp4`
- `32-karisan-kelimeler-testi/` — "Karışan kelimeler testi" (bonus, 39,9 sn): Türkçe anlam verilir, "Hangisi? elicit, illicit?" diye sorulur ("mi" TTS'te harf harf okunduğu için kullanılmadı); cevap "ikincisini seçtim, yanlış. Doğrusu …" kalıbıyla, kelimeler en fazla iki kez söylenir; art arda söylenen İngilizce kelimeler arasında 0,3 sn duraklama (TTS_EN_GAP=0.32 TTS_GAP=0.12, hız 1,15). `tools/tts_google.py` artık "st" ile başlayan İngilizce kelimelerde başlangıçtaki "s" sesini ölçer, zayıfsa (TTS bazen yutuyor) yeniden üretir. Seslendirme kontrolü: `tools/verify_vo.py <klasör>` (Whisper; yalnızca Türkçe kelimeleri ve harf harf okumayı yakalar, ton/vurguyu yargılayamaz). ElevenLabs: ücretsiz planda API'den kütüphane sesi kullanılamıyor ve aylık kredi tükendi (31 Aralık'ta yenilenir), bu yüzden Google Chirp3 kullanıldı; 3 çift (elicit/illicit, stationary/stationery, personnel/personal), her birinde iki şık. Oyuncu üç soruda da yanlış işaretler (kırmızı, sonuç 0/3), her birinde doğrusu gösterilir; her çift için ekranda ve seslendirmede hafıza ipucu (ill = kötü, stationary'de a = duran araba, personnel'de iki n = iki kişilik ekip). Story-loop: Risk ("Şu kelimeleri sürekli karıştırıyorsun ve sınavda bunun bedelini ödüyorsun") → Büyük soru ("Peki hangisini seçeceksin?") → Ters köşe (yanlış + hafıza ipucu) → Yeniden kanca / kapanış ("Karıştırdığın kelimeleri yorumlara yaz, birlikte bakalım") → "Vokabigo'yu indir, sen de oyna". Tema: açık nane zemin, yeşil avatar çerçevesi. Test arayüzü uygulamanın gerçek ekranı değil, çizim. Hazır video: `32-karisan-kelimeler-testi/32 - Karışan kelimeler testi.mp4`
- İçerik kuralı: doğrulanamayan istatistik/iddia ("binlerce kişiyi eleyen" gibi) kullanılmaz; ÖSYM sorusu birebir kullanılmaz, özgün örnek soru yazılır.
- `uygulama-build-tam/` — uygulamanın tam derlemesi (Defterim, Oyunlar vb. tüm ekran parçaları var). Kayıtlar bunu `http://localhost:8767` üzerinden kullanır: `python3 -m http.server 8767 --directory uygulama-build-tam`.
- `08-tanitim-avatarli/` — Tanıtım videosu (seriden bağımsız): HeyGen yapay zekâ sunucu + uygulama kayıtları (34 sn). Hazır video: `08-tanitim-avatarli/08 - Tanıtım videosu (avatarlı).mp4`. Ayrıntılar aşağıda.
- Bölüm sonları (Part 8 ve sonrası) yalnızca "Bir sonraki bölümde görüşmek üzere" der; bölüm numarası ve sonraki bölümün içeriği söylenmez (Part 1–7: "Part N'de görüşürüz").
- Seri notu: platformların tekrarlayan/şablon içerik kurallarına takılmamak için her bölüm farklı oyun, farklı akış ve farklı görsel düzenle yapılır.
- `tools/rebuild_part.py` — yeni bir oynanış kaydından bir bölümü yeniden derler (video, ses karışımı, altyazı, kapanış kartı, süreler).

## Seri planı (konu dönüşümü)

Bölümler tek konuya yığılmaz; dört konu sırayla döner, her konu kendi içinde kolaydan zora ilerler. Part numarası tüm seride ortaktır. YouTube'da her konu için ayrı oynatma listesi açılır.

| Konu | Bölümler | Konu içi sıra |
|---|---|---|
| YDS kelimeleri | 4, 8, 12… | karışık test (4) → Kelime Kaydır ile YDS listesi (8) → farklı test modları |
| Gramer (Gerund / Infinitive) | 5, 9, 13… | anlamı değişenler (5) → sadece -ing alanlar → sadece to V alanlar → ikisi de / yalın fiil |
| Yarışma | 6, 10, 14… | Lig (6) → Düello → … |
| Oyun | 1–3, 7, 11… | Kart (1), Sincap (2–3) → Zar (7) → … |

Her bölüm farklı görsel tarz ve akışla yapılır; sonunda yalnızca "Bir sonraki bölümde görüşmek üzere" denir.

## Part 7'den itibaren anlatım tarzı (avatarsız)

Tanıtım videosundaki (`08-tanitim-avatarli/`) anlatım ve görsel dil kullanılır, ama **avatar yok** (HeyGen maliyetli):
- Anlatıcı sesi (ElevenLabs) konuşur; ekranda sunucu yerine telefon çerçevesinde gerçek uygulama kaydı oynar.
- Yanda o an yapılan adım/özellik listesi dolar (aktif madde turuncu yanar), altta logo.
- Kelime kelime beyaz, kalın siyah konturlu altyazı (konuşulan kelime sarı), platform güvenli alanında.
- Açılışta kısa merak uyandıran yazı, sonda App Store / Google Play rozetli kapanış kartı ve yalnızca "Bir sonraki bölümde görüşmek üzere".
- İçerik: test çözme, Kelime Kaydır, lig/düello, oyunlar. Renkler ve yerleşim her bölümde değişir (tekrarlayan içerik kuralları).
- Her bölüm ilk 2–4 sn'de merak uyandıran bir kanca cümlesiyle açılır (ekranda büyük yazı + seslendirme); seslendirmede "Vocabigo" adı geçer.
- Kanca yazısı ve altyazılar telefonun **altında** durur (y≈1350–1580); telefon ekranının üstüne binmez.
- Part 8 ve sonrası: videoda bölüm numarası geçmez (ne seslendirmede ne ekrandaki etikette); etiket yalnızca "Vocabigo ile kelime ezberliyoruz".
- Avatar (Part 8+): sağ altta çerçeveli kart; ağız konuşma bandı enerjisiyle hece hece senkron (ölçülen gecikme ≤1 kare), eller SVG olarak çizili ve jest yapar (kaydırmada sağa/sola savurma, "Eyvah"ta iki el, kapanışta el sallama). Zamanlama `10-part8-kelime-kaydir-yds/tools/build.py` (`T.mouth`, `T.gest`).
- Kapanış kısa: kapanış kartı "Bir sonraki bölümde görüşmek üzere" söylenirken açılır, ~2 sn sürer.
- Telaffuz gereken yerde uygulamanın kendi 🔊 telaffuz butonuna dokunulur; İngilizce okunuş (Google TTS en-US-Neural2-F) duyulur, sonra anlatıcı tekrar eder.

## Seslendirme sesleri

| Bölüm | Ses | ElevenLabs ses kimliği |
|---|---|---|
| Part 1–5 | Will (premade) | `bIHbv24MWmeRgasZH58o` |
| Part 6 | Cavit (kütüphane, Türkçe, öğretmen tarzı metin) | `lxZLq5dcyw12UangGJgN` |
| Part 7 ve sonrası | Google Cloud TTS **tr-TR-Wavenet-E** (erkek, doğal Türkçe), hız 1.05 | Google Cloud TTS (`texttospeech.googleapis.com`, ortamda ağ gizli anahtarı) |

Kütüphane sesleri ElevenLabs ücretli planı gerektirir. Part 7'den itibaren ElevenLabs yerine Google Cloud TTS kullanılır (ücretsiz kota içinde). Kelime zamanları whisper ile çıkarılır.

## Tanıtım: avatar sunuculu video (`08-tanitim-avatarli/`)
Seriden bağımsız, gerçekçi yapay zekâ sunuculu (HeyGen, "Blue-shirted coffee drinker") tanıtım videosu. Sunucu tam ekran ↔ yuvarlak yüz kamerası olarak değişir; konuşulan özelliğe göre telefonda uygulama kaydı oynar, sağda özellik listesi dolar.
- Kaynak: `assets/video/avatar_src.mp4` (HeyGen, 720p ücretsiz plan, HeyGen filigranı korunur)
- `tools/record_broll.js`: Seviye listeleri, Kelime Kaydır, Öğrenilmedi → Defterim → Testi Çöz kaydı (tam uygulama derlemesi gerekir; `uygulama-build` içinde WordListScreen parçası eksik)
- `tools/build_assets.py`: klipleri keser, altyazıları üretir (kelime zamanları whisper ile); `tools/make_mix.py`: ses
- Yüklerken platformlarda "yapay zekâ ile oluşturuldu" etiketini aç (YouTube: altered/synthetic content, TikTok: AI-generated content)
