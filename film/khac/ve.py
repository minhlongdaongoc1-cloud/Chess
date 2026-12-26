"""Nét vẽ: tấm khắc (Skia + tô đa giác nhanh), con rối cắt từ tranh cổ, nét dao, chữ khắc."""
import contextlib
import functools
import os
import zlib

import cv2
import numpy as np
import skia

from may_in import DIEP, HERE, HOE, LUC, SON, THAN, muc, net

LOP = dict(trang=DIEP, vang=HOE, do=SON, xanh=LUC, den=THAN)
FD = os.path.join(HERE, "..", "fonts")


def mt(x=0.0, y=0.0, s=1.0, g=0.0, sx=None, sy=None, tx=0.0, ty=0.0, nghieng=0.0):
    """Ma trận: đặt gốc (tx, ty) của hình vào (x, y), phóng s (hoặc sx, sy), xoay g độ."""
    m = skia.Matrix.Translate(x, y)
    if g:
        m = m.preRotate(g)
    if nghieng:
        m = m.preSkew(nghieng, 0)
    m = m.preScale(s if sx is None else sx, s if sy is None else sy)
    return m.preTranslate(-tx, -ty)


def np3(m):
    return np.array([m[i] for i in range(9)], np.float64).reshape(3, 3)


class Tam:
    """Một lượt vẽ lên bộ đệm mã mực. Mọi toạ độ theo hệ 1920x1080. lua = 8: in trên lụa, mực ăn đều nên ít đốm hơn trên giấy."""

    def __init__(s, c, a):
        s.c, s.a, s.lua = c, a, 0

    @contextlib.contextmanager
    def dat(s, *m):
        s.c.save()
        for x in m:
            s.c.concat(x)
        yield s
        s.c.restore()

    @contextlib.contextmanager
    def khung(s, p, ngoai=False):
        """Chỉ vẽ bên trong (hoặc ngoài) đường p. Không áp dụng cho da()."""
        s.c.save()
        s.c.clipPath(p, skia.ClipOp.kDifference if ngoai else skia.ClipOp.kIntersect, False)
        yield s
        s.c.restore()

    def to(s, p, k, cao=0, tuoi=0):
        s.c.drawPath(p, muc(k | s.lua, cao, tuoi))

    def ke(s, p, k, day, cao=0, tuoi=0, dau="round"):
        s.c.drawPath(p, net(k | s.lua, day, cao, tuoi, dau))

    def hop(s, x0, y0, x1, y1, k, cao=0, tuoi=0):
        s.c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), muc(k | s.lua, cao, tuoi))

    def tron(s, x, y, r, k, cao=0, tuoi=0):
        s.c.drawCircle(x, y, r, muc(k | s.lua, cao, tuoi))

    def da(s, ds, k, cao=0, tuoi=0):
        """Tô kiểu chẵn-lẻ nhiều đa giác numpy một lúc (nhanh hơn dựng skia.Path)."""
        M = np3(s.c.getTotalMatrix())
        n = [len(d) for d in ds]
        if not n:
            return
        p = np.concatenate(ds).astype(np.float64)
        q = p @ M[:2, :2].T + M[:2, 2]
        if abs(M[2, 0]) + abs(M[2, 1]) > 1e-12:
            q = q / (p @ M[2, :2] + M[2, 2])[:, None]
        q = np.round((np.clip(q, -30000, 30000) - .5) * 16).astype(np.int32)
        i = np.cumsum([0] + n)
        cv2.fillPoly(s.a, [q[a:b] for a, b in zip(i[:-1], i[1:])], (int(k) | s.lua, int(cao), int(tuoi), 255), cv2.LINE_8, 4)


    def vien(s, ds, k, day, cao=0, tuoi=0):
        """Nét viền đều quanh các đa giác (day theo đơn vị đang vẽ)."""
        M = np3(s.c.getTotalMatrix())
        d = day * np.sqrt(abs(np.linalg.det(M[:2, :2])))
        q = [np.round((np.clip(p @ M[:2, :2].T + M[:2, 2], -30000, 30000) - .5) * 16).astype(np.int32) for p in ds]
        if q:
            cv2.polylines(s.a, q, True, (int(k) | s.lua, int(cao), int(tuoi), 255), max(1, int(round(d))), cv2.LINE_8, 4)


# ---------------------------------------------------------------- con rối
@functools.lru_cache(None)
def _kho():
    d = np.load(os.path.join(HERE, "tranh_co.npz"))
    r = {}
    for f in d.files:
        if f.endswith(".p"):
            t, k, _ = f.split(".")
            r.setdefault(t, {})[k] = (d[f].astype(np.float32) / 16, d[f[:-1] + "n"])
    return r


def _min(p, n):
    """Cắt góc một lần (Chaikin) cho đường bao mềm khi phóng to."""
    r, i, m = [], 0, []
    for k in n:
        q = p[i:i + k]
        t = np.roll(q, -1, 0)
        r.append(np.stack([.75 * q + .25 * t, .25 * q + .75 * t], 1).reshape(-1, 2))
        m.append(2 * k)
        i += k
    return np.concatenate(r).astype(np.float32), np.array(m)


class Roi:
    """Con rối: các bản màu của một nhân vật, bẻ bằng hàm biến dạng trên toạ độ ảnh gốc."""

    def __init__(s, ten, min=False, lop=None):
        s.ten = ten
        s.l = {k: (_min(*v) if min else v) for k, v in _kho()[ten].items() if lop is None or k in lop}
        a = np.concatenate([p for p, _ in s.l.values()])
        s.x0, s.y0 = a.min(0)
        s.x1, s.y1 = a.max(0)

    def ve(s, T, uon=None, doi=None, cao=0, tuoi=0, lop=("trang", "vang", "do", "xanh", "den"), lech=None, vien=None, chi_muc=None):
        """uon: hàm (n,2)->(n,2) hoặc danh sách hàm; doi: đổi mã mực {lớp: mã}; lech: {lớp: (dx, dy)} lệch bản in;
        vien: (mã, bề dày) nét chạy quanh hình, dùng cho ván đêm; chi_muc: chỉ in các mã mực này."""
        uon = [] if uon is None else uon if isinstance(uon, (list, tuple)) else [uon]
        if vien:
            for k in lop:
                if k in s.l:
                    p, n = s.l[k]
                    for f in uon:
                        p = f(p)
                    i = np.cumsum(np.r_[0, n])
                    T.vien([p[a:b] for a, b in zip(i[:-1], i[1:]) if b - a > 24 or k == "den"], vien[0], vien[1] * 2, cao, tuoi)
        for k in lop:
            if k not in s.l or (chi_muc and (doi or {}).get(k, LOP[k]) not in chi_muc):
                continue
            p, n = s.l[k]
            for f in uon:
                p = f(p)
            if lech and k in lech:
                p = p + np.float32(lech[k])
            i = np.cumsum(np.r_[0, n])
            T.da([p[a:b] for a, b in zip(i[:-1], i[1:])], (doi or {}).get(k, LOP[k]), cao, tuoi)


def _s(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def xoay(tam, do, huong, mem, vung=None):
    """Xoay phần nằm về phía huong (độ, 0 = phải, 90 = xuống) so với trục đi qua tam; mem: bề rộng vùng chuyển tiếp.
    vung: (x, y, r, mềm) chỉ tác dụng trong hình tròn này."""
    c, g, h = np.float32(tam), np.radians(do), np.radians(huong)
    d = np.float32([np.cos(h), np.sin(h)])

    def f(p):
        q = p - c
        w = _s((q @ d) / mem + .5) * g
        if vung:
            w = w * _s((vung[2] + vung[3] - np.hypot(p[:, 0] - vung[0], p[:, 1] - vung[1])) / vung[3])
        s, k = np.sin(w), np.cos(w)
        return np.stack([c[0] + q[:, 0] * k - q[:, 1] * s, c[1] + q[:, 0] * s + q[:, 1] * k], 1).astype(np.float32)
    return f


def phinh(tam, r, a, ax=1.0, ay=1.0):
    """Phồng quanh tam, bán kính r, biên độ a (tỉ lệ)."""
    c = np.float32(tam)

    def f(p):
        q = p - c
        w = a * np.exp(-((q[:, 0] / r) ** 2 + (q[:, 1] / r) ** 2) * 1.6)[:, None]
        return (p + q * w * np.float32([ax, ay])).astype(np.float32)
    return f


def nhun(y0, k, x0=None):
    """Ép giãn theo chiều đứng quanh mặt đất y0: k > 0 cao lên, k < 0 bẹp xuống; giữ diện tích."""
    def f(p):
        q = p.copy()
        q[:, 1] = y0 + (p[:, 1] - y0) * (1 + k)
        cx = p[:, 0].mean() if x0 is None else x0
        q[:, 0] = cx + (p[:, 0] - cx) / np.sqrt(1 + k)
        return q
    return f


def ham(goc, moi, mo, sau, phia=1):
    """Há miệng: phần dưới đường goc -> moi quay quanh goc một góc mo (độ); sau: tầm ảnh hưởng xuống cổ."""
    c, t = np.float32(goc), np.float32(moi)
    u = (t - c) / np.linalg.norm(t - c)
    v = np.float32([-u[1], u[0]]) * phia
    L = np.linalg.norm(t - c)

    def f(p):
        q = p - c
        a, b = q @ u, q @ v
        w = _s(b / 4.0 + .2) * _s(1 - (b - sau * .35) / sau) * _s((a + L * .5) / (L * .75))
        g = np.radians(mo) * w * phia
        s, k = np.sin(g), np.cos(g)
        return np.stack([c[0] + q[:, 0] * k - q[:, 1] * s, c[1] + q[:, 0] * s + q[:, 1] * k], 1).astype(np.float32)
    return f


def mieng(T, goc, moi, mo, phia=1, cao=0, tuoi=0, luoi=True):
    """Khoang miệng: hình nêm từ khoé goc tới môi trên moi và môi dưới (moi quay mo độ)."""
    c, t = np.float32(goc), np.float32(moi)
    if mo < .8:
        return
    g = np.linspace(0, np.radians(mo) * phia, 9)
    q = t - c
    arc = np.stack([c[0] + q[0] * np.cos(g) - q[1] * np.sin(g), c[1] + q[0] * np.sin(g) + q[1] * np.cos(g)], 1)
    T.da([np.vstack([c[None] - q * .10, arc])], THAN, cao, tuoi)
    if luoi and mo > 7:
        a = g[4:-1]
        arc2 = np.stack([c[0] + (q[0] * np.cos(a) - q[1] * np.sin(a)) * .74, c[1] + (q[0] * np.sin(a) + q[1] * np.cos(a)) * .74], 1)
        T.da([np.vstack([c[None] + q * .22, arc2])], SON, cao, tuoi)


# ---------------------------------------------------------------- nét dao và chữ
@functools.lru_cache(None)
def mat_chu(ten):
    f = skia.Typeface.MakeFromFile(os.path.join(FD, ten + ".ttf"))
    if f is None:
        raise FileNotFoundError(ten)
    return f


def _phang(p, buoc=1.5):
    """Đường Skia -> danh sách đa giác numpy (mỗi đường kín một mảng)."""
    m, r = skia.PathMeasure(p, True), []
    while True:
        L = m.getLength()
        if L > 0:
            n = max(8, int(L / buoc))
            q = []
            for i in range(n):
                a = m.getPosTan(L * i / n)
                q.append((a[0].x(), a[0].y()))
            r.append(np.array(q, np.float32))
        if not m.nextContour():
            return r


@functools.lru_cache(None)
def _chu1(ch, ten, seed):
    """Một chữ cái cỡ 1000, gọt bằng dao: cung tròn thành các vát thẳng, góc hơi lệch tay."""
    f = skia.Font(mat_chu(ten), 1000)
    f.setHinting(skia.FontHinting.kNone)
    g = f.textToGlyphs(ch)
    if 0 in g:
        raise ValueError(f"{ten} thiếu chữ {ch}")
    w = f.getWidths(g)[0]
    p = f.getPath(g[0])
    if p.isEmpty():
        return w, ()
    p = skia.Simplify(p)
    r = np.random.default_rng(seed)
    ds = []
    for q in _phang(p, 7.0):
        k = cv2.approxPolyDP(q[:, None], 6.5, True)[:, 0]
        if len(k) >= 3:
            ds.append((k + r.normal(0, 2.6, k.shape)).astype(np.float32))
    return w, tuple(ds)


@functools.lru_cache(4096)
def dong_chu(s, ten="Protest", gian=0.0, seed=0):
    """[(chữ, đa giác cỡ 1000, x)], bề rộng; gốc ở đầu dòng, chân chữ y = 0. Mỗi chữ khắc hơi khác nhau."""
    x, r = 0.0, []
    for i, ch in enumerate(s):
        w, ds = _chu1(ch, ten, zlib.crc32(f"{ch}{i}{seed}".encode()) if ch != " " else 0)
        r.append((ch, ds, x))
        x += w + gian * 1000
    return r, x - gian * 1000


def chu(T, s, x, y, co, k=THAN, neo=.5, ten="Protest", gian=0.0, cao=0, tuoi=0, tung=None, seed=0):
    """In một dòng chữ khắc. tung(i, ch) -> None (bỏ) hoặc ma trận thêm quanh tâm chữ, hoặc (ma trận, mã mực, độ tươi)."""
    L, w = dong_chu(s, ten, gian, seed)
    f = co / 1000
    x0 = x - w * f * neo
    for i, (ch, ds, gx) in enumerate(L):
        if not ds:
            continue
        kk, tt, m = k, tuoi, None
        if tung:
            m = tung(i, ch)
            if m is None:
                continue
            if isinstance(m, tuple):
                m, kk, tt = m
        with T.dat(mt(x0 + gx * f, y, f)):
            if m is not None:
                a = ds[0]
                cx, cy = (min(d[:, 0].min() for d in ds) + max(d[:, 0].max() for d in ds)) / 2, -350.0
                T.c.concat(skia.Matrix.Translate(cx, cy).preConcat(m).preTranslate(-cx, -cy))
            T.da(ds, kk, cao, tt)
    return w * f


def chu_poly(s, x, y, co, neo=.5, ten="Protest", gian=0.0, seed=0):
    """Đa giác của một dòng chữ (để bẻ cong tuỳ ý trước khi tô)."""
    L, w = dong_chu(s, ten, gian, seed)
    f = co / 1000
    x0 = x - w * f * neo
    return [(d * f + np.float32([x0 + gx * f, y])).astype(np.float32) for _, ds, gx in L for d in ds]


HOA = 700.0                                                                       # chiều cao chữ hoa ở cỡ 1000 (đo lại bằng do_hoa())


@functools.lru_cache(None)
def do_hoa(ten="Protest"):
    _, ds = _chu1("H", ten, 0)
    return float(-min(d[:, 1].min() for d in ds))


@functools.lru_cache(4096)
def be_rong(s, ten="Protest", gian=0.0):
    """Mép trái, mép phải thật của dòng chữ cỡ 1000."""
    L, _ = dong_chu(s, ten, gian, 0)
    return min(d[:, 0].min() + gx for _, ds, gx in L for d in ds), max(d[:, 0].max() + gx for _, ds, gx in L for d in ds)


def chu_khoi(s, x0, y0, x1, y1, ten="Protest", gian=0.0, seed=0):
    """Ép dòng chữ vừa khít khối [x0, x1] x [y0, y1] (y1 là chân chữ, y0 đỉnh chữ hoa; dấu nhô ra ngoài)."""
    L, _ = dong_chu(s, ten, gian, seed)
    a, b = be_rong(s, ten, gian)
    fx, fy = (x1 - x0) / (b - a), (y1 - y0) / do_hoa(ten)
    return [np.stack([x0 + (d[:, 0] + gx - a) * fx, y1 + d[:, 1] * fy], 1).astype(np.float32) for _, ds, gx in L for d in ds]


def duong(*p, kin=False):
    """Đường Skia từ danh sách điểm."""
    q = skia.Path()
    q.addPoly([skia.Point(float(a), float(b)) for a, b in p], kin)
    return q


def nhat(p, day0, day1=None, seed=0, lac=.12, buoc=22):
    """Nhát dao dọc theo các điểm p: dày day0 ở đầu, day1 ở cuối (hoặc hàm bề dày theo 0..1), mép hơi lắc tay. Trả về đa giác numpy."""
    p = np.asarray(p, np.float64)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    L = d[-1]
    n = max(3, int(L / buoc) + 1)
    s = np.linspace(0, L, n)
    q = np.stack([np.interp(s, d, p[:, i]) for i in (0, 1)], 1)
    t = np.gradient(q, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    v = np.stack([-t[:, 1], t[:, 0]], 1)
    w = day0(s / L) if callable(day0) else np.interp(s / L, [0, 1], [day0, day0 if day1 is None else day1])
    r = np.random.default_rng(seed)
    a, b = (w * (.5 + lac * r.uniform(-1, 1, n) * .5) for _ in range(2))
    return np.vstack([q + v * a[:, None], (q - v * b[:, None])[::-1]]).astype(np.float32)
