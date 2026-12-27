# Ay yarın yok olsaydı? — fotoğraftan sinematik sahne

```
pip install -r requirements.txt && python fetch.py     # ffmpeg de gerekli
# fotograflar: refs/01_moon_ocean.jpg, 02_astronaut.jpg, 04_storm_coast.jpg
python depth.py 01_moon_ocean 02_astronaut 04_storm_coast
python render.py astronaut storm space moon_ocean      # out/<sahne>.mp4
python render.py --stills storm 1,6                    # hizli kare kontrolu
```
Her sahne `scenes/` altında ayrı dosyadır. Fotoğraflar, dokular, model ve videolar depoya konmaz (depo herkese açık).
Metin: `senaryo_tr.md`.
