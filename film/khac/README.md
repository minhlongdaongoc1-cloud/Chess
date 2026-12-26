# Khắc

Phim motion graphics 45 giây về Đại học Quốc gia Hà Nội, theo lối tranh khắc gỗ Đông Hồ. Một tiếng trống là một năm: từ 1906 tới 2026 có đúng 120 phách, và viền tranh được khắc thêm một vạch ở mỗi phách. Mọi thứ trong phim đều hiện ra bằng cách *được in*: rơi từ phía người xem, chạm giấy đúng phách, mực ướt loáng lên rồi khô.

Phim không chính thức, không do Đại học Quốc gia Hà Nội làm hay duyệt, và không dùng logo của trường.

## Dựng lại

```bash
../setup.sh                                                          # thư viện, soundfont, font chữ, giọng đọc (Ubuntu/Debian)
PIPER_VI=../moc/giong/vi_VN-vais1000-medium.onnx NHAC_KHO=out/kho ../.venv/bin/python music.py out      # nhạc: out/khac.wav
../.venv/bin/python render.py --work work --audio out/khac.wav --mbps 16 --x264 chroma-qp-offset=-4:no-dct-decimate=1 -o khac.mp4
```

Trên máy 4 nhân, tám phách mở đầu (3D) mất khoảng 35 phút để dựng, phần còn lại khoảng 15 phút. Sửa một cảnh thì chỉ cần vẽ lại đoạn đó, ví dụ `--only 33.7-35.2`.

## Nhịp

163,64 BPM: một phách là 22 khung hình, phách 120 rơi đúng giây 44, một giây cuối để ngân. Bảng nhịp đầy đủ ở [KICHBAN.md](KICHBAN.md), nhạc và hình cùng đọc `nhip.py`.

| Giây | Năm | Cảnh | File |
|---|---|---|---|
| 0,0 | 1906 | Đục ba nhát lên viền ván, úp giấy dó, xoa hai lượt, bóc tờ tranh lên ống kính (3D) | `mo_dau.py`, `go3d.cpp` |
| 2,9 | 1914 | 1906, bốn bản màu son, hoè, chàm, than; lớp học Thầy đồ Cóc; toà 19 Lê Thánh Tông mọc từng tầng | `canh1.py` |
| 14,3 | 1945 | Chữ co giãn theo trống trên giấy hồng điều; 1956; chui vào lòng mực đen | `canh2.py` |
| 21,6 | 1965 | Ván đêm: lớp học trong rừng, ngọn đèn hoá trăng, trăng đổ thành thác, cá chép vượt Vũ Môn, một phách lặng | `canh3.py` |
| 31,9 | 1993 | Qua cổng hoá rồng, tên trường, đám rước, lớp học thời nay, Hoà Lạc, tờ tranh cuối | `canh4.py` |

## Bên trong

- `may_in.py`, `may_in.cpp`: máy in. Hình được vẽ thành mã mực rồi in lên giấy điệp có thớ, vỏ sò lấp lánh, mực mới còn ướt; cảnh đêm thì ngược lại, khắc sáng vào ván đen. Máy quay lao nhanh thì đốm mực, thớ giấy và thớ gỗ nhoè theo (`giay_nhoe` trong `chung.py`).
- `long_ngu.py`: cá chép và con rồng 120 vây. `toa_nha.py`: toà 19 Lê Thánh Tông. `do_vat.py`: đạo cụ, cờ, mây, triện. `vien_khac.py`: viền 120 vạch.
- `tach_muc.py`, `cat_tranh.py`: tách bản quét tranh cổ thành từng bản màu véc-tơ, rồi cắt mỗi chú cóc thành một con rối có khớp (`coc.py`). Kết quả nằm trong `tranh_co.npz`.
- `music.py`, `nhaccu_khac.py`: nhạc. Nét chính là sáu dấu thanh của "Đại học Quốc gia Hà Nội" (nặng nặng, sắc ngang, huyền nặng: rê rê, la son, mi rê). Đàn bầu nói lần đầu, đàn nguyệt lấy làm câu đàn, cả dàn hô ở 1998, rồi lên giọng mi cho tám phách cuối.

## Nguồn

- 16.5.1906, 1945, 1956, 1993: [sách giới thiệu ĐHQGHN 2026](https://cdnportal.vnu.edu.vn/data/0/documents/2026/06/04/upload_9/vnu-brochure-s.pdf). Lễ kỷ niệm 120 năm: [VietNamNet](https://vietnamnet.vn/le-ky-niem-120-nam-ngay-truyen-thong-dai-hoc-quoc-gia-ha-noi-2516386.html).
- Năm ghi trên cờ (năm thành lập trường hoặc khoa; riêng Ngoại ngữ là năm vào ĐHQGHN): [sách giới thiệu ĐHQGHN 2012](https://files.vnu.edu.vn/data/upload/2012/09/13583/Sach%20gioi%20thieu%20DHQGHN%202012.pdf), [Kinh tế](https://congthongtin.ueb.edu.vn/enNewdetail/44/ThongBao/39591/quyet-dinh-thanh-lap-truong-đai-hoc-kinh-te-thuoc-đai-hoc-quoc-gia-ha-noi.htm), [Việt Nhật](https://luatvietnam.vn/giao-duc/quyet-dinh-1186-qd-ttg-thu-tuong-chinh-phu-88248-d1.html), [Y Dược](https://nhandan.vn/thanh-lap-truong-dai-hoc-y-duoc-thuoc-dai-hoc-quoc-gia-ha-noi-post622180.html), [Quốc tế, Quản trị và Kinh doanh](https://giaoduc.net.vn/dhqghn-thanh-lap-truong-quoc-te-truong-quan-tri-va-kinh-doanh-post222797.gd), [Luật](https://daibieunhandan.vn/thanh-lap-truong-dh-luat-thuoc-dai-hoc-quoc-gia-ha-noi-10293763.html), [Khoa học liên ngành và Nghệ thuật](https://daibieunhandan.vn/dai-hoc-quoc-gia-ha-noi-co-them-truong-khoa-hoc-lien-nganh-va-nghe-thuat-10330158.html).
- Lớp học trong rừng: Trường Đại học Tổng hợp Hà Nội sơ tán lên Thái Nguyên từ 1965, theo [Nhân Dân](https://nhandan.vn/ocop/dia-chi-gan-bo-voi-sinh-vien-ngu-van-khoa-8-post821064.html). Ngọn đèn là hình ảnh nghệ thuật.
- Tranh gốc "Thầy đồ Cóc" (Lão oa giảng độc): tranh dân gian Đông Hồ, phạm vi công cộng, bản quét trên [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Grenouilles2.jpg). Cách in mỗi màu một ván: [Wikipedia](https://en.wikipedia.org/wiki/%C4%90%C3%B4ng_H%E1%BB%93_painting).
- Mặt trống đồng mọc sau tháp: sao mười bốn cánh như trống Ngọc Lũ ([Wikipedia](https://en.wikipedia.org/wiki/Bronze_drum)); cóc vốn là tượng ở mép mặt một nhóm trống Đông Sơn ([Wikipedia](https://en.wikipedia.org/wiki/Dong_Son_drum)). Hoa văn vẽ lại tự do, không chép riêng chiếc nào.
- Tiếng hô là giọng tổng hợp: [Piper vais1000](https://huggingface.co/rhasspy/piper-voices), học từ bộ [VAIS-1000](https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus), giấy phép CC BY 4.0, đã biến đổi cao độ và nhân thành đám đông.
- Soundfont [MuseScore General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) (MIT). Font chữ [Protest Strike](https://fonts.google.com/specimen/Protest+Strike), giấy phép OFL.
