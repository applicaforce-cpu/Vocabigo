# Yayın öncesi kontrol raporu – Pipe & Ball (iOS + Android)
Tarih: 2026-12-22 · Sürüm 1.0.0 (build 1) · Paket: com.applicaforce.borutop

**Güncel iletişim e-postası: erdalfiratapp@gmail.com** (gizlilik politikasına yazıldı). Projede başka kişisel e-posta yok (yalnızca Capacitor'un otomatik ürettiği `hi@example.com` podspec yazar alanları var; kullanıcıya görünmez).

## 1. Teknik hazırlık
- ✅ Android release AAB (13,8 MB) ve debug APK derlendi; targetSdk/compileSdk 36, minSdk 23. İmza ayarı `android/keystore.properties` ile (örnek dosya İngilizceye çevrildi).
- ✅ Sürüm 1.0.0 / versionCode 1 (ilk yayın, artırmaya gerek yok; sonraki her yüklemede artır).
- ✅ Debug log, API anahtarı, test kodu yok (arama temiz).
- ✅ Çevrimdışı çalışır; yerel kayıtlar güncellemede korunur (localStorage).
- ⚠️ Çökme raporlama yok (bilinçli: veri beyanını değiştirmez). Play "Android vitals" ve App Store Connect çökme raporları yeterli.
- ❌ iOS: bu ortamda Mac/Xcode yok; `ios/` projesi senkron ve hazır ama **derlenip imzalanamadı**. Mac'te `npm run ios` → Archive.

## 2. Cihaz ve ekran uyumu
- ✅ 17 ekran boyutu (280×653 katlanabilir → 1920×1080) otomatik testten geçti; iPhone/iPad/Android telefon ve tablet boyutları dahil.
- ✅ Güvenli alan (çentik, Dynamic Island, alt çubuk) için `env(safe-area-inset-*)`, `viewport-fit=cover` ve Capacitor kenardan kenara ayarı var.
- ❌ Edge-to-edge gerçek cihazda doğrulanmadı (Android 15/16, iPhone Dynamic Island).
- ✅ Yatay mod: iPhone/Android telefon dikey kilitli, iPad tüm yönler (yatay yerleşim var).
- ⚠️ Sistem yazı boyutu %130-150 gerçek cihazda denenmeli (üst çubuk).
- ✅ Karanlık mod: oyun zaten koyu tema, sistem moduna bağlı değil.

## 3. Kullanıcı deneyimi ve tasarım
- ✅ Kontrast ve dokunma alanları büyük; ikon ve splash üretildi (Android + iOS).
- ✅ İlk açılış ipucu eklendi (kaydır/nişan al/bırak). Giriş ekranı ve hesap yok.
- ⚠️ Puan isteme (rate prompt) yok; ilk sürümde gerekmez.
- 🟡 Gizli bölümler (101-108) sayfa kodunda yazan 7 dokunuşla açılıyor; mağaza sürümünde de var. Zararsız ama kapatmak istersen söyle.

## 4. Üyelik ve veri
- ✅ Üyelik yok. ⚠️ Telefon değişince ilerleme kaybolur (yedek/dışa aktarma yok); mağaza açıklamasında belirtmeye gerek yok ama destek sorusu gelebilir.

## 5. Abonelik ve reklam
- ✅ Abonelik, satın alma ve reklam yok → ATT/consent/Restore gerekmez.

## 6. Yasal
- ✅ Gizlilik politikası İngilizce, uygulama içinden açılıyor (Ayarlar). ❌ Web URL'si: `store/privacy.html` (e-posta eklendi) bir adreste yayınlanmalı.
- ✅ Veri güvenliği / App Privacy cevapları: `store/data-safety.md` (veri toplanmıyor).
- ✅ İzinler: yalnızca internet (Capacitor şablonu) ve titreşim; iOS'ta kullanım açıklaması gerektiren izin yok.
- ❌ Yaş derecelendirme anketi konsolda doldurulacak (öneri: şiddet/kumar yok → 3+/4+).
- ✅ Font sistemden, sesler kodla üretiliyor, görseller proje için üretildi; lisans sorunu yok.

## 7. Mağaza politikaları ve ASO
- ✅ Başlık, kısa açıklama, uzun açıklama, anahtar kelimeler: `store/listing.md` (yalnızca İngilizce, ×3 ve +1 top eklendi).
- ✅ Ekran görüntüleri yeniden üretildi (`store/screenshots/`, 30 dosya, 7,8 MB): Android telefon + 7" + 10" tablet; iPhone 6.7" (1290×2796), 6.5" (1242×2688), iPad 12.9" (2048×2732). Öne çıkan grafik 1024×500 hazır.
- ❌ Ad "Pipe & Ball: Neon Bricks" için marka/müsaitlik kontrolü sende. Slogan: "100 levels of neon breakout".
- ❌ Destek URL'si + destek e-postası.
- ❌ Google Play yeni kişisel hesapsa kapalı test (12 test kullanıcısı, 14 gün).
- ❌ Apple Developer hesabı (99 $/yıl) ve App Store Connect kaydı.

## 8. Dil, bölge, para birimi
- ✅ Arayüz ve mağaza metni tamamen İngilizce; para birimi yok; sayı biçimi basit.
- ⚠️ Letter bölümlerinde Türkçe harfler (Ç Ğ İ Ö Ş Ü) var; zararsız.
- ❌ Kapalı ülke kararı sende (öneri: hepsi açık).

## 9. İletişim bilgileri
- ✅ Gizlilik politikasına erdalfiratapp@gmail.com yazıldı. ❌ Mağaza konsollarındaki destek e-postası aynı adres olmalı (sende).

## 10. Son kontroller
- ✅ Otomatik oynanış testi: kural dünyalarından 9 bölüm, 17 ekran boyutu, gizli bölümler ve ×3/+1 mekanikleri geçti.
- ❌ Gerçek iPhone ve Android'de temiz kurulum + güncelleme testi.
- ❌ Başka yapay zekalara inceletme.

## Claude'un önerileri ve uyarıları
🔴 **Capacitor/hedef SDK:** Android 36 ile derlendi, ama Play'in yeni zorunlu seviyesi çıkarsa yükseltme gerekebilir. iOS için Xcode'un güncel sürümü ve Mac şart.
🔴 **Edge-to-edge:** Android 15+ zorunlu kılıyor; gerçek cihaz görüntüsü gelmeden "çözüldü" denmez.
🟡 **Zorluk dengesi:** Bölümler yalnızca bot ile test edildi. Metal koridor bölümleri (101-108) uzun sürebilir; gerçek oyuncuyla ayarla.
🟡 **Alev/lazer/×3:** ×3 top ve sınırsız top hakkı oyunu kolaylaştırabilir; kapalı testte oran izlenmeli.
🟡 **INTERNET izni:** Oyun ağ kullanmıyor; cihazda test edildikten sonra kaldırılabilir (Play "izin" sorularını azaltır).
🟡 **Apple 4.2 (minimum işlevsellik):** Web görünümü tabanlı oyunlar bazen sorgulanır. Oyun içeriği zengin (100+ bölüm, ses, titreşim), ama inceleme notuna "tamamen çevrimdışı oyun" yazmak iyi olur.
🟢 İlerleme yedeği/dışa aktarma ve ilk açılışta ses uyarısı sonraki sürümde düşünülebilir.
