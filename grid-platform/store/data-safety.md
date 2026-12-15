# Google Play – Veri güvenliği formu (önerilen cevaplar)
- Uygulama kullanıcı verisi topluyor mu veya paylaşıyor mu? **Hayır**
- Veriler aktarım sırasında şifreleniyor mu? Uygulama veri iletmiyor → **Uygulanamaz**
- Kullanıcıların veri silme talebi: Veri yalnızca cihazda; uygulamayı kaldırmak yeterli.
- Reklam kimliği: **Kullanılmıyor**. İçerik derecelendirme anketi (IARC): şiddet/kumar/satın alma **Hayır**.
- Hedef kitle: 13+ ya da "Tüm yaşlar" (Aile politikası gerekmiyorsa 13+ seçmek süreci kolaylaştırır).
- Uygulama erişimi: kısıtlama yok (giriş gerekmez).

# App Store – Uygulama gizliliği
- "Veri toplanmıyor" (Data Not Collected) → tüm kategoriler **Hayır**.
- İzleme (ATT) **yok**, Info.plist'e NSUserTrackingUsageDescription **ekleme**.
- İhracat uyumluluğu: standart şifreleme dışında yok → ITSAppUsesNonExemptEncryption = NO (Info.plist'e eklendi).
- Yaş: 4+.
