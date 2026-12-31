"""Tileable 3D noise for the cloud raymarcher: R perlin-worley, G/B worley octaves, A soft perlin."""
import os, sys, numpy as np
from numba import njit, prange
N = 96
@njit
def h3(x, y, z, s):
    n = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    n = (n ^ (n >> 16)) * 2246822519 & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 16777215.0
@njit(parallel=True, fastmath=True)
def worley(F, seed):
    o = np.empty((N, N, N), np.float32)
    for k in prange(N):
        for j in range(N):
            for i in range(N):
                x, y, z = i / N * F, j / N * F, k / N * F
                a, b, c = int(x), int(y), int(z); m = 9.0
                for dz in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            u, v, w = (a + dx) % F, (b + dy) % F, (c + dz) % F
                            px = a + dx + h3(u, v, w, seed); py = b + dy + h3(u, v, w, seed + 1); pz = c + dz + h3(u, v, w, seed + 2)
                            d = (px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2
                            if d < m: m = d
                o[k, j, i] = 1 - min(1.0, np.sqrt(m))
    return o
@njit(parallel=True, fastmath=True)
def perlin(F, seed):
    o = np.empty((N, N, N), np.float32)
    for k in prange(N):
        for j in range(N):
            for i in range(N):
                x, y, z = i / N * F, j / N * F, k / N * F
                a, b, c = int(x), int(y), int(z); fx, fy, fz = x - a, y - b, z - c; s = 0.0
                for dz in (0, 1):
                    for dy in (0, 1):
                        for dx in (0, 1):
                            u, v, w = (a + dx) % F, (b + dy) % F, (c + dz) % F
                            gx, gy, gz = h3(u, v, w, seed) * 2 - 1, h3(u, v, w, seed + 1) * 2 - 1, h3(u, v, w, seed + 2) * 2 - 1
                            wx = fx if dx else 1 - fx; wy = fy if dy else 1 - fy; wz = fz if dz else 1 - fz
                            wx = wx ** 3 * (wx * (wx * 6 - 15) + 10); wy = wy ** 3 * (wy * (wy * 6 - 15) + 10); wz = wz ** 3 * (wz * (wz * 6 - 15) + 10)
                            s += wx * wy * wz * (gx * (fx - dx) + gy * (fy - dy) + gz * (fz - dz))
                o[k, j, i] = s
    return o
def nrm(x): return (x - x.min()) / (x.max() - x.min())
w = {f: worley(f, f * 7) for f in (4, 8, 16, 32)}
p = nrm(perlin(4, 3) + .5 * perlin(8, 5) + .25 * perlin(16, 9) + .12 * perlin(32, 11))
wf = .625 * w[4] + .25 * w[8] + .125 * w[16]
R = np.clip(nrm(p * .55 + nrm(wf) * .75), 0, 1)
G = nrm(.62 * w[8] + .28 * w[16] + .10 * w[32]); B = nrm(.7 * w[16] + .3 * w[32]); A = p
os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True); np.stack([R, G, B, A], -1).__mul__(255).astype(np.uint8).tofile(sys.argv[1]); print('noise', N, [round(float(c.mean()), 3) for c in (R, G, B, A)])
