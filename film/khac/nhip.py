"""Bảng nhịp chung của nhạc và hình: mỗi phách là một năm.

22 khung hình một phách (60 khung/giây) = 163,64 BPM. Phách k là năm 1906 + k, k = 0..120.
Phách 120 = khung 2640 = 44 s; còn 60 khung để ngân. Cả phim 2700 khung = 45 s.
Các mốc rơi đúng vào năm thật, nên khúc thức do lịch sử viết sẵn: 1945 đến sớm một phách so với ô nhịp,
1992 là phách lặng trước cú rơi 1993, và 8 ô nhịp cuối khép ở 2026.
"""
FPS, KH, N = 60, 22, 2700
DUR, BEAT = N / FPS, KH / FPS
BAR = 4 * BEAT
NAM0, NHAT = 1906, 120


def P(k):
    """Giây của phách k."""
    return k * BEAT


def nam(n):
    """Phách của năm n."""
    return n - NAM0


DD, QGVN, TH, RUNG, LANG, HN, NAY = map(nam, (1906, 1945, 1956, 1965, 1992, 1993, 2026))

# lá cờ của 12 trường, cắm đúng năm thành lập (Ngoại ngữ: năm vào ĐHQGHN)
CO = [(1993, "NGOẠI NGỮ"), (1995, "KHOA HỌC TỰ NHIÊN"), (1995, "KHOA HỌC XÃ HỘI VÀ NHÂN VĂN"), (2004, "CÔNG NGHỆ"), (2007, "KINH TẾ"),
      (2009, "GIÁO DỤC"), (2014, "VIỆT NHẬT"), (2020, "Y DƯỢC"), (2021, "QUỐC TẾ"), (2021, "QUẢN TRỊ VÀ KINH DOANH"), (2022, "LUẬT"),
      (2024, "KHOA HỌC LIÊN NGÀNH VÀ NGHỆ THUẬT")]
