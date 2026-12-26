# Fizibilite raporu

## İncelenen ortam
Bulut oturumundaki konteyner. **Sizin bilgisayarınız incelenmedi** (bağlı bir bilgisayar yok).

| Bileşen | Değer |
|---|---|
| İşlemci | 4 sanal çekirdek, Intel Xeon 2.3 GHz |
| Ekran kartı / VRAM | Yok |
| Bellek | 15 GB |
| Boş disk | ~59 GB |
| Sistem | Ubuntu 24.04 |

Deneme videosu burada, ekran kartı olmadan üretildi. Kod Windows/macOS/Linux için yazıldı; yalnızca Linux'ta denendi.

## Seçilen araçlar
| Araç | Görev | Lisans |
|---|---|---|
| Python, NumPy, SciPy, Pillow | zaman çizelgesi, ses tasarımı, yazı | PSF / BSD / HPND |
| ModernGL + Mesa (GLSL) | 3D Dünya, şehir, parçacık, bloom, renk | MIT |
| FFmpeg (x264) | kodlama, ses seviyesi (-14 LUFS) | LGPL/GPL |
| Kokoro-82M (kokoro-onnx, espeak-ng) | İngiliz İngilizcesi seslendirme | Apache-2.0 / MIT / GPL |
| Natural Earth | sınırlar, kıyılar, şehirler | kamu malı |
| NASA Blue/Black Marble (three-globe paketinden) | Dünya dokuları | NASA görseli; paket MIT |
| Inter | yazı tipi | OFL |

Müzik ve efektler kodla sıfırdan üretiliyor: telif riski yok.

## Kullanılmayanlar
- **Remotion:** bireyler ve küçük ekipler için ücretsiz ama açık kaynak lisanslı değil. Önceki bölümde kullanılmıştı; bu motorda yok.
- **GSAP:** ücretsiz ama açık kaynak lisansı değil.
- **Three.js:** uygun (MIT), fakat ekran kartsız tarayıcıda gereksiz yavaş; aynı işi doğrudan GLSL yapıyor.
- **Blender:** şimdilik gerekmedi. Parlamento iç mekânı gibi sahnelerde eklenebilir (`bpy`).

## Yerel yapay zekâ modelleri (ekran kartsız)
| İş | Aday | Durum |
|---|---|---|
| Seslendirme | Kokoro-82M | kullanılıyor |
| Derinlik (fotoğraf parallax) | Depth Anything V2 **Small** (Apache-2.0) | uygun; büyük sürümleri ticari kullanıma kapalı |
| Arka plan ayırma | rembg / BiRefNet (MIT) | uygun |
| Kare ara doldurma | RIFE (MIT) | gerek yok, her kare gerçekten hesaplanıyor |
| Görsel üretme | FLUX.1-schnell (Apache-2.0) | işlemcide çok yavaş, önerilmez |
| Görselden video | Wan 2.1 1.3B vb. | yaklaşık 8 GB VRAM ister; **bu donanımda yok** |

## Süre ve sınırlar
- 1080p30 render yaklaşık 1 kare/sn: 19,5 sn video ≈ 10 dk. Aynı hızda 10 dakikalık bölüm ≈ 5 saat (sahne bazında önbellekli, tek sahne ayrı yenilenebilir).
- Fotogerçekçi insan ve kalabalık bu yöntemle yapılamaz. Seçenek: silüet/ışık noktası kalabalıklar ya da sizin sağlayacağınız görsellere katmanlı parallax.
