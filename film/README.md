# Một chấm. Một nét.

Phim motion graphics 33 giây về Claude Opus 5.6. Cả phim chỉ dùng một chấm và một nét: chúng thành chữ, thành nhạc, thành dấu tiếng Việt, thành code, thành một triệu chấm, rồi quay về dấu chấm hết câu. Hình và nhạc đều do mã trong thư mục này tạo ra.

Phim không chính thức, không do Anthropic làm hay duyệt.

## Dựng lại

```bash
./setup.sh                                   # thư viện, soundfont, font chữ (Ubuntu/Debian)
.venv/bin/python score.py out                # nhạc: out/score.wav
.venv/bin/python render.py --work work --audio out/score.wav -o film.mp4
```

Trên máy 4 nhân, bản 1080p60 mất khoảng 5 phút để vẽ, chưa tính bước nén. Thêm `--scale 2` để ra bản 4K. Sửa một cảnh thì chỉ cần vẽ lại đoạn đó, ví dụ `--only 13.0-16.2`.

Xem nhanh vài khung hình: `.venv/bin/python still.py film 7.6 20.2 24.0 -o still.png`

## Nhịp

150 BPM, một phách là 24 khung hình. Nhạc và hình cùng đọc một bảng nhịp trong `grid.py`, nên đổi mốc ở đó thì cả hai cùng đổi.

| Giây | Cảnh | File |
|---|---|---|
| 0,0 | Chấm nảy trên dây, mỗi lần chạm bật ra một tiếng | `scene_a.py` |
| 3,4 | Dây thành khuông nhạc | `scene_b.py` |
| 6,6 | Sáu thanh tiếng Việt: ma má mà mả mạ mã | `scene_c.py` |
| 9,0 | Viết code | `scene_d.py` |
| 13,0 | 1 đến 1.000.000 chấm (ngữ cảnh 1 triệu token) | `scene_e.py` |
| 15,8 | Năm mức effort | `scene_f.py` |
| 19,4 | Cao trào: OPUS 5.6 và ba điểm benchmark | `scene_g.py`, `ribbon.py` |
| 25,8 | Ngôi sao, tên, câu kết | `scene_h.py` |

`engine.py` là phần vẽ chung (chữ, dây, chấm, máy quay, nhoè chuyển động, hậu kỳ), `px.cpp` là phần xử lý điểm ảnh, `score.py` là nhạc, `nhaccu.py` là nhạc cụ.

Ba phim khác dùng lại phần nhạc cụ và khung render này:

- [Gõ](go/README.md), 33 giây về GPT-6.3 Astra, theo lối tranh sơn mài.
- [Mọc](moc/README.md), 33 giây về Nature's Way và linh thú Poddy, mọi thứ đều phủ lông.
- [Khắc](khac/README.md), 45 giây về Đại học Quốc gia Hà Nội, theo lối tranh khắc gỗ Đông Hồ.

## Nguồn số liệu

Điểm benchmark do Anthropic tự công bố ngày 21.12.2026: [bài giới thiệu Opus 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6), [thông số mô hình](https://platform.claude.com/docs/en/models/opus-5-6/overview).

Font chữ tải từ Google Fonts, giấy phép OFL: Newsreader, Be Vietnam Pro, JetBrains Mono, Archivo, Playfair Display, Alfa Slab One, Big Shoulders Display.
