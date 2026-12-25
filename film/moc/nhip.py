"""Bảng nhịp chung của nhạc và hình: 109,09 BPM, nhịp 4/4.

1 phách = 0,55 s = đúng 33 khung hình; 60 phách = 15 ô nhịp = 33 s = 1980 khung.
"""
FPS, DUR, N = 60, 33.0, 1980
BEAT, BAR, S16 = .55, 2.2, .1375


def T(bar, beat=1, s=1):
    """Giây của ô nhịp / phách / móc kép, đếm từ 1."""
    return (bar - 1) * BAR + (beat - 1) * BEAT + (s - 1) * S16


# mốc
ROI, HAT, CAY, NANG, LONG = T(1, 2), T(2), T(2, 3), T(3), T(3, 3)          # hạt rơi; hạt, cây, nắng, lông mọc
SINH, NHAY1, NAM = T(4), T(5), T(6)                                        # Poddy ra đời; cao trào 1; mọc như nấm
TRAI, DUONG, DONG, GIO, DAY = T(7), T(8), T(9), T(10), T(11)               # trái đất; đường tới Việt Nam; cánh đồng; gió viết chữ; ngọn đồi thức dậy
NHAY2, XU, LOGO, KET = T(12), T(13), T(14), T(15, 4)                       # cao trào 2; xù; logo; hạt rơi vào dấu phẩy
