# Yayın öncesi kontrol raporu – Boru ve Top (Android / Google Play)
Tarih: 2026-12-18. Kapsam: yalnızca Android (iOS maddeleri bu sürüm için geçerli değil).

## ✅ Tamam
- **Derleme doğrulandı:** Android SDK 35 kuruldu; debug APK (17 MB) ve release AAB (13,8 MB) başarıyla derlendi, imzalama yapılandırması test anahtarıyla doğrulandı (jar verified). Paket: com.applicaforce.borutop, v1.0.0 (1), minSdk 23, targetSdk 35
- Sürüm: versionCode 1 / versionName 1.0.0 (ilk sürüm)
- Debug log / test kodu yok (console, alert, debugger taraması temiz)
- API anahtarı / gizli bilgi yok (anahtar gerektiren hiçbir hizmet kullanılmıyor)
- Çevrimdışı çalışma: servis çalışanı + yerel dosyalar, internet gerekmez
- Yerel veri: yalnızca localStorage; anahtarlar sabit, sürüm güncellemesinde korunur (kayıt yapısı geriye uyumlu)
- Ekran uyumu: 17 boyut test edildi (280×653 katlanabilir → 1920×1080), güvenli alan, yatay kilit (telefon), tablet döndürme
- Karanlık mod: oyun tek koyu temada, tüm ekranlar koyu
- Simge (adaptive + maskeli), özellik grafiği 1024×500, telefon/7"/10" ekran görüntüleri hazır
- Üyelik yok, abonelik yok, reklam yok → ilgili maddeler uygulanamaz
- İzinler: yalnızca titreşim (+ Capacitor'un standart INTERNET izni)
- Yaş derecelendirmesi: şiddet/kumar/satın alma yok → Everyone / PEGI 3
- Lisans: yazı tipi sistem fontu, sesler kodla üretiliyor, görseller bu proje için üretildi

## ⚠️ Eksikti, düzeltildi
- Açılış ekranı Capacitor'un varsayılan logosuydu → oyunun kendi açılış ekranı üretildi (resources/splash*.png, 74 Android kaynağı)
- Gizlilik politikası uygulama içinden açılamıyordu → Ayarlar'a "🔒 Gizlilik politikası" paneli eklendi (çevrimdışı çalışır)
- Kenardan kenara (edge-to-edge, Android 15+) → capacitor.config'e adjustMarginsForEdgeToEdge=auto
- Release imzalama tanımı yoktu → build.gradle'a keystore.properties tabanlı imza + örnek dosya (anahtar repoya girmez)
- Gizlilik metni "internet yok" diyordu ama manifestte INTERNET izni var → ifade "hiçbir sunucuya veri göndermez" olarak düzeltildi

## ❌ Senin kararın / işlemin gerekiyor (öncelik sırasıyla)
1. **Android hedef sürümü (targetSdk 35).** Play, yeni uygulamalar ve güncellemeler için zamanla daha yeni hedef seviye ister (2026 ağustosundan itibaren API 36 bekleniyor). Play Console'da "target API level" uyarısını kontrol et. Gerekirse Capacitor'u 8+ sürüme yükseltip derleyebilirim; derleme ortamı artık hazır.
2. **İletişim e-postası.** Kontrol listesindeki "güncel e-posta" alanı boş. `store/privacy-policy.md`, `store/privacy.html` içindeki `[E-POSTA ADRESİ]` ve `[E-MAIL]` yerine yazılacak adresi bana ver; mağaza destek e-postası da aynı olmalı.
3. **Gizlilik politikası URL'si.** Play Console zorunlu tutar. `store/privacy.html` bir adreste yayınlanmalı (ör. GitHub Pages).
4. **Uygulama kimliği** `com.applicaforce.borutop` — benim uydurduğum; kendinle değiştir (yayından sonra değişmez).
5. **Dil.** Oyun arayüzü yalnızca Türkçe, ama `store/listing.md` içinde İngilizce açıklama var. Arayüz çevrilmeden İngilizce listeleme yanıltıcı olabilir. Seçenek: (a) ilk sürümde yalnızca Türkçe listeleme, (b) arayüzü İngilizceye çevirmek (yaklaşık 100 metin).
6. **Ad / slogan.** "Boru ve Top: Neon Tuğla" ve kısa açıklamayı onayla; Play'de başka uygulamayla marka çakışması var mı sen kontrol et.
7. **Yeni kişisel geliştirici hesabı:** üretimden önce 12 test kullanıcısıyla 14 günlük kapalı test.
8. **Gerçek cihaz testi** (en az 1 küçük, 1 büyük telefon, 1 tablet): temiz kurulum, eski sürümden güncelleme, ses/titreşim, geri tuşu, uygulama arka plana alınıp dönme.
9. **İmza anahtarı:** `keytool` ile oluştur, yedekle, `android/keystore.properties` dosyasını doldur. Release AAB'yi Android Studio ya da `./gradlew bundleRelease` ile al.
10. Başka yapay zekalara inceletme, Play Console formları (veri güvenliği, içerik derecelendirme, hedef kitle): `store/data-safety.md` cevapları hazır.

## Claude'un önerileri ve uyarıları
🔴 **Capacitor sürümü / hedef SDK.** Proje Capacitor 7 (hedef 35). Play politikası hedef seviyeyi yükseltmeni isteyebilir; Capacitor 8/9 geçişi küçük ama derleme ile doğrulanmalı.
🟡 **Çökme raporlama yok.** Crashlytics eklemek veri toplama beyanını değiştirir. İlk sürümde Play Console'un "Android vitals" raporu yeterli (SDK gerekmez).
🟡 **INTERNET izni.** Oyun ağ kullanmıyor; Capacitor şablonu izni ekliyor. Kaldırılabilir ama cihazda boş ekran riskine karşı derlemeyle test edilmeli.
🟡 **Sistem yazı boyutu büyütüldüğünde** üst çubuktaki yazılar taşabilir; gerçek cihazda %130 / %150 ile dene.
🟡 **Zorluk ve yıldız eşiği** (`STAR_PER_WORLD=13`) gerçek oyuncu verisiyle ayarlanmalı; 100 bölüm içeriğinin tamamı test edilmedi (yalnızca otomatik oyuncuyla örnek bölümler).
🟡 **Yedekleme.** android:allowBackup=true; WebView yerel depolaması yeni telefona taşınabilir ama garanti değil. Hesap olmadığı için dışa aktarma yok; reklam/satın alma eklediğinde ilerleme kaybı destek yükü getirir.
🟢 `store/screenshots` 53 MB; depoyu şişirir, yayından sonra repodan çıkarılabilir.
🟢 Oyunda gerçek "ses kapalı" varsayılanı yok; ilk açılışta ses hemen çalar. Sessiz modda ya da toplu taşımada rahatsız edebilir; ilk açılışta kısık ses düşünülebilir.
🟢 Yeni dünyaya geçiş eşiği ve kilit mesajı net, ama ilk 10 bölümde öğretici yok (onboarding yok). Atlanabilir tek ekranlık "kaydır, topu yönlendir" ipucu kayıpları azaltır.
