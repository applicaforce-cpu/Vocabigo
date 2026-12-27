# Ay yarın yok olsaydı? — fotoğraftan sinematik sahne

```
pip install -r requirements.txt && python fetch.py     # ffmpeg de gerekli
# fotograflar: refs/01_moon_ocean.jpg ... 08_aurora.jpg (8 adet)
python depth.py 01_moon_ocean 02_astronaut 04_storm_coast 05_milkyway_peaks 07_turtles
python narrate.py                  # Kokoro + faster-whisper hizalama
python render.py --sheet           # renders/qa_contact_sheet.jpg
python render.py hook astronaut space moon_ocean
python assemble.py --preview       # renders/preview_30s.mp4
python render.py milkyway coast storm turtles aurora tilt
python assemble.py                 # renders/film_v2.mp4 + film_v2_subtitled_en.mp4
```
Her sahne `scenes/` altında ayrı dosyadır. Fotoğraflar, dokular, model ve videolar depoya konmaz (depo herkese açık).
Metin: `senaryo_tr.md`, kesme planı: `shots.py`. Yollar `pathlib` ile; Windows'ta denenmedi.
Yazı tipi Inter (SIL OFL).
