# Sinematik belgesel motoru — deneme (proof of concept)

`./make.sh` → `output/world_one_country_poc.mp4`

- `config/poc.json` — sahne süreleri, ekran yazıları, seslendirme satırları
- `scenes/` — her sahne ayrı modül (`earth.py`, `city.py`)
- `engine/` — render (`render.py`), ortak GPU/yazı katmanı (`core.py`), ses (`audio.py`)
- Tek sahneyi yenile: `python -m engine.render config/poc.json --scene city`
- Hızlı kare önizleme: `python -m engine.render config/poc.json --stills 2,8,16`
- `docs/` — fizibilite raporu ve 13 sahnelik görsel plan

Tam üretim motoru, deneme videosu onaylandıktan sonra kurulacak.
