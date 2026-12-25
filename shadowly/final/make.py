"""Yayın dosyaları: her videonun güncel render'ı (final/videos.json) + tek aile kapanış kartları.
Kullanım (shadowly/ içinde): python3 final/make.py"""
import json, shutil
for folder in json.load(open("final/videos.json")):
    name = folder.rsplit("-v", 1)[0] if folder.rsplit("-v", 1)[-1].isdigit() else folder
    shutil.copy(f"{folder}/shadowly-{folder}.mp4", f"final/shadowly-final-{name}.mp4")
exec(open("final/unify.py").read())
exec(open("final/tail.py").read())
