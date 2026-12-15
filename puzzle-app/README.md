# Parça Parça — Yapboz Uygulaması

Mobil öncelikli, çevrimdışı çalışan, kurulabilir (PWA) yapboz oyunu. Saf JavaScript + Canvas; derleme adımı yok.

## Çalıştırma
```bash
python3 -m http.server 8801 --directory puzzle-app   # sonra http://localhost:8801
```
Telefonda aynı ağdan açıp "Ana ekrana ekle" ile kurulabilir. Mağaza paketi için Capacitor ile sarmalanabilir (`npx cap add ios|android`, web dizini = `puzzle-app`).

## Akış (isteğe göre)
1. **İlk açılış:** menü yok; doğrudan 9 parçalık hazır yapboz (arka plan ipucu açık, ses efektleri). Bitince ana ekran.
2. **Ana ekran:** Koleksiyonlar · Kendi Fotoğrafını Yükle (galeri → 3:4 kırpma → cihaz içinde yapboz) · Günün Yapbozu. Yarım kalan oyun için "devam et" kartı.
3. **Parça sayısı:** 16 · 36 · 64 · 144 serbest; 256 · 500 · 1000 ve kişisel fotoğrafta 144+ ödüllü reklam veya Premium ister.
4. **Oyun ekranı:** üstte çalışma alanı (zoom/pan), altta kaydırılabilir tepsi, en altta banner. Doğru parça mıknatısla kilitlenir; çok parmaklı harekette parça sürüklenmez. Kenar parçaları ve arka plan ipucu butonları (yapboz başına 2 ve 3 ücretsiz hak, sonra ödüllü reklam). Durum otomatik kaydedilir.
5. **Tamamlama:** kutlama animasyonu, parça sayısına göre XP (rütbe) ve puan (yeni paket açar). Geçiş reklamı yalnızca burada, ardından ana ekran.

## Yapı
| Dosya | Görev |
|---|---|
| `js/puzzle.js` | Motor: jigsaw şekilleri, tepsi, zoom/pan, kilitleme, kayıt, kutlama |
| `js/app.js` | Ekranlar, kırpma, ödül/reklam/ipucu mantığı |
| `js/data.js` | Koleksiyonlar, parça seçenekleri, rütbeler, `CONFIG` |
| `js/store.js` | localStorage (profil, oyun kaydı) + IndexedDB (kişisel fotoğraf) |
| `js/ads.js` | Reklam katmanı (şu an **simülasyon**) |
| `js/audio.js` | WebAudio ses efektleri + titreşim |
| `tools/make_images.py` | Gömülü WebP görselleri üretir (`assets/img/`) |

## Gerçek sistemlere bağlanacak yerler
- **Reklamlar / abonelik:** `js/ads.js` içindeki `rewarded()`, `interstitial()` ve banner alanı simülasyondur; Capacitor'da AdMob eklentisiyle, Premium satın alma da mağaza IAP'siyle değiştirilir. Ayarlardaki "Satın al (test)" yalnızca bayrağı çevirir.
- **Günün Yapbozu (bulut):** `js/data.js` → `CONFIG.DAILY_URL`. Boşsa tarihten türeyen yerel bulmaca kullanılır. Adres şu JSON'u döndürmeli: `{"date":"2026-12-15","title":"…","image":"https://…/gorsel.jpg","pieces":144}` (görsel CORS'a izin vermeli, parça sayısı 16/36/64/144/256/500/1000'den biri).
- **Görseller:** koleksiyon görselleri prosedürel üretilmiş yer tutuculardır; gerçek fotoğraflarla `assets/img/<kategori>/<n>.webp` (3:4, 1200×1600) ve küçük resimle `t<n>.webp` (300×400) değiştirilebilir.

## Ödül tablosu
XP = parça sayısı; puan = `0,8 × parça + 10`. Paketler: Manzaralar ücretsiz, Uzay 120 ⭐, Desenler 300 ⭐, Şehir 500 ⭐. Günlük bulmaca ilk tamamlayışta 2×.
