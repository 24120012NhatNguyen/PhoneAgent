"""Canh máy quay cho khối đứng đối xứng trùng alpha của tranh đứng 3/4."""
import sys, json, numpy as np, trimesh, torch, cv2, fast_simplification
from scipy.optimize import minimize
sys.path.insert(0, "da/tool")
from lib import *
m = trimesh.load("da/out/nen-dung.glb", force="mesh"); m.merge_vertices()
v, f = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces), 0.8)
ctr = (m.bounds[0] + m.bounds[1]) / 2
a = cv2.imread("da/out/alpha-dung34.png", 0); ys, xs = np.nonzero(a > 127)
ref = torch.tensor(cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA) > 127, device=DEV)
def diem(p):
    uv, z = May(p, ctr).chieu(v)
    s = raster(uv / 2, z, f, W // 2, H // 2)[0] >= 0
    return float((s & ref).sum() / (s | ref).sum())
D = 7.0
f0 = (ys.max() - ys.min()) * D / m.extents[1]
cac = [[yaw, pitch, 0, D, f0, (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2] for yaw in (-40, -30, -20, -10, 10, 30) for pitch in (4, 14)]
cac.sort(key=lambda p: -diem(p))
best = None
for x in cac[:3]:
    x = np.array(x, float)
    for st in ([8, 6, 3, 1.5, 30, 30, .06], [2, 2, 1, .7, 8, 8, .02], [.5, .5, .3, .25, 2, 2, .005]):
        def ap(d):
            q = x.copy(); q[[0, 1, 2, 5, 6]] += d[[0, 1, 2, 4, 5]]; D2 = max(2.5, q[3] + d[3]); q[4] *= D2 / q[3] * (1 + d[6]); q[3] = D2; return q
        r = minimize(lambda d: -diem(ap(d)), np.zeros(7), method="Nelder-Mead", options=dict(initial_simplex=np.vstack([np.zeros(7), np.diag(st)]), maxiter=400, xatol=1e-3, fatol=1e-5))
        x = ap(r.x)
    s = diem(x); print(round(s, 4), np.round(x, 2).tolist(), flush=True)
    if best is None or s > best[0]: best = (s, x)
json.dump(dict(dung=dict(iou=best[0], p=best[1].tolist(), ctr=ctr.tolist(), san=0.0)), open("da/out/may34.json", "w"))
