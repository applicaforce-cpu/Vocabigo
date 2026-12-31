# Senin yapman gerekenler (Google Play yayını)

1. ~~İletişim e-postası~~ (erdalfiratapp@gmail.com gizlilik dosyalarına yazıldı; Play/App Store destek e-postası da aynı olmalı) → `store/privacy-policy.md` ve `store/privacy.html` içindeki `[CONTACT EMAIL]` yerine yaz (veya bana söyle, ben yazayım). Play Console destek e-postası da aynı olsun.
2. **Gizlilik politikasını yayınla** → `store/privacy.html` dosyasını bir web adresinde (GitHub Pages, Google Sites vb.) yayınla; URL'yi Play Console'a gir.
3. **Uygulama kimliği** → `com.applicaforce.borutop` benim seçtiğim değer; yayından sonra değişmez. Beğenmezsen söyle, değiştirip yeniden derleyeyim.
4. **Ad kontrolü** → "Pipe & Ball: Neon Bricks" adının Play'de başkasıyla çakışmadığını kontrol et.
5. **Google Play Developer hesabı** (25 $ bir kerelik) aç ve kimlik doğrulamasını tamamla.
6. **İmza anahtarı oluştur ve yedekle**:
   `keytool -genkey -v -keystore pipeball.keystore -alias pipeball -keyalg RSA -keysize 2048 -validity 10000`
   `android/keystore.properties.example` dosyasını `android/keystore.properties` olarak kopyalayıp doldur. Anahtarı ve şifreyi güvenli yere yedekle (kaybedersen güncelleme yayınlayamazsın). Sonra `cd android && ./gradlew bundleRelease` → `app/build/outputs/bundle/release/app-release.aab`. (İstersen Play App Signing'e geç; Play yükleme anahtarını sorar.)
7. **Gerçek cihaz testi**: küçük telefon, büyük telefon, tablet. Temiz kurulum, güncelleme, geri tuşu, yazı boyutu %130-150, ekran döndürme. Takılan bölüm veya çökme olursa bana yaz.
8. **Play Console formları**: mağaza metni (`store/listing.md`), ekran görüntüleri (`store/screenshots/`), öne çıkan grafik (`store/feature-graphic-1024x500.png`), Veri güvenliği (`store/data-safety.md`), içerik derecelendirme anketi, hedef kitle, reklam yok beyanı.
9. **Kapalı test**: Yeni kişisel hesaplarda üretime çıkmadan önce en az 12 test kullanıcısıyla 14 gün kapalı test gerekir.
10. **Üretime gönder** ve inceleme sonucunu bekle.

## iOS / App Store ek işleri
11. **Mac + Xcode** gerekli: `npm install && npm run ios` → Xcode'da imza ekibini seç, Bundle ID `com.applicaforce.borutop`, Archive → App Store Connect'e yükle.
12. **Apple Developer hesabı** (99 $/yıl) ve App Store Connect'te uygulama kaydı (ad, alt başlık, anahtar kelimeler `store/listing.md`).
13. Ekran görüntüleri: `store/screenshots/iphone-6.7-*`, `iphone-6.5-*`, `ipad-12.9-*`.
14. App Privacy: "Data Not Collected" (`store/data-safety.md`), yaş 4+, destek ve gizlilik URL'si.
15. İnceleme notuna: "Fully offline game, no account, no ads, no purchases."
