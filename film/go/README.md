# Gõ

Phim motion graphics 33 giây về GPT-6.3 Astra, vẽ theo lối tranh sơn mài. Hơn 2.000 năm trước, người ta gõ vào ngôi sao giữa mặt trống đồng. Giờ ta gõ vào một ô trống, và ngôi sao (*astra*, tiếng Latinh) trả lời. Hình và nhạc đều do mã trong thư mục này tạo ra.

Phim không chính thức, không do OpenAI làm hay duyệt.

## Dựng lại

```bash
../setup.sh                                          # thư viện, soundfont, font chữ (Ubuntu/Debian)
../.venv/bin/python music.py out                     # nhạc: out/go.wav
../.venv/bin/python render.py --work work --audio out/go.wav --mbps 20 -o go.mp4
```

Trên máy 4 nhân, bản 1080p60 mất khoảng 9 phút để vẽ và 6 phút để nén. Lần chạy đầu tạo thêm vân vàng lá, vỏ trứng và các trường khoảng cách; những tệp đệm đó nằm ngay trong thư mục này. Sửa một cảnh thì chỉ cần vẽ lại đoạn đó, ví dụ `--only 10.5-12.5`.

Xem nhanh vài khung hình: `../.venv/bin/python xem.py 8.6 17.8 24.0 --k 0 -o xem.png`

## Nhịp

120 BPM, nhịp 12/8: một phách là 30 khung hình, chia ba thành chùm 10 khung. Nhạc và hình cùng đọc bảng nhịp trong `grid.py`, nên đổi mốc ở đó thì cả hai cùng đổi.

| Giây | Cảnh | File |
|---|---|---|
| 0,0 | Chữ GÕ dát vàng rung lên, vành sóng quanh chữ co thành mặt trống đồng | `c1_go.py` |
| 4,5 | Mặt trống, mõ, con dấu, ba phím G-O-X: một khối tự biến hình theo phách | `c2_tuoi.py` |
| 6,5 | Phím duỗi thành ô nhập, câu được gõ từng tiếng, rồi dùi gõ vào nút gửi | `c3_o.py` |
| 8,5 | Lao vào mặt trống tí hon, các vành bung thành quả cầu thiên văn | `c4_sao.py` |
| 10,5 | Ngôi sao thu lại thành dấu chấm của 6.3, lộ ra tên GPT-6.3 ASTRA | `c5_ten.py` |
| 12,5 | NGHE: tên vỡ thành bụi vàng, mỗi nốt nhạc xếp bụi thành một hình Chladni | `c6_nghe.py` |
| 16,5 | NHÌN: trống quay tít, hình khắc cử động, đàn chim bay khỏi mặt trống | `c7_nhin.py` |
| 20,5 | THỨC: mỗi chùm ba là một giờ; trời sáng thì mài lớp then đi, lộ ra màu | `c8_thuc.py` |
| 24,5 | Bức tranh là tấm bình phong bốn cánh; cá chép vượt vũ môn đúng hai cú trống, rồi các cánh lật ra bốn con số và khép lại thành con trỏ | `c9_tubinh.py`, `ca_chep.py` |
| 29,5 | "Đến lượt bạn gõ", phím cuối giáng xuống, trống nổ ra rồi thu về dấu chấm | `c10_ket.py` |

`lac.py` và `lac.cpp` là phần sơn mài: skia chỉ vẽ mỗi điểm thuộc chất liệu nào (vàng lá, son, vỏ trứng, then), phần C++ cộng đèn, vân và nét đắp nổi. `trong.py` là mặt trống, `tranh.py` là bức tranh phong cảnh, `tieude.py` là ba chữ NGHE, NHÌN, THỨC, `chung.py` là đồ dùng chung. Nhạc nằm trong `music.py`, bộ gõ riêng trong `nhaccu_go.py`, còn `../nhaccu.py` là nhạc cụ dùng chung với phim kia.

## Nguồn

- Tính năng và điểm benchmark do OpenAI tự công bố: [bài giới thiệu GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/), [thông số mô hình](https://developers.openai.com/api/docs/models/gpt-6.3-astra).
- Mặt trống trong phim vẽ phỏng theo hoa văn trống Đông Sơn, tham khảo [trống đồng Ngọc Lũ](https://www.vietnamplus.vn/trong-dong-ngoc-lu-bau-vat-ngan-nam-va-bieu-tuong-van-minh-viet-post1147835.vnp); số hình trong từng vành được đổi để chạy hoạt ảnh.
- Font chữ tải từ Google Fonts, giấy phép OFL: Dela Gothic One, Josefin Sans.
