"""6,5 – 8,5 s. Ô trống: phím duỗi ra thành ô nhập, câu được gõ từng tiếng theo chùm ba, lặng đi, rồi dùi gõ vào nút gửi."""
from chung import *
import c2_tuoi
import trong

CX, CY = 960, 540
BX = CX + HOP[0] / 2 - 88                        # tâm nút gửi, là một mặt trống tí hon
R0 = 62
SENT = "Hôm nay, ta gõ vào một ô trống."
WT = [T(4) + (i + 1) * TRI for i in range(8)]    # lúc từng tiếng được gõ
SEND, DONE = T(5), T(4) + 8 * TRI + .12
SZ, TX = 74, CX - HOP[0] / 2 + 78


def shown(t):
    o = []
    for w, a in zip(SENT.split(), WT):
        n = int(cl((t - a) / .10) * len(w) + 1e-6) if t >= a else 0
        if t >= a:
            o.append(w[:max(1, n)])
    return " ".join(o)


def cam(t):
    """Máy quay: tiến chậm, rồi ghé dần về phía nút gửi."""
    k = inn(ramp(t, SEND - .36, SEND), 2.4)
    z = lerp(1, 1.06, ramp(t, T(4), SEND)) * lerp(1, 1.24, k)
    return lerp(CX, BX - 330, k), CY, z


def button(c, t, on):
    """Nút gửi: vòng tròn mờ, sáng lên khi câu đã đủ chữ."""
    c.save()
    c.translate(BX, CY)
    s = R0 / 214 * lerp(.86, 1, spring(t - DONE, 3.4, .45) if t > DONE else 0)
    c.scale(s, s)
    c.drawCircle(0, 0, 214, ink(SON, on))
    c.drawPath(trong.star_path(), ink(GOLD, lerp(.45, 1, on)))
    c.drawCircle(0, 0, 214, line(GOLD, 13, lerp(.5, 1, on)))
    c.restore()


def paint(S, t):
    d = t - T(4)
    u, v, z = cam(t)
    V = flat(u, v, z)
    L = (lerp(700, 1500, ss(ramp(t, T(4), SEND))), 90, 760)
    rip = wave(t, [(T(4), CX, CY, .8)], c=1900, w=60, amp=.7, tau=.20)
    par = dict(L=L, rip=rip)
    if d < .22:
        S.ground(GOLD, tu=260, tv=1240, **par)
        S.layer(lambda c, t: (c.drawCircle(CX, CY, (r := 380 + 1500 * out(cl((t - T(4) + .012) / .17), 1.9)), ink(THEN)), c.drawCircle(CX, CY, r, line(GOLD, 14))), **par)
    else:
        S.ground(**par, coat=.016)
    q = [(.035 * j, 1 - .15 * j) for j in range(4)]
    B = [(6 + 1300 * e, 1.6 + 3 * math.exp(-e / .2), GOLD, max(0, 1 - e / .6) * a, 1.5 + 5 * e) for o, a in q if (e := d - o) > 0]
    pr = profile(B + [(0, 2.6, GOLD, 1)], -200, 1300, fillin=THEN)
    k = spring(d + .012, 4.6, .58)
    sx, sy = V.pt(CX, CY)
    S.layer(pre=lambda S: S.rings(sdf("phim"), (sx, sy, z), sdf("hop"), (sx, sy, z), 2.0, k, pr, -200, .5), relief=1.4, coat=.02, spot=.09, **par)

    def d_(c, t):
        flat(*cam(t)).on(c)
        on = ss(ramp(t, DONE, DONE + .12))
        a = ss(ramp(t, T(4) + .08, T(4) + .22))
        if a > 0:
            button(c, t, on) if a >= 1 else None
        g = text(SM, shown(t), SZ) if t >= WT[0] else None
        if g:
            g.draw(c, TX, CY + 25, ink(EGG))
        x = TX + (g.w + 8 if g else 0)
        idle = t < WT[0] or t > WT[-1] + .15
        if a >= 1 and (not idle or (t - T(4)) % BEAT < BEAT * .62):
            c.drawRect(skia.Rect.MakeXYWH(x, CY - 40, 6, 80), ink(GOLD))
        for w in WT:                                                 # mỗi phím bật ra một vành nhỏ
            e = t - w
            if 0 < e < .4:
                c.drawCircle(TX + text(SM, shown(w + .1), SZ).w, CY, 40 + 260 * out(e / .4, 2.4), line(GOLD, 3.2 * (1 - e / .4), .8 * (1 - e / .4)))
    S.layer(d_, **V.par(gap=0, relief=.8, hole=.2, texs=1.4, **par))
    if t > SEND - .36:                                                # dùi vung xuống
        S.layer(lambda c, t: (flat(*cam(t)).on(c), c2_tuoi.mallet(c, t, SEND, 4, 900, GOLD, SON, BX, CY, .34, .95)), K=max(6, S.K), **par)
    return dict(bloom=.10, halo=.06, vig=.34)
