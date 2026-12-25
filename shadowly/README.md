# Shadowly videoları

Shorts / Reels / TikTok için dikey (1080x1920) tanıtım videoları. Video dili yalnız sade İngilizce.

## KORUMA KURALI
`shadowly-videos.zip` **hiçbir koşulda silinmez**. İçinde her videonun yalnız en güncel hali bulunur: `./zip.sh`

## Yayın dosyaları
`final/shadowly-final-NN-*.mp4` (01–15, 17–20). 16 (5 deneme) üretilmedi: gerçek oturum kaydı gerekiyor.
Diğer video klasörleri arşivdir. Başlık, kanca ve sloganlar: `PROMPT.md`.

## Üretim
```bash
python3 engine/build.py <klasor>      # <klasor>/script.json -> ses, zamanlama, index.html
cd <klasor> && npx --yes hyperframes@0.10.2 check && npx --yes hyperframes@0.10.2 render -o shadowly-<klasor>.mp4
cd .. && python3 final/make.py        # yayın dosyaları + tek aile kapanışlar (final/unify.py)
./zip.sh
python3 engine/verify.py final/shadowly-final-<ad>.mp4
```
Uygulama ekranları: `node engine/capture.js '{"dir":...,"track":...,"title":...,"line":...}'` (gerçek uygulama, `app/index.html`).

## Yayın kontrol listesi
- Yapay ses kullanıldığını platformda belirt.
- IELTS videolarının (08, 09) açıklamasına "Not affiliated with IELTS." ekle.
- Filigranlı kopya yükleme; ücret veya kesin sonuç vaadi yazma.
