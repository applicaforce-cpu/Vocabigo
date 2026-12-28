#!/usr/bin/env bash
# Kullanım: ./make.sh [proje.json]   (Gerekenler: Python 3.10+, ffmpeg; Linux'ta libegl1 libegl-mesa0)
set -e
cd "$(dirname "$0")"
CFG="${1:-projects/world-one-country/poc.json}"
pip install -q -r requirements.txt
python -m tools.fetch_assets
case "$CFG" in */film.json) P=$(dirname "$CFG"); python -m engine.narrate "$P"; python "$P/storyboard.py";; esac
python -m engine.audio "$CFG"
python -m engine.render "$CFG"
