"""B · Thành nhạc.  (3.4 - 6.6 s)

Một dây tách thành năm (ngũ cung D F G A C), chấm nảy móc đơn, mỗi lần chạm để lại
một nốt. Mặt khuông nghiêng dần thành mặt đàn, rồi máy quay lao vào lòng dây.
"""
from numba import njit
import scene_a as A
from engine import *
from grid import *

T0B, T1B = T(3, 1), T(5, 1)
SP, R = 116, A.R
VC = -165.0
V = {i: VC + (3 - i) * SP for i in range(1, 6)}        # dây 1 (trầm) ở dưới cùng
DU = 262.0
U0 = A.x_end
NOTES = [(t, U0 + k * DU, s) for k, (t, s) in enumerate(STAVE)]
HITS = [(t, k, 235 if k else 250) for k, (t, u, s) in enumerate(NOTES)] + [(T1B + .3, len(NOTES), 900)]


def split(t):
    """0 -> 1: năm dây bung ra từ một dây."""
    return spring(t - T0B - .012, 3.3, .46)


def pitch(t):
    return 56 * sss(ramp(t, T0B + .06, T0B + 1.15)) + 10 * ss(ramp(t, T(4, 1), T(4, 4)))


def ball_at(t):
    """(u, v, cao, vận tốc màn hình xấp xỉ, pha chạm)"""
    k, h, vk, vh, ph = bounce(t, HITS, .058)
    i = int(min(k, len(NOTES) - 1))
    j = min(i + 1, len(NOTES) - 1)
    f = cl(k - i)
    s = split(t)
    va, vb = V[NOTES[i][2]], V[NOTES[j][2]]
    if i == 0:
        va = va * s
    u = U0 + k * DU if i < len(NOTES) - 1 else NOTES[-1][1]
    return u, lerp(va, vb, f), h, vk * DU, vh, ph


# --- năm dây ------------------------------------------------------------------------
X0, X1, DX, SR = U0 - 2600.0, U0 + 15 * DU + 2600, 7.0, 1440
NX = int((X1 - X0) / DX) + 1
_ts = T0B + np.arange(int((T1B - T0B + .1) * SR)) / SR


@njit(cache=True)
def _sim(n, steps, dt, dx, x0, bu, bd, bs, y0):
    rec = np.zeros((steps // 2, 5, n), np.float32)
    for q in range(5):
        c2 = ((3300.0 + 260 * q) * dt / dx) ** 2
        w2, damp = (15.0 * dt) ** 2, 1 - 5.2 * dt
        y, yp = y0.copy(), y0.copy()
        for s in range(steps):
            yn = np.zeros(n)
            for i in range(1, n - 1):
                yn[i] = y[i] + damp * (y[i] - yp[i]) + c2 * (y[i + 1] - 2 * y[i] + y[i - 1]) - w2 * y[i]
            if bd[s] > 0 and (bs[s] == 0 or bs[s] == q + 1):
                for i in range(int((bu[s] - 38 - x0) / dx) + 1, int((bu[s] + 38 - x0) / dx) + 1):
                    d = x0 + i * dx - bu[s]
                    low = bd[s] - 38 + (38 * 38 - d * d) ** .5
                    if yn[i] < low:
                        yn[i] = low
            yp, y = y, yn
            if s % 2 == 0 and s // 2 < rec.shape[0]:
                rec[s // 2, q] = y
    return rec


_bu, _bd, _bs = np.zeros(len(_ts)), np.zeros(len(_ts)), np.zeros(len(_ts), np.int64)
for _i, _t in enumerate(_ts):
    _u, _, _h, _, _, _ph = ball_at(_t)
    _k = max(k for k, n in enumerate(NOTES) if n[0] <= _t + 1e-9)
    _bu[_i], _bd[_i] = _u, (-_h if _ph is not None else -999)
    _bs[_i] = 0 if _k == 0 else NOTES[_k][2]
XS = X0 + DX * np.arange(NX)
REC = _sim(NX, len(_ts), 1 / SR, DX, X0, _bu, _bd, _bs, A.string_y(T0B, XS))


def string_d(t, i, x):
    k = cl((t - T0B) * SR / 2, 0, len(REC) - 1.001)
    a = int(k)
    return np.interp(x, XS, REC[a, i - 1] * (1 - (k - a)) + REC[a + 1, i - 1] * (k - a))


# --- camera ----------------------------------------------------------------------------
_x0, _y0, _z0 = A.cam_at(T0B)


def cam_at(t):
    p = pitch(t)
    e = sss(ramp(t, T0B, T0B + .85))
    kt = (t - T0B) / .2
    u = lerp(_x0, U0 + kt * DU - 60, ss(ramp(t, T0B - .1, T0B + .75)))
    y = ss(ramp(t, T(4, 1) - .25, T(4, 4) + .12))
    zoom = lerp(_z0, 1.08, e) + .34 * y
    v = lerp(_y0, VC + 30, e) - 10 * y
    return Cam3(u, v, p + 2 * y, yaw=-52 * y, roll=-13 * y, zoom=zoom, D=lerp(2600, 1300, e), cx=W / 2 - 90 * y, cy=H / 2 + 50 * e - 78 * ss(ramp(t, T(3, 1, 3), T(3, 3))))


def dive(t):
    """Lao vào dây 5 ở lần chạm cuối: phóng theo hàm mũ, tâm trượt về giữa khung."""
    k = ramp(t, T(4, 4) + .045, T1B - .012)
    return math.exp(math.log(520) * k ** 1.9), io(cl(k * 1.25), 2.4)


STEM = 300.0


def note(c, t, k):
    t0, u, s = NOTES[k]
    d = t - t0 - .015
    if d <= 0:
        return
    v = V[s] * (split(t) if k == 0 else 1)
    a = spring(d, 6.5, .42)
    age = cl(d / .3)
    paint = fill(mix(CLAY, INK, ss(age)))
    c.save()
    c.translate(u, v)
    c.rotate(-21)
    c.scale(a, a)
    c.drawOval(skia.Rect.MakeLTRB(-60, -43, 60, 43), paint)
    c.restore()


def beam_ends(k):
    """Đầu trên của hai đuôi nốt trong cùng một phách."""
    a, b = NOTES[k], NOTES[k + 1]
    va, vb = V[a[2]], V[b[2]]
    top = min(va, vb) - STEM
    sl = cl((vb - va) * .22, -40, 40)
    return top - sl / 2 + (abs(sl) / 2), top + sl / 2 + (abs(sl) / 2)


def stems(c, t):
    for k in range(0, len(NOTES), 2):
        if t <= NOTES[k][0]:
            break
        two = k + 1 < len(NOTES)
        ya, yb = beam_ends(k) if two else (V[NOTES[k][2]] - STEM,) * 2
        for j, yt in ((k, ya), (k + 1, yb)):
            if j >= len(NOTES) or t <= NOTES[j][0]:
                continue
            t0, u, s = NOTES[j]
            v = V[s] * (split(t) if j == 0 else 1) - 12
            g = spring(t - t0 - .02, 5.2, .55)
            c.drawLine(u + 52, v, u + 52, lerp(v, yt, g), pen(INK, 11, cap="butt"))
        if two and t > NOTES[k + 1][0]:
            q = expo(ramp(t, NOTES[k + 1][0], NOTES[k + 1][0] + .13), 5)
            xa, xb = NOTES[k][1] + 46.5, NOTES[k + 1][1] + 57.5
            m = lerp(xa, xb, q)
            ym = lerp(ya, yb, q)
            c.drawPath(poly([(xa, ya - 20), (m, ym - 20), (m, ym + 22), (xa, ya + 22)], True), fill(INK))


CAP = [text(A.F, "Thành", 158), text(A.F, "nhạc.", 158)]
_cu = U0 + DU * .56
CAPX = [_cu, _cu + CAP[0].w + 40]
CAPV = V[1] + 222
_follow = .80 * (1 - ss(np.clip((_ts - 4.62) / .5, 0, 1))) * (_ts > T(3, 2))
_ride = np.cumsum(_follow) / SR * DU / .2


def cap_x(t):
    """Lời đi theo máy quay một quãng cho kịp đọc rồi mới bị bỏ lại."""
    return float(np.interp(t, _ts, _ride))


def lyrics(c, t):
    for tx, x, t0 in zip(CAP, CAPX, (T(3, 2), T(3, 3))):
        for i, g in enumerate(tx.glyphs):
            d = t - t0 + .06 - i * .018
            if d <= 0:
                continue
            k = spring(d, 4.6, .55)
            c.save()
            c.translate(x + g.x + cap_x(t), CAPV + (1 - k) * 120)
            c.scale(1, max(.02, k))
            last = tx is CAP[1] and i == len(tx.glyphs) - 1
            c.drawPath(g.path, fill(CLAY if last else INK, cl(d / .05)))
            c.restore()


def draw(c, t):
    c.clear(col(IVORY))
    cam = cam_at(t)
    z, m = dive(t)
    p = math.radians(pitch(t))
    s5 = NOTES[-1]
    if z > 1:
        d = float(string_d(t, 5, np.array([s5[1]]))[0])
        sx, sy, _ = cam.pt(s5[1], V[5] + d * math.cos(p), -d * math.sin(p))
        c.translate(lerp(sx, W / 2, m), lerp(sy, H / 2, m))
        c.scale(z, z)
        c.translate(-sx, -sy)
    s = split(t)
    top = V[5] * s
    c.save()
    cam.on(c)
    # câu 3 của cảnh A bị dây trên cùng quét đi khi nó bật lên
    if t < T0B + .25:
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(A.P3 - 1500, -900, A.P3 + 1500, min(6, top)), skia.ClipOp.kIntersect, True)
        A.phrase3(c, t)
        c.restore()
    if z < 40:
        lyrics(c, t)
        stems(c, t)
        for k in range(len(NOTES)):
            note(c, t, k)
    c.restore()
    # dây: điểm 3D thật nên to dần khi lại gần máy quay
    if z < 60:
        yk = ramp(t, T(4, 1) - .25, T(4, 4))
        us = np.concatenate([np.arange(cam.o[0] - 2300 + 1000 * yk, cam.o[0] + 2300 + 1500 * yk, 14.0), cam.o[0] + 2320 + 1500 * yk + 60000 * np.linspace(0, 1, 40) ** 2.5])
    else:
        us = s5[1] + np.linspace(-1, 1, 41) * 2600 / z * 3
    for i in range(1, 6):
        if z >= 60 and i != 5:
            continue
        d = string_d(t, i, us)
        P = np.stack([us, V[i] * s + d * math.cos(p), -d * math.sin(p)], 1)
        q, sc = cam.pts(P)
        c.drawPath(strip(q, 3.3 * sc), fill(INK))
        if z < 6:
            c.drawPath(strip(q + [0, 9], 6 * sc), fill(INK, .05))
    # chấm và bóng của nó trên mặt đàn
    u, v, h, vu, vh, ph = ball_at(t)
    up = max(h, 0)
    c.save()
    cam.on(c)
    k = math.sin(p)
    if z < 8:
        soft(c, u + 8 + up * .1, v + 6 + up * .15 * (1 - k), 46 + up * .10, 40 + up * .10, .30 * math.exp(-up / 300))
    c.restore()
    sq = .42 * math.sin(math.pi * ph) if ph is not None else 0
    hh = h + R * (1 - sq)
    x, y, sc = cam.pt(u, v - hh * math.cos(p), hh * math.sin(p))
    e = .004
    u2, v2, h2 = ball_at(t + e)[:3]
    x2, y2, _ = cam.pt(u2, v2 - (h2 + R) * math.cos(p), (h2 + R) * math.sin(p))
    vx, vy = ((x2 - x) / e, (y2 - y) / e) if ph is None else (0, 0)
    ball(c, x, y, R * sc, vx, vy, sq)


def look(t):
    cam = cam_at(t)
    return dict(px=cam.o[0], py=cam.o[1], paper=.011 * (1 - ramp(t, T0B, T0B + .3)), bloom=.045, vig=.055 * (1 - ramp(t, T1B - .1, T1B)))


def samples(t):
    return 32 if t > T(4, 4) + .03 else 22 if t < T0B + .12 else 16
