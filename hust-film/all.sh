#!/bin/bash
# all.sh <dir> <width> <N> <jobs> : resumable parallel render, finished chunks are skipped
mkdir -p $1; seq 0 40 2399 | xargs -P $4 -I{} bash -c 'f=$(printf "%s/%04d.mp4" '$1' {}); [ -f $f ] || node render.mjs seg {} $(({}+40)) $f '$2' '$3' >/dev/null'
