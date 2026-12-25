"""H · Ngôi sao, cái tên, câu kết.  (25.8 - 33.0 s)

Ba bó dây cắt nhau thành sao 6 cánh, mỗi cánh 5 sợi, 1 chấm ở giữa: 5 . 6.
Sao khép lại thành đúng sợi dây ở cảnh mở đầu; chấm nảy ra cái tên rồi câu cuối,
đậu lại làm dấu chấm. Sợi dây dựng lên thành con trỏ, chờ người xem gõ tiếp.
"""
import scene_a as A5
import scene_g as G5
from engine import *
from grid import *

T0H, T_FOLD, T_TOSS = T_STAR, T(17, 3), T(17, 4)
T_HOP = T(18, 4) + .05                                      # chấm tách khỏi "5.6", sang câu cuối
T_REEL, F = T(20, 4) + .06, "NewsreaderD-600"

# --- ngôi sao ------------------------------------------------------------------------------
ARMS = [[k, INK, k] for k in (CLAY, BLUE, GREEN)] * 2
OLD = [IVORY, G5.FIVE, INK]                                 # màu sợi lúc còn là 9, 1, 4
STAR_L, STAR_R, STAR_S, STAR_W = 352.0, 156.0, 34.0, 19.5


def spin(u):
    return G5.SPIN0 * (1 - spring(u, 1.25, .62))


def star(t):
    """Trạng thái sáu cánh: [(góc, dài)], bán kính lòng, bước sợi, bề dày, tỉ lệ khép."""
    u = t - T0H
    L = lerp(1300, STAR_L, spring(u - .035, 2.3, .55))
    r0 = STAR_R * spring(u - .02, 3.0, .55)
    k = spring(u - .05, 2.6, .7)
    sp, w = lerp(G5.SP, STAR_S, k), lerp(G5.SW, STAR_W, k)
    f = ramp(t, T_FOLD, T_TOSS)
    arms = []
    for i in range(6):
        a, to = 60.0 * i, 0 if i in (0, 1) else 360 if i == 5 else 180
        d = {5: 0, 4: .05, 1: .10, 2: .15}.get(i, 0)
        arms.append((lerp(a, to, sss(ramp(t, T_FOLD - .03 + d, T_FOLD + .19 + d))) + spin(u) * (1 - f), L))
    g = sss(ramp(t, T_FOLD + .13, T_TOSS))
    stretch = inn(ramp(t, T_FOLD + .12, T_TOSS - .02), 2)
    return [(a, lerp(l, 1300, stretch)) for a, l in arms], r0 * (1 - ss(ramp(t, T_FOLD, T_FOLD + .2))), lerp(sp, 0, g), lerp(w, 6.4, g), g


def draw_star(c, t, new=True):
    arms, r0, sp, w, g = star(t)
    u = t - T0H
    vib = 7 * math.exp(-u / .20) * (1 - g)
    for i, (ang, L) in enumerate(arms):
        cc = ARMS[i] if new else OLD[(i - 1) % 3]
        c.save()
        c.rotate(ang)
        for j, h in enumerate((2 * sp, sp, 0)):
            x0 = math.sqrt(max(r0 * r0 - h * h, 0))
            hue = cc[j] if isinstance(cc, list) else cc
            n = 26
            xs = np.linspace(x0, max(L, x0 + 1), n)
            dv = vib * np.sin(np.linspace(0, math.pi * (3 + j), n)) * math.cos(u * (150 + 22 * j) + i)
            if h > .4:
                a = np.radians(np.linspace(-90, 90, 17))[1:-1]
                p = np.concatenate([np.stack([xs, -h + dv], 1), np.stack([xs[-1] + h * np.cos(a), h * np.sin(a)], 1), np.stack([xs[::-1], h + dv[::-1]], 1)])
            else:
                p = np.stack([xs, dv], 1)
            c.drawPath(poly(p), pen(mix(hue, INK, g), w, cap="butt"))
        c.restore()


def echo(c, t):
    """Đường viền ngôi sao loang ra như sóng âm. Vòng phát sớm giữ góc xoay cũ nên cả chùm xoắn lại."""
    u, lay = t - T0H, []
    for j in range(12):
        d = u - .03 - .040 * j
        w = 19 * math.exp(-max(d, 0) / .30) * ss(cl(d / .03)) * (1 - ramp(t, T_FOLD - .16, T_FOLD))
        if d > 0 and w > .3:
            lay.append((2 * STAR_S + STAR_W / 2 + 26 + 1560 * d ** .94, w, (INK, CLAY, INK, BLUE, INK, GREEN)[j % 6], spin(u - .5 * d)))
    for r, w, hue, a in sorted(lay, reverse=True):          # vẽ từ ngoài vào trong: tô màu rồi khoét lại bằng nền
        b = skia.PathBuilder()
        for i in range(3):
            x, y = STAR_L * math.cos(math.radians(a + 60 * i)), STAR_L * math.sin(math.radians(a + 60 * i))
            b.moveTo(-x, -y)
            b.lineTo(x, y)
        q = b.detach()
        c.drawPath(q, pen(hue, 2 * r + w))
        c.drawPath(q, pen(IVORY, 2 * r - w))


# --- dây và chữ ----------------------------------------------------------------------------
NAME = text(F, "Claude Opus 5.6", 200)
GAP6 = 14.0
XN = -(NAME.w + GAP6) / 2
_g = NAME.glyphs
PARTS = [_g[0:6], _g[7:11], _g[12:13], None, _g[14:15]]
mid = lambda gl, x: x + (gl[0].x + gl[-1].x + gl[-1].adv) / 2
X_DOT = XN + (_g[12].x + _g[12].box.right() + _g[14].x + _g[14].box.left() + GAP6) / 2
R1, R_DOT, R2 = 38.0, 19.5, 25.0

LINE = [text(F, w[1], 106) for w in CLOSE[:-1]]
_sp = .235 * 106
_tot = sum(w.w for w in LINE) + 6 * _sp + 46
XL, _x = [], -_tot / 2
for w_ in LINE:
    XL.append(_x)
    _x += w_.w + _sp
X_END = XL[-1] + LINE[-1].w + 26
X_CARET = X_END + 46

H1 = [(T_TOSS, 0.0, 400), (T_NAME[0], mid(PARTS[0], XN), 268), (T_NAME[1], mid(PARTS[1], XN), 235),
      (T_NAME[2], mid(PARTS[2], XN), 70), (T_NAME[3], X_DOT)]
H2 = [(h[0], x + w_.w * .5, 128) for h, x, w_ in zip(CLOSE, XL, LINE)] + [(T(20, 4), X_END)]

SIM0, SIM1, SX = 26.5, 32.4, 3000.0


def path(t):
    """Chấm so với sợi dây: x, cao, vx, vcao, pha chạm. Khi đang bay từ tên xuống câu cuối thì cao = None."""
    if t < T_TOSS:
        return 0.0, 0.0, 0.0, 0.0, None
    if t < T_HOP:
        return bounce(t, H1, .064)
    if t < H2[0][0]:
        return 0.0, None, 0.0, 0.0, None
    return bounce(t, H2, .064)


_ts = np.arange(int((SIM1 - SIM0) * A5.SR)) / A5.SR + SIM0
_p = [path(t) for t in _ts]
_rec = A5._sim(int(2 * SX / A5.DX) + 1, len(_ts), 1 / A5.SR, A5.DX, -SX, np.array([p[0] for p in _p]),
               np.array([-9999.0 if p[1] is None else -p[1] for p in _p]), 30.0, np.zeros(1), np.full(1, 1e9), np.zeros(1), A5.SUB)
_xs = -SX + A5.DX * np.arange(_rec.shape[1])


def wave(t, x):
    k = cl((t - SIM0) * A5.SR / A5.SUB, 0, len(_rec) - 1.001)
    i = int(k)
    return np.interp(x, _xs, _rec[i] * (1 - (k - i)) + _rec[i + 1] * (k - i))


def y_line(t):
    return 540 + 62 * sss(ramp(t, T_TOSS - .06, T_NAME[0] - .08)) + 122 * sss(ramp(t, T_HOP - .02, H2[0][0] - .03))


def y_name(t):
    return y_line(min(t, T_HOP - .02)) - 110 * sss(ramp(t, T_HOP - .02, H2[0][0] + .06))


def ball_xy(t):
    """Vị trí chấm trên màn hình, bán kính, vận tốc, độ bẹp."""
    u = t - T0H
    if t < T_TOSS:
        k = ss(ramp(t, T_FOLD + .05, T_FOLD + .34))
        r = lerp(lerp(66, 84, spring(u, 3.4, .45)), R1, k)
        return 0.0, y_line(t) - R1 * ss(ramp(t, T_FOLD + .15, T_FOLD + .36)), r, 0.0, 0.0, 0.0
    x, h, vx, vh, ph = path(t)
    if h is None:                                          # vòng qua đầu cái tên, đáp xuống câu cuối
        a, b = T_HOP, H2[0][0]
        k, r = (t - a) / (b - a), lerp(R_DOT, R2, ramp(t, a, a + .1))
        y0, y1 = y_name(T_HOP - .02) - R_DOT, y_line(b) - R2
        f = lambda k: (lerp(X_DOT, H2[0][1], k), lerp(y0, y1, k) - 4 * 330 * k * (1 - k))
        p, q = f(k), f(k + .004)
        return p[0], p[1], r, (q[0] - p[0]) / .004 / (b - a), (q[1] - p[1]) / .004 / (b - a), 0.0
    q = .42 * math.sin(math.pi * ph) if ph is not None else 0
    if t < T_HOP:
        r = lerp(R1, R_DOT, spring(t - T_NAME[3] - .01, 5.5, .5))
    else:
        r = lerp(R2, 14.5, spring(t - T(20, 4) - .01, 5.0, .5))
    return x, y_line(t) - h - r * (1 - q), r, vx, -vh, q


def string(c, t):
    y = y_line(t)
    k = ramp(t, T_REEL, T_CARET - .10)
    if k < 1:
        e = inn(k, 2.2)
        a, b = lerp(-1100, X_CARET, e), lerp(1100, X_CARET + 100, e)
        xs = np.arange(a, b + 6, 6.0)
        xs[-1] = b
        ys = wave(t, xs) * (1 - k)
        for dy, w, al in ((9, 7, .05), (11, 14, .035), (13, 24, .022)):
            c.drawPath(poly(np.stack([xs, ys + dy + y], 1)), pen(INK, w, al, "butt"))
        c.drawPath(poly(np.stack([xs, ys + y], 1)), pen(INK, 6.4, cap="butt"))
    else:                                                  # sợi dây dựng lên thành con trỏ
        a = -90 * inn(ramp(t, T_CARET - .10, T_CARET), 2) - 7 * kick(t - T_CARET, 5, .05)
        if T(21, 2) <= t < T(21, 2, 3):
            return
        n = ramp(t, T_CARET - .10, T_CARET)
        c.save()
        c.translate(X_CARET, y + lerp(0, 16, n))
        c.rotate(a)
        c.drawLine(0, 0, lerp(100, 108, n), 0, pen(INK, lerp(6.4, 7.5, n), cap="butt"))
        c.restore()


def draw(c, t):
    fl = expo(ramp(t, T0H - .012, T0H + .13), 3.2)
    if fl < 1:                                             # nền cũ, chờ nền ngà loang ra
        G5.stats(c, t)
        c.save()
        c.translate(W / 2, H / 2)
        draw_star(c, t, False)
        c.restore()
    z = 1 + .022 * ss(ramp(t, T_NAME[0], DUR))
    c.save()
    cam2(c, W / 2, H / 2, z)
    c.translate(W / 2, 0)
    if fl < 1:
        c.clipPath(skia.Path.Circle(0, H / 2, 1130 * fl), skia.ClipOp.kIntersect, True)
    c.drawPaint(fill(IVORY))
    u = t - T0H
    if t < T_TOSS:
        c.save()
        c.translate(0, H / 2)
        echo(c, t)
        if t > T_FOLD:
            c.translate(0, y_line(t) - H / 2)
        draw_star(c, t)
        c.restore()
    else:
        yn, yl = y_name(t), y_line(t)
        det = ramp(t, T_HOP - .02, T_HOP + .08)
        sy = lambda t, x: wave(t, x) * (1 - det)
        c.save()
        c.translate(0, yn)
        for gl, t0, h, tone in zip(PARTS, T_NAME, H1[1:] + [(0, X_DOT)], ("sắc", "ngang", "sắc", "", "sắc")):
            if gl:
                A5.pop(c, NAME, XN + (GAP6 if gl is PARTS[4] else 0), t, t0, h[1], tone, sy=sy, gl=gl)
        if t >= T_HOP:
            ball(c, X_DOT, -R_DOT, R_DOT, 0, 0, .3 * math.exp(-(t - T_HOP) / .05))
        c.restore()
        c.save()
        c.translate(0, yl)
        for tx, x, h, (t0, _, tone, _, _) in zip(LINE, XL, H2, CLOSE):
            A5.pop(c, tx, x, t, t0, h[1], tone, sy=wave)
        c.restore()
        string(c, t)
    x, y, r, vx, vy, q = ball_xy(t)
    hgt = max(0, y_line(t) - y - r)
    soft(c, x + r * .26 + hgt * .10, y + r * .5 + hgt * .16, r * 1.5 + hgt * .05, r * 1.4 + hgt * .05, .20 * math.exp(-hgt / 420))
    ball(c, x, y, r, vx, vy, q)
    c.restore()
    a = ss(ramp(t, T(19, 2), T(19, 3)))
    if a > 0:                                              # chữ nhỏ đứng yên, không theo máy quay
        text("BeVietnam-500", "Phim không chính thức. Hình và nhạc đều dựng bằng mã.", 27).draw(c, 92, 1010, fill("#6E6C64", a))


def look(t):
    return dict(paper=.011, bloom=.045, vig=.055)


def samples(t):
    if t < T0H + .35:
        return 36
    return 24 if t < T_NAME[0] or T_HOP < t < H2[0][0] or T_REEL < t < T_CARET + .05 else 14
