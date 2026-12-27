# Sinematik belgesel motoru

`./make.sh projects/world-one-country/poc.json` → `projects/world-one-country/videos/poc-vN.mp4` + kalite raporu

## Yeni bir video için
`projects/<ad>/` klasörü açıp bir JSON yazmak yeterli: sahneler (`type`, `start`, `end`, `transition`: `cut` / `dip` / `rush`),
ekran yazıları, seslendirme satırları ve ses işaretleri. Yeni sahne türü = `scenes/<tür>.py` içinde `Scene.render(t)`.

- Yalnız değişen sahne yeniden render edilir (ayar + kod parmak izi); `--force` hepsini yeniler.
- Hızlı kare önizleme: `python -m engine.render <json> --stills 2,8,16`
- Videolar sürümlenir, üzerine yazılmaz.
- Büyük NASA görselleri ilk çalıştırmada `tools/fetch_assets.py` ile iner (depoya girmez).

## Film
`./make.sh projects/world-one-country/film.json` seslendirmeyi, zaman çizelgesini, sesi ve görüntüyü sırayla üretir.
Görseller `projects/world-one-country/images/p0X_ad.jpg` olarak konunca ilgili plan fotoğraf parallax sahnesine döner.

## Henüz olmayanlar
Kendi ses kaydınızı ve hazır müzik dosyasını içeri alma.

## Klasörler
`engine/` render, ses, kalite kontrol · `scenes/` sahneler · `projects/` videolar ve senaryo · `docs/` rapor ve görsel plan
