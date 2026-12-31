#!/usr/bin/env bash
# Joins the rendered chunks with the soundtrack.
#   tools/encode.sh [out.mp4] [8600k = light file, two passes | 19 = master, constant quality] [segment dir] [soundtrack]
# The light file has its film grain averaged out over seven frames first: bits spent on noise would otherwise show up as
# blocks in the dark blue gradients. The master keeps the grain.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-MO_VNU-IS_45s_1080p60.mp4}; RATE=${2:-8600k}; SEG=${3:-out/seg}; SND=${4:-audio/mo_theme.flac}
mkdir -p out "$(dirname "$OUT")"; LIST=out/list-$$.txt; P=out/2pass-$$; trap 'rm -f "$LIST" "$P"*' EXIT; : > "$LIST"
for f in "$SEG"/s[0-9]*.mkv; do case $f in *.part.mkv) ;; *) echo "file '$(realpath "$f")'" >> "$LIST" ;; esac; done
N=$(wc -l < "$LIST"); [ "$N" -gt 0 ] || { echo "no chunks in $SEG: run tools/render.mjs first" >&2; exit 1; }
V=(-map 0:v -c:v libx264 -profile:v high -level 4.2 -preset "${PRESET:-slow}" -pix_fmt yuv420p -g 60 -bf 3 -aq-mode 3 -aq-strength 1.4
   -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv)
A=(-map 1:a -c:a aac -b:a 320k -ar 48000)
IN=(-f concat -safe 0 -i "$LIST" -i "$SND")
case $RATE in
  *k) V+=(-vf "atadenoise=0a=0.03:0b=0.06:1a=0.03:1b=0.06:2a=0.03:2b=0.06:s=7" -b:v "$RATE" -maxrate 24M -bufsize 32M -passlogfile "$P")
      ffmpeg -y -v error -stats "${IN[@]}" "${V[@]}" -pass 1 -an -f null /dev/null
      ffmpeg -y -v error -stats "${IN[@]}" "${V[@]}" -pass 2 "${A[@]}" -t 45 -movflags +faststart "$OUT" ;;
  *)  ffmpeg -y -v error -stats "${IN[@]}" "${V[@]}" -crf "$RATE" -maxrate 50M -bufsize 60M "${A[@]}" -t 45 -movflags +faststart "$OUT" ;;
esac
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=nw=1 "$OUT"
