#!/bin/sh
# Zip'lerde her videonun yalnız EN GÜNCEL hali bulunur (final/). Zip dosyası silinmez, içeriği eşitlenir (-FS).
cd "$(dirname "$0")" && zip -j -q -FS shadowly-videos.zip final/shadowly-final-*.mp4 && zip -j -q -FS shadowly-yayin.zip final/shadowly-final-*.mp4
