"""A · Một chấm. Một nét. Đủ để bắt đầu.  (0 - 3.4 s)

"chấm" xếp bằng chấm, "nét" uốn từ chính sợi dây, câu cuối là chữ đủ chấm đủ nét.
Dây là mô phỏng phương trình sóng thật, bóng là vật cản một phía.
"""
from numba import njit
from engine import *
from grid import *

F, S, R = "NewsreaderD-600", 300, 38
GAP = .235 * S
END = T(3, 1)

# --- dàn chữ trên sợi dây (toạ độ thế giới, y = 0 là dây) ---
P1, P2, P3 = 0.0, 2250.0, 4650.0
S3 = 268
_mot, _cham, _dot = text(F, "Một", S), text(F, "chấm", S), .068 * S
x_mot1 = P1 - (_mot.w + GAP + _cham.w + 60) / 2
x_cham = x_mot1 + _mot.w + GAP
x_dot1 = x_cham + _cham.w + 26

NET = bez((0, 0), ((26, 0), (40, 60), (48, 130)), ((53, 88), (54, 44), (54, 3)), ((57, 66), (86, 133), (114, 131)),
          ((139, 129), (137, 92), (137, 52)), ((137, 15), (147, 0), (164, 0)), ((199, 0), (250, 38), (254, 88)),
          ((256, 118), (241, 133), (225, 132)), ((197, 130), (186, 97), (187, 64)), ((188, 22), (208, 0), (238, 0)),
          ((284, 0), (312, 84), (322, 222)), ((314, 160), (311, 100), (311, 46)), ((311, 13), (324, 0), (346, 0)), n=26) * [1.12, -1.06]
NET, NET_L = resample(NET, 520)
NET_W = NET[-1, 0]
x_mot2 = P2 - (_mot.w + GAP * .8 + NET_W + 60) / 2
x_net = x_mot2 + _mot.w + GAP * .8
x_dot2 = x_net + NET_W + 14

W3 = [text(F, s, S3) for s in ("Đủ", "để", "bắt", "đầu")]
g3 = .235 * S3
_tot = sum(w.w for w in W3) + 3 * g3 + 56
X3, _x = [], P3 - _tot / 2
for w in W3:
    X3.append(_x)
    _x += w.w + g3
x_dot3 = X3[-1] + W3[-1].w + 24
x_end = P3 + 40

HITS = [(T(1, 1), x_mot1 + _mot.w * .47), (T(1, 2), x_cham + _cham.w * .45, 125), (T(1, 2, 3), x_dot1, 210),
        (T(1, 3), x_mot2 + _mot.w * .47), (T(1, 4), x_net + NET_W * .5, 140), (T(1, 4, 3), x_dot2, 230),
        (T(2, 1), X3[0] + W3[0].w * .5), (T(2, 2), X3[1] + W3[1].w * .5), (T(2, 3), X3[2] + W3[2].w * .5),
        (T(2, 4), X3[3] + W3[3].w * .42, 130), (T(2, 4, 3), x_dot3, 330), (END, x_end, 300), (END + .4, x_end)]


def ball_at(t):
    """(x, y đáy bóng so với dây, vx, vy, pha chạm) - y dương là xuống."""
    if t < HITS[0][0]:
        u = t / HITS[0][0]
        return HITS[0][1], -430 * (1 - u * u), 0.0, 2 * 430 * u / HITS[0][0], None
    x, h, vx, vh, ph = bounce(t, HITS, .064)
    return x, -h, vx, -vh, ph


# --- sợi dây ---------------------------------------------------------------------
X0, X1, DX, SR, SUB = -2600.0, 8200.0, 5.0, 1920, 2
NX = int((X1 - X0) / DX) + 1
DUR_A = 4.4


@njit(cache=True)
def _sim(n, steps, dt, dx, x0, bx, by, r, sag_x, sag_t, sag_f, sub):
    c2, w2 = (3500.0 * dt / dx) ** 2, (17.0 * dt) ** 2
    damp = 1 - 5.5 * dt
    y, yp = np.zeros(n), np.zeros(n)
    rec = np.zeros(((steps + sub - 1) // sub, n), np.float32)
    for s in range(steps):
        yn = np.zeros(n)
        for i in range(1, n - 1):
            yn[i] = y[i] + damp * (y[i] - yp[i]) + c2 * (y[i + 1] - 2 * y[i] + y[i - 1]) - w2 * y[i]
        t = s * dt
        for k in range(len(sag_x)):
            if t > sag_t[k]:
                g = min(1.0, (t - sag_t[k]) / .06) * sag_f[k] * dt * dt
                j = int((sag_x[k] - x0) / dx)
                for i in range(j - 5, j + 6):
                    yn[i] += g
        if by[s] > -4 * r:
            j0, j1 = int((bx[s] - r - x0) / dx) + 1, int((bx[s] + r - x0) / dx)
            for i in range(max(1, j0), min(n - 1, j1 + 1)):
                d = x0 + i * dx - bx[s]
                low = by[s] - r + (r * r - d * d) ** .5
                if yn[i] < low:
                    yn[i] = low
        yp, y = y, yn
        if s % sub == 0:
            rec[s // sub] = y
    return rec


def _dotbelow(tx, x):
    """Vị trí dấu nặng dưới chữ ộ."""
    g = [g for g in tx.glyphs if g.ch == "ộ"][0]
    d = max(contours(g.path), key=lambda p: p.getBounds().top())
    b = d.getBounds()
    return x + g.x + (b.left() + b.right()) / 2, d, g


_n1, _n2 = _dotbelow(_mot, x_mot1), _dotbelow(_mot, x_mot2)
_ts = np.arange(int(DUR_A * SR)) / SR
_b = np.array([ball_at(t)[:2] if t < END + .05 else (0, -9999) for t in _ts])
REC = _sim(NX, len(_ts), 1 / SR, DX, X0, _b[:, 0].copy(), _b[:, 1].copy(), float(R),
           np.array([_n1[0], _n2[0]]), np.array([T(1, 1) + .07, T(1, 3) + .07]), np.array([90000.0, 90000.0]), SUB)
XS = X0 + DX * np.arange(NX)


def string_y(t, x):
    """Độ lệch của dây tại thời điểm t, các vị trí x."""
    k = cl(t * SR / SUB, 0, len(REC) - 1.001)
    i = int(k)
    r = REC[i] * (1 - (k - i)) + REC[i + 1] * (k - i)
    return np.interp(x, XS, r)


# --- "chấm" bằng chấm --------------------------------------------------------------
def halftone(tx, pitch, rmax):
    """Xếp chấm lục giác trong lòng chữ; bán kính theo độ phủ nên nét mảnh vẫn hiện."""
    from scipy.ndimage import gaussian_filter
    b, k = tx.box, 2
    w, h = int(b.width() * k) + 40, int(b.height() * k) + 40
    buf = np.zeros((h, w, 4), np.uint8)
    sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(w, h), buf, w * 4)
    c = sf.getCanvas()
    c.translate(20 - b.left() * k, 20 - b.top() * k)
    c.scale(k, k)
    c.drawPath(tx.path, fill("#FFFFFF"))
    m = gaussian_filter(buf[..., 3] / 255.0, pitch * k * .24)
    o, y, row = [], b.top(), 0
    while y < b.bottom():
        x = b.left() + (pitch / 2 if row % 2 else 0)
        while x < b.right():
            v = m[int((y - b.top()) * k + 20), int((x - b.left()) * k + 20)]
            if v > .2:
                o.append((x, y, rmax * min(1, .42 + .68 * v)))
            x += pitch
        y += pitch * .866
        row += 1
    return np.array(o)


DOTS = halftone(_cham, 9.6, 4.75)
_r = np.random.default_rng(6)
_dj = _r.random((len(DOTS), 4))


def draw_dots(c, t):
    d = t - T(1, 2)
    if d <= 0:
        return
    hx = HITS[1][1] - x_cham
    X, Y, Rr = DOTS.T
    dl = np.abs(X - hx) / 7500 + _dj[:, 0] * .022
    u = np.maximum(0, d - dl)
    # bay lên từ chỗ bóng chạm rồi khớp vào mặt chữ: x hãm dần, y là lò xo
    ex = 1 - np.exp(-u * 40)
    w, z = TAU * 5.6, .58
    wd = w * math.sqrt(1 - z * z)
    ey = 1 - np.exp(-z * w * u) * (np.cos(wd * u) + z * w / wd * np.sin(wd * u))
    x = hx + (_dj[:, 1] - .5) * 60 + (X - hx - (_dj[:, 1] - .5) * 60) * ex
    y = Y * ey - 80 * _dj[:, 2] * np.exp(-u * 20) * (u > 0) * np.sin(np.minimum(u * 16, 3.14))
    y = y + string_y(t, x + x_cham)
    r = Rr * np.minimum(1, u * 22 + .25) * (u > 0)
    b = skia.PathBuilder()
    for a, e, q in zip((x + x_cham).tolist(), y.tolist(), r.tolist()):
        if q > 0:
            b.addCircle(a, e, q)
    c.drawPath(b.detach(), fill(CLAY))


# --- chữ mọc lên từ dây ---------------------------------------------------------------
def above(t, xa, xb, pad=2.0, sy=None):
    """Vùng phía trên sợi dây, để chữ trồi lên như sau đường chân trời."""
    xs = np.arange(xa - 60, xb + 60, 10.0)
    ys = (sy or string_y)(t, xs) - pad
    return poly(np.concatenate([np.stack([xs, ys], 1), [[xb + 60, -2000], [xa - 60, -2000]]]), True)


def rise(tone, u):
    """Độ lệch dọc của chữ (1 = còn nằm dưới dây, 0 = yên vị), đi theo dáng thanh điệu."""
    if u <= 0:
        return 1.0
    if tone == "nặng":      # nặng: lên nhanh, rơi phịch xuống
        return 1 - spring(u, 5.4, .62) - .22 * pulse(u - .05, .05, .06)
    if tone == "sắc":       # sắc: vút lên, vọt lố
        return 1 - spring(u, 6.4, .40)
    if tone == "hỏi":       # hỏi: trũng rồi mới lên
        return 1 - spring(u, 4.8, .50) + .17 * kick(u - .06, 4.6, .11)
    if tone == "huyền":     # huyền: treo cao rồi chùng xuống
        return 1 - spring(u, 7.5, .8) - .30 * pulse(u, .07, .13)
    return 1 - spring(u, 5, .6)


def pop(c, tx, x, t, t0, hx, tone, hang=None, sy=None, gl=None):
    """Chữ mọc lên khỏi dây tại phách t0, lan từ chỗ bóng chạm hx. `gl`: chỉ lấy một phần chữ."""
    sy, d = sy or string_y, t - t0
    if d <= 0:
        return
    b = tx.box
    clip = d < .55
    if clip:
        c.save()
        c.clipPath(above(t, x, x + tx.w, sy=sy), skia.ClipOp.kIntersect, True)
    ink = fill(INK)
    H_ = -b.top() + 30
    for g in gl or tx.glyphs:
        gx = x + g.cx
        u = d - abs(gx - hx) / 5000 - .012
        k = rise(tone, u)
        xs = np.array([gx - g.adv * .3, gx, gx + g.adv * .3])
        ys = sy(t, xs)
        rot = math.degrees(math.atan2(ys[2] - ys[0], xs[2] - xs[0])) * .8
        c.save()
        c.translate(gx, ys.mean() + k * H_)
        c.rotate(rot)
        c.translate(x + g.x - gx, 0)
        p = g.path if not (hang and g is hang[2]) else HANG_BASE
        c.drawPath(p, ink)
        c.restore()
    if clip:
        c.restore()
    if hang:  # dấu nặng rơi qua dây, treo phía dưới
        cx, dot, g = hang
        u = d - .03
        if u > 0:
            bb = dot.getBounds()
            y0, y1 = 0, (bb.top() + bb.bottom()) / 2
            y = lerp(y0, y1, spring(u, 5.0, .42)) + float(sy(t, np.array([cx]))[0])
            k = min(1, u * 14)
            c.drawCircle(cx, y, bb.width() / 2 * k, ink)


HANG_BASE = join([p for p in contours(_n1[2].path) if p.getBounds().top() < 0])


def period(c, t, t0, x, r):
    d = t - t0 - .02
    if d <= 0:
        return
    k = spring(d, 6, .45)
    y = float(string_y(t, np.array([x]))[0])
    c.drawOval(skia.Rect.MakeLTRB(x - r * (1.6 - .6 * k), y - 2 * r * k, x + r * (1.6 - .6 * k), y), fill(CLAY))


def net(c, t):
    """Sợi dây tự uốn thành chữ "nét"; trả về đoạn dây đã bị chữ chiếm."""
    d = t - T(1, 4)
    hx = HITS[4][1] - x_net
    sx = np.linspace(0, NET_W, len(NET))
    u = d - np.abs(sx - hx) / 5200 - .010
    e = np.array([spring(v, 4.9, .50) for v in u[::8]])
    e = np.interp(np.arange(len(NET)), np.arange(0, len(NET), 8), e)
    px = sx + (NET[:, 0] - sx) * np.clip(e, 0, 1.15)
    py = NET[:, 1] * e
    pts = np.stack([x_net + px, py + string_y(t, x_net + px)], 1)
    edge = np.minimum(1, np.minimum(np.arange(len(NET)), len(NET) - 1 - np.arange(len(NET))) / 26)
    return pts, 3.2 + 6.0 * np.clip(e, 0, 1) * edge, e


def draw_string(c, t, xa, xb, w=6.4):
    xs = np.arange(xa, xb + 8, 8.0)
    if T(1, 4) < t < END and xa < x_net + NET_W and xb > x_net:
        pts, half, e = net(c, t)
        for a, b in ((xa, x_net), (x_net + NET_W, xb)):
            if b - a < 1:                               # đầu này đã ra ngoài khung
                continue
            q = np.arange(a, b + 8, 8.0)
            q[-1] = b
            c.drawPath(poly(np.stack([q, string_y(t, q)], 1)), pen(INK, w, cap="butt"))
        # nét liền: nhiều đoạn bút tròn đầu, bề dày đổi dần
        for i in range(0, len(pts) - 1, 13):
            j = min(len(pts), i + 14)
            c.drawPath(poly(pts[i:j]), pen(INK, 2 * half[i:j].mean()))
        for (ax, ay), (bx, by), dl in (((302, -139), (380, -141), .07), ((256, -170), (292, -216), .05)):
            v = spring(t - T(1, 4) - dl, 6, .5)
            if v > 0:
                y = float(string_y(t, np.array([x_net + ax]))[0])
                off = (1 - v) * 60
                q = cl(v)
                if q > .02:
                    c.drawLine(x_net + ax, y + ay + off, x_net + lerp(ax, bx, q), y + lerp(ay, by, q) + off, pen(INK, 17.6 * min(1, q * 3)))
    else:
        c.drawPath(poly(np.stack([xs, string_y(t, xs)], 1)), pen(INK, w, cap="butt"))


# --- camera -----------------------------------------------------------------------------
def cam_at(t):
    go = lambda t0, f=6.4: spring(t - t0, f, 1.0)
    a, b = go(T(1, 2, 3) + .095), go(T(1, 4, 3) + .095)
    x = P1 + (P2 - P1) * a + (P3 - P2) * b
    x += 14 * ramp(t, 0, .8) + 18 * ramp(t, 1.0, 1.7) + 20 * ramp(t, 1.8, 3.4) - 20
    z = 1.0 + .02 * ramp(t, 0, .8) + .15 * a + .02 * ramp(t, 1.0, 1.7) - .29 * b + .02 * ramp(t, 1.8, 3.4)
    _, by, _, _, _ = ball_at(min(t, END))
    bump = sum(7 * pulse(t - h[0], .03, .08) for h in HITS[:-2])
    y = -165 + .035 * (by + 200) * ramp(t, 0, .2) - bump * .55
    return x, y, z


def phrase3(c, t):
    for tx, x_, (t0, _, tone, _, _), h in zip(W3, X3, OPEN[6:10], HITS[6:10]):
        pop(c, tx, x_, t, t0, h[1], tone)
    period(c, t, T(2, 4, 3), x_dot3, .068 * S3)


def draw(c, t):
    c.clear(col(IVORY))
    x, y, z = cam_at(t)
    c.save()
    cam2(c, x, y, z)
    xa, xb = x - W / 2 / z - 40, x + W / 2 / z + 40
    # bóng của dây và chấm trên giấy
    xs = np.arange(xa, xb + 12, 12.0)
    ys = string_y(t, xs)
    for dy, w, a in ((9, 7, .05), (11, 14, .035), (13, 24, .022)):
        c.drawPath(poly(np.stack([xs, ys + dy], 1)), pen(INK, w, a, "butt"))
    vis = lambda p, w=1100: abs(x - p) < w + 960 / z
    if vis(P1):
        pop(c, _mot, x_mot1, t, T(1, 1), HITS[0][1], "nặng", _n1)
        draw_dots(c, t)
        period(c, t, T(1, 2, 3), x_dot1, _dot)
    if vis(P2):
        pop(c, _mot, x_mot2, t, T(1, 3), HITS[3][1], "nặng", _n2)
        period(c, t, T(1, 4, 3), x_dot2, _dot)
    if vis(P3, 1300):
        phrase3(c, t)
    draw_string(c, t, xa, xb)
    draw_ball(c, t)
    c.restore()


def draw_ball(c, t):
    bx, by, vx, vy, ph = ball_at(t)
    h = max(0, -by)
    soft(c, bx + 10 + h * .10, by - R + 20 + h * .16, R * 1.5 + h * .05, R * 1.4 + h * .05, .20 * math.exp(-h / 420))
    q = .42 * math.sin(math.pi * ph) if ph is not None else 0
    ball(c, bx, by - R * (1 - q), R, vx, vy, q)


def look(t):
    x, y, z = cam_at(t)
    return dict(px=x * z, py=y * z, paper=.011 * cl(1.2 - abs(cam_at(t + .01)[0] - x) / 60), bloom=.045, vig=.055)


def samples(t):
    v = abs(cam_at(t + .008)[0] - cam_at(t)[0])
    return 14 if v < 25 else 30 if v < 90 else 52
