# 3B sürüm: kalite denemesi (3 sahne)

"Dünya tek ülke olsaydı" filminin render hattıyla (`core.py`: HDR, bloom, ACES, gren) kurulan, fotoğraf kullanmayan sürüm.

| Sahne | Dosya | İçerik |
|---|---|---|
| ocean | `ocean.py` | Işın yürüyüşlü dalgalar, hacimli bulutlar, kayalar, köpük |
| earth | `space.py` | NASA dokulu Dünya, atmosfer, kabartmalı Ay |
| vanish | ikisi | Ay uzayda yok olur, ışığı 1,28 sn sonra söner; denizde gece açığa çıkar |

Çalıştırma: `python v3/render.py --stills`, sonra `python v3/render.py ocean earth vanish` (OpenGL 4.1; Linux'ta EGL).
Dokular `assets/` altında beklenir: NASA Black Marble ve Blue Marble (referans projenin `tools/fetch_assets.py` betiği) ile Clementine Ay haritası (Wikimedia Commons).

Gerçeklikten sapmalar ekranda yazar: denizdeki Ay büyütülmüştür, uzayda uzaklık sıkıştırılmış ve ay ışığı abartılmıştır.
