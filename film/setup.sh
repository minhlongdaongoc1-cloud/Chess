#!/usr/bin/env bash
# Chuẩn bị máy (Ubuntu/Debian): thư viện, soundfont, phần C++ và bộ chữ. Chạy một lần.
set -euo pipefail
cd "$(dirname "$0")"

sudo=; [ "$(id -u)" = 0 ] || sudo=sudo
$sudo apt-get install -y -q ffmpeg fluidsynth musescore-general-soundfont-lossless libegl1 libgl1 g++ libembree-dev python3-venv
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy numba opencv-python-headless skia-python==144.1 uharfbuzz soundfile mido pedalboard pyloudnorm scikit-image pyworld 'piper-tts[alignment]'
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC px.cpp -o px.so
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC go/lac.cpp -o go/liblac.so
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC moc/long.cpp -o moc/liblong.so
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC khac/may_in.cpp -o khac/libmayin.so
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC khac/go3d.cpp -o khac/libgo3d.so -lembree4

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
get Bricolage-800      "Bricolage+Grotesque:opsz,wdth,wght@96,100,800"
get Bricolage-600      "Bricolage+Grotesque:opsz,wdth,wght@24,100,600"
get Protest            "Protest+Strike"
ls fonts/*.ttf | wc -l

# Giọng đọc (Piper vais1000, CC BY 4.0) cho "Mọc" và "Khắc", logo cho "Mọc" lấy từ trang của hãng; không để trong kho mã
mkdir -p moc/giong moc/logo
tai() { [ -s "$1" ] || curl -fsSL -m 180 -o "$1" "$2"; }
for d in onnx onnx.json; do
  tai "moc/giong/vi_VN-vais1000-medium.$d" "https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vais1000/medium/vi_VN-vais1000-medium.$d"
done
tai moc/logo/chu.png "https://www.naturesway.com.au/media/wysiwyg/naturesway/2026/naturesway-footer-logo.png"
tai moc/logo/bia.jpg "https://natureswayvietnam.vn/images/banners/original/natures-way-1676026095.jpg"
.venv/bin/python -c "import cv2; cv2.imwrite('moc/logo/bieu_tuong.png', cv2.imread('moc/logo/bia.jpg')[36:216, 1088:1562])"
