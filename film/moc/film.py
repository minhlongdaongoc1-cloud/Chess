"""Cả phim: chọn cảnh theo thời điểm, dựng, chỉnh màu, đặt chữ."""
import importlib

import numpy as np

import chu
from long import bloom, grade
from nhip import *

CUTS = [(0, "canh_a"), (NHAY1, "canh_b"), (TRAI, "canh_c"), (DONG, "canh_d"), (NHAY2, "canh_e"), (T(13, 3), "canh_f")]

NHAP = round(DONG * FPS)                                                   # hai khung cuối của cú lao xuống Việt Nam hoà vào cánh đồng
HOA = {NHAP - 2: .30, NHAP - 1: .66}


def scene(t):
    return importlib.import_module([m for a, m in CUTS if t >= a - 1e-6][-1])


class Phim:
    def __init__(s, scale=1.0):
        s.W, s.H = round(1920 * scale / 2) * 2, round(1080 * scale / 2) * 2
        s.lop = chu.Lop(s.W, s.H)

    def frame(s, f, n=0):
        im, a = s.canh(f, n), HOA.get(f, 0)
        return im if not a else (im * (1 - a) + s.canh(NHAP, n) * a + .5).astype(np.uint8)

    def canh(s, f, n=0):
        t, sh = f / FPS, .5 / FPS
        m = scene(t)
        if n:
            m.samples = lambda _: n
        im, k = m.draw(t, sh, s.W, s.H)
        k = {**dict(ev=1.0, con=1.22, sat=1.04, vig=.16, grain=3.0, bloom=.06), **k}
        im = grade(bloom(im, k.pop("bloom")), seed=f, **k)
        return chu.over(im, s.lop.shot(m.text, t, sh))
