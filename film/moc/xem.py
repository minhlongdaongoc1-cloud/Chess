"""Xem thử vài khung hình: python xem.py -s 0.5 -o tấm.png 2.4 3.6 5.0"""
import argparse
import time

import cv2
import numpy as np

import film

a = argparse.ArgumentParser()
a.add_argument("-s", type=float, default=.5)
a.add_argument("-o", default="xem.png")
a.add_argument("-c", type=int, default=2)
a.add_argument("-n", type=int, default=0, help="số mẫu mỗi khung (0: như phim)")
a.add_argument("t", type=float, nargs="+")
a = a.parse_args()
V, im = film.Phim(a.s), []
for t in a.t:
    k = time.time()
    im.append(V.frame(round(t * 60), a.n))
    print(f"{t:.2f}s: {time.time() - k:.1f}s", flush=True)
while len(im) % a.c:
    im.append(np.zeros_like(im[0]))
cv2.imwrite(a.o, np.vstack([np.hstack(im[i:i + a.c]) for i in range(0, len(im), a.c)])[..., ::-1])
