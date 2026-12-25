#!/usr/bin/env bash
# Chuẩn bị máy (Ubuntu/Debian): thư viện, soundfont, phần C++ và bộ chữ. Chạy một lần.
set -euo pipefail
cd "$(dirname "$0")"

sudo=; [ "$(id -u)" = 0 ] || sudo=sudo
$sudo apt-get install -y -q ffmpeg fluidsynth musescore-general-soundfont-lossless libegl1 libgl1 g++ python3-venv
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy numba opencv-python-headless skia-python==144.1 uharfbuzz soundfile mido pedalboard pyloudnorm
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC px.cpp -o px.so
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC go/lac.cpp -o go/liblac.so

mkdir -p fonts
get() { # tên file, truy vấn Google Fonts (tất cả theo giấy phép OFL)
  [ -s "fonts/$1.ttf" ] && return
  local u
  u=$(curl -fsS -m 30 "https://fonts.googleapis.com/css2?family=$2" | grep -o 'https://[^)]*' | head -1)
  curl -fsS -m 60 -o "fonts/$1.ttf" "$u"
}
get NewsreaderD-600    "Newsreader:opsz,wght@72,600"
get NewsreaderD-700    "Newsreader:opsz,wght@72,700"
get BeVietnam-500      "Be+Vietnam+Pro:wght@500"
get BeVietnam-600      "Be+Vietnam+Pro:wght@600"
get BeVietnam-800      "Be+Vietnam+Pro:wght@800"
get JBMono-500         "JetBrains+Mono:wght@500"
get JBMono-800         "JetBrains+Mono:wght@800"
get Archivo-w100-d125  "Archivo:wdth,wght@125,100"
get Archivo-w900-d125  "Archivo:wdth,wght@125,900"
get PlayfairI-900      "Playfair+Display:ital,wght@1,900"
get AlfaSlab           "Alfa+Slab+One"
get BigShoulders-900   "Big+Shoulders+Display:wght@900"
get Dela               "Dela+Gothic+One"
get Josefin-700        "Josefin+Sans:wght@700"
ls fonts/*.ttf | wc -l
