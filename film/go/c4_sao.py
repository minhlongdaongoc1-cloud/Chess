"""8,5 – 10,5 s. Gõ vào nút gửi: máy quay lao vào mặt trống tí hon, các vành bung thành quả cầu thiên văn. NGÔI SAO TRẢ LỜI."""
from chung import *
import c3_o
import trong

A, B, C, D = T(5), T(5, 2), T(5, 3), T(6)
# mỗi nhóm vành quay quanh một trục riêng: (các vành, góc nghiêng, hướng trục, tốc độ trục, tự xoay)
# (hai vành lớn chỉ đảo quanh trục ngang và trục dọc để không che bốn chữ ở bốn góc)
GR = [(("v6", "v7", "vien"), 69, -21, 23, .5), (("chim",), 63, 110, -18, -1.1), (("v4", "huou", "v5"), 71, 142, 27, .9), (("nguoi",), 50, 212, -52, -1.3),
      (("v1", "v2", "v3"), 64, 290, 60, 1.6)]
RAD = [(890, 1002), (737, 890), (527, 738), (349, 527), (220, 348)]


def rot3(tilt_, axis, spin=0.0):
    """Nghiêng quanh một trục nằm trong mặt phẳng (độ)."""
    a, b = math.radians(axis), math.radians(tilt_)
    x, y = math.cos(a), math.sin(a)
    c, s = math.cos(b), math.sin(b)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c), y * s], [x * y * (1 - c), c + y * y * (1 - c), -x * s], [-y * s, x * s, c]])


def orb(R, z, cx, cy, D=2600):
    """Mặt phẳng qua tâm, xoay theo R, nhìn phối cảnh. Trục thứ ba hướng về người xem."""
    P = np.array([[z, 0, 0], [0, z, 0], [0, 0, 1.0]])
    F = np.array([[1, 0, -cx / D], [0, 1, -cy / D], [0, 0, -1 / D]]) @ P @ np.column_stack([R[:, 0], R[:, 1], [0, 0, 0]])
    F[:, 2] = [cx, cy, 1]
    return View(F, R)


def opening(t):
    """0 = mặt trống phẳng, 1 = quả cầu mở hết."""
    return spring(t - A - .16, 1.35, .62) * (1 - io(ramp(t, T(5, 4) + .05, D - .02), 3))


def dive(t):
    """Cỡ và tâm của mặt trống trên màn hình."""
    k = out(ramp(t, A - .01, A + .50), 3)
    u, v, z = c3_o.cam(A)
    x0, y0 = 960 + (c3_o.BX - u) * z, 540
    r0 = c3_o.R0 * z / 214
    s = r0 * (.53 / r0) ** k
    e = io(ramp(t, T(5, 4) + .05, D), 3)
    x, y, _ = shake(t, [(A, 26), (B, 10), (C, 10)])
    import c5_ten
    zd, xd, yd = c5_ten.dot(D)
    s *= 1 + .07 * ramp(t, A + .5, D)
    return s * (zd / s) ** e, lerp(lerp(x0, 960, k), xd, e) + x, lerp(lerp(y0, 540, k), yd, e) + y


def ring_view(t, i, z, cx, cy):
    _, ti, ax, sp, _ = GR[i]
    o = opening(t)
    e = t - A
    return orb(rot3(ti * o, ax + sp * e * (1 + .8 * math.exp(-e / .5))), z, cx, cy)


def ring_draw(c, t, i, front, dv):
    z, cx, cy = dv(t)
    V = ring_view(t, i, z, cx, cy)
    n = V.R[2, :2]
    c.save()
    V.on(c)
    if abs(n[0]) + abs(n[1]) > 1e-4:                                   # nửa trước / nửa sau theo độ sâu
        c.rotate(math.degrees(math.atan2(n[1], n[0])))
        c.clipRect(skia.Rect.MakeLTRB(0, -1100, 1100, 1100) if front else skia.Rect.MakeLTRB(-1100, -1100, 1.5, 1100), True)
        c.rotate(-math.degrees(math.atan2(n[1], n[0])))
    elif not front:
        c.restore()
        return
    r0, r1 = RAD[i]
    j = 4 - i                                                         # vành chui ra từ sau ngôi sao, trong trước ngoài sau
    q = out(ramp(t, A + .025 * j, A + .24 + .045 * j), 3)
    c.scale(lerp(210 / r1, 1, q), lerp(210 / r1, 1, q))
    c.drawCircle(0, 0, (r0 + r1) / 2, line(THEN, r1 - r0))
    q = GR[i][4] * (t - A)
    for k in GR[i][0]:
        trong.drum(c, {n: float(n == k) for n in trong.BANDS}, {k: q}, ph=(t - A) * 2, base=False)
    for r in (r0, r1):
        c.drawCircle(0, 0, r, line(GOLD, 5))
    c.restore()


def sphere(S, t, front, L, rip, dv=dive, **k):
    z, cx, cy = dv(t)
    for i in range(5):
        V = ring_view(t, i, z, cx, cy)
        S.layer(lambda c, t: ring_draw(c, t, i, front, dv), **V.par(L=L, rip=[(0, 0, r[2] / z, r[3] / z, r[4]) for r in rip], texs=.7, relief=1.1, tu=200 * i, tv=310 * i, **k))


def star_disc(S, t, L, rip, dv=dive, **k):
    z, cx, cy = dv(t)
    g = .35 * opening(t)
    R = rot3(16 * g * 2, 60 * (t - A))
    V = orb(R, z, cx, cy)

    def d_(c, t):
        z, cx, cy = dv(t)
        orb(R, z, cx, cy).on(c)
        c.rotate(-24 * (t - A) * opening(t))
        trong.drum(c, {n: float(n == "sao") for n in trong.BANDS}, base=False)
    S.layer(d_, **V.par(L=L, rip=[(0, 0, r[2] / z, r[3] / z, r[4]) for r in rip], texs=.9, **SAO, **k))


def tia(c, t):
    """Mười bốn cánh sao phóng dài ra khỏi khung đúng lúc gõ, rồi rút về thành ngôi sao."""
    d = t - A
    z, cx, cy = dive(t)
    q = 1 + 1.5 * math.exp(-max(d, 0) / .10)                              # lúc mới bắn ra, gốc tia dày hơn
    r0, r1 = 78 * z * q, 205 * z + 2500 * out(cl((d + .012) / .07), 2.2) * (1 - out(ramp(d, .09, .44), 2.4))
    c.save()
    c.translate(cx, cy)
    c.rotate(-24 * d * opening(t))
    n = trong.RAYS
    for i in range(n):
        a = -math.pi / 2 + i * TAU / n
        e = [(0, 0), (r1 * math.cos(a), r1 * math.sin(a))]
        for s, m in ((-1, GOLD), (1, tuple(.50 * g + .50 * k for g, k in zip(GOLD, SON)))):       # hai mặt vát, một sáng một sẫm
            c.drawPath(poly([e[0], (r0 * math.cos(a + s * math.pi / n), r0 * math.sin(a + s * math.pi / n)), e[1]], True), ink(m))
    c.restore()


def paint(S, t):
    d = t - A
    z, cx, cy = dive(t)
    fl = math.exp(-d / .11)
    L = (960 + 520 * math.sin(d * 1.7), 170, 820)
    rip = wave(t, [(A, cx, cy, 1.25), (B, 330, 240, .8), (T(5, 2, 3), 1600, 240, .8), (C, 330, 920, .8), (T(5, 3, 3), 1600, 920, .8), (T(5, 4), cx, cy, .5), (T(5, 4, 2), cx, cy, .5), (T(5, 4, 3), cx, cy, .5)], c=2500, amp=.95)
    par = dict(L=L, rip=rip)
    S.ground(**par, coat=.016 + .07 * fl, expo=1 + .8 * fl, fleck=1.4)
    if d < .3:                                                        # viền ô nhập văng ra ngoài khung
        zc = z / (c3_o.R0 / 214)
        q = profile([(0, 2.6 * min(zc, 6), GOLD, 1 - ramp(d, .1, .3), 2)], -200, 400)
        S.layer(pre=lambda S: S.rings(sdf("hop"), (cx - (c3_o.BX - 960) * zc, cy, zc), sdf("hop"), (cx, cy, zc), 2.0, 0, q, -200, .5), **par)
    ex = dict(expo=1 + .9 * fl)
    sphere(S, t, False, L, rip, **ex)
    e, z = D - .20, 222
    W4 = [("NGÔI", 64, 300, 0, B), ("SAO", 1856, 300, 1, T(5, 2, 3)), ("TRẢ", 64, 1010, 0, C), ("LỜI", 1856, 1010, 1, T(5, 3, 3))]
    star_disc(S, t, L, rip, **ex)
    sphere(S, t, True, L, rip, **ex)
    # chữ nằm trên cùng để vành nào lướt qua cũng không che mất
    S.layer(lambda c, t: [words(c, t, w, x, y, z, a - .035, e, BIG, GOLD, h, dur=.24) for w, x, y, h, a in W4], K=4, relief=1.3, tu=150, tv=620, **par)
    if d < .5:
        S.layer(tia, K=10, relief=1.6, texs=.9, **par, **ex)
        star_disc(S, t, L, rip, **ex)
    burst(S, A, cx, cy, 9000, 3300, .26, 1.5, 120, 1.9, key=30)
    for n, (_, x, y, h, a) in enumerate(W4):
        burst(S, a, x + (280 if h == 0 else -280), y - 80, 1500, 1500, .22, .8, 300, key=31 + n)
    return dict(bloom=.10 + .16 * fl, halo=.07 + .16 * fl, vig=.28)
