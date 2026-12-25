"""Vẽ bản đồ đất/biển (0 biển, 85 đất, 170 Úc, 255 Việt Nam) từ gói npm world-atlas 2.0.2 (dữ liệu Natural Earth, phạm vi công cộng).

  npm pack world-atlas@2.0.2 && tar xzf world-atlas-2.0.2.tgz && python ban_do.py package/countries-50m.json dat.png
"""
import json
import sys

import cv2
import numpy as np

W, H = 3600, 1800                                                       # 0,1 độ mỗi điểm
topo = json.load(open(sys.argv[1]))
(sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
ARC = [np.cumsum(np.array(a), 0) * [sx, sy] + [tx, ty] for a in topo["arcs"]]


def ring(ids):
    p = [ARC[i] if i >= 0 else ARC[~i][::-1] for i in ids]
    return np.concatenate([p[0]] + [q[1:] for q in p[1:]])


def px(r, d):
    """Vòng cắt qua kinh tuyến 180 thì nối liền lại, rồi vẽ ở cả hai phía."""
    return np.round(np.stack([(np.degrees(np.unwrap(np.radians(r[:, 0]))) + 180 + d) / 360 * W, (90 - r[:, 1]) / 180 * H], 1) * 16 - 8).astype(np.int32)


m = np.zeros((H, W), np.uint8)
for g in topo["objects"]["countries"]["geometries"]:
    polys = {"Polygon": [g.get("arcs")], "MultiPolygon": g.get("arcs")}.get(g["type"], [])
    v = {"704": 255, "036": 170}.get(g.get("id"), 85)
    for p in polys:
        rs = [ring(r) for r in p]
        for d in (-360, 0, 360):
            cv2.fillPoly(m, [px(r, d) for r in rs], v, cv2.LINE_8, 4)
# hai quần đảo của Việt Nam quá nhỏ ở tỉ lệ này nên chấm thêm cho thấy được: Hoàng Sa, Trường Sa
for lon, lat in ((111.6, 16.5), (112.3, 16.8), (112.0, 16.1), (111.2, 15.8), (111.9, 8.65), (113.0, 8.9), (112.9, 9.9), (114.3, 9.7), (114.4, 10.4), (114.3, 11.4), (112.8, 7.9), (115.5, 9.8), (113.9, 10.2)):
    cv2.circle(m, (round((lon + 180) * 10), round((90 - lat) * 10)), 2, 255, -1)
cv2.imwrite(sys.argv[2], m, [cv2.IMWRITE_PNG_COMPRESSION, 9])
print("đất", (m > 0).mean(), "VN", (m == 255).sum())
