# YouTube video sistemi — kalıcı kurallar
Kullanıcıyla Türkçe konuş; videolar İngilizce. Düşük token önceliklidir.

## Onay akışı (sırayla; onay gelmeden sonrakine geçme)
1. Başlık(lar) ve içerik **Türkçe** sunulur → ONAY. (İngilizce senaryo, scenes.json, sources.md bu adımda hazırlanır.)
2. Önemli görseller paylaşılır (preview.html) → ONAY / SEÇİM.
3. Video üretimi başlar (seslendirme → altyazı → montaj → kontrol).

## Kurallar
- AI yalnızca araştırma, senaryo, sahne listesi, başlık/açıklama için. Gerisi script.
- Alt ajan yok; araştırmada en fazla 6 kaynak; doğrulanamayan iddia kullanılmaz (sources.md).
- story-loop: Risk, Büyük soru, Ters köşe, Yeniden kanca; 4-6 bölüm, 60-90 sn'de bir yeni soru; 1200-1900 kelime; her videonun açılışı/yapısı farklı.
- 3 başlık + açıklama + etiketler senaryoyla birlikte (videos/<slug>/meta.md). Sahne başına 10-20 kelime.
- Görseller yalnızca Pexels, NASA, Wikimedia Commons (PD, CC0, CC BY, Pexels License); belirsiz lisans yok. Görselleri tek tek inceleme.
- Ücretli servis onaysız yok. YouTube'a yükleme yok. Loglar dosyaya; hatada son 30 satır; aynı hata 3 kez → dur, özetle.
- Video başına yeni oturum açılmasını hatırlat.

## Komutlar (youtube/ içinde)
images.py <slug> → pick.py <slug> "secim 1:2 ..." → tts.py → subtitles.py → render.py → check.py  (hepsi scripts/ altında, tekrar çalıştırılabilir)
music.py ["File:...ogg"] — müzik kitaplığı. Konular: topics.md
Test videosu: scenes.json içinde "test": true (süre sınırı 45-90 sn).

## Kanal tarzı (kullanıcı brief'i)
Sinematik belgesel; doğal İngiliz İngilizcesi (British); 10-11 dk, ~1300-1500 kelime; 30-45 sn'de bir yeni soru; gerçek / yorum / spekülasyon ayrımı; "Welcome", "In today's video" yok.
