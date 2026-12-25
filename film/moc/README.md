# Mọc

Phim motion graphics 33 giây về Nature's Way và linh thú Poddy. Cả phim xoay quanh một động từ: hạt mọc, cây mọc, nắng mọc, lông mọc. Mọi thứ trong phim đều phủ lông, từ con chữ, trái đất, ruộng lúa cho tới logo. Hạt giống rơi ở khung hình đầu cũng là dấu nặng của chữ MỌC, và ở phách cuối nó rơi vào đúng chỗ dấu phẩy của *Nature's*.

Phim không chính thức, không do Nature's Way làm hay duyệt. Tên, logo và linh thú thuộc về hãng.

## Dựng lại

```bash
../setup.sh                                                          # thư viện, soundfont, font chữ, giọng đọc, logo (Ubuntu/Debian)
NHAC_KHO=out/kho ../.venv/bin/python music.py out                    # nhạc: out/moc.wav, và khẩu hình giong.npz
../.venv/bin/python render.py --work work --audio out/moc.wav --mbps 21 --x264 chroma-qp-offset=-4:no-dct-decimate=1 -o moc.mp4
```

Trên máy 4 nhân, bản 1080p60 mất khoảng một giờ để vẽ và 6 phút để nén. Sửa một cảnh thì chỉ cần vẽ lại đoạn đó, ví dụ `--only 26.4-27.5`.

Xem nhanh vài khung hình: `../.venv/bin/python xem.py -s .5 -o xem.png 2.9 8.6 26.5`

Mỗi lần chạy, giọng Piper đọc một khác. `music.py` giữ lại bản đọc đầu tiên trong `NHAC_KHO` và ghi khẩu hình vào `giong.npz`; đổi bản đọc thì vẽ lại từ giây 27,5.

## Nhịp

109,09 BPM, nhịp 4/4: một phách là 33 khung hình, 15 ô nhịp vừa đúng 33 giây. Nhạc và hình cùng đọc bảng nhịp trong `nhip.py`.

| Giây | Cảnh | File |
|---|---|---|
| 0,0 | Hạt rơi, một con gì đó đào tới ngửi rồi hất nó lên. M, O, C đội đất trồi ra, hoá cỏ, hoá nắng, mọc lông; chữ O tỉnh dậy thành Poddy | `canh_a.py` |
| 8,8 | P-O-D-D-Y: từng chữ hất Poddy lên trời. Mỗi cú giậm chân lại mọc thêm một đám Poddy con | `canh_b.py` |
| 13,2 | Poddy cuộn tròn thành trái đất phủ lông: Úc, 1972, hơn 40 quốc gia, rồi Việt Nam | `canh_c.py` |
| 17,6 | Gió viết lên ruộng lúa nghĩa của cái tên: "cách của thiên nhiên". Quả đồi ngáy, rồi mở mắt | `canh_d.py` |
| 24,2 | Poddy khổng lồ giũ lông như chó ướt, giũ sạch cả lông. Nhạc tắt. "MỌC!" | `canh_e.py` |
| 27,5 | Chữ cuộn thành mặt trời, cái cây mọc ra logo, Poddy đọc câu khuyến cáo, hạt rơi vào dấu phẩy | `canh_f.py` |

## Bên trong

- `long.cpp`, `long.py`: bộ dựng lông viết riêng cho phim. Mỗi sợi là một đường cong có gốc, ngọn, độ quăn và màu; bóng đổ qua lưới mật độ; mỗi khung hình gộp nhiều thời điểm để nhoè chuyển động.
- `poddy.py`, `poddy_khoi.py`: thân lông và các khối đặc của Poddy (mắt, miệng, lưỡi, vương miện, túi).
- `hinh.py`, `bieu_tuong.py`, `logo.py`: chữ, cỏ, hoa, hạt giống và logo bằng lông. `chu.py` là chữ phẳng, `dong.py` là lò xo và đường cong chuyển động.
- `music.py`, `nhaccu_moc.py`: nhạc funk có đàn môi, còi trượt, t'rưng, sáo trúc. `giong_noi.py` tách giọng đọc ra để hát đúng nốt, nhân thành cả bầy Poddy con và đọc câu khuyến cáo.
- `ban_do.py` vẽ `dat.png`, bản đồ dùng cho trái đất lông. Bản đồ chỉ tô riêng Úc và Việt Nam, có Hoàng Sa và Trường Sa.

## Nguồn

- Năm 1972, hơn 40 quốc gia: [Nature's Way Australia](https://www.naturesway.com.au/about-us). Tên Poddy: [Kids Smart](https://www.naturesway.com.au/brands/kids-smart).
- Logo: [naturesway.com.au](https://www.naturesway.com.au) và [natureswayvietnam.vn](https://natureswayvietnam.vn/ve-chung-toi-st1). `setup.sh` tải về máy, không để trong kho mã.
- Câu khuyến cáo và việc phải đọc thành tiếng: [Nghị định 342/2025/NĐ-CP](https://luatvietnam.vn/linh-vuc-khac/yeu-cau-bat-buoc-doi-voi-noi-dung-quang-cao-tu-15-2-2026-883-106300-article.html).
- Giọng nói là giọng tổng hợp: [Piper vais1000](https://huggingface.co/rhasspy/piper-voices), học từ bộ [VAIS-1000](https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus), giấy phép CC BY 4.0, đã biến đổi cao độ và âm sắc.
- Bản đồ: [world-atlas](https://www.npmjs.com/package/world-atlas) (Natural Earth, phạm vi công cộng).
- Font chữ Bricolage Grotesque tải từ Google Fonts, giấy phép OFL.
