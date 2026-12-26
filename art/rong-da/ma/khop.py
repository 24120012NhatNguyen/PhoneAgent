"""Canh máy quay cho bóng khối trùng alpha của từng con trong ngoi.jpg."""
import sys, json, numpy as np, trimesh, torch, fast_simplification, cv2
from scipy.optimize import minimize
sys.path.insert(0, "da/tool")
from lib import *

m = trimesh.load("da/out/nen.glb", force="mesh"); m.merge_vertices()
v, f = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces), 0.8)
ctr = (m.bounds[0] + m.bounds[1]) / 2
K = 2
ket = {}
for ten in ("trang", "den"):
    a = cv2.imread(f"da/out/alpha-{ten}.png", 0)
    ys, xs = np.nonzero(a > 127); box = (xs.min(), ys.min(), xs.max(), ys.max())
    ref = torch.tensor(cv2.resize(a, (W // K, H // K), interpolation=cv2.INTER_AREA) > 127, device=DEV)
    def diem(p):
        uv, z = May(p, ctr).chieu(v)
        s = raster(uv / K, z, f, W // K, H // K)[0] >= 0
        return float((s & ref).sum() / (s | ref).sum())
    best = None
    for yaw in (-36, -30, -42):
        D = 6.0; hpx = box[3] - box[1]
        h3 = m.extents[1]
        p0 = [yaw, 8, 0, D, hpx * D / h3, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2]
        x = np.array(p0, float)
        for step in ([6, 6, 4, 1.5, 0, 25, 25], [2, 2, 1.5, .7, 0, 8, 8], [.6, .6, .5, .25, 0, 2, 2]):
            # f đi cùng D để đổi phối cảnh mà không đổi cỡ; thêm một biến tỉ lệ
            def loss(d):
                q = x.copy(); q[[0, 1, 2, 5, 6]] += d[[0, 1, 2, 4, 5]]; D2 = max(2.0, q[3] + d[3]); q[4] = q[4] * D2 / q[3] * (1 + d[6]); q[3] = D2
                return -diem(q), q
            st = np.array([step[0], step[1], step[2], step[3], step[5], step[6], 0.03 if step[0] > 3 else 0.01 if step[0] > 1 else 0.003])
            sim = np.vstack([np.zeros(7), np.diag(st)])
            r = minimize(lambda d: loss(d)[0], np.zeros(7), method="Nelder-Mead", options=dict(initial_simplex=sim, maxiter=350, xatol=1e-3, fatol=1e-5))
            x = loss(r.x)[1]
        s = diem(x)
        print(ten, yaw, round(s, 4), np.round(x, 3).tolist(), flush=True)
        if best is None or s > best[0]: best = (s, x)
    ket[ten] = dict(iou=best[0], p=best[1].tolist(), ctr=ctr.tolist())
json.dump(ket, open("da/out/may.json", "w"))
