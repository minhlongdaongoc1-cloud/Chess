"""Cầu nối Python với long.cpp: bó lông, khối đặc, đèn, máy quay, dựng một khung hình."""
import ctypes
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
fp, ip = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_int32)
f4, lg = ctypes.c_float, ctypes.c_long
L = ctypes.CDLL(os.environ.get("LONG_SO") or os.path.join(HERE, "liblong.so"))


def _st(name, *fields):
    return type(name, (ctypes.Structure,), {"_fields_": fields})


CFur = _st("CFur", ("n", lg), ("K", lg), *[(k, fp) for k in ("P", "V", "D", "F", "VF", "Q", "N", "C0", "C1", "A")],
           *[(k, f4) for k in ("dens", "taper", "tip", "kd", "ks", "ks2", "gloss", "shift", "tt", "root", "two")])
CMesh = _st("CMesh", ("nv", lg), ("nt", lg), ("P", fp), ("V", fp), ("N", fp), ("UV", fp), ("C", fp), ("I", ip), ("tex", fp), ("tw", lg), ("th", lg),
            *[(k, f4) for k in ("spec", "gloss", "coat", "sheen", "emis", "wrap", "occ", "two")])
CLight = _st("CLight", ("d", f4 * 3), ("e", f4 * 3), ("wrap", f4), ("k", f4), ("spec", f4), ("vol", ctypes.c_int32))
CCam = _st("CCam", ("a", f4 * 12), ("b", f4 * 12), ("f", f4), ("cx", f4), ("cy", f4), ("focus", f4), ("lens", f4))
CEnv = _st("CEnv", ("sky", f4 * 3), ("gnd", f4 * 3), ("fill", f4 * 3), ("fog", f4 * 3), ("fogk", f4), ("fog0", f4), ("aok", f4), ("aovol", ctypes.c_int32), ("box", f4))


def F32(x):
    return np.ascontiguousarray(x, np.float32)


def ptr(a):
    return None if a is None else a.ctypes.data_as(fp)


def lin(c):
    """'#RRGGBB' hay bộ ba sRGB [0,1] -> tuyến tính."""
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.asarray(c, np.float32)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)


def unit(v):
    return v / np.sqrt((v * v).sum(-1, keepdims=True) + 1e-20)


class Fur:
    """n sợi lông. A: dài, rộng, xoăn, tần số xoăn, pha, độ chụm, thứ tự tỉa, tự sáng."""
    PAR = dict(K=8, dens=0.0, taper=.72, tip=0.0, kd=.92, ks=.10, ks2=.30, gloss=60.0, shift=.10, tt=1.1, root=.34, two=0.0)

    def __init__(s, P, D, N, C0, C1, A, V=None, F=None, VF=None, Q=None, **par):
        n = len(P)
        s.P, s.D, s.N, s.A = F32(P), F32(D), F32(N), F32(A)
        s.C0, s.C1 = (F32(np.broadcast_to(c, (n, 3))) for c in (C0, C1))
        s.V, s.VF, s.Q = (None if x is None else F32(np.broadcast_to(x, (n, 3))) for x in (V, VF, Q))
        s.F = F32(np.broadcast_to(0.0 if F is None else F, (n, 3)))
        assert s.P.shape == s.D.shape == s.N.shape == (n, 3) and s.A.shape == (n, 8)
        assert set(par) <= set(s.PAR), par
        s.c = CFur(n=n, **{k: ptr(getattr(s, k)) for k in ("P", "V", "D", "F", "VF", "Q", "N", "C0", "C1", "A")}, **{**s.PAR, **par})


class Mesh:
    PAR = dict(spec=.05, gloss=20.0, coat=0.0, sheen=.3, emis=0.0, wrap=.35, occ=1.5, two=0.0)

    def __init__(s, P, I, C, V=None, N=None, UV=None, tex=None, **par):
        s.P, s.I = F32(P), np.ascontiguousarray(I, np.int32)
        s.C = F32(np.broadcast_to(C, s.P.shape))
        s.N = F32(normals(s.P, s.I) if N is None else N)
        s.V, s.UV, s.tex = (None if x is None else F32(x) for x in (V, UV, tex))
        tw, th = (s.tex.shape[1], s.tex.shape[0]) if tex is not None else (0, 0)
        assert set(par) <= set(s.PAR), par
        s.c = CMesh(nv=len(s.P), nt=len(s.I), P=ptr(s.P), V=ptr(s.V), N=ptr(s.N), UV=ptr(s.UV), C=ptr(s.C), I=s.I.ctypes.data_as(ip), tex=ptr(s.tex), tw=tw, th=th, **{**s.PAR, **par})


def normals(P, I):
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
    f = np.cross(b - a, c - a)
    return unit(np.stack([sum(np.bincount(I[:, k], f[:, j], len(P)) for k in range(3)) for j in range(3)], 1))


def grid(nu, nv, wrapu=False):
    """Tam giác của lưới nu x nv đỉnh (đi theo v trước)."""
    u = np.arange(nu if wrapu else nu - 1)[:, None]
    v = np.arange(nv - 1)[None]
    a, b = u * nv + v, (u + 1) % nu * nv + v
    return np.concatenate([np.stack([a, b, b + 1], -1).reshape(-1, 3), np.stack([a, b + 1, a + 1], -1).reshape(-1, 3)])


def look_at(eye, to, roll=0.0, up=(0, 1, 0)):
    eye, to = np.asarray(eye, float), np.asarray(to, float)
    z = unit(to - eye)
    x = unit(np.cross(z, np.asarray(up, float)))
    y = np.cross(x, z)
    c, s = np.cos(roll), np.sin(roll)
    R = np.stack([c * x + s * y, -s * x + c * y, z])
    return np.concatenate([R, -(R @ eye)[:, None]], 1)


class Cam:
    """fn(t) -> dict(eye, to, roll, fov (độ, theo chiều cao), focus, lens)."""
    DEF = dict(roll=0.0, fov=30.0, focus=None, lens=0.0, up=(0, 1, 0), sx=0.0, sy=0.0)

    def __init__(s, fn, t, sh, W, H):
        a, m, b = ({**s.DEF, **fn(t + d)} for d in (-sh / 2, 0, sh / 2))
        s.f = H / 2 / np.tan(np.radians(m["fov"]) / 2)
        s.M0, s.M, s.M1 = (look_at(q["eye"], q["to"], q["roll"], q["up"]) for q in (a, m, b))
        s.eye = np.asarray(m["eye"], float)
        s.cx, s.cy = W / 2 + m["sx"] * H, H / 2 + m["sy"] * H
        foc = m["focus"] or float(np.linalg.norm(np.asarray(m["to"], float) - s.eye))
        s.c = CCam((f4 * 12)(*s.M0.ravel()), (f4 * 12)(*s.M1.ravel()), s.f, s.cx, s.cy, foc, m["lens"] * H / 1080)
        s.W, s.H = W, H

    def px(s, P):
        """Toạ độ thế giới -> điểm ảnh (x, y, độ sâu)."""
        q = np.asarray(P, float) @ s.M[:, :3].T + s.M[:, 3]
        return np.stack([s.cx + s.f * q[..., 0] / q[..., 2], s.cy - s.f * q[..., 1] / q[..., 2], q[..., 2]], -1)

    def ground(s, y=0.0):
        """1/độ sâu của mặt phẳng ngang y tại mỗi điểm ảnh (0 nếu không gặp)."""
        u, v = np.meshgrid((np.arange(s.W) + .5 - s.cx) / s.f, (s.cy - np.arange(s.H) - .5) / s.f)
        d = u * s.M[0, 1] + v * s.M[1, 1] + s.M[2, 1]
        return np.maximum(0, d / (y - s.eye[1])).astype(np.float32)

    def hom(s, y=0.0):
        """Ma trận 3x3 đưa (x, z, 1) trên mặt phẳng y ra màn hình."""
        M = s.M
        A = np.stack([M[:, 0], M[:, 2], M[:, 1] * y + M[:, 3]], 1)
        return np.array([[s.f, 0, s.cx], [0, -s.f, s.cy], [0, 0, 1]]) @ A


def light(d, e, power=1.0, wrap=.25, k=1.0, spec=1.0, vol=-1):
    return CLight((f4 * 3)(*d), (f4 * 3)(*(np.asarray(e) * power)), wrap, k, spec, vol)


def env(sky=(.3, .3, .3), gnd=(.1, .1, .1), fill=(.05, .05, .05), fog=(0, 0, 0), fogk=0.0, fog0=0.0, aok=.6, ao=True, box=5.0):
    v = [(f4 * 3)(*c) for c in (sky, gnd, fill, fog)]
    return CEnv(*v, fogk, fog0, aok, 3 if ao else -1, box)


class Frame:
    """Một khung hình: gọi add() cho mọi vật, build() để tính bóng, rồi render(nền)."""

    def __init__(s, cam, lights, en, center, radius, depth=None, res=224, nz=72):
        s.cam, s.ob = cam, []
        s.center, s.radius = F32(center), radius
        ls = (CLight * len(lights))(*lights)
        vr = F32([radius, depth or radius])
        L.volfree()
        L.setup(cam.W, cam.H, ctypes.byref(cam.c), ls, len(lights), ctypes.byref(en), ptr(s.center), ptr(vr), res, nz)

    def add(s, *obs, shadow=True, step=0):
        for o in obs:
            if o is None:
                continue
            if isinstance(o, (list, tuple)):
                s.add(*o, shadow=shadow, step=step)
                continue
            s.ob.append(o)
            if shadow and isinstance(o, Fur):
                L.occ_fur(ctypes.byref(o.c), step or max(1, o.c.n // 90000), f4(1.0))
            elif shadow:
                L.occ_mesh(ctypes.byref(o.c))

    def build(s):
        L.volsum()
        for o in s.ob:
            (L.add_fur if isinstance(o, Fur) else L.add_mesh)(ctypes.byref(o.c))

    def od(s, vol, P):
        P = F32(P).reshape(-1, 3)
        r = np.empty(len(P), np.float32)
        L.od(vol, lg(len(P)), ptr(P), ptr(r))
        return r

    def shadow(s, vol, y=0.0, size=None, n=256, k=1.0, blur=(.04,)):
        """Bản đồ sáng của mặt đất y (1 = sáng hẳn), làm nhoè theo từng bán kính (đơn vị thế giới)."""
        size = size or s.radius
        g = (np.arange(n) + .5) / n * 2 - 1
        x, z = np.meshgrid(g * size + s.center[0], g * size + s.center[2])
        T = np.exp(-k * s.od(vol, np.stack([x, np.full_like(x, y + .02), z], -1)).reshape(n, n))
        px = n / (2 * size)
        out = [cv2.GaussianBlur(T, (0, 0), max(.3, b * px), borderType=cv2.BORDER_REPLICATE) for b in blur]
        A = np.array([[1 / px, 0, s.center[0] - size], [0, 1 / px, s.center[2] - size], [0, 0, 1]])
        H = s.cam.hom(y) @ A
        # cv2 lấy tâm điểm ảnh ở toạ độ nguyên
        c = np.array([[1, 0, -.5], [0, 1, -.5], [0, 0, 1]])
        H = c @ H @ np.linalg.inv(c)
        q = s.cam.ground(y) > 0
        r = [np.where(q, cv2.warpPerspective(o, H, (s.cam.W, s.cam.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1), 1) for o in out]
        return r[0] if len(r) == 1 else r

    def render(s, bg, bgq=None, N=12, seed=0):
        bg = F32(bg)
        out = np.empty((s.cam.H, s.cam.W, 4), np.float32)
        q = None if bgq is None else F32(bgq)
        L.raster(int(N), ptr(bg), ptr(q), ptr(out), ctypes.c_uint32(seed))
        return out


def bloom(im, k=.06, tint=(1, 1, 1), lv=6):
    """Quầng sáng: cộng dồn các mức thu nhỏ."""
    h, w = im.shape[:2]
    a, acc = cv2.resize(im[..., :3], (w // 2, h // 2), interpolation=cv2.INTER_AREA), None
    pyr = [a]
    for _ in range(lv - 1):
        a = cv2.pyrDown(a)
        pyr.append(a)
    for a in reversed(pyr):
        a = cv2.GaussianBlur(a, (0, 0), 1.6)
        acc = a if acc is None else a + cv2.resize(acc, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
    acc = cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR) / lv
    return im[..., :3] * (1 - k) + acc * (k * np.asarray(tint, np.float32))


def grade(im, ev=1.0, con=1.22, sat=1.04, vig=.16, grain=3.0, seed=0):
    im = F32(im)
    h, w, c = im.shape
    out = np.empty((h, w, 3), np.uint8)
    L.grade(ptr(im), c, out.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)), w, h, *[f4(x) for x in (ev, con, sat, vig, grain)], ctypes.c_uint32(seed))
    return out
