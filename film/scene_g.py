"""G · OPUS 5.6 và ba con số.  (19.4 - 25.8 s)

Chấm rơi trúng dây, dây nổ thành chùm nét song song. Mỗi phách một con chữ, máy quay
quất từ ô này sang ô kia rồi lùi ra: tất cả là một tấm áp phích. Số 5 vẽ bằng 5 sợi,
số 6 bằng 6 sợi. Sau đó 5.6 mở ra thành 57.6%, 79.3%, 91.4%.
"""
from engine import *
from grid import *
from ribbon import GL, Morph, Wire, aligned, bend, _core

T0G, T1G = T(13, 1), T(17, 1)
TD = [t for t, *_ in DROP]
FIVE = [CLAY, IVORY, BLUE, GREEN, IVORY]
SIXC = [IVORY, INK, IVORY, INK, IVORY, INK]
#       chữ   khung trên áp phích        nền    sợi
CELLS = [("O", (0, 0, 480, 480), CLAY, [IVORY]), ("P", (480, 0, 960, 480), IVORY, [INK]),
         ("U", (960, 0, 1440, 480), BLUE, [INK]), ("S", (1440, 0, 1920, 480), GREEN, [IVORY]),
         ("5", (0, 480, 780, 1080), INK, FIVE), (".", (780, 480, 1140, 1080), IVORY, [INK]),
         ("6", (1140, 480, 1920, 1080), CLAY, [IVORY])]
SHOT = [(240, 240, 2.55, -2.0), (720, 240, 2.55, 1.6), (1200, 240, 2.55, -1.4), (1680, 240, 2.55, 2.0),
        (390, 780, 1.86, -1.6), (960, 800, 2.05, 0.0), (1530, 780, 1.86, 1.4), (960, 540, 1.0, 0.0)]
SHOT_T = TD + [T_POSTER]
DOT = (960.0, 928.0, 92.0)

# --- ba con số -----------------------------------------------------------------------------
# Điểm và điều kiện đo chép nguyên từ bảng của Anthropic (21.12.2026); tên mục dịch từ nhãn gốc:
# "Agentic coding", "Agentic scientific research", "Visual reasoning".
ST = [dict(d="57,6", old=47.3, new=57.6, name="Viết code", sub="FrontierCode 2.0 Main, effort xhigh",
           pal=[(INK, FIVE), (BLUE, [INK]), (IVORY, 0), (CLAY, [IVORY]), (GREEN, [IVORY])]),
      dict(d="79,3", old=58.7, new=79.3, name="Làm khoa học", sub="Terminal-Bench-Science 0.1",
           pal=[(IVORY, [INK]), (GREEN, [IVORY]), (INK, 0), (BLUE, [INK]), (CLAY, [IVORY])]),
      dict(d="91,4", old=65.3, new=91.4, name="Suy luận hình ảnh", sub="BenchCAD 2.1, có dùng công cụ",
           pal=[(CLAY, [IVORY]), (INK, FIVE), (BLUE, 0), (IVORY, [INK]), (GREEN, [IVORY])])]
WP, WS = [780, 0, 360, 780, 0], [444, 444, 168, 444, 420]
YS, LEAD, ZG = 640.0, .055, .92
PAD = 40                                                    # ô ở rìa trùm quá mép khung, máy rung cũng không lộ nền
MO = {(i, j): Morph(ST[i - 1]["d"][j], ST[i]["d"][j]) for i in (1, 2) for j in (0, 1, 3)}
T_UN = T_STAR - .32                                         # các con số bắt đầu bung thành đường thẳng
C0 = (W / 2, H / 2)
SPIN0, SP, SW = -52.0, 26 * ZG, 15 * ZG                     # góc lệch của ngôi sao lúc chạm, bước và bề dày sợi


def reflow(t):
    return spring(t - STATS[0] + .07, 2.9, .72)


def stat(t):
    return max(0, sum(t >= x - LEAD for x in STATS) - 1)


def cam_at(t):
    x, y, z, r = SHOT[0]
    lz = math.log(z)
    p = SHOT[0]
    for i, (s, tb) in enumerate(zip(SHOT[1:], SHOT_T[1:])):
        e = sss(ramp(t, tb - .125, tb + .035)) if i < 6 else sss(ramp(t, T_ZOOM - .02, T_POSTER + .05) ** .80)
        x += (s[0] - p[0]) * e
        y += (s[1] - p[1]) * e
        lz += (math.log(s[2]) - math.log(p[2])) * e
        r += (s[3] - p[3]) * e
        p = s
    if t < T_POSTER:
        i = max(0, sum(t >= b for b in TD) - 1)
        lz += .055 * math.exp(-(t - TD[i]) / .07) + .05 * cl((t - TD[i]) / .4) * (1 - sss(ramp(t, T_ZOOM - .02, T_POSTER)))
    lz += .024 * ramp(t, T_POSTER - .15, T_POSTER) * (1 - ramp(t, T_POSTER, STATS[0] - .07))
    return x, y, math.exp(lz), r


def ball_at(t):
    """Chấm nhảy từ con chữ này sang con chữ kia rồi thành dấu chấm của 5.6."""
    r = 30.0
    K = [(TD[0], 240, 240, 0), (TD[1], 480 + 262, 194, 105), (TD[2], 1200, 292, 150), (TD[3], 1680 + 40, 240 - 176 - 28, 110),
         (TD[4], 390 + 60, 540 - 30, 60), (TD[5], DOT[0], DOT[1], 210)]
    if t >= TD[5]:
        u = t - TD[5]
        hop = 0.0
        for b in (T_POSTER, T(15, 1, 3), T(15, 2), T(15, 2, 3)):
            v = (t - b) / .19
            if 0 < v < 1:
                hop = 34 * 4 * v * (1 - v)
        return DOT[0], DOT[1] - hop, lerp(r, DOT[2], spring(u, 5.0, .5)), 0, 0, .42 * math.exp(-u / .04)
    i = max(k for k in range(len(K)) if K[k][0] <= t + 1e-9)
    (a, xa, ya, _), (b, xb, yb, h) = K[i], K[i + 1]
    d = t - a
    hold = .16
    if d < hold:
        q = .30 * math.exp(-d / .03)
        bob = -9 * abs(math.sin(d * 24)) * math.exp(-d / .06)
        return xa, ya + bob, r, 0, 0, q
    u = (t - a - hold) / (b - a - hold)
    e = .003
    f = lambda u: (lerp(xa, xb, u), lerp(ya, yb, u) - 4 * h * u * (1 - u))
    x, y = f(u)
    x2, y2 = f(u + e)
    return x, y, r, (x2 - x) / e / (b - a - hold), (y2 - y) / e / (b - a - hold), 0


def enter(t, tb):
    """Đoàn tàu nét: vào trước phách một chút, tới nơi ngay sau phách."""
    return expo(ramp(t, tb - .085, tb + .20), 5.2)


def rings(c, x, y, r0, t, tb, color, w=11.5):
    """Vòng gợn lan từ dấu chấm."""
    for i in range(6):
        k = spring(t - tb - .012 * i, 4.0, .55)
        c.drawCircle(x, y, r0 + (28 + 27 * i) * k, pen(color, w * cl(k * 1.4)))


def poster(c, t):
    edge = 1700
    for i, (g, (x0, y0, x1, y1), bg, ln) in enumerate(CELLS):
        tb = TD[i]
        if t < tb - .03:
            continue
        X0, Y0 = x0 - (edge if x0 == 0 else 0), y0 - (edge if y0 == 0 else 0)
        X1, Y1 = x1 + (edge if x1 == 1920 else 0), y1 + (edge if y1 == 1080 else 0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), skia.ClipOp.kIntersect, True)
        if i == 0:                                      # nền đất nung loang tròn từ chỗ chạm
            c.drawCircle(cx, cy, 1100 * expo(ramp(t, tb, tb + .16), 5), fill(bg))
        else:
            c.drawPaint(fill(bg))
        vib = 5.0 * sum(math.exp(-(t - b) / .11) * (t >= b) for b in [tb + .06, T_POSTER, T(15, 2)])
        if i == 0:
            for j, off in enumerate(GL["O"].off):       # O là sóng tròn lan ra từ cú chạm
                k = spring(t - tb - .010 * j, 3.8, .48)
                if k > 0:
                    w = off + 5 * math.exp(-max(t - tb - .1, 0) / .12) * math.sin(t * 90 + j)
                    c.drawCircle(cx, cy, max(1, (128 + w) * k), pen(IVORY, 11.5 * cl(k)))
        elif g == ".":
            rings(c, DOT[0], DOT[1], DOT[2], t, tb, INK)
        else:
            c.translate(cx, cy)
            GL[g].draw(c, ln, bg, enter(t, tb), 0, vib, t)
        c.restore()
    if t < TD[0] + .2:                                  # sợi dây đứt đôi, rút về hai phía
        k = expo(ramp(t, TD[0], TD[0] + .13), 4)
        for s in (-1, 1):
            c.drawLine(240 + s * (20 + 700 * k), 240, 240 + s * 900, 240, pen(IVORY, 2.2, 1, "butt"))


F1, F2 = "NewsreaderD-600", "BeVietnam-600"


def percent(c, cx, cy, ln, dot, k, ang=0.0, cut=0.0):
    """% = một nét và hai chấm; xoay nửa vòng thì lại là chính nó."""
    e = expo(cl(k), 4)
    c.save()
    c.translate(cx, cy)
    c.save()
    c.rotate(ang)
    d = np.array([132.0, -238.0])
    n = np.array([238.0, 132.0]) / np.hypot(238, 132)
    for j in range(5):
        o = n * (j - 2) * 22
        e2 = cl(e * 1.12 - .03 * j) * 2 - 1
        a = -1 + cut
        if min(e2, 1 - cut) > a:
            c.drawLine(d[0] * a + o[0], d[1] * a + o[1], d[0] * min(e2, 1 - cut) + o[0], d[1] * min(e2, 1 - cut) + o[1], pen(ln[j % len(ln)], 13, 1, "butt"))
    c.restore()
    if cut <= 0:
        for x, y, q in pdots(k, ang):
            if q > 0:
                ball(c, x, y, 62 * q) if dot == CLAY else c.drawCircle(x, y, 62 * q, fill(dot))
    c.restore()


def pdots(k, ang):
    r = math.radians(ang)
    return [(s * (118 * math.cos(r) - 128 * math.sin(r)), s * (118 * math.sin(r) + 128 * math.cos(r)), spring((k - dl) * .5, 4.4, .5))
            for s, dl in ((-1, .25), (1, .4))]


def comma(c, x, y, r, k):
    """Dấu phẩy: chấm mọc thêm một nét."""
    if k > .02:
        p = bez((.40, .05), ((.66, .70), (.40, 1.32), (-.34, 1.74)), n=24)[:max(3, int(25 * cl(k)))]
        h = np.linspace(.56, .05, len(p)) * min(1, k * 1.5)
        c.drawPath(strip(p * r + [x, y], h * r), fill(mix(CLAY, "#B4573A", .30)))


def cells(t):
    """Khung các ô ở thời điểm t: [(x0, x1)], y0, y1."""
    q = reflow(t)
    w = [max(0, lerp(a, b, q)) for a, b in zip(WP, WS)]
    x = np.concatenate([[0], np.cumsum(w)]) * 1920 / sum(w)
    return list(zip(x[:-1], x[1:])), lerp(480, 0, q), lerp(1080, YS, q)


def dot_state(t):
    """Chấm (dấu phẩy) trong đoạn ba con số: x, y, r, bẹp, đuôi."""
    X, y0, y1 = cells(t)
    q, i = reflow(t), stat(t)
    u = t - STATS[i]
    v = (u + .19) / .19 if i else -1
    if i < 2:                                            # nhún lấy đà trước khi sang số mới
        v = max(v, (t - STATS[i + 1] + .19) / .19)
    hop = 120 * 4 * v * (1 - v) if 0 < v < 1 else 0
    r = lerp(DOT[2], 54, q)
    y = lerp(DOT[1], (y0 + y1) / 2 + 221 - 54, q)
    sq = .30 * math.exp(-max(u, 0) / .045) * (i > 0 and u >= 0)
    return (X[2][0] + X[2][1]) / 2, y - hop, r, sq, spring(t - STATS[0] - .02, 3.8, .5)


def stats(c, t):
    q, i = reflow(t), stat(t)
    s, tb = ST[i], STATS[i]
    u = t - tb
    if q < .98:                                          # hàng trên của áp phích trượt lên khỏi khung
        c.save()
        c.translate(0, -700 * q)
        for g, (x0, y0, x1, y1), bg, ln in CELLS[:4]:
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(x0 - PAD * (x0 == 0), y0 - PAD, x1 + PAD * (x1 == W), y1), skia.ClipOp.kIntersect, True)
            c.drawPaint(fill(bg))
            c.translate((x0 + x1) / 2, (y0 + y1) / 2)
            GL[g].draw(c, ln, bg)
            c.restore()
        c.restore()
    X, y0, y1 = cells(t)
    m = spring(u + LEAD, 2.9, .50)
    vib = 5.5 * math.exp(-max(u - .1, 0) / .10) * (u > .1) + 5 * ramp(t, T(16, 4), T_UN) ** 2
    un = ramp(t, T_UN, T_STAR)
    bx, by, br, sq, tail = dot_state(t)
    for j, (xa, xb) in enumerate(X):
        if xb - xa < 2:
            continue
        cx, cy = (xa + xb) / 2, (y0 + y1) / 2
        xl, xr, yt = xa - PAD * (j == 0), xb + PAD * (j == 4), y0 - PAD * ss(ramp(q, .88, .96))
        e = expo(ramp(u, -.045 + .014 * j, .075 + .014 * j), 4) if i else 1.0
        for side in ((0, 1) if e < 1 else (1,)):         # màu mới quét qua, nét đổi màu đúng tại mép quét
            bg, ln = ST[i - 1 + side]["pal"][j] if i else s["pal"][j]
            h = (y1 - yt) * (e if side else 1)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(xl, y1 - h, xr, y1) if j % 2 else skia.Rect.MakeLTRB(xl, yt, xr, yt + h), skia.ClipOp.kIntersect, True)
            c.drawPaint(fill(bg))
            if j == 2:
                if q < .9:
                    rings(c, bx, by, br, 99, 0, mix(INK, IVORY, cl(q * 1.2)), 11.5 * (1 - cl(q * 1.1)))
                if un <= 0:
                    comma(c, bx, by, br, tail)
                    ball(c, bx, by, br, 0, 0, sq)
            elif j == 4:
                percent(c, cx, cy, ln, CLAY if bg != CLAY else IVORY, 9 if i else max(0, u / .30),
                        180 * i - 180 * (1 - spring(u + LEAD, 2.2, .62)) if i else 0, cl(un * 1.6))
            elif un <= 0:
                c.translate(cx, cy)
                z = lerp(1, ZG, q)
                c.scale(z, z)
                if i and u < .9:
                    MO[i, j].draw(c, ln, ln, bg, m, vib, t)
                else:
                    kin = expo(ramp(t, tb - .03 + .025 * j, tb + .24 + .025 * j), 5) if j == 1 and not i else 1.0
                    GL[s["d"][j]].draw(c, ln, bg, kin, 0, vib, t)
            c.restore()
    strip_(c, t, i, q, u)
    if 0 < un < 1:
        unravel(c, t)
        converge(c, t)


# --- bung ra: ba chữ số thành ba bó dây, ba chấm thành một ---------------------------------------
def _rays():
    o, X = [], cells(STATS[2] + .7)[0]
    ang = [SPIN0 + 60, SPIN0 + 120, SPIN0 + 180]
    for j, a in zip((0, 1, 3), ang):
        cx, d = sum(X[j]) / 2, np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        g = GL[ST[2]["d"][j]]
        parts = _core(g)
        ends = [(-1300, 1300)] if len(parts) == 1 else [(-1300, 0), (0, 1300)]
        for p, pc, (e0, e1) in zip(parts, g.pieces, ends):
            A = Wire(p * ZG + [cx, YS / 2])
            B, rev = aligned(A, Wire(np.array(C0) + d * np.linspace(e0, e1, 60)[:, None]))
            cut = int(Wire.N * (pc.split - pc.ext) / pc.L) if pc.split else 0
            o.append((j, A, B, *ST[2]["pal"][j], cut, cut or getattr(pc, "over", False)))
    return o


RAYS = _rays()


def unravel(c, t):
    q = inn(ramp(t, T_UN, T_STAR), 2.3)
    v = 7 * math.sin(math.pi * cl(q * 1.4)) if q < .72 else 0
    v0 = 5 * ZG * math.exp(-(t - T_UN) / .035)              # rung nốt nhịp rung cũ, không tắt đột ngột
    X, y0, y1 = cells(t)
    case = (4 * SP + SW + (SP - SW) * 1.6) * (1 - ss(ramp(t, T_UN, T_UN + .15)))
    x = np.linspace(0, 1, Wire.N + 1)
    for j, A, B, bg, ln, cut, over in RAYS:
        p, n = bend(A, B, q)

        def strands(a, b):
            for i in range(5):
                o = (i - 2) * SP + v * np.sin(9 * x) * math.cos(t * 160 + i) \
                    + v0 * np.sin(np.pi * (2 + i % 3) * x) * math.cos(t * (118 + 13 * i) + i * 1.7)
                c.drawPath(poly((p + n * o[:, None])[a:b]), pen(ln[i % len(ln)], SW, cap="butt"))
        if cut:                                             # phần đuôi nằm dưới, như lúc còn là con số
            strands(cut - 2, None)
        if over and case > 1:                               # nền che chỗ giao co dần lại, để nét dưới lộ ra êm
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(X[j][0], y0, X[j][1], y1))
            c.drawPath(poly(p[:cut] if cut else p), pen(bg, case, cap="butt"))
            c.restore()
        strands(0, cut + 1 if cut else None)


def converge(c, t):
    """Dấu phẩy và hai chấm của % cùng rơi vào tâm, nhập làm một."""
    k = inn(ramp(t, T_UN, T_STAR), 2.6)
    X, y0, y1 = cells(t)
    bx, by, br, _, _ = dot_state(t)
    px, py = sum(X[4]) / 2, (y0 + y1) / 2
    P = [(px + x, py + y, 62) for x, y, _ in pdots(9, 0)] + [(bx, by, br)]
    comma(c, bx, by, br, 1 - 4 * ramp(t, T_UN, T_STAR))
    for x, y, r in P:
        f = lambda k: (lerp(x, C0[0], k), lerp(y, C0[1], k))
        a, b = f(k), f(inn(ramp(t + .003, T_UN, T_STAR), 2.6))
        ball(c, a[0], a[1], lerp(r, 66, k), (b[0] - a[0]) / .003, (b[1] - a[1]) / .003)


def roll(c, new, old, u, x, y, size, f, color, anchor=0.0):
    """Dòng chữ lật lên theo phách."""
    k = expo(ramp(u, -.02, .22), 6)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, y - size * 1.02, W, y + size * .34))
    text(f, new, size).draw(c, x, y + size * 1.3 * (1 - k), fill(color), anchor)
    if old and k < 1:
        text(f, old, size).draw(c, x, y - size * 1.35 * k, fill(color), anchor)
    c.restore()


def strip_(c, t, i, q, u):
    yy = lerp(1080, YS, q)
    c.save()
    c.translate(0, yy - YS)
    c.drawRect(skia.Rect.MakeLTRB(-10, YS, W + 10, YS + 700), fill(INK))
    s, p = ST[i], ST[i - 1] if i else None
    roll(c, s["name"], p and p["name"], u, 84, 808, 101, F1, IVORY)
    roll(c, s["sub"], p and p["sub"], u - .03, 89, 884, 42, F2, MID)
    x0, L = 1240.0, 500.0
    vn = lambda v: f"{v:.1f}".replace(".", ",")
    for n, (lab, key, y, color) in enumerate((("Opus 5.5", "old", 772, MID), ("Opus 5.6", "new", 872, IVORY))):
        a = expo(ramp(t, STATS[0] + .02, STATS[0] + .2), 5)
        text(F2, lab, 46).draw(c, x0 - 34 - 60 * (1 - a), y + 16, fill(color, a), 1.0)
        prev = p[key] if p else 0
        v = lerp(prev, s[key], spring(u + LEAD - .02 - .03 * n, 3.4, .55))
        num = lerp(prev, s[key], expo(ramp(u, -LEAD + .03 * n, .20 + .03 * n), 5))
        xe = x0 + L * v / 100
        c.drawLine(x0, y, xe, y, pen(MID if n == 0 else CLAY, 7 if n == 0 else 11, 1))
        if n == 0:
            c.drawCircle(xe, y, 15, fill(MID))
        else:
            ball(c, xe, y, 25)
        text("BeVietnam-800", vn(num), 48).draw(c, xe + 42, y + 17, fill(color, a))
    text("BeVietnam-500", "Nguồn: Anthropic, 21.12.2026. Điểm do hãng tự công bố.", 27).draw(c, 90, 1024, fill(MID, .85))
    c.restore()


def draw(c, t):
    c.clear(col(INK))
    hits = [(b, 15) for b in TD] + [(T_POSTER, 12)] + [(b, 9) for b in STATS]
    dx, dy, rot = shake(t, hits, tau=.06)
    if t < STATS[0] - .07:
        x, y, z, r = cam_at(t)
        c.save()
        cam2(c, x + dx / z, y + dy / z, z, r + rot * .5)
        poster(c, t)
        bx, by, br, vx, vy, sq = ball_at(t)
        soft(c, bx + 5, by + br * .55, br * 1.35, br * 1.1, .34)
        ball(c, bx, by, br, vx, vy, sq)
        c.restore()
    else:
        c.save()
        c.translate(dx, dy)
        stats(c, t)
        c.restore()


def look(t):
    return dict(paper=.006, bloom=.045, vig=.045)


def samples(t):
    if any(-.14 < t - b < .05 for b in SHOT_T[1:7]) or T0G <= t < T0G + .07:
        return 48
    if t > T_UN:
        return 32
    if T_ZOOM - .03 < t < T_POSTER + .05 or any(-.06 < t - b < .18 for b in STATS) or t < T0G + .1:
        return 28
    return 14
