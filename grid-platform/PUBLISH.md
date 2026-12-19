# Pipe & Ball – Mağaza yayın rehberi

Bu klasör hem web oyunu hem de Capacitor (Android + iOS) projesidir.

## Yapı
- `index.html` – oyunun tamamı (tek dosya), `manifest.webmanifest`, `sw.js` (çevrimdışı), `icons/`
- `capacitor.config.json` – uygulama kimliği `com.applicaforce.borutop` (**yayından önce kendi kimliğinle değiştir; sonradan değişmez**)
- `android/`, `ios/` – hazır yerel projeler (simgeler ve açılış ekranı üretildi)
- `resources/` – simge kaynakları (`npm run assets` ile yeniden üretilir)
- `store/` – listeleme metinleri, gizlilik politikası, veri güvenliği cevapları, ekran görüntüleri, özellik grafiği

## Ekran uyumu (test edildi)
17 boyut: 280×653 katlanabilir kapak → 1920×1080 masaüstü; telefon, tablet, yatay. Çentik/güvenli alan (`env(safe-area-inset-*)`), yatay modda yan panel düzeni, `viewport-fit=cover`. Telefonlarda dikey kilitli (Android `portrait`, iPhone yalnız dikey); iPad/tabletler döndürülebilir.

## Android (Google Play)
1. `npm install && npm run sync`
2. Android Studio ile `android/` aç (SDK 36 gerekir). `versionCode`/`versionName`: `android/app/build.gradle`.
3. İmza: `android/keystore.properties.example` dosyasını `android/keystore.properties` olarak kopyalayıp doldur (repoya girmez). Anahtarı bir kez oluştur, güvenli sakla:
   `keytool -genkey -v -keystore boru.keystore -alias boru -keyalg RSA -keysize 2048 -validity 10000`
4. Build › Generate Signed Bundle (AAB). Play Console'a yükle (Play App Signing aç).
5. Mağaza girişi: `store/listing.md`, görseller `store/screenshots/android-*`, özellik grafiği `store/feature-graphic-1024x500.png`, simge 512: `icons/icon-512.png`, gizlilik URL'si (aşağı), veri güvenliği: `store/data-safety.md`.
6. Yeni kişisel geliştirici hesaplarında üretimden önce 12 test kullanıcısıyla 14 günlük kapalı test gerekir.

## iOS (App Store) – Mac gerekli
1. `npm install && npm run sync`, `npx cap open ios`
2. Xcode: Signing & Capabilities › Team seç, Bundle Identifier = `appId`.
3. Product › Archive › Distribute (App Store Connect).
4. Görseller: `store/screenshots/iphone-6.7-*`, `iphone-6.5-*`, `ipad-12.9-*`. Gizlilik: "Veri toplanmıyor".

## Gizlilik politikası URL'si
`store/privacy.html` dosyasını herhangi bir statik adreste yayınla (ör. GitHub Pages) ve `[E-POSTA ADRESİ]` yerine iletişim adresini yaz.

## Yayın öncesi kontrol
- [ ] Gerçek cihazda dokunma/kaydırma ve ses (Android + iPhone + tablet) denendi
- [ ] Uygulama kimliği, ad ("Pipe & Ball: Neon Bricks") marka çakışması kontrol edildi
- [ ] Gizlilik URL'si canlı, e-posta dolduruldu
- [ ] Keystore yedeklendi
- [ ] Sürüm kodu artırıldı


Kontrol listesi sonucu: `store/yayin-oncesi-rapor.md`
