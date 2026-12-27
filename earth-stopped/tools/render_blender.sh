#!/usr/bin/env bash
# Renders every Blender shot; existing frames are skipped, so it is safe to restart.
cd "$(dirname "$0")/.."
for s in "morning 12" "storm 12" "surge 12" "settlement 10" "ruins 10"; do
  set -- $s
  python scenes/blender_city.py $1 --fps $2 --res 1280x720 --samples 5 | grep --line-buffered FRAME
done
echo ALL_DONE
