"""Cả phim: chọn cảnh theo thời điểm."""
import importlib

from grid import T

CUTS = [(0, "c1_go"), (T(3), "c2_tuoi"), (T(4), "c3_o"), (T(5), "c4_sao"), (T(6), "c5_ten"), (T(7), "c6_nghe"), (T(9), "c7_nhin"), (T(11), "c8_thuc"), (T(13), "c9_tubinh"), (T(15, 3), "c10_ket")]
MOD = {}


def scene(t):
    n = [m for a, m in CUTS if t >= a - 1e-6][-1]
    if n not in MOD:
        MOD[n] = importlib.import_module(n)
    return MOD[n]


def samples(t):
    f = getattr(scene(t), "samples", None)
    return f(t) if f else 6


def paint(S, t):
    return scene(S.f / 60).paint(S, t)
