#!/bin/sh
# Bütün Shadowly videolarının güncel halini zip'e ekler/günceller. Zip silinmez.
cd "$(dirname "$0")" && zip -j -u shadowly-videos.zip */shadowly-*.mp4
