"""Model ve dokulari indirir (depoya girmez). Fotograflar refs/ klasorune elle konur."""
import urllib.request
from pathlib import Path
R = Path(__file__).parent
T = "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/"
K = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
F = {**{f"models/{n}": K + n for n in ("kokoro-v1.0.onnx", "voices-v1.0.bin")},
     "models/depth.onnx": "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx",
     **{f"assets/{n}": T + n for n in ("moon_1024.jpg", "earth_atmos_2048.jpg", "earth_lights_2048.png", "earth_clouds_1024.png")}}
for p, u in F.items():
    (R / p).parent.mkdir(exist_ok=True)
    if not (R / p).exists():
        urllib.request.urlretrieve(u, R / p)
