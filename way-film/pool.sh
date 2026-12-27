#!/bin/bash
# pool.sh <dir> <width> <workers> [f0] [f1] : add render workers. Each one claims the next unfinished 50-frame (1 beat) chunk, so it can be started several times
# and resumed after a stop (remove stale <dir>/*.lock first). Only the module a chunk needs is loaded. a: beats 0-12 + 41-46, b: 12-25 + 46-54, c: 25-41
export LP_NUM_THREADS=1;mkdir -p $1
work(){ for c in $(seq $3 50 $4);do f=$(printf "%s/%04d.mp4" $1 $c);[ -f $f ]&&continue;mkdir $f.lock 2>/dev/null||continue
 m=a;((c>=600))&&m=b;((c>=1250))&&m=c;((c>=2050))&&m=a;((c>=2300))&&m=b;M=$m node render.mjs seg $c $((c+50)) $f $2 0;rmdir $f.lock;done;}
for i in $(seq $3);do work $1 $2 ${4:-0} ${5:-2699}& sleep 1;done;wait
