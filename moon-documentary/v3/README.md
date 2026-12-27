# 3B film: "Ay yarın yok olsaydı" (10 sahne, ≈103 sn, 1920x1080, 30 fps)

"Dünya tek ülke olsaydı" filminin render hattıyla (`core.py`: HDR, bloom, ACES, gren) kurulan, fotoğraf kullanmayan sürüm. Tüm sahneler GLSL ile 3B hesaplanır.

| Sahne | Dosya | İçerik |
|---|---|---|
| hook, moon_ocean, storm | `ocean.py` | Işın yürüyüşlü deniz, bulutlar, kayalar, fırtına |
| astronaut | `lunar.py` | Ay yüzeyi, astronot, gökte Dünya |
| space, tilt | `space.py` | NASA dokulu Dünya ve Ay |
| milkyway, aurora | `mountains.py` | Dağ gölü, Samanyolu, kutup ışığı |
| coast | `coast.py` | Gelgitli kıyı |
| turtles | `turtles.py` | Kumsalda yavru kaplumbağalar |

`film.py` sahne listesi ve ayarları, `overlays.py` başlık, etiket ve diyagramlar, `assemble.py` ses karışımı ve altyazı.

```
python v3/film.py --sheet      # her sahneden kare: renders/v3/sheet.jpg
python v3/film.py              # sahne klipleri (var olanı atlar; --force yeniden üretir)
python v3/assemble.py          # renders/v3/moon_3d.mp4 ve moon_3d_subtitled_en.mp4
```

Gerekenler: OpenGL 4.1 (Linux'ta EGL), ffmpeg, `requirements.txt`. Seslendirme (`out/vo`, `out/timing.json`, `out/alignment.json`) klasörün ana hattıyla üretilir. NASA dokuları `assets/` altında beklenir: Black Marble ve Blue Marble (referans projenin `tools/fetch_assets.py` betiği); LRO Ay haritaları `moonmap.py` ile iner.

Gerçeklikten sapmalar ekranda yazar (büyütülmüş Ay/Dünya, sıkıştırılmış uzaklık ve zaman, şematik diyagram). `render.py` ilk 3 sahnelik kalite denemesidir.

Windows'ta denenmedi.
