#!/usr/bin/env bash
# Tek komut: ses + görüntü. Gerekenler: Python 3.10+, ffmpeg (Linux'ta ayrıca libegl1, libegl-mesa0)
set -e
cd "$(dirname "$0")"
pip install -q -r requirements.txt
python -m engine.audio config/poc.json
python -m engine.render config/poc.json
