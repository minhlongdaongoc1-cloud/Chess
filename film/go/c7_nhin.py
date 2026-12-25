"""16,5 – 20,5 s. NHÌN: mặt trống quay tít, chớp mắt một cái, mọi hình khắc cử động, rồi đàn chim bay khỏi mặt trống."""
from chung import *
import tieude
import trong

A, LOCK, NEAR, FLY, END = T(9), T(9, 3), T(10), T(10, 3), T(11)
CX, CY, Z0 = 1300, 470, .58


def angle(t):
    """Góc quay của mặt trống (radian): tăng tốc tới lúc chớp mắt, rồi trôi chậm."""
    if t < LOCK:
        return 23 * inn(ramp(t, A, LOCK), 2.3)
    return .15 * (t - LOCK) + .10 * spring(t - LOCK, 2, .4)


def dust_target(c):
    c.translate(CX, CY)
    c.scale(Z0, Z0)
    trong.drum(c, ph=0)


def tham(t):
    """Tham số máy quay: nhìn thẳng, rồi hạ máy sà thấp trên vành chim."""
    k = io(ramp(t, NEAR - .12, FLY - .10), 2.6)
    e = io(ramp(t, FLY - .2, END), 2.0)
    x, y, r = shake(t, [(A, 14), (LOCK, 12), (NEAR, 5), (FLY, 5)])
    z = Z0 * (1 + .05 * math.exp(-max(0, t - LOCK) / .12) * (t >= LOCK)) * (1 + .05 * ramp(t, LOCK, NEAR))
    return dict(u=lerp(0, -330, k), v=lerp(0, -690, k) - 60 * e, pitch=lerp(0, 57, k) - 14 * e, yaw=lerp(0, 9, k), roll=lerp(0, -9, k) + 5 * e + r, zoom=lerp(z, 1.42, k) * (1 + .10 * e),
                D=lerp(2600, 1500, k), cx=lerp(CX, 1010, k) + x, cy=lerp(CY, 500, k) + y)


def cam(t, h=0.0):
    return tilt(**tham(t), h=h)


def lids(t):
    """Mí mắt: 0 mở, 1 nhắm."""
    if t < LOCK - .02:
        return inn(ramp(t, LOCK - .17, LOCK - .03), 1.8)
    return 1 - out(ramp(t, LOCK, LOCK + .22), 2.4)


# ba con lướt sát ống kính: (cất cánh, ra khỏi khung, điểm ra, độ sâu lúc ra, độ vồng)
GAN = {17: (FLY + .03, T(10, 4) + .12, (-1100, -60), .15, 70), 0: (FLY + .24, T(10, 4, 3) + .08, (-1500, 420), .13, 95), 16: (FLY + .40, END + .13, (-2300, 1000), .075, 22)}


def lift(t, i):
    """Chim thứ i rời mặt trống: (đã bay được bao lâu, độ cao, tiến lên trước)."""
    if i in GAN:
        return max(0, t - GAN[i][0]), 9999, 0
    o = (i * 5) % trong.N_CHIM                                           # thứ tự cất cánh
    d = t - (FLY + o * TRI / 3.4)
    if d <= 0:
        return 0, 0, 0
    return d, 760 * inn(cl(d / .95), 1.9), 2.1 * (d - .35 * (1 - math.exp(-d / .35)))


def birds(c, t, ph, q, shadow, cam=cam, toa=0.0):
    """Đàn chim đang bay; toa = bán kính nới thêm để bay xa mặt trống."""
    r = sum(trong.BANDS["chim"]) / 2 - 8
    for i in range(trong.N_CHIM):
        d, h, f = lift(t, i)
        if d <= 0 or h > 1330:
            continue
        c.save()
        (cam(t) if shadow else cam(t, h)).on(c)
        trong.place(c, r + toa + (h * .30 if shadow else -h * .06), q + i * TAU / trong.N_CHIM + f, 1.46 * (1 + (.25 * h / 760 if shadow else .35 * h / 760)))
        k = (ph + i / 6) * trong.Q
        if shadow:
            b = trong.bird(int(k) % trong.Q)
            for z in b[:3]:
                c.drawPath(z, ink(THEN, .62 * (1 - h / 900)))
        else:
            trong.d_bird(c, k)
        c.restore()


def gan_F(t, i):
    """Phối cảnh thật của con chim bay thẳng về phía ống kính: độ sâu giảm đều nên càng gần càng vọt."""
    t0, t1, (x1, y1), z1, vong = GAN[i]
    V = cam(min(t, END))
    a = angle(min(t, END)) + i * TAU / trong.N_CHIM
    r = sum(trong.BANDS["chim"]) / 2 - 8
    p = np.array([-r * math.sin(a), -r * math.cos(a)])
    ex, ey = np.array([-math.cos(a), math.sin(a)]), np.array([math.sin(a), math.cos(a)])      # trước mặt, dưới bụng
    o, x, y = (np.array(V.pt(*q)) for q in (p, p + ex, p + ey))
    J0 = np.column_stack([x - o, y - o])
    s = math.sqrt(abs(np.linalg.det(J0)))

    def at(k):
        e = cl(k) ** 1.45
        z = lerp(1, z1, e)
        return np.array([960, 540]) + (lerp(o - [960, 540], np.array([x1 - 960, y1 - 540]) * z1, e) - [0, vong * math.sin(math.pi * e)]) / z, z
    k = (t - t0) / (t1 - t0)
    q, z = at(k)
    h = at(k + .02)[0] - at(k)[0]
    h = h / max(np.hypot(*h), 1e-6)
    J = lerp(J0, s * np.array([[h[0], h[1]], [h[1], -h[0]]]), ss(cl(k / .4))) * 1.46 / z
    return np.array([[J[0, 0], J[0, 1], q[0]], [J[1, 0], J[1, 1], q[1]], [0, 0, 1.0]])


def gan(S, t, L):
    """Vẽ mấy con chim sát ống kính, đè lên mọi thứ."""
    for i, (t0, t1, *_) in GAN.items():
        if not t0 < t < t1:
            continue

        def d_(c, t):
            if t0 < t < t1:
                View(gan_F(t, i)).on(c)
                trong.d_bird(c, (3.1 * (t - t0) + (phase(t0) + i / 6) % 1) * trong.Q)
        S.layer(d_, K=28, **View(gan_F(t, i)).par(L=L, relief=1.5, texs=2.2, crink=.8, hole=.3, expo=1.12, tu=300 * i, tv=170))


def disc(c, t, ph, xem=True):
    q = angle(t)
    if xem:
        cam(t).on(c)
    c.drawCircle(0, 0, 1006, ink(THEN))
    fly = t > FLY
    trong.drum(c, None, dict(nguoi=q, huou=q, chim=q, v2=q, v3=q, v4=q, v5=q, v6=q, v7=q, sao=q) if t < LOCK else
               dict(nguoi=1.3 * q, huou=-q, chim=q, sao=.5 * q, v7=q), ph=ph, base=False, figures=not fly)
    if fly:                                                              # chim nào đã bay thì để lại chỗ trống
        for i in range(trong.N_NGUOI):
            c.save(); trong.place(c, trong.BANDS["nguoi"][0] + 5, 1.3 * q + i * TAU / trong.N_NGUOI, 1.26); trong.d_dancer(c, (ph + (i % 4) / 4) * trong.Q); c.restore()
        for i in range(trong.N_HUOU):
            c.save(); trong.place(c, trong.BANDS["huou"][0] + 4, -q + i * TAU / trong.N_HUOU, .90); trong.d_deer(c, (ph + i / 7) * trong.Q, THEN, EGG); c.restore()
        for i in range(trong.N_CHIM):
            c.save(); trong.place(c, sum(trong.BANDS["chim"]) / 2 - 8, q + i * TAU / trong.N_CHIM, 1.46)
            d = lift(t, i)[0]
            if d <= 0:
                trong.d_bird(c, (ph + i / 6) * trong.Q)
            else:
                b = trong.bird(int((ph0(t, i)) * trong.Q) % trong.Q)
                c.drawPath(b[0], line(GOLD, 2.2, .7)); c.drawPath(b[1], line(GOLD, 2.2, .7))
            c.restore()


def phase(t):
    return 2 * max(0, t - LOCK)


def ph0(t, i):
    """Pha đông cứng lúc cất cánh: nét khắc còn lại trên trống."""
    return phase(t - lift(t, i)[0]) + i / 6


def samples(t):
    return 26 if A + .25 < t < LOCK else 6


def paint(S, t):
    V = cam(t)
    d = t - A
    fl = math.exp(-d / .10) + .8 * math.exp(-max(0, t - LOCK) / .10) * (t >= LOCK)
    L = (lerp(560, 1500, ss(ramp(t, LOCK, END))), 130, 780)
    beats = [T(9), T(9, 3), T(9, 4), T(10), T(10, 2), T(10, 3), T(10, 4)]
    rip = wave(t, [(b, 0, 0, 1.0 if n in (0, 1) else .6) for n, b in enumerate(beats)], c=2700, w=75, amp=.8, tau=.28)
    k = ramp(t, NEAR, FLY)
    par = dict(L=L, coat=.014)
    S.ground(**par, rip=[(V.pt(0, 0) + (r[2] * Z0, r[3], r[4] * .7)) for r in rip] if t < NEAR else ())
    e = phase(t)
    S.layer(lambda c, t: disc(c, t, phase(t)), **V.par(rip=rip, texs=lerp(.6, 1.0, k), expo=1 + .7 * fl, relief=1.2, **SAO, **par))
    if t > FLY:
        q = angle(t)
        S.layer(lambda c, t: birds(c, t, phase(t), angle(t), True), relief=0, coat=0, spot=0, fleck=0)
        S.layer(lambda c, t: birds(c, t, phase(t), angle(t), False), K=8, L=L, relief=1.2, texs=1.0, crink=.6, expo=1.1)
    burst(S, A, CX, CY, 9000, 1500, .3, .9, 560, 1.5, key=70)
    b = lids(t)
    if b > 0:                                                            # chớp mắt
        def lid(c, t):
            b = lids(t)
            for s in (-1, 1):
                y = 540 + 40 + s * (1 - b) * 760
                e = bez((-80, y + s * 210 * (1 - b)), ((480, y - s * 190 * (1 - b) + 60 * b), (1440, y - s * 190 * (1 - b) + 60 * b), (2000, y + s * 210 * (1 - b))))
                p = poly(np.concatenate([e, [(2000, 540 + s * 1500), (-80, 540 + s * 1500)]]), True)
                c.drawPath(p, ink(THEN)); c.drawPath(poly(e), line(GOLD, 9)); c.drawPath(poly(e + [0, s * 26]), line(GOLD, 3)); c.drawPath(poly(e + [0, s * 44]), line(GOLD, 1.6))
        S.layer(lid, K=6, L=L)
    tieude.scrim(S)
    tieude.paint(S, t, L=L)
    gan(S, t, L)
    return dict(bloom=.10 + .07 * fl, halo=.05 + .07 * fl, vig=.32)
