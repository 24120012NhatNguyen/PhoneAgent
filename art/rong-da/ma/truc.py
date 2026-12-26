"""Tìm mặt đối xứng của lưới, xoay cho mặt đó là x = 0, đầu hướng +Z, chân ở y = 0. In sai số đối xứng.
Dùng: truc.py vào.glb ra.glb [vào ra ...]"""
import sys, json, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy.optimize import minimize

def phep(p, x):
    yaw, roll, dx = x
    R = trimesh.transformations.euler_matrix(0, np.radians(yaw), np.radians(roll), "ryzx" if False else "sxyz")[:3, :3]
    q = p @ R.T; q[:, 0] -= dx
    return q, R

def lech(x, a, b, cay):
    q, R = phep(b, x); m = q * [-1, 1, 1]
    m[:, 0] += x[2]
    d = cay.query(m @ R)[0]
    return np.mean(np.minimum(d, 0.08))

for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    mesh = trimesh.load(src, force="mesh"); mesh.merge_vertices()
    pts = trimesh.sample.sample_surface(mesh, 40000, seed=0)[0]
    a = pts; b = pts[::8]; cay = cKDTree(a)
    cg = pts.mean(0)
    cac = [(lech((y, 0, phep(cg[None], (y, 0, 0))[0][0, 0]), a, b, cay), y) for y in range(0, 180, 4)]
    y0 = min(cac)[1]
    x0 = np.array([y0, 0, phep(cg[None], (y0, 0, 0))[0][0, 0]])
    r = minimize(lech, x0, args=(a, b, cay), method="Nelder-Mead", options=dict(initial_simplex=x0 + np.array([[0, 0, 0], [4, 0, 0], [0, 4, 0], [0, 0, .04]]), xatol=1e-3, maxiter=300))
    q, R = phep(mesh.vertices.copy(), r.x)
    # đầu (phần cao nhất) phải ở phía +Z
    cao = q[q[:, 1] > np.percentile(q[:, 1], 85)]
    if cao[:, 2].mean() < q[:, 2].mean(): q = q * [-1, 1, -1]
    q -= [0, q[:, 1].min(), (q[:, 2].max() + q[:, 2].min()) / 2]
    out = mesh.copy(); out.vertices = q; out.export(dst)
    print(json.dumps(dict(file=src.split("/")[-1], lech=round(float(r.fun), 4), yaw=round(float(r.x[0]), 1), nghieng=round(float(r.x[1]), 1), cao=round(float(out.extents[1]), 3), rong=round(float(out.extents[0]), 3), dai=round(float(out.extents[2]), 3))))
