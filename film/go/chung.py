"""Đồ dùng chung của các cảnh: góc nhìn (2D / phối cảnh), chữ, bụi vàng, trường khoảng cách."""
import math
import os
from functools import lru_cache

import numpy as np
import skia

import lac
from engine import (H, W, TAU, Cam3, Text, bez, cl, contours, expi, expo, fill, inn, io, join, kick, lerp, moved, out, poly, pulse, ramp,  # noqa: F401
                    resample, shake, spring, ss, sss, strip, text, xform)
from grid import BAR, BEAT, T, TRI  # noqa: F401
from lac import EGG, GOLD, SON, THEN, ink, line, wave  # noqa: F401

BIG, SM = "Dela", "Josefin-700"
SAO = dict(tu=420, tv=829)                      # chỗ lá vàng lành lặn cho ngôi sao


# --- góc nhìn -----------------------------------------------------------------------------
class View:
    """Mặt sơn (u, v) -> màn hình. F là ma trận 3x3, R xoay pháp tuyến để vàng bắt sáng đúng khi nghiêng."""

    def __init__(self, F, R=None):
        self.F, self.R = F, np.eye(3) if R is None else R

    def on(self, c):
        m = skia.Matrix()
        m.setAll(*(self.F / self.F[2, 2]).reshape(-1).tolist())
        c.concat(m)

    def par(self, **k):
        return dict(M=np.linalg.inv(self.F), R=self.R, **k)

    def pt(self, u, v):
        q = self.F @ [u, v, 1]
        return q[0] / q[2], q[1] / q[2]

    def pts(self, P):
        q = np.asarray(P) @ self.F[:, :2].T + self.F[:, 2]
        return q[:, :2] / q[:, 2:]


def flat(x=0.0, y=0.0, z=1.0, rot=0.0, cx=W / 2, cy=H / 2):
    """Nhìn thẳng: điểm (x, y) của mặt sơn nằm ở (cx, cy)."""
    a = math.radians(rot)
    r = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    return View(np.array([[1, 0, cx], [0, 1, cy], [0, 0, 1.0]]) @ np.diag([z, z, 1]) @ r @ np.array([[1, 0, -x], [0, 1, -y], [0, 0, 1.0]]), r)


def tilt(u=0, v=0, pitch=0, yaw=0, roll=0, zoom=1.0, D=2600, cx=W / 2, cy=H / 2, h=0.0):
    """Phối cảnh; h nâng cả mặt lên khỏi mặt phẳng gốc."""
    k = Cam3(u, v, pitch, yaw, roll, zoom, D, cx, cy)
    F = np.column_stack([k.M[:, 0], k.M[:, 1], k.M[:, 2] * h + k.M[:, 3]])
    return View(F, np.diag([1, 1, -1.0]) @ k.R)


# --- chữ --------------------------------------------------------------------------------------
def words(c, t, s, x, y, size, t0, t1=99, fnt=SM, m=EGG, anchor=0.0, lag=.045, rise=.9, track=0.0, a=1.0, dur=.30):
    """Từng tiếng trồi lên từ một khe, lần lượt; rời đi cũng vậy."""
    g = text(fnt, s, size, track)
    x -= anchor * g.w
    i, w = 0, []
    for q in g.glyphs:                          # gom glyph thành từng tiếng
        if q.ch == " ":
            i += 1
            continue
        while len(w) <= i:
            w.append([])
        w[i].append(q)
    for i, gs in enumerate(w):
        if not gs:
            continue
        k = expo(ramp(t, t0 + i * lag, t0 + i * lag + dur), 7) * (1 - inn(ramp(t, t1 + i * lag * .4, t1 + i * lag * .4 + .16), 2))
        if k <= 0:
            continue
        up = ramp(t, t1 + i * lag * .4, t1 + i * lag * .4 + .16)
        c.save()
        c.translate(x, y)
        c.clipRect(skia.Rect.MakeLTRB(gs[0].x - size * .2, -size * 1.25, gs[-1].x + gs[-1].adv + size * .2, size * .34), True)
        c.translate(0, (1 - k) * size * rise * (1 if up <= 0 else -1))
        p = ink(m, a)
        for q in gs:
            c.drawPath(moved(q.path, q.x), p)
        c.restore()
    return g.w


def caption(S, *lines, rows=None, **par):
    """Lớp chữ nhỏ: ngà trơn, không rạn để dễ đọc. lines = [(chữ, x, y, cỡ, vào, ra, {tuỳ chọn})]."""
    live = [q for q in lines if q[4] - .02 <= S.t <= q[5] + .5]
    if not live:
        return
    ys = [q[2] for q in live]
    sz = max(q[3] for q in live)
    S.layer(lambda c, t: [words(c, t, *q[:6], **(q[6] if len(q) > 6 else {})) for q in live], K=min(S.K, 4),
            rows=rows or (min(ys) - sz * 1.3, max(ys) + sz * .6), **{**dict(gap=0, relief=.35, hole=0, crink=.35, coat=0, spot=0), **par})


# --- trường khoảng cách ------------------------------------------------------------------------------
SW, SH, ST = 1440, 810, 2.0                     # lưới SDF phủ 2880 x 1620 quanh gốc


@lru_cache(None)
def sdf(key):
    """key = "go" (chữ GÕ) hoặc "sao" (sao 14 tia, đơn vị trống). Âm ở trong hình."""
    f = os.path.join(os.path.dirname(lac.CACHE), f"sdf_{key}.npy")
    if os.path.exists(f):
        return np.load(f)
    from scipy.ndimage import distance_transform_edt as edt
    q = 2
    s = skia.Surface(int(SW * ST * q), int(SH * ST * q))
    c = s.getCanvas()
    c.clear(0xFF000000)
    c.scale(q, q)
    c.translate(SW * ST / 2, SH * ST / 2)
    c.drawPath(shape(key), skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
    m = s.toarray()[..., 0] > 127
    d = (edt(~m) - edt(m)) / q
    k = int(ST * q)
    d = d.reshape(SH, k, SW, k).mean((1, 3)).astype(np.float32)
    lac.luu(f, d)
    return d


def rrect(w, h, r):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), r, r))
    return p


HOP = (1440, 176)                                # ô nhập: rộng, cao
MO = ((0, -330), ((250, -345), (455, -190), (470, 40)), ((480, 250), (270, 335), (0, 335)), ((-270, 335), (-480, 250), (-470, 40)), ((-455, -190), (-250, -345), (0, -330)))


@lru_cache(None)
def shape(key):
    """Các hình có thể biến qua lại: chữ, sao, mặt trống cái, mõ, con dấu, phím, ô nhập."""
    import trong
    if key == "tron":
        p = skia.Path()
        p.addCircle(0, 0, 415)
        return p
    return dict(go=go_path, sao=trong.star_path, mo=lambda: poly(bez(*MO, n=60), True), an=lambda: rrect(690, 690, 34), phim=lambda: rrect(640, 610, 92),
                hop=lambda: rrect(*HOP, HOP[1] / 2), nut=lambda: rrect(136, 136, 68))[key]()


def go_path(size=760):
    g = text(BIG, "GÕ", size)
    b = g.box
    return moved(g.path, -(b.left() + b.right()) / 2, -(b.top() + b.bottom()) / 2)


def profile(bands, d0, d1, step=.5, fillin=None):
    """Dải 1 chiều theo khoảng cách. bands = [(tâm, nửa bề rộng, chất liệu, đậm[, mềm])], vẽ chồng theo thứ tự."""
    d = np.arange(d0, d1, step, np.float32)
    o = np.zeros((len(d), 4), np.float32)
    for q in ([(d0, -d0, fillin, 1)] if fillin else []) + list(bands):
        x, w, m, a = q[:4]
        e = q[4] if len(q) > 4 else .8
        i0, i1 = max(0, int((x - w - e - d0) / step)), min(len(d), int((x + w + e - d0) / step) + 2)
        if i1 <= i0:
            continue
        k = np.clip((w + e / 2 - np.abs(d[i0:i1] - x)) / e, 0, 1)[:, None] * a
        o[i0:i1] = o[i0:i1] * (1 - k) + k * np.array([*m, 1], np.float32)
    return o


# --- bụi vàng ------------------------------------------------------------------------------------------
@lru_cache(None)
def seeds(n, key=0):
    r = np.random.default_rng(1000 + key)
    return dict(a=r.uniform(0, TAU, n).astype(np.float32), u=r.random(n).astype(np.float32), v=r.random(n).astype(np.float32),
                w=r.random(n).astype(np.float32), g=r.standard_normal((n, 2)).astype(np.float32))


def twinkle(t, q, lo=.35, hi=1.5, f=5.0):
    return lo + (hi - lo) * np.abs(np.sin(q["a"] * 3 + t * f * (.5 + q["u"]))) ** 6


def burst(S, t0, x, y, n=2600, v=1500, tau=.22, life=1.1, r0=0.0, size=1.7, key=0, ay=0.0, ring=False):
    """Bụi văng khỏi điểm gõ, chậm dần rồi tắt. ring: bật ra từ một vành bán kính r0 thay vì từ tâm."""
    d = S.t - t0
    if not 0 <= d < life:
        return
    q = seeds(n, key)
    e = d + .012                                                     # khung đầu đã kịp toả ra
    R = r0 * (1 + .10 * q["g"][:, 0] if ring else .55 * np.abs(q["g"][:, 0])) + v * (.12 + q["u"] ** 1.6) * tau * (1 - np.exp(-e / tau))
    k = np.clip(1 - d / (life * (.35 + .65 * q["v"])), 0, 1) ** .7 * np.clip((e - .07 * q["g"][:, 1] ** 2) / .02, 0, 1)
    S.dust(x + np.cos(q["a"]) * R, y + np.sin(q["a"]) * R + ay * d * d, size * (.45 + q["w"]), twinkle(S.t, q), k)


@lru_cache(None)
def grains(key, n, seed=0):
    """n điểm rải đều bên trong một hình."""
    d = sdf(key)
    yy, xx = np.nonzero(d < -1)
    r = np.random.default_rng(seed)
    i = r.integers(0, len(xx), n)
    return ((xx[i] + r.random(n) - SW / 2) * ST).astype(np.float32), ((yy[i] + r.random(n) - SH / 2) * ST).astype(np.float32)


def spray(S, t0, x, y, key, n=5000, v=900, tau=.25, life=1.0, seed=0, size=1.6):
    """Bụi bật ra từ cả một hình rồi bay toả."""
    d = S.t - t0
    if not 0 <= d < life:
        return
    px, py = grains(key, n, seed)
    q = seeds(n, seed)
    a = np.arctan2(py, px) + (q["u"] - .5) * 1.1
    R = v * (.1 + q["v"] ** 1.5) * tau * (1 - np.exp(-d / tau))
    S.dust(x + px + np.cos(a) * R, y + py + np.sin(a) * R, size * (.45 + q["w"]), twinkle(S.t, q), np.clip(1 - d / (life * (.35 + .65 * q["u"])), 0, 1) ** .7)


def vun(S, t0, x, y, w, h, n=2600, v=1100, tau=.24, life=1.0, seed=0, size=1.6, hat=None):
    """Bụi bật ra từ cả một khung chữ nhật (tâm x, y); hat = các điểm xuất phát có sẵn, ví dụ mặt chữ."""
    d = S.t - t0
    if not 0 <= d < life:
        return
    q = seeds(n, seed)
    px, py = ((q["w"] - .5) * w, (q["v"] - .5) * h) if hat is None else (hat[0] - x, hat[1] - y)
    a = np.arctan2(py / h, px / w) + q["g"][:, 0] * .5
    R = v * (.05 + q["u"] ** 1.8) * tau * (1 - np.exp(-(d + .012) / tau))
    k = np.clip(1 - d / (life * (.3 + .7 * q["a"] / TAU)), 0, 1) ** .8 * np.clip((d + .012 - .05 * q["g"][:, 1] ** 2) / .02, 0, 1)
    S.dust(x + px + np.cos(a) * R, y + py + np.sin(a) * R + 160 * d * d, size * (.45 + np.abs(q["g"][:, 1]) * .5), twinkle(S.t, q), k)


def hat_chu(path, n, seed=0):
    """n điểm rải đều trên mặt chữ (toạ độ của path)."""
    b = path.getBounds()
    a = np.zeros((int(b.height() / 4) + 2, int(b.width() / 4) + 2, 4), np.uint8)
    with skia.Surface(a) as c:
        c.scale(.25, .25); c.translate(-b.left(), -b.top()); c.drawPath(path, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
    yy, xx = np.nonzero(a[..., 3] > 128)
    r = np.random.default_rng(seed)
    i = r.integers(0, len(xx), n)
    return b.left() + 4 * (xx[i] + r.random(n)), b.top() + 4 * (yy[i] + r.random(n))


def capmid(size, fnt=BIG):
    """Nửa chiều cao chữ hoa, để canh giữa theo thân chữ (bỏ qua dấu)."""
    return -text(fnt, "N", size).box.top() / 2


def fit(s, w, h=1e9, fnt=BIG):
    """Cỡ chữ lớn nhất để vừa bề rộng w và chiều cao chữ hoa h."""
    return min(w / text(fnt, s, 100).w * 100, h / (2 * capmid(100, fnt)) * 100)


def fade(t, a, b, da=.12, db=.12):
    return ss(ramp(t, a, a + da)) * (1 - ss(ramp(t, b - db, b)))
