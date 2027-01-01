# MỞ: phim giới thiệu Trường Quốc tế – ĐHQGHN

Phim đồ họa chuyển động phong cách anime, dài đúng 45,0 giây, 1920×1080, 60 khung hình/giây, có nhạc.
Bản xem ngay: [`MO_VNU-IS_45s_1080p60.mp4`](MO_VNU-IS_45s_1080p60.mp4).

Toàn bộ hình ảnh được vẽ bằng mã (Three.js, WebGL2, Canvas 2D). Không dùng mẫu có sẵn, không dùng ảnh hay video tạo bằng AI.

## Ý tưởng

Một vòng tròn không khép lại. Con ngươi mở ra bầu trời, mặt trống trường hóa trống đồng, quả địa cầu lặn xuống thành mặt trăng, chữ **Ở** trong "MỞ" là cánh cửa dẫn từ thế giới này sang thế giới khác. Mỗi lần chuyển cảnh, vòng tròn cũ trở thành cánh cửa của cảnh sau.

## Nhân vật

Cô sinh viên là một mô hình 3D viết bằng mã trong `film/src/g3/`, tô bóng kiểu anime, dùng chung cho mọi cảnh có cô nên lúc nào cũng là cùng một người. Riêng cận cảnh con mắt mở đầu (`scenes/eye.js`) được vẽ 2D theo đúng khuôn mắt của mô hình.

| Tệp | Việc |
|---|---|
| `face.js`, `head.js` | Khuôn mặt (mắt, mày, miệng, má) được mã vẽ riêng cho từng khung hình rồi áp lên đầu 3D |
| `hair.js`, `body.js` | Tóc, nơ vàng, thân người, áo dài, giày, dùi trống |
| `actor.js`, `props.js` | Ghép các phần thành cô bé; trống trường |
| `rig.js`, `moves.js`, `shore.js`, `cameo.js` | Khung xương và động tác: chạy, bật nhảy, đánh trống, đón trăng, quay lại cười, vẫy tay |
| `sim.js` | Mô phỏng vải và tóc: tà áo, ống quần, tóc, dải nơ tự bay theo chuyển động |
| `toon.js` | Tô bóng hai mảng màu, nét mực viền, và chế độ trang in cho cảnh manga |

Muốn đổi dáng: sửa các tư thế trong `moves.js` (chạy, nhảy) hoặc `shore.js` (hồ trăng, nụ cười). Mỗi dòng là một tư thế, góc khớp tính bằng độ.

## Phim theo nhịp nhạc

160 nhịp/phút, 30 ô nhịp, mỗi ô 1,5 giây. Mọi điểm cắt đều rơi đúng phách.

| Giây | Cảnh | Âm nhạc |
|---|---|---|
| 0–6 | Mở mắt, 06:00 Hà Nội; đàn chim Lạc lướt qua tròng mắt; con ngươi mở ra bầu trời | Mở đầu, dồn dần |
| 6–9 | Bay cùng chim Lạc qua mây tới nhà HT1, Hòa Lạc | Điệp khúc 1 |
| 9–12 | Chạy tới trống trường, ba tiếng TÙNG! | Ngắt nhịp |
| 12–15 | Mặt trống hóa trống đồng, tên trường nổi lên | Cao trào |
| 15–17,6 | HỌC TẬP: trang manga, 30 chương trình đào tạo | Đoạn dồn |
| 17,6–24 | SÁNG TẠO CÙNG THẾ GIỚI: 7.500 hạt sáng đổi hình theo phách | Drop |
| 24–30 | Hồ trăng, 7.500 sinh viên, học viên; một ngôi sao rơi xuống làm dấu chấm của con số | Khoảng lặng, đàn bầu |
| 30–31,6 | Bình minh, nụ cười | Dựng lại |
| 31,6–36 | MỞ SÁCH, MỞ CỬA, MỞ LÒNG, MỞ LỐI, MỞ THẾ GIỚI | Điệp khúc 2 |
| 36–39 | TRƯỜNG QUỐC TẾ dựng lên giữa biển mây | Đỉnh |
| 39–41,6 | Khẩu hiệu, mỗi phách một chữ | Kết |
| 41,6–45 | Logo, khẩu hiệu, is.vnu.edu.vn | Vang |

## Dựng lại phim

Cần Node, FFmpeg, Playwright (Chromium), Python (`numpy scipy numba soundfile pedalboard opencv-python`), `fluidsynth` và gói `fluid-soundfont-gm`.

```bash
npm install
python3 tools/gen_noise.py film/assets/gen/noise96.bin   # nhiễu 3D cho mây
export NODE_PATH=$(npm root -g)                          # nơi cài Playwright

node tools/still.mjs xem.jpg 13.4 26.4 38.3 c=3 w=640    # xem thử vài thời điểm
node tools/render.mjs from=0 to=45 workers=4             # 2.700 khung, khoảng một giờ với 4 nhân
bash tools/encode.sh                                     # ghép hình với nhạc: bản nhẹ, khoảng 50 MB
bash tools/encode.sh out/ban_goc.mp4 19                  # bản chất lượng cao, giữ hạt phim, để đăng tải
```

Muốn sửa một đoạn: chỉnh cảnh trong `film/src/scenes/`, chạy lại riêng đoạn đó (ví dụ `node tools/render.mjs only=0-6,23-24`), rồi `encode.sh`.

Nhạc nằm sẵn ở `audio/mo_theme.flac`. Muốn tạo lại từ đầu:

```bash
cd audio
python3 compose.py /tmp/stems && python3 sfx.py /tmp/stems && python3 mix.py /tmp/stems /tmp/mix.wav
python3 analyze.py /tmp/stems /tmp/mix.wav ../film/assets/env.json   # đường bao âm thanh cho hình
```

## Nguồn số liệu

- [Sứ mệnh, tầm nhìn, giá trị cốt lõi và khẩu hiệu hành động](https://www.is.vnu.edu.vn/gioithieu/su-menh-tam-nhin-gia-tri-cot-loi-va-khau-hieu-hanh-dong/): khẩu hiệu "Học tập và sáng tạo cùng thế giới".
- [Sơ lược về Trường Quốc tế](https://www.is.vnu.edu.vn/gioithieu/so-luoc-ve-tqt/): 30 chương trình đào tạo (17 đại học, 11 thạc sĩ, 2 tiến sĩ), 7.500 sinh viên và học viên, gần 60 đối tác, hơn 1.300 công bố quốc tế thuộc WoS và Scopus từ năm 2015.
- [Logo mới của Trường Quốc tế](https://en.vnu.edu.vn/vnu-international-school-announces-its-new-logo-post30717.html): màu và ý nghĩa logo.

Nên kiểm tra lại số liệu với Trường trước khi đăng, vì các con số thay đổi theo năm học.

## Bản quyền

- Logo thuộc Trường Quốc tế – ĐHQGHN, dùng nguyên bản, không chỉnh sửa. Đây không phải ấn phẩm chính thức của Trường: cần được Trường đồng ý trước khi dùng cho truyền thông chính thức.
- Nhạc và hiệu ứng âm thanh: sáng tác riêng cho phim bằng mã trong `audio/`. Một số nhạc cụ dùng bộ tiếng FluidR3 GM của Frank Wen (giấy phép MIT).
- Phông chữ, giấy phép [SIL Open Font License 1.1](https://openfontlicense.org): Dela Gothic One, Be Vietnam Pro, Barlow Condensed, Anton, Potta One. Thông tin tác giả nằm trong từng tệp phông.
- Bản đồ: Natural Earth, phạm vi công cộng.
