"""Khối đứng đã nướng màu -> duỗi thân và đuôi thẳng, giữ nửa gần (+x, nửa thấy rõ trên tranh) rồi lật gương cả lưới, UV và mắt.
Dùng (từ tranh-ra-3d): doi_xung.py  (đọc da/out/dung-nuong.npz, ghi da/out/dung.npz)"""
import sys, json, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy.optimize import minimize
sys.path.insert(0, "da/tool")
from thang import duoi_thang

d = dict(np.load("da/out/dung-nuong.npz"))
v, n, f, uv = d["v"], d["n"], d["f"], d["uv"]
# nắn theo tranh có thể đẩy mặt đối xứng lệch đi một chút: tìm lại trên đầu và ngực
dau = v[(v[:, 2] > .2) & (np.abs(v[:, 0]) < .34)]
cay = cKDTree(dau); mau = dau[::7]
def quay(p, yaw, dx):
    c, s = np.cos(yaw), np.sin(yaw)
    return p @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T - [dx, 0, 0]
def lech(x):
    q = quay(mau, *x) * [-1, 1, 1]
    c, s = np.cos(x[0]), np.sin(x[0])
    nguoc = (q + [x[1], 0, 0]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.mean(np.minimum(cay.query(nguoc)[0], .05))
x = minimize(lech, [0.0, 0.0], method="Nelder-Mead", options=dict(initial_simplex=[[0, 0], [.04, 0], [0, .03]], xatol=1e-4)).x
print("mặt đối xứng: quay", round(float(np.degrees(x[0])), 2), "độ, lệch", round(float(x[1]), 4), "sai", round(float(lech(x)), 4))
v = duoi_thang(quay(v, *x))

# cắt ở x = 0, nội suy UV trên cạnh bị cắt
V, U, F = list(v), list(uv), []
nho = {}
def cat(i, j):
    k = (min(i, j), max(i, j))
    if k not in nho:
        a, b = k; t = V[a][0] / (V[a][0] - V[b][0])
        p = V[a] + t * (V[b] - V[a]); p[0] = 0
        nho[k] = len(V); V.append(p); U.append(U[a] + t * (U[b] - U[a]))
    return nho[k]
giu = v[:, 0] >= 0
dem = giu[f].sum(1)
F = list(f[dem == 3])
for tri, c in zip(f[(dem == 1) | (dem == 2)], dem[(dem == 1) | (dem == 2)]):
    poly = []
    for k in range(3):
        i, j = tri[k], tri[(k + 1) % 3]
        if giu[i]: poly.append(i)
        if giu[i] != giu[j]: poly.append(cat(i, j))
    F += [[poly[0], poly[m], poly[m + 1]] for m in range(1, len(poly) - 1)]
V, U, F = np.array(V), np.array(U), np.array(F)
dung = np.unique(F); map_ = np.full(len(V), -1); map_[dung] = np.arange(len(dung))
V, U, F = V[dung], U[dung], map_[F]
V[np.abs(V[:, 0]) < 6e-4, 0] = 0
F = F[~(V[F, 0] == 0).all(1)]                  # tam giác nằm lọt trong mặt cắt: lật gương sẽ chồng hai lớp
V2 = np.vstack([V, V * [-1, 1, 1]]); U2 = np.vstack([U, U]); F2 = np.vstack([F, F[:, ::-1] + len(V)])
V2[:, 1] -= V2[:, 1].min()
day = float((duoi_thang(quay(d["v"], *x))[:, 1]).min())
# pháp tuyến liền qua đường cắt UV và đường giữa: hàn theo vị trí rồi tính
_, goc, nguoc = np.unique(np.round(V2, 5), axis=0, return_index=True, return_inverse=True)
han = trimesh.Trimesh(V2[goc], nguoc.ravel()[F2], process=False)
han.update_faces(han.nondegenerate_faces())
N2 = np.asarray(han.vertex_normals)[nguoc.ravel()]
ra = dict(v=V2, n=N2, f=F2, uv=U2)
# mắt: mắt 1 (ảnh phải) là mắt +x; mắt kia lật gương, mang ảnh mắt còn lại của tranh
i = int(np.argmax([d[f"ev{k}"][:, 0].mean() for k in (0, 1)])); j = 1 - i
assert i == 1
ev = quay(d["ev1"], *x); ev[:, 1] -= day
eu = d["eu1"]
ra.update(ev1=ev, ef1=d["ef1"], eu1=eu, ev0=ev * [-1, 1, 1], ef0=d["ef1"][:, ::-1], eu0=np.c_[1 - eu[:, 0], eu[:, 1]])
np.savez("da/out/dung.npz", **ra)
# nửa giữ lại chỉ bị dời cứng (quay, tịnh tiến), nên máy quay dời theo thì ảnh góc tranh vẫn khớp đúng nửa đó
may = json.load(open("da/out/may-dung.json"))["dung"]
p = list(may["p"]); p[0] -= float(np.degrees(x[0]))
json.dump(dict(may, p=p, ctr=(quay(np.array(may["ctr"]), *x) - [0, day, 0]).tolist(), san=0.0), open("da/out/may-dung34.json", "w"))
m = han
print("tam giác", len(F2), "kín", m.is_watertight, "mảnh", len(m.split(only_watertight=False)), "kích thước", np.ptp(V2, axis=0).round(3))
