"""Phim "Khắc": chọn cảnh theo phách và in từng khung."""
from may_in import May
from nhip import KH


class Phim:
    def __init__(s, scale=1.0):
        s.M = May(int(round(1920 * scale)), int(round(1080 * scale)))

    def frame(s, f):
        b = f / KH
        import canh1
        import canh2
        import canh3
        import canh4
        if b < 8:
            import mo_dau
            return mo_dau.khung(s.M, f)
        if b < 39:
            return canh1.khung(s.M, f)
        if b < 59:
            return canh2.khung(s.M, f)
        if b < 87:
            return canh3.khung(s.M, f, lambda f: canh4.ngay(s.M, f))
        return canh4.khung(s.M, f)
