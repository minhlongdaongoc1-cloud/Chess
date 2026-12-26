#!/bin/bash
# master.sh <chunk dir> <out.mp4> : joins the rendered chunks with score.wav into the delivery file (H.264 High, bt709, AAC 320k)
set -e; ls $1/*.mp4 | grep -v part | sed "s|^|file '$PWD/|;s|$|'|" > $1/list.txt
ffmpeg -y -v error -f concat -safe 0 -i $1/list.txt -i score.wav -c:v libx264 -preset medium -profile:v high -crf ${CRF:-17} -maxrate 24M -bufsize 36M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -vf "scale=out_color_matrix=bt709:out_range=tv" -r 60 -c:a aac -b:a 320k -movflags +faststart -t 45 $2
