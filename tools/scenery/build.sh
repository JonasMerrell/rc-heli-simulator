#!/bin/sh
# Rebuilds assets/sites. Needs Blender 4.2, an NVIDIA GPU and Python with numpy and Pillow; takes about 20 minutes.
# usage: SRC=<download folder> OUT=<work folder> tools/scenery/build.sh
set -e
cd "$(dirname "$0")"; export SRC OUT; mkdir -p "$SRC" "$OUT/raw"
python3 fetch.py
blender -b -P sky.py; blender -b -P lawn.py
blender -b -P trees.py -- broad light old bush_a bush_b
# sky.py and lawn.py must come first, and every change to trees.py needs the sites again: they share the collision shapes.
for site in field garden hangar; do blender -b -P sites.py -- $site; done
blender -b -P greens.py; blender -b -P park/build.py
blender -b -P exr.py; python3 pack.py; python3 park/pack.py
