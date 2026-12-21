#!/bin/bash
# look.sh "s01 s02" [fractions] [pct] [spp]: a few frames of some shots, two at a time, on one sheet each
S=${SCRATCH:?}; export FILM_CACHE=$S/cache FILM_TEX=$S/tex; cd "$(dirname "$0")"
for s in $1; do rm -rf $S/look/$s; echo $s; done | xargs -P 2 -I{} sh -c "timeout 560 $S/bl/venv/bin/python render.py {} $S/look/{} --frames ${2:-0.05,0.5,0.95} --pct ${3:-34} --spp ${4:-6} 2>&1 | grep -v CUEW | grep '^s[0-9]\|Error\|line ' | tail -8"
for s in $1; do ffmpeg -loglevel error -y -pattern_type glob -i "$S/look/$s/0*.png" -vf "tile=${5:-3}x1:padding=6" -pix_fmt rgb24 -frames:v 1 $S/look/$s.png; done
