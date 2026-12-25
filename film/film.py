"""Cả phim: chọn cảnh theo thời gian. Dùng như một cảnh bình thường với still.py và render.py."""
import scene_a, scene_b, scene_c, scene_d, scene_e, scene_f, scene_g, scene_h
from grid import *

CUTS = [(0.0, scene_a), (T(3, 1), scene_b), (T(5, 1), scene_c), (T(6, 3), scene_d), (T(9, 1), scene_e),
        (scene_f.T_IN, scene_f), (T(13, 1), scene_g), (T(17, 1), scene_h)]


def at(t):
    return [m for s, m in CUTS if t >= s - 1e-9][-1]


def draw(c, t):
    at(t).draw(c, t)


def look(t):
    return at(t).look(t)


def samples(t):
    return at(t).samples(t)
