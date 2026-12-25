"""Bộ chữ nét chùm tự vẽ cho đoạn cao trào: mỗi con chữ là một đường tâm bo góc,
chạy song song n sợi. Có thể vẽ dần như đoàn tàu lao vào ray, và rung như dây đàn."""
from engine import *


SHARP = math.radians(20)                                    # gãy hơn mức này thì coi là góc nhọn, không phải đường cong
MITER, ROUND = skia.Paint.kMiter_Join, skia.Paint.kRound_Join


def corner(s, P, d1, d2):
    """Góc gãy tại P: vị trí dọc dây, đỉnh, pháp tuyến chéo, và tan nửa góc (dương khi rẽ về phía lệch dương)."""
    n1, n2 = np.array([-d1[1], d1[0]]), np.array([-d2[1], d2[0]])
    k = 1 + float(n1 @ n2)
    return s, P, (n1 + n2) / k, (d1[0] * d2[1] - d1[1] * d2[0]) / k


def strand(p, n, s, o, corners):
    """Sợi chạy song song đường tâm p, lệch o. Ở góc gãy, hai đoạn gặp nhau đúng một đỉnh chứ không vọt qua nhau.
    Khi rung, độ lệch phải dịu dần về giá trị ngay tại góc; nếu không các điểm sát đỉnh chạy chéo và nét mọc gai."""
    o = np.broadcast_to(np.asarray(o, float), (len(p),))
    if not corners:
        return p + n * o[:, None]
    tip = [(s0, P, m, float(np.interp(s0, s, o)), k) for s0, P, m, k in corners]
    for s0, _, _, o0, k in tip:
        e = np.clip((np.abs(s - s0) - max(o0 * k, 0)) / 40, 0, 1)
        o = o0 + (o - o0) * e * e * (3 - 2 * e)
    q = p + n * o[:, None]
    for s0, P, m, o0, k in tip:
        q[np.abs(s - s0) <= max(o0 * k, 0) + .02] = P + m * o0
    return q


def rpoly(P, r, step=3.0):
    """Đường gấp khúc bo góc: P các đỉnh, r bán kính (một số, hoặc danh sách cho từng đỉnh trong; 0 là góc vuông sắc)."""
    P = [np.array(p, float) for p in P]
    r = list(r) if isinstance(r, (list, tuple)) else [r] * (len(P) - 2)
    if 0 in r:                                              # dựng riêng từng khúc rồi nối tại đúng đỉnh
        e = [0] + [i + 1 for i, x in enumerate(r) if x == 0] + [len(P) - 1]
        seg = [rpoly(P[a:b + 1], r[a:b - 1], step) for a, b in zip(e[:-1], e[1:])]
        return np.concatenate([seg[0]] + [x[1:] for x in seg[1:]])
    o, a = [P[0]], P[0]
    for i in range(1, len(P) - 1):
        d1, d2 = P[i] - P[i - 1], P[i + 1] - P[i]
        d1, d2 = d1 / np.hypot(*d1), d2 / np.hypot(*d2)
        cr = d1[0] * d2[1] - d1[1] * d2[0]
        turn = math.atan2(cr, float(d1 @ d2))
        R = r[i - 1]
        tl = R * math.tan(abs(turn) / 2)
        s, sg = P[i] - d1 * tl, 1 if turn > 0 else -1
        n = np.array([-d1[1], d1[0]]) * sg
        ctr = s + n * R
        k = max(3, int(abs(turn) * R / step))
        o.append(s)
        for j in range(1, k + 1):
            q = turn * j / k
            v = -n * R
            o.append(ctr + [v[0] * math.cos(q) - v[1] * math.sin(q), v[0] * math.sin(q) + v[1] * math.cos(q)])
    o.append(P[-1])
    o = np.array(o)
    keep = np.r_[True, np.hypot(*np.diff(o, axis=0).T) > 1e-6]
    L = np.hypot(*np.diff(o[keep], axis=0).T).sum()
    return resample(o[keep], max(8, int(L / step)))[0]


def circle(r, x=0, y=0, a0=-90, n=280):
    t = np.radians(a0) + np.linspace(0, TAU, n)
    return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)


class Piece:
    """Một mạch nét: đường tâm + đoạn dạo đầu thẳng để cả chùm lao vào từ ngoài khung."""

    def __init__(self, pts, split=None, ext=1500.0, closed=False):
        d = pts[0] - pts[1]
        d /= np.hypot(*d)
        self.closed, self.n = closed, len(pts)
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        self.L, self.ext = L[-1], 0.0 if closed else ext
        if not closed:
            m = 40
            pre = pts[0] + d * np.linspace(ext, 0, m, endpoint=False)[:, None]
            pts = np.concatenate([pre, pts])
            L = np.concatenate([np.linspace(0, ext, m, endpoint=False), L + ext])
        self.P, self.S = pts, L
        g = np.gradient(pts, axis=0)
        if closed:
            g[0] = g[-1] = pts[1] - pts[-2]
        g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]
        self.N = np.stack([-g[:, 1], g[:, 0]], 1)
        d = np.diff(pts, axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        self.corners = [corner(L[i], pts[i], d[i - 1], d[i]) for i in np.nonzero((d[1:] * d[:-1]).sum(1) < math.cos(SHARP))[0] + 1]
        self.split = None if split is None else self.ext + split * self.L

    def line(self, off, a, b, vib=None):
        """Sợi lệch `off`, từ độ dài a tới b."""
        S = self.S
        i, j = np.searchsorted(S, a, "right"), np.searchsorted(S, b, "left")
        q = np.concatenate([[a], S[i:j], [b]])
        x, y = np.interp(q, S, self.P[:, 0]), np.interp(q, S, self.P[:, 1])
        nx, ny = np.interp(q, S, self.N[:, 0]), np.interp(q, S, self.N[:, 1])
        o = off if vib is None else off + vib((q - self.ext) / self.L)
        return strand(np.stack([x, y], 1), np.stack([nx, ny], 1), q, o, self.corners)


class Glyph6:
    """Con chữ nét chùm: các mạch, số sợi, bước, bề dày."""

    def __init__(self, pieces, n=5, s=20.0, w=11.0):
        self.pieces, self.n, self.s, self.w = pieces, n, s, w
        self.off = [(i - (n - 1) / 2) * s for i in range(n)]
        self.cache = {}
        self.join = MITER if any(p.corners for p in pieces) else ROUND

    def draw(self, c, cols, bg, k=1.0, out_=0.0, vib=0.0, t=0.0, lag=.10, scale=1.0, wk=1.0):
        """k: 0 -> 1 đoàn tàu lao vào; out_: 0 -> 1 lao ra; vib: biên độ rung (px)."""
        c.save()
        c.scale(scale, scale)
        still = k >= 1 and out_ <= 0 and abs(vib) < .05
        nP = len(self.pieces)
        for z in (1, 0):                                  # phần đuôi nằm dưới, phần đầu đè lên
            for m, p in enumerate(self.pieces):
                if z == 1 and p.split is None:
                    continue
                k_ = cl(k * (1 + .35 * (nP - 1)) - .35 * m) if nP > 1 else k
                if k_ <= 0:
                    continue
                full = p.ext + p.L
                pts = []
                for i, off in enumerate(self.off):
                    e = cl(k_ * (1 + lag) - lag * i / max(1, self.n - 1)) if k_ < 1 else 1.0
                    if e <= 0:
                        continue
                    b = full * e if p.closed else p.ext * .0 + full * e
                    a = 0.0 if p.closed else max(0.0, b - p.L)
                    if out_ > 0:
                        x = cl(out_ * (1 + lag) - lag * i / max(1, self.n - 1))
                        a = lerp(p.ext, full, x)
                    if p.split is not None:
                        a, b = (max(a, p.split - 10), b) if z == 1 else (a, min(b, p.split))
                    if b - a < 1:
                        continue
                    f = None if abs(vib) < .05 else (lambda q, i=i: vib * np.sin(np.pi * (2 + i % 3) * q) * math.cos(t * (118 + 13 * i) + i * 1.7))
                    key = (m, z, i)
                    if still and key in self.cache:
                        pts.append((i, self.cache[key]))
                    else:
                        g = poly(p.line(off, a, b, f), False)
                        if still:
                            self.cache[key] = g
                        pts.append((i, g))
                if bg is not None and p.split is not None and z == 0 and pts:
                    a, b = max(p.ext, 0), p.split - 6       # viền ngắn hơn nét, nếu không chỗ nối hở khe
                    if k_ >= .5:
                        c.drawPath(poly(p.line(0, a, b)), pen(bg, (self.n - 1) * self.s + self.w + (self.s - self.w) * 1.6, cap="butt"))
                elif bg is not None and m > 0 and pts and k_ > .2 and getattr(p, "over", False):
                    b = (p.ext + p.L) * cl(k_ * (1 + lag))
                    a = max(0, b - p.L)
                    c.drawPath(poly(p.line(0, a, max(a + 1, b))), pen(bg, (self.n - 1) * self.s + self.w + (self.s - self.w) * 1.6, cap="butt"))
                for i, g in pts:
                    c.drawPath(g, pen(cols[i % len(cols)], self.w * wk, cap="butt", join=self.join))
        c.restore()


def _over(p):
    p.over = True
    return p


def make():
    s, w, h = 20.0, 11.5, 128.0                             # hàng trên: O P U S, cao 346
    G = {}
    G["O"] = Glyph6([Piece(circle(h), closed=True)], 5, s, w)
    G["P"] = Glyph6([Piece(rpoly([(-92, 176), (-92, -h), (92, -h), (92, 38), (-92, 38)], [52, 83, 83]), split=.80)], 5, s, w)
    G["U"] = Glyph6([Piece(rpoly([(-108, -176), (-108, h), (108, h), (108, -176)], 107))], 5, s, w)
    G["S"] = Glyph6([Piece(rpoly([(118, -h), (-104, -h), (-104, 0), (104, 0), (104, h), (-118, h)], 63.9))], 5, s, w)
    s, w, h = 26.0, 15.0, 178.0                             # hàng dưới: chữ số cao 480
    G["5"] = Glyph6([Piece(rpoly([(158, -h), (-122, -h), (-122, -38), (140, -38), (140, h), (-150, h)], [0, 0, 107.9, 107.9]))], 5, s, w)   # hai góc trái vuông sắc để không lẫn với S
    six = rpoly([(120, -h), (-118, -h), (-118, h), (118, h), (118, -56), (-116, -56)], [117.9, 117.9, 117.9, 116.9])
    s6, w6 = 21.6, 12.6
    G["6"] = Glyph6([Piece(six, split=.80)], 6, s6, w6)
    G["9"] = Glyph6([Piece(-six, split=.80)], 5, s, w)
    G["7"] = Glyph6([Piece(rpoly([(-160, -h), (138, -h), (-52, 240)], 66))], 5, s, w)
    G["1"] = Glyph6([Piece(rpoly([(-126, -66), (34, -206), (34, 240)], 64))], 5, s, w)
    G["3"] = Glyph6([Piece(rpoly([(-138, -h), (106, -h), (106, 0), (-40, 0)], 88.9)),
                     _over(Piece(rpoly([(-40, 0), (112, 0), (112, h), (-146, h)], 88.9), ext=0.0))], 5, s, w)
    G["4"] = Glyph6([Piece(rpoly([(34, -240), (-172, 92), (176, 92)], 66)), _over(Piece(np.array([(66, -96), (66, 0), (66, 120), (66, 240.0)]), ext=700))], 5, s, w)
    return G


GL = make()


# --- uốn chữ này thành chữ kia ---------------------------------------------------------------
class Wire:
    """Đường tâm ghi bằng góc tiếp tuyến theo độ dài. Nội suy góc thì nét uốn như dây thép,
    không bị bẹp như khi nội suy toạ độ."""
    N = 240

    def __init__(self, pts):
        p = self.nodes(pts)
        d = np.diff(p, axis=0)
        self.th, self.ds, self.c = np.unwrap(np.arctan2(d[:, 1], d[:, 0])), np.hypot(*d.T), p.mean(0)

    def nodes(self, pts):
        """N + 1 mốc dọc dây; góc gãy phải rơi đúng vào một mốc."""
        d = np.diff(pts, axis=0)
        ln = np.hypot(*d.T)
        u = d / np.maximum(ln, 1e-9)[:, None]
        k = np.nonzero((u[1:] * u[:-1]).sum(1) < math.cos(SHARP))[0] + 1
        if not len(k):
            return resample(pts, self.N + 1)[0]
        S = np.concatenate([[0], np.cumsum(ln)])
        e = np.r_[0, k, len(pts) - 1]
        m = np.r_[0, np.round(S[k] / S[-1] * self.N).astype(int), self.N]
        seg = [resample(pts[a:b + 1], j - i + 1)[0] for a, b, i, j in zip(e[:-1], e[1:], m[:-1], m[1:])]
        return np.concatenate([seg[0]] + [x[1:] for x in seg[1:]])

    def flip(self):
        w = Wire.__new__(Wire)
        w.th, w.ds, w.c = self.th[::-1] + math.pi, self.ds[::-1], self.c
        return w


def aligned(A, B):
    """Chọn chiều và số vòng quay của B sao cho A phải xoay ít nhất. Trả về (B', có đảo chiều không)."""
    best = None
    for rev in (False, True):
        w = B.flip() if rev else B
        w.th = w.th + TAU * round(float(A.th.mean() - w.th.mean()) / TAU)
        e = float(((A.th - w.th) ** 2).mean())
        if best is None or e < best[0] - 1e-6:
            best = (e, w, rev)
    return best[1], best[2]


def bend(A, B, q, sharp=False):
    """Điểm và pháp tuyến của dây khi đã uốn được q (q > 1: vọt lố). sharp: kèm vị trí dọc dây và các góc gãy."""
    th = A.th + (B.th - A.th) * q
    ds = np.maximum(A.ds + (B.ds - A.ds) * q, 0)
    p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.cos(th), np.sin(th)], 1) * ds[:, None], 0)])
    p += A.c + (B.c - A.c) * q - p.mean(0)
    a = np.concatenate([[th[0]], (th[1:] + th[:-1]) / 2, [th[-1]]])
    n = np.stack([-np.sin(a), np.cos(a)], 1)
    if not sharp:
        return p, n
    s, d = np.concatenate([[0], np.cumsum(ds)]), np.stack([np.cos(th), np.sin(th)], 1)
    return p, n, s, [corner(s[i], p[i], d[i - 1], d[i]) for i in np.nonzero(np.abs(np.diff(th)) > SHARP)[0] + 1]


def _core(g):
    return [p.P[np.searchsorted(p.S, p.ext - 1e-6):] for p in g.pieces]


def _cut(pts, f):
    p, _ = resample(pts, 400)
    k = int(399 * f)
    return [p[:k + 1], p[k:]]


class Morph:
    """Con chữ A uốn thành con chữ B (số sợi và số mạch có thể khác nhau)."""

    def __init__(self, a, b):
        self.A, self.B = A, B = GL[a], GL[b]
        pa, pb = _core(A), _core(B)
        ln = lambda q: np.hypot(*np.diff(q, axis=0).T).sum()
        if len(pa) < len(pb):
            pa = _cut(pa[0], ln(pb[0]) / (ln(pb[0]) + ln(pb[1])))
        elif len(pb) < len(pa):
            pb = _cut(pb[0], ln(pa[0]) / (ln(pa[0]) + ln(pa[1])))
        self.w = []
        for x, y in zip(pa, pb):
            wa = Wire(x)
            wb, rev = aligned(wa, Wire(y))
            self.w.append((wa, wb, rev))
        one = len(self.w) == 1
        self.sa = A.pieces[0].split and (A.pieces[0].split - A.pieces[0].ext) / A.pieces[0].L if one else None
        self.sb = B.pieces[0].split and (B.pieces[0].split - B.pieces[0].ext) / B.pieces[0].L if one else None

    def draw(self, c, ca, cb, bg, q, vib=0.0, t=0.0):
        A, B, k = self.A, self.B, cl(q)
        n = max(A.n, B.n)
        sp = lerp(A.s, B.s, k)
        case = lerp((A.n - 1) * A.s + A.w, (B.n - 1) * B.s + B.w, k) + (sp - A.w) * 1.4
        for m, (wa, wb, rev) in enumerate(self.w):
            p, nv, s, cor = bend(wa, wb, q, True)
            sa, sb = self.sa or 1.0, self.sb or 1.0
            if rev and self.sb:                         # phần đè của B nằm ở đầu kia
                sb = 1 - self.sb
                rng = [(0, int(Wire.N * sb) + 2, 1), (int(Wire.N * sb), Wire.N + 1, 0)] if k > .5 else [(0, Wire.N + 1, 0)]
            else:
                j = int(Wire.N * (sa if k < .5 else sb))
                rng = [(j, Wire.N + 1, 1), (0, j + 2, 0)] if j < Wire.N - 2 else [(0, Wire.N + 1, 0)]
            for i0, i1, under in rng:
                if i1 - i0 < 3:
                    continue
                if not under and (m > 0 or len(rng) > 1):
                    c.drawPath(poly(p[i0 + (i0 > 0):i1 - (i1 <= Wire.N)]), pen(bg, case, cap="butt"))
                for i in range(n):
                    wd = lerp(A.w if i < A.n else 0, B.w if i < B.n else 0, k)
                    if wd < .3:
                        continue
                    sg = -1 if rev else 1               # sợi i của B; đảo chiều thì A đánh số ngược lại
                    ia = (A.n - 1 - i if rev else i) if i < A.n else 0
                    oa = A.off[ia] if i < A.n else sg * A.off[-1]
                    o = lerp(oa, sg * B.off[min(i, B.n - 1)], q)
                    if vib:
                        o = o + vib * np.sin(np.pi * (2 + i % 3) * np.linspace(0, 1, Wire.N + 1)) * math.cos(t * (118 + 13 * i) + i * 1.7)
                    q_ = strand(p, nv, s, o, cor)[i0:i1]
                    c.drawPath(poly(q_), pen(mix(ca[ia % len(ca)], cb[i % len(cb)], k), wd, cap="butt", join=MITER if cor else ROUND))
