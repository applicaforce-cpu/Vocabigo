# What If Earth Stopped Spinning? (documentary)

```
pip install numpy scipy pillow moderngl glcontext soundfile kokoro-onnx bpy   # ffmpeg + libegl1 also needed
python tools/fetch_assets.py          # NASA imagery and terrain (not committed)
python tools/ocean_model.py           # sea redistribution table
python -m engine.narrate .            # narration, timing, subtitles (Kokoro files in models/)
python storyboard.py                  # film.json: every shot and label
bash tools/render_blender.sh          # path-traced shots (hours on CPU, resumable)
python -m sound.soundtrack            # original sound design + mix
python -m engine.render film.json     # renders/earth-stopped-vN.mp4 + quality check
```
Editable scenes: `scenes/`. Script, sources, endings, titles: `docs/`. Videos are versioned, never overwritten.

Models in `models/`: `kokoro.onnx` (onnx/model.onnx) and `voices.bin.npz` built from `voices/bm_george.bin`
of huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX.
