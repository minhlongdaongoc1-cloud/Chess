#!/bin/bash
# all.sh <dir> <width> <N> <jobs> : resumable parallel render of all 2700 frames, finished chunks are skipped
[ $4 -ge 4 ] && export LP_NUM_THREADS=1
mkdir -p $1; seq 0 30 2699 | xargs -P $4 -I{} bash -c 'f=$(printf "%s/%04d.mp4" '$1' {}); [ -f $f ] || node render.mjs seg {} $(({}+30)) $f '$2' '$3
