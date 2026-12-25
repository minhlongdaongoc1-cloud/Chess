"""Bảng nhịp chung của nhạc và hình: 120 BPM, nhịp 12/8 (mỗi phách chia ba).

1 phách = 0,5 s = 30 khung; 1 chùm ba = 10 khung; 1 ô nhịp = 2 s. Phim dài đúng 33 s = 1980 khung.
"""
FPS, DUR = 60, 33.0
N = 1980
BEAT, BAR, TRI, T0 = .5, 2.0, 1 / 6, .5


def T(bar, beat=1, tri=1):
    """Thời điểm (giây) của ô nhịp / phách / chùm ba, đếm từ 1."""
    return T0 + (bar - 1) * BAR + (beat - 1) * BEAT + (tri - 1) * TRI


# mốc các cảnh
GO, TRONG, TUOI, O, TRALOI, TEN = T(1), T(2), T(3), T(4), T(5), T(6)
NGHE, NHIN, THUC, TUBINH, GOM, KET = T(7), T(9), T(11), T(14), T(15), T(16)
