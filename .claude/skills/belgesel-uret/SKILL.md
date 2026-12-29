---
name: belgesel-uret
description: YouTube kanalı için National Geographic tarzında sinematik popüler bilim belgeseli üretir ("Ya ... olsaydı?", bilim, uzay). Kullanıcı yeni belgesel, video, senaryo ya da bölüm istediğinde kullan. 8-12 dk, İngiliz İngilizcesi seslendirme, gömülü altyazı, ücretsiz ve yerel motor.
---

# Belgesel üretimi

Kullanıcıyla **Türkçe** konuş; video **İngilizce (British)**. Bir video = bir oturum.
Bu skill, belgesellerde `youtube/CLAUDE.md` ile çeliştiği yerde (süre, motor, görsel kaynağı) önceliklidir.

## Ücretsiz olma zorunluluğu (istisnasız)
- **Ses:** seslendirme Kokoro (yerel); müzik ve efektler motorun kendi ürettikleri ya da lisansı açık (PD, CC0, CC BY) dosyalar.
- **Görsel:** motorun ürettikleri, NASA, Wikimedia Commons, Pexels ya da kullanıcının yüklediği dosyalar. Filigranlı, ücretli stok ya da lisansı belirsiz hiçbir şey yok.
- Oturuma bağlı olsalar bile **HeyGen, ElevenLabs, Google seslendirme/görsel üretimi, Canva üretimi** gibi kredi ya da ücret harcayabilen servisler kullanılmaz. "Zaten bağlı" izin sayılmaz; gerekiyorsa önce sor ve maliyeti söyle.
- Kullanıcıya görsel prompt'u verirken ücretsiz bir araçla üretebileceğini ve aracın kullanım koşullarının YouTube'da yayına izin verdiğini kontrol etmesini söyle.

## 0. Motor: sıfırdan yazma
Referans kalite, `popsci-world-one-country/` motoruyla üretilen "What If the Entire World Was One Country?" filmidir.
- **Her video bu motorla yapılır.** Slayt, Ken Burns, "resim + yazı" montajı ya da başka bir hızlı yol kabul edilmez.
- Klasör yoksa dur ve söyle: `applicaforce-cpu/Vocabigo` deposunun `main` dalı gerekiyor.
- Kurulum: `ffmpeg`, `libegl1 libegl-mesa0`, `pip install -r requirements.txt`, `python -m tools.fetch_assets`.
- Gereken adresler: `assets.science.nasa.gov`, `raw.githubusercontent.com`, `github.com` (ses modeli), `huggingface.co` (derinlik modeli). Engellenirse ortam ayarından izin iste; kalitesi düşük bir yedekle devam etme.
- Önce `README.md` ve örnek projeyi oku: `projects/world-one-country/{storyboard.py, senaryo/02_script.md}`.

## 1. Senaryo (ONAY 1)
- **Süre hedefi 8-12 dk.** Ses hızı duraklarla birlikte dakikada yaklaşık 145 kelime: **1250-1650 kelime** yaz; konuşulan hedefi onayda belirt (ör. "≈10 dk").
- Seslendirme üretilince gerçek süreyi ölç (`timing.json`). Hedeften 45 sn'den fazla saparsa görüntüye geçmeden metni düzelt.
- 4-6 bölüm; ilk 15 saniyede çarpıcı bir görüntü ve soru; 30-45 sn'de bir yeni merak sorusu. "Welcome", "In today's video" yok.
- Somut ve insani ol: bir kişi, bir yer, bir an. Her soyut fikrin görülebilir bir karşılığı olsun.
- Cümle etiketleri: `[F]` gerçek, `[I]` yorum, `[S]` spekülasyon. En fazla 6 kaynak; doğrulanamayan iddia girmez. Alıntı ve rakamları kaynak sayfasından kontrol et; açamadıysan söyle.
- Sayıları seslendirmede doğru okunacak biçimde yaz (yıllar dahil).
- **Tek final:** film tek bir güçlü soruyla biter. Sondan önce kapanış gibi duyulan cümle, "one last question" gibi haber veren ifade ve art arda iki soru yok. Sorudan sonra yaklaşık 10 sn bitiş ekranı.
- Kullanıcıya Türkçe sun: 3 başlık, bölüm bölüm içerik, kapanış sorusu, tahmini süre. Onaysız ilerleme.

## 2. Görsel araştırma ve plan
Tarz: **National Geographic**; gerçekçi, sinematik, derinlikli. Koyu ama boğucu değil: lacivert gölgeler, sıcak amber ışık. Çizgi film, neon, "yapay zekâ havası" yok.

**Gerçekçilik zorunlu.** Sahneler çekilmiş bir belgesel gibi görünmeli:
- İnsan, mekân, doğa ve olay anlatan planlar **gerçek video ya da gerçekçi fotoğraf** olur. Işık noktaları, parçacık figürleri, nokta haritalar ve basit 3B bloklar bunların yerine geçmez; yalnız veri ve harita anlatımında kullanılır.
- Soyut grafik planları toplam sürenin yaklaşık üçte birini geçmesin; art arda ikiden fazla soyut plan koyma.
- Fotoğraf gerçekliği: doğal ışık ve gölge, doğru ölçek, atmosfer derinliği, ön-orta-arka plan, gerçek doku. Plastik yüzey, tekrar eden bina, bozuk yüz ya da el varsa plan reddedilir.
- Görsel prompt'ları "photorealistic documentary photograph, National Geographic style, natural light, 35mm lens" kalıbıyla yaz.
- Önizlemede her plana sor: "Bu gerçek bir belgesel karesi gibi mi?" Değilse arşivden bul ya da kullanıcıdan iste. Gerçekçi karşılığı bulunamayan planları onaya giderken açıkça listele; sessizce şemayla doldurma.

Her plan için sırayla dene:
1. **Ücretsiz arşiv:** NASA, Wikimedia Commons (PD, CC0, CC BY), Pexels. Önce gerçek video, sonra yüksek çözünürlüklü fotoğraf (en az 1920 px). Her dosyanın bağlantısı, yazarı ve lisansı `sources.md`'ye. Belirsiz lisans yok; CC BY atfı açıklamaya girer.
2. **Motorla üret:** 3B Dünya, harita ve veri, meclis, parçacık, şehir. Yalnız gerçekçi duruyorsa; yapay duracaksa üretme.
3. **Kullanıcıdan iste:** bulunamayan her görsel için İngilizce, kopyala-yapıştır prompt yaz (16:9, yüksek çözünürlük, gerçek kişi, bayrak, logo, yazı yok) ve öncelik sırası ver. Gelen dosya `projects/<ad>/images/` içine.

Kurallar:
- Her videoya **konuya özel en az 3 yeni sahne ya da görünüm** tasarla (`scenes/<tür>.py`); önceki filmin kopyası olmasın.
- Fotoğraflar `photo` sahnesiyle derinlik parallaksı alır; yüz ve bina bozuluyorsa hareketi azalt.
- Arşiv **video klibi** için `scenes/footage.py` kullan: `clip`, `start`, `speed`, `light` (0 = aynı yer, Güneş yok), `off_at` / `on_at`, `exposure`, `warm`, `push`. Klipler `projects/<ad>/footage/<kimlik>.mp4`; repoya girmez. Uzay planları için `sun`, `planet`, `cosmos` sahneleri hazır.
- Arşiv görüntüsü ya da yapay görsel, gerçek bir olayın kaydı gibi sunulmaz.
- Haritada ülkeler tek blok boyanmaz (ör. Afrika): ülkeler ayrı ayrı gösterilir, toplam kıta çerçevesiyle birleştirilir.
- Bir plan 4-15 sn; 15 sn'yi geçerse içinde belirgin bir olay olsun.
- Grafikler anlatıldığı anda, satır satır gelir; gerçek veride kaynak görünür, "REAL DATA / HYPOTHETICAL SCENARIO" etiketi kullanılır.

## 3. Üretim
1. Seslendirme: `python -m engine.narrate projects/<ad>` (Kokoro, `bm_lewis`, en-gb).
2. Çekim listesi: `projects/<ad>/storyboard.py`; her plan ve grafik metindeki bir ifadeye bağlanır.
3. **Önizleme (ONAY 2):** `--stills` ile her plandan bir kare, kontak sayfası olarak bak; taşan, çakışan, karanlık, boş kareleri düzelt; sonra kullanıcıya gönder. Onaysız tam render yok.
4. `python -m engine.audio .../film.json` → `python -m engine.render .../film.json` → `python -m engine.subtitles .../film.json .../videos/film-vN.mp4` (İngilizce gömülü altyazı + `.srt`).

Render süresi (4 çekirdek, GPU yok): yaklaşık 2,5-3 saat, altyazı +40 dk. Bunu baştan söyle. Arka planda, `timeout` 7200000 ile çalıştır; render ve altyazıyı ayrı iş yap. Değişmeyen planlar önbellekten gelir; `engine/` dosyalarındaki bir değişiklik hepsini yeniden render ettirir, bu yüzden motor değişikliklerini tam renderdan önce bitir.

## 4. Teslim
- `*.qc.md` kontrolleri geçmeli (1080p, süre, -14 LUFS, donuk ve siyah kare yok).
- Bitmiş videodan kare çekip gözle kontrol et; bölüm kartı, altyazı ve grafik çakışmasın.
- Sesi dinleyemediğini söyle; kullanıcıdan telaffuz ve müzik dengesine bakmasını iste.
- İzleme kopyasını gönder (GitHub için 100 MB altı); tam kalite dosyanın geçici ortamda kaldığını belirt.
- `meta.md`: 3 başlık, açıklama, etiketler, atıflar.
- Videoların üzerine yazma ve silme. YouTube'a yükleme ve ücretli servis yok.

## 5. Teslimden önce kendi denetimin (zorunlu)
Kullanıcı "test et" demeden yap, bulduğunu düzelt:
- Bitmiş videodan **her 4 saniyede bir kare** al, kontak sayfalarını tek tek incele.
- Bölüm kartı grafikle ya da rakamla çakışmıyor; kart bölümün ilk cümlesinde kayboluyor.
- Sayaçlar hızlı döner (≤0,6 sn): yarım sayılmış rakam yanlış bilgi gibi görünür.
- Ekrandaki her kelime en az 2,5 sn okunur halde kalır.
- Karanlık, boş ya da 12 saniyeden uzun tekdüze plan yok.
- Seslendirmeyi yerel `faster-whisper` ile yazıya döküp metinle karşılaştır (telaffuz ve eksik cümle kontrolü). Müzik dengesi yine kullanıcının kulağına kalır.
- Ses tepe değeri -1 dB altında.

## Kullanıcının öğrettikleri (her videoda uygula)
İlk filmde verilen geri bildirimler. Yeni bir geri bildirim gelirse bu listeye ekle.

**Anlatım**
- En güçlü soru izleyiciyi işin içine koyan, özgürlüğe ve gücün denetimine dokunan sorudur. Örnek: "If humanity became one country, where would you go if you disagreed with the government?"
- O sorunun gerekçesini de anlat: bugün hükümetinden memnun değilsen başka ülkeye taşınabilirsin; tek ülkede başka şehre ya da bölgeye taşınsan da aynı egemenliğin altındasın. İktidarın iyi niyetli olması yetmez; kötü karar aldığında onu kim denetleyecek?
- Her konuda bu derinliği ara: "iyi fikir mi?" ile kalma, "ters giderse insan ne yapabilir?" diye sor.
- Film tek soruyla biter. "Would you sign?" gibi ikinci, daha zayıf bir soru ekleme.
- Sonu uzatma: kapanış iki kez bitiyor gibi olursa izleyici çıkar.

**Ekrandaki veri**
- Paylaşımları sade bir liste olarak, anlatıldıkça satır satır ver. Örnek:
  India: 177 seats · China: 172 seats · African countries, total: 186 seats · Other regions: the remaining seats.
- Toplam her zaman tamamlanır: "diğer / kalan" satırını unutma.
- Bir kıta ya da bölge asla tek ülke gibi boyanmaz. Ülkeleri sınırlarıyla ayrı ayrı göster, toplamı sonra kıta ölçeğinde birleştir.

**Teslim**
- Altyazı görüntüye gömülü olur; yalnız ayrı dosya vermek "altyazı yok" sayılır.
- Videoyla birlikte, istenirse içeriğin Türkçe prompt'unu da ver (konu, ton, bölüm bölüm akış, kapanış sorusu, görsel dil).
- Kullanıcıdan bir şey gerekiyorsa açıkça yaz: ne, kaç tane, zorunlu mu, ne yapacak. Gerekmiyorsa "sizden bir şey gerekmiyor" de.
- Görsel gerekiyorsa beklemeden prompt'unu hazır ver.

**Gerçekçilik ve tempo (Güneş filmi)**
- 2D animasyon yok; görüntü sunum ya da slayt gibi durmasın. Filmin en az üçte ikisi gerçek çekim olsun, soyut grafik yalnız fizik ve veri anlatırken gelsin.
- Kullanıcı "sabaha kadar çalış, soru sorma" dediyse onay kartı gönderme; varsayımlarını teslimde kısaca yaz.
- Her klibin sahibi ve lisansı kendi sayfasından okunur (`https://www.pexels.com/video/video-<kimlik>/`) ve `credits.txt` ile `asset_manifest.csv` dosyasına yazılır.
- Anlatımda adı geçen tür, yer ya da meslek görüntüde de aynısı olmalı ("barred owl" denirken başka baykuş, "control room" denirken ofis olmaz). Benzeriyle idare etme; ilgili klip sayfasındaki "related videos" listesinden doğrusunu ara.
- Teslimden önce her planı söylenen cümleyle yan yana oku: "Shutters go up" denirken gerçekten açılan bir panjur, "Buses pull out" denirken kadrajı dolduran bir otobüs görünmeli. Yer adı geçiyorsa (ör. Svalbard) ve doğrulanmış çekim yoksa başka yeri gösterme; gerçek konumu gösteren dünya sahnesini kullan.
- Uzay sahnelerinde anlatılan fizik görüntüde de tutmalı: ışık gecikmesi anlatılıyorsa Dünya, Güneş'le aynı anda kararmaz; 36.000 km'deki uydu Dünya'nın hemen üstünde durmaz.
- Yeni klibin ilk karesi bazen siyahtır; başlangıcı en az 0,1 sn'den al.
- Klibin içinde gizli kesme olabilir: kullanılan aralığı ffmpeg `scene` filtresiyle tara.
- Müzik yatağı konuşmanın en az 10 dB altında kalsın: `music_gain` (film.json) ile ayarla, cümle aralarını ve konuşmayı ayrı ayrı ölç. `loudnorm` tek geçişte sessizlikleri yükseltir; son sesi sabit kazanç + limiter ile ver ve videoya `-c:v copy` ile ekle.
- Render `python -m tools.prerender ... --workers 2-3` ile paralel; bellek 16 GB ise aynı anda en fazla iki uzay sahnesi işçisi.

**Görüntü hataları (teslimden önce tek tek ara)**
Kullanıcı yamukluk, kırpılma ve sahne kaymasını hemen fark ediyor. Her planın başından, ortasından ve sonundan kare al ve bak:
- Fotoğraf parallaksında insan, korkuluk ve bina çizgileri bükülmesin; hareket çok hafif olsun (`scenes/photo.py` değerlerini büyütme).
- İç mekânda uçuşan toz, kar gibi görünmesin.
- Küre yuvarlak görünsün: kenardaki kıyı ve atmosfer parlaması şekli bozmasın; küre yazının altında kalmasın.
- Ay, büyük yazı ve yansımalar kare kenarında kesilmesin.
- Grafik paneli sahnedeki ana nesnenin üstüne binmesin; kaynak satırı sıkışmasın.
- Altyazıda ikinci satıra tek kelime düşmesin.
- Hızlı bulanık geçiş hata gibi görünüyorsa yumuşak kararma kullan; kısa ve önemli planı kararmayla yeme.

**Kullanıcının görselleri**
- Gelen her görseli yalnız anlatılan cümleyle gerçekten örtüşüyorsa kullan; örtüşmeyeni ekleme ve nedenini söyle.
