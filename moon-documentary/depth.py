"""Depth Anything V2 Small (Apache-2.0) ile derinlik haritasi (yakin = parlak)."""
import sys, numpy as np, onnxruntime as ort
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).parent
s = ort.InferenceSession(str(ROOT / "models/depth.onnx"), providers=["CPUExecutionProvider"])
for name in sys.argv[1:]:
    im = Image.open(ROOT / f"refs/{name}.jpg").convert("RGB")
    W = 1036; H = round(W * im.height / im.width / 14) * 14
    x = (np.asarray(im.resize((W, H), Image.BICUBIC), np.float32) / 255 - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    d = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("f4")})[0][0]
    d = ((d - d.min()) / np.ptp(d) * 255).astype(np.uint8)
    Image.fromarray(d).resize(im.size, Image.BICUBIC).save(ROOT / f"assets/{name}.depth.png")
    print(name, "ok")
