"""D · Thành mã.  (9.0 - 13.0 s)

Chữ "mã" khổng lồ lùi lại, hoá ra nằm trong một dòng chú thích. Mã chạy được năm nốt
thì khựng vì range(5): tự soát, tự sửa thành 6, chạy lại trọn câu.
"""
import scene_c as C
from engine import *
from grid import *

T0D, T1D = T(6, 3), T(9, 1)
FN, FB, FS = "JBMono-500", "JBMono-800", 78
CW = text(FN, "m", FS).w
X0, R = 322.0, 30
ROW = [214, 352, 462, 640, 750]
STR, NUM, FUN, DIM = "#A9BE8C", IVORY, "#8DB4DC", "#8B897F"
SRC = [
    [("# Thành ", DIM), ("mã", IVORY), (".", CLAY)],
    [("dây", IVORY), (" = [", DIM), ('"ngang"', 0), (", ", DIM), ('"sắc"', 1), (", ", DIM), ('"huyền"', 2), (",", DIM)],
    [("       ", DIM), ('"hỏi"', 3), (", ", DIM), ('"nặng"', 4), (", ", DIM), ('"ngã"', 5), ("]", DIM)],
    [("for", CLAY), (" i ", IVORY), ("in", CLAY), (" ", DIM), ("range", FUN), ("(", DIM), ("5", "n"), (")", DIM), (":", DIM)],
    [("    ", DIM), ("gảy", FUN), ("(", DIM), ("dây", IVORY), ("[", DIM), ("i", IVORY), ("]", DIM), (")", DIM)],
]
# rải thành từng ký tự: (hàng, cột, ký tự, màu, tên thứ mấy, thứ tự gõ)
CH, NAME = [], {}
for r, segs in enumerate(SRC):
    q = 0
    for s, k in segs:
        if isinstance(k, int):
            NAME[k] = (X0 + (q + len(s) / 2) * CW, ROW[r], len(s) * CW)
        for ch in s:
            CH.append((r, q, ch, k))
            q += 1
TYPED = [i for i, c in enumerate(CH) if c[2] != " " and not (c[0] == 0 and c[2] in "mã")]
_at = {i: T0D + .05 + 26 * .0285 * n / len(TYPED) for n, i in enumerate(TYPED)}
X5 = X0 + 15 * CW                                           # ô của chữ số trong range( )
XM = X0 + 8 * CW                                            # "mã" trong dòng chú thích
S5 = C.CARDS[5][1]
Z0 = S5 / FS


# --- camera ------------------------------------------------------------------------------
def cam_at(t):
    """(tâm x, tâm y, phóng) trong toạ độ mã."""
    wide = (936.0, 482.0, 1.0)
    if t < T(7, 3):
        k = 1 - sss(ramp(t, T0D - .02, T0D + .50) ** .72)
        z = math.exp(math.log(Z0) * k)
        # phép phóng thuần quanh một điểm cố định, để "mã" lùi thẳng về chỗ của nó
        fx = (C.X0[5] - Z0 * (XM - wide[0]) - W / 2) / (1 - Z0) + wide[0]
        fy = (C.BASE - Z0 * (ROW[0] - wide[1]) - H / 2) / (1 - Z0) + wide[1]
        x, y = fx + (wide[0] - fx) / z, fy + (wide[1] - fy) / z
        return x, y, z
    a = expo(ramp(t, T_STOP + .05, T_KNOCK - .02), 5)
    b = sss(ramp(t, T_FLAT + .02, T_FLAT + .34))
    k = a * (1 - b)
    z = math.exp(math.log(2.75) * k) * (1 + .02 * ramp(t, T(7, 3), T_STOP) + .05 * ramp(t, T_KNOCK, T_FLAT) * k)
    f = k ** .8
    return lerp(wide[0], X5 - 10, f), lerp(lerp(wide[1], 556, b), ROW[3] + 42, f), z


# --- đường đi của chấm ----------------------------------------------------------------------
_top = lambda i: (NAME[i][0], NAME[i][1] - 66 - R)
_gut = lambda r: (X0 - 46, ROW[r] - 26)
KEYS = [(9.56, X0 + 10.5 * CW, ROW[0] - 8, 0)] + [(T(7, 1) + .2 * i, *_gut(i + 1), 190 if i == 0 else 58) for i in range(4)] \
    + [(t, *_top(i), 210 if i == 0 else 52 if i != 3 else 78) for i, t in enumerate(RUN1)]
P5 = (X5 + CW / 2, ROW[3] - 28)
KEYS2 = [(T_SIX + .03, *P5, 0)] + [(t, *_top(i), 330 if i == 0 else 56 if i != 3 else 84) for i, t in enumerate(RUN2)]


def _arc(t, K):
    i = max(k for k in range(len(K)) if K[k][0] <= t)
    if i == len(K) - 1:
        return K[i][1], K[i][2], t - K[i][0]
    (a, xa, ya, _), (b, xb, yb, h) = K[i], K[i + 1]
    u = (t - a) / (b - a)
    return lerp(xa, xb, u), lerp(ya, yb, u) - 4 * h * u * (1 - u), t - a


def ball_at(t):
    if t < T_STOP:
        return _arc(t, KEYS)
    x5, y5 = NAME[4][0], NAME[4][1] - 66 - R
    halt = (lerp(NAME[4][0], NAME[5][0], .70), y5 - 78)
    if t < T_STOP + .10:                                  # khựng giữa không trung
        u = t - T_STOP
        j = 9 * math.exp(-u / .035) * math.sin(TAU * 34 * u)
        return halt[0] + j, halt[1], 1
    back = (P5[0] - 205, P5[1])
    if t < T_KNOCK - .055:                                # lùi về lấy đà bên trái số 5
        u = sss(ramp(t, T_STOP + .10, T_KNOCK - .075))
        return lerp(halt[0], back[0], u), lerp(halt[1], back[1], u ** 1.6), 1
    if t < T_KNOCK:
        u = ramp(t, T_KNOCK - .055, T_KNOCK) ** 1.7
        return lerp(back[0], P5[0] - 26, u), back[1], 1
    if t < T_SIX + .03:
        return P5[0] - 26 * math.exp(-(t - T_KNOCK) / .03), P5[1], t - T_KNOCK
    return _arc(t, KEYS2)


def lit(i, t):
    """Độ sáng của tên thứ i (0..1) và cú nảy tại thời điểm chạm."""
    a = RUN1[i] if i < 5 else 99
    b = RUN2[i]
    off = ss(ramp(t, T_FLAT + .05, T_FLAT + .25))
    k1 = pulse(t - a, .02, 9) * (1 - off) if t < b else 0
    k = max(k1, 1.0 if t >= b else 0)
    last = b if t >= b else a
    return k, kick(t - last, 5.5, .07) if t >= last else 0.0


def draw_code(c, t, z):
    band = None
    for i in range(4):
        if T(7, 1) + .2 * i <= t < T_STOP + .1:
            band = i + 1
    if band:
        y = ROW[min(band, 4)]
        a = ss(ramp(t, T(7, 1), T(7, 1) + .06)) * (1 - ramp(t, T_STOP, T_STOP + .1))
        c.drawRect(skia.Rect.MakeLTRB(-600, y - 78, 2600, y + 30), fill("#23221F", a))
    for r in range(1, 5):
        k = ss(ramp(t, _at[next(i for i in TYPED if CH[i][0] == r)], T0D + .85))
        n = text(FN, str(r), 50)
        n.draw(c, X0 - 118, ROW[r], fill("#55534C", k), 1.0)
    fix = t >= T_KNOCK
    foc = ss(ramp(t, T_STOP + .05, T_STOP + .2)) * (1 - ss(ramp(t, T_FLAT + .04, T_FLAT + .3)))
    for i, (r, q, ch, k) in enumerate(CH):
        if ch == " ":
            continue
        x, y = X0 + q * CW, ROW[r]
        if r == 0 and ch in "mã" and k == IVORY:
            text(FB, "m" if ch == "m" else "a", FS).draw(c, x, y, fill(IVORY))
            continue
        if t < _at[i]:
            continue
        u = t - _at[i]
        pop = 1 + .5 * math.exp(-u / .03)
        if k == "n":
            if not fix:
                e = pulse(t - T_STOP, .03, .5)
                text(FB, "5", FS).draw(c, x + 5 * kick(t - T_STOP, 26, .07), y, fill(mix(NUM, CLAY, .0 + e)), 0, pop)
            continue
        if ch == "." and r == 0:
            c.drawCircle(x + CW / 2, y - 8, 8.5, fill(CLAY))
            continue
        fnt, dy, color = FN, 0.0, k
        if isinstance(k, int):
            l, b = lit(k, t)
            color, dy = mix(STR, "#FFFFFF", l), 15 * b
            fnt = FB if l > .5 else FN
            if ch == '"':
                color, fnt = STR, FN
        elif r == 3 and ch in "()" and t > T_KNOCK:
            dy = 0
            x += (7 if ch == ")" else -3) * kick(t - T_KNOCK, 9, .08)
        text(fnt, ch, FS).draw(c, x, y + dy, fill(color, 1 if r == 3 else 1 - .72 * foc), 0, pop)
    # con trỏ gõ
    done = [i for i in TYPED if _at[i] <= t]
    if done and t < T(7, 1):
        r, q, *_ = CH[done[-1]]
        c.drawRect(skia.Rect.MakeXYWH(X0 + (q + 1) * CW + 5, ROW[r] - 62, CW * .82, 78), fill(CLAY))


def squiggle(c, t):
    if t < T_STOP:
        return
    k = expo(ramp(t, T_STOP, T_STOP + .10), 4)
    d = t - T_FLAT
    a = 7.5 * (1 + 1.1 * math.exp(-(t - T_STOP) / .05))
    if d > 0:
        a = 13 * math.exp(-d / .075) * math.cos(TAU * 13 * d)
    gone = inn(ramp(t, T_FLAT + .20, T_FLAT + .34), 2)
    xa, xb = X5 - 8, X5 + CW + 8
    ext = 5 * CW * expo(ramp(t, T_FLAT, T_FLAT + .16), 5)
    xa, xb = xa - ext, xb + ext * .32
    x = np.linspace(lerp(xa, xb, gone), lerp(xa, xb, k), 90)
    if x[-1] - x[0] < 2:
        return
    y = ROW[3] + 25 + a * np.sin((x - xa) / 19.0 * math.pi + (t - T_STOP) * 26 * (d < 0))
    c.drawPath(poly(np.stack([x, y], 1)), pen(mix(CLAY, IVORY, cl(d * 9)), 6.2))


def digits(c, t):
    b = text(FB, "5", FS)
    u = t - T_KNOCK
    if 0 <= u < .5:                                         # số 5 bị đánh bật
        c.save()
        c.translate(P5[0] + 1750 * u, P5[1] - 420 * u + 1500 * u * u)
        c.rotate(1250 * u)
        c.translate(-b.w / 2, 28)
        c.drawPath(b.path, fill(CLAY))
        c.restore()
    u = t - T_SIX
    if u > -.13:                                            # số 6 rơi vào chỗ
        y = -430 * (1 - ramp(u, -.13, 0) ** 1.8) if u < 0 else -14 * abs(math.sin(min(u, .16) / .16 * math.pi)) * (u < .16)
        q = .30 * math.exp(-max(u, 0) / .04) * (u >= 0)
        s = text(FB, "6", FS)
        c.save()
        c.translate(X5 + CW / 2, ROW[3] + y)
        c.scale(1 + q * .6, 1 - q)
        c.translate(-s.w / 2, 0)
        c.drawPath(s.path, fill(mix(CLAY, NUM, ss(ramp(t, RUN2[-1] - .2, RUN2[-1])))))
        c.restore()


def draw(c, t):
    c.clear(col(INK))
    x, y, z = cam_at(t)
    dx, dy, rot = shake(t, [(T_STOP, 10), (T_KNOCK, 13), (T_SIX, 8)], tau=.05)
    c.save()
    cam2(c, x + dx / z, y + dy / z, z, rot)
    draw_code(c, t, z)
    # dấu ngã của "mã": đúng cái nét ở cảnh trước, giờ bé lại
    k = 1 / Z0
    C.mark(c, 5, 5, 0, XM + (C.MX[5] - C.X0[5]) * k, ROW[0] + (C.MY + 14 - C.BASE) * k, CLAY, k)
    squiggle(c, t)
    digits(c, t)
    c.restore()
    a = 1 - ramp(t, T0D, T0D + .09)
    if a > 0:                                               # nhãn của cảnh C rút đi
        text(A_, C.CAP2, 66).draw(c, 92, 1004 + 90 * (1 - a) ** 2, fill(IVORY, a))
        text(C.CARDS[5][0], "ngã", 74).draw(c, W - 92, 1004 + 90 * (1 - a) ** 2, fill(IVORY, a), 1.0)
    captions(c, t)
    draw_ball(c, t, x, y, z)


A_ = "NewsreaderD-600"
_c1, _c2 = text(A_, "Tự soát.", 128), text(A_, "Tự sửa.", 128)


def captions(c, t):
    x = (W - _c1.w - 46 - _c2.w) / 2
    for tx, t0, xx in ((_c1, T_STOP + .10, x), (_c2, T_SIX, x + _c1.w + 46)):
        u = t - t0
        if u <= 0:
            continue
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, 820, W, H))
        for i, g in enumerate(tx.glyphs):
            k = spring(u - i * .012, 5.0, .62)
            c.save()
            c.translate(xx + g.x, 972 + 190 * (1 - k))
            c.drawPath(g.path, fill(CLAY if i == len(tx.glyphs) - 1 else IVORY))
            c.restore()
        c.restore()


def draw_ball(c, t, x, y, z):
    if t < KEYS[0][0]:
        return
    bx, by, d = ball_at(t)
    e = .004
    b2 = ball_at(t + e)
    vx, vy = (b2[0] - bx) / e, (b2[1] - by) / e
    if math.hypot(vx, vy) > 9000 or t > T_STOP - .004 and t < T_STOP + .11:
        vx = vy = 0
    r = R * lerp(.28, 1, out(ramp(t, KEYS[0][0], KEYS[0][0] + .12), 2))
    sq = .30 * math.exp(-d / .022) if d < .2 and t > T(7, 1) else 0
    if T_SIX - .012 < t < T_SIX + .05:
        sq = .55 * math.exp(-abs(t - T_SIX - .01) / .02)
        vx = vy = 0
    sx, sy = (bx - x) * z + W / 2, (by - y) * z + H / 2
    g = ramp(t, RUN2[-1] + .03, T1D - .006)
    if g > 0:                                               # chấm phồng lên, nuốt cả khung hình
        up = 1 - (1 - cl(g / .55)) ** 2
        sy -= 210 * up
        k = g ** 1.15
        sx, sy = lerp(sx, W / 2, ss(k)), lerp(sy, H / 2, ss(k))
        ball(c, sx, sy, R * z * math.exp(math.log(42) * g ** 2.0), 0, -900 * (1 - g) ** 3, flat=ss(ramp(g, .45, .95)))
        return
    ball(c, sx, sy, r * z, vx * z, vy * z, sq)


def look(t):
    return dict(paper=.004, bloom=.06, bloom_sigma=11, vig=.05)


def samples(t):
    if t < T0D + .4 or t > RUN2[-1] + .15 or T_STOP < t < T_KNOCK + .1 or T_FLAT < t < T_FLAT + .4:
        return 26
    return 14
