# Ay yarın yok olsaydı? — fotoğraftan sinematik sahne

```
pip install -r requirements.txt && python fetch.py     # ffmpeg de gerekli
# fotograflar: refs/01_moon_ocean.jpg ... 08_aurora.jpg (8 adet)
python depth.py 01_moon_ocean 02_astronaut 04_storm_coast 05_milkyway_peaks 07_turtles
python narrate.py                                      # models/ icinde Kokoro dosyalari gerekir
python render.py astronaut space moon_ocean milkyway coast storm turtles aurora tilt
python assemble.py                                     # out/film_v1.mp4 + .srt
python subtitles.py en                                 # altyazi gomulu kopya
python render.py --stills storm 1,6                    # hizli kare kontrolu
```
Her sahne `scenes/` altında ayrı dosyadır. Fotoğraflar, dokular, model ve videolar depoya konmaz (depo herkese açık).
Metin: `senaryo_tr.md`.
