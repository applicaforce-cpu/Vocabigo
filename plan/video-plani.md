# Vocabigo Videoları -1 — günlük üretim planı

Videolar her sabah 08:20'de (İstanbul) tek seferlik zamanlanmış görevlerle, günde 1 tane üretilir: "Vocabigo Videoları -N" görevi yalnızca **Gün N**'i üretir (Gün 3 = 9 Aralık ... Gün 10 = 16 Aralık). Gün 1 ve 2 elle üretildi. Aynı anda birden fazla gün üretme.

## Push yetkisi (ÖNEMLİ)
Zamanlanmış oturumlarda `git push` 403 verebiliyor (depo oturumun yetkili kaynağı değil). Üretime başlamadan ÖNCE `mcp__claude-code-remote__add_repo` aracını owner=applicaforce-cpu, repo=Vocabigo, access=push ile çağır; clone komutu verirse mevcut /home/user/Vocabigo klasörünü kullanmaya devam et. Push yine 403 olursa nedenini yaz ve videoyu yine de sohbete gönder; "GitHub'a gitti" deme.

## Üretim kuralları

- **Kanca ve metin (story-loop):** Bundan sonraki videolarda kanca ve metin akışı `story-loop` skilline (Risk, Büyük soru, Ters köşe, Yeniden kanca) uygun yazılır. Kanca doğal olmalı; yapıya uymak için zorlama cümle kurulmaz. Konu yapıya doğal oturmuyorsa sade ve samimi kanca tercih edilir.
- Gün N → klasör numarası **16+N** (Gün 2 = 18, ... Gün 10 = 26). Yalnızca kendi klasörüne, README'ye kendi satırını ve bu dosyadaki kendi satırına/kelime listesine dokun.
- Bu tablodaki TÜM günlerin kelimeleri baştan ayrılmıştır: kendi günün dışındaki günlerin kelimelerini hiçbir videoda kullanma (örnek cümlelerde bile).
- Push reddedilirse: `git fetch origin <dal> && git merge --no-edit FETCH_HEAD`, çakışmada iki tarafın satırlarını da koru, tekrar push.
- Görsel tarz atamaları (her video farklı olsun; 13–17'deki tarzlardan da farklı): G2 gazete/dergi küpürü, G3 karanlık sahne spot ışığı + 3 kapı/kart, G4 telefon arayüzü maketi (kendin çiz, ekran kaydı yok), G5 uçak/bilet-bagaj teması, G6 trafik tabelası/yol işaretleri, G7 aile ağacı/kök-dal diyagramı, G8 etiket/tuzak (şüpheli kutu açılışı) teması, G9 oyun konsolu/piksel (8-bit) teması, G10 lig tablosu/arena, rakipler "Bot".
- Cümle sonlarında ünlem kullanma (TTS son heceyi uzatıyor); "to", "a" gibi tek heceli İngilizce kısa kelimeleri tek başına `{{}}` içine koyma, ikili/üçlü grupla.
- Süre hedefi 30–40 sn (kapanış dahil); 17 numaralı video 50 sn oldu, o kadar uzatma.


## Kurallar
- Gerçek uygulama kaydı ŞART DEĞİL: her şey animasyonla kendin üretilir (HyperFrames). Ekran kaydı yok.
- **Kelime tekrarı yok:** bir kelime/çift/kök bir videoda geçtiyse başka videoda geçmez. Üretmeden önce "Kullanılan kelimeler"e bak; yeni video bitince oraya ekle.
- Hedef kitle YDS/YÖKDİL öğrencileri; kelimeler ve örnekler YDS düzeyine uygun. ÖSYM sorusu birebir kullanılmaz; doğrulanamayan istatistik/iddia kullanılmaz; rakipler "Bot" etiketli.
- Her video farklı görsel tarz (README'deki "farklı tarz" kuralı). Ses: Chirp3-HD Puck (`tools/tts_google.py`), İngilizce kısımlar `{{...}}`, hafif vurgu `((...))` (tek kelimelik vurgu yok).
- Süre 25–40 sn, 1080x1920. Klasör: `NN-kisa-ad/`, dosya: `NN - Başlık.mp4`. Bitince README'ye ekle, commit, push (`claude/vocabigo-hyperframes-setup-tifniq`), kullanıcıya videoyu gönder.
- Önceki videolar (örnek tarz ve kod için): `13`–`16` en yenileri.

## Güncelleme kuralı (kullanıcı kararı bana bıraktı)
- Kullanıcı bir videoda değişiklik isterse: aynı klasörde **yerinde güncelle** (kaynak + mp4), eski sürüm git geçmişinde kalır; ayrı "v2" dosyası açma. İstisna: kullanıcı iki sürümü karşılaştırmak isterse `... v2.mp4` olarak ayrı kaydet. Güncellemeden sonra commit + push ve güncel mp4'ü gönder.

## Anlatım üslubu (kullanıcının isteği — her videoda uygula)
- **Samimi, konuşur gibi** Türkçe. Kelime öğrenirken insanların gerçekten yaşadığı sorunlara değin (karıştırıp durmak, ezberleyip unutmak, defterin dağınık olması, sıkıcı gelmesi). Kuru ders anlatımı yok.
- **Kanca (ilk 3–4 sn) her videoda farklı**, merak uyandıran; örnek kalıplar (aynen tekrarlama, varyasyon üret):
  - "Bak şimdi, sana öyle bir tüyo vereceğim ki..."
  - "Yeter artık şu kelimeleri karıştırıp durma!"
  - "Sana phrasal verb'ler aslında çok kolay desem?"
  - "Yıllarca İngilizce çalıştın ama kaç kelime ezberledin bilmiyorsun, değil mi?"
  - "Sınavda hep şu ikisinde takılıyorsan bu video tam sana göre."
  - "Neden aynı kelimeyi üçüncü kez unutuyorsun? Çünkü..."
- **Kapanış (her videoda, ~8–10 sn, kapanış kartı bu sırada açılır):**
  1. Yorum çağrısı, o videonun konusuna uygun: örn. "Sen de en çok hangi kelimeleri karıştırıyorsan yoruma yaz, bir sonraki bölümde onlara bakalım" / "Ezberleyemediğin bağlaç varsa yoruma yaz, sıradaki bölüm onunla ilgili olsun" / "Hangi phrasal verb'ü hiç aklında tutamıyorsun? Yaz, sıradakini ona göre yapalım."
  2. "Kaydetmeyi unutma."
  3. "Vocabigo'yu indir, kelimeleri en kolay ve en hızlı yoldan öğren." (Vokabigo'da! gibi, yumuşak vurgu)
  Bu kapanış, README'deki eski "yalnızca 'Bir sonraki bölümde görüşmek üzere'" kuralının yerine geçer. Yorum çağrısı her seferinde aynı cümle olmasın.
- Videonun ortasında da bir kez "kaydet" hatırlatması olabilir; abartma.
- Ses: yumuşak vurgu, tek kelimelik `((...))` yok (ayrı konuşmacı gibi duyuluyor); İngilizce kısımlar `{{...}}`.

## 10 günlük başlıklar
| Gün | Başlık | Durum |
|---|---|---|
| 1 | Karıştırılan kelimeler (bir harfle anlam değişir): accept/except, loose/lose, later/latter, proceed/precede | yapıldı (17-bir-harf-farki) |
| 2 | Borrow/lend, bring/take, say/tell, learn/teach: hangisi hangisi | yapıldı (18-odunc-al-ver) |
| 3 | Tek kelime, 3 anlam: right (doğru, sağ, hak) | bekliyor |
| 4 | Vocabigo genel tanıtım: "Neden İngilizce kelime ezberlemek zor?" soru-cevap kancaları (yeterince tekrar etmiyorsun / defterin yok ya da karmakarışık / eğlenceli değil / kelime yarışması var / kaç kelime ezberledin bilmiyorsun) | bekliyor |
| 5 | Take ile 4 phrasal verb: take off, take after, take over, take in | bekliyor |
| 6 | Bağlaç tuzağı: despite, in spite of, although, even though | bekliyor |
| 7 | Aynı kökten kelimeler: compete, competition, competitor, competent | bekliyor |
| 8 | Yanıltan kelimeler 2: college, magazine, pension (anlamları üretmeden önce doğrula) | bekliyor |
| 9 | Get ile 4 phrasal verb: get up, get over, get along, get away | bekliyor |
| 10 | Uygulamada ligde yarışıyorum (animasyon; rakipler "Bot") | yapıldı (26-ligde-yarisiyorum) |

## Kullanılan kelimeler (tekrar etme)
adverse, averse, inherent, inherit, eminent, imminent, sensible, sensitive, principal, principle, complement, compliment,
actually, eventually, sympathetic, fabric, give (up/in/away/back), run (koşmak/işletmek/akmak), whereas,
subject to, adversely affect, affect, arise, comprehensive, absorb, accordingly, remember, forget, try, stop (gerund/infinitive)
accept, except, lose, loose, later, latter, proceed, precede
borrow, lend, bring, take, say, tell, learn, teach
abandon, abolish, abbreviate, abstain, betray, bestow, bewilder, besiege, conceive, concede, conceit, conceal, determine, detest, deter, deteriorate, enforce, endorse, endure, enroll (27 - Kelime çarkı, bonus)
forfeit, foster, forge, fortify, gaze, gaudy, gauge, gaunt, harbor, hasty, haggard, harsh, impede, impart, impair, impose, jettison, jubilant, jumble, jeopardize, kennel, kindred, kindle, kernel (28 - Kelime çarkı devam, bonus)
lethal, lenient, lavish, lucrative, mediate, migrate, mitigate, meddle, negotiable, negligent, negligible, nonchalant, oblivious, obscure, obstinate, obsolete, prudent, prevalent, preliminary, profound, quench, quell, quiver, quarrel (29 - Kelime çarkı devam 2, bonus)
resentful, residual, resilient, resolute, subsequent, substantial, subsidiary, sufficient, thrift, thwart, thrust, thrive, unravel, unveil, uphold, undermine, vulnerable, vigorous, vague, versatile (30 - Kelime çarkı R-V, bonus)
withdraw, withstand, withhold, wither, xylophone, xenon, xerox, xenophobia, yearn, yawn, yield, yell, zenith, zealot, zealous, zeal (31 - Kelime çarkı W-Z, bonus)
elicit, illicit, stationary, stationery, personnel, personal (32 - Karışan kelimeler testi, bonus)
avoid, answer, answering, decide, finish, finishing, suggest, leave, leaving, postpone, deny, plan, hope, consider, admit (33 - Gerund infinitive testi, bonus)
mandatory, mandate, benevolent, malevolent, bene, mal, spect, inspect, prospect (34 - Hafıza teknikleri ile kelime ezberleme, bonus)
predict, contradict, dictate, verdict, edict, dict (35 - Aynı kökten kelimeler, bonus)
phrasal verb, put, put off, put up with, put forward, put out, put across (36 - Phrasal verb put, bonus)
surpass, formidable, relentless, triumph (26 - Ligde yarışıyorum, Gün 10)
address, president, nation, report, problem (38 - Address üç anlam: adres / hitap etmek / ele almak, bonus)
affect, effect, lie, lay, principle, principal (37 - Karışan çiftler 2, bonus)
phrasal verb, break, break out, break down, break up, break through (39 - Phrasal verb break, bonus)
inflation, recession, deficit, surplus (40 - Ekonomi kelimeleri, Konuya özel seri 1)

however, therefore, moreover, nevertheless (45 - Cümleyi değiştiren bağlaç, bonus)

## Konuya özel seri (kelime ezberleme)
Her video tek bir konunun (ekonomi, küresel ısınma…) 4 kelimesini küçük bir hikâye olarak anlatır. Kanca haber değil SINAV temellidir (bu kelimeler haberde değil YDS/YÖKDİL okuma parçalarında çıkar). Sayı/istatistik yok, yalnızca kavram. Kapanış: konuya özel yorum çağrısı + kaydet + Vokabigo'yu indir.
| # | Konu | Kelimeler | Durum |
|---|---|---|---|
| 1 | Ekonomi | inflation, recession, deficit, surplus | yapıldı (40-ekonomi-kelimeleri) |
| 2 | Küresel ısınma | emission, greenhouse, drought, renewable | yapıldı (41-kuresel-isinma) |
| 3 | Sağlık | symptom, diagnose, chronic, contagious | yapıldı (42-saglik-kelimeleri) |
| 4 | Bilim | hypothesis, phenomenon, evidence, conduct | yapıldı (43-bilim-kelimeleri) |
| 5 | Psikoloji | perception, anxiety, motivation, cognitive | yapıldı (44-psikoloji-kelimeleri) |
| 6 | Eğitim | curriculum, literacy, assessment, scholarship | yapıldı (46-egitim-kelimeleri) |
| 7 | (sıradaki konu: teknoloji vb.) | | bekliyor |
emission, greenhouse, drought, renewable (41 - Küresel ısınma kelimeleri, Konuya özel seri 2)
symptom, diagnose, chronic, contagious (42 - Sağlık kelimeleri, Konuya özel seri 3)
hypothesis, phenomenon, evidence, conduct (43 - Bilim kelimeleri, Konuya özel seri 4)
perception, anxiety, motivation, cognitive (44 - Psikoloji kelimeleri, Konuya özel seri 5)
curriculum, literacy, assessment, scholarship (46 - Eğitim kelimeleri, Konuya özel seri 6)

## Ses kuralı (kullanıcı geri bildirimi, 25 Ara)
- "ama/fakat" ile bağlanan karşıt cümleleri İKİ cümleye böl ("…tanıyorsun. Ama anlamını hatırlayamıyorsun."): tek cümlede TTS son kelimeyi "devam edecek" gibi okuyor. Kullanıcı bu okunuşu seçti.
- Cümle ortasına `[pause short]` koyma/`TTS_PAUSE` kullanma (cümle sonu hissini bozuyor olabilir); parçalar arası boşluk `TTS_GAP=0.12`, hız 1.04.
