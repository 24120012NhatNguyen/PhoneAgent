"""Nắn khối trong mặt phẳng ảnh (giữ độ sâu) cho trùng tranh: mốc tay ở mặt + đối chiếu đường viền bóng."""
import sys, json, numpy as np, trimesh, cv2
from scipy.interpolate import RBFInterpolator
from scipy.optimize import linprog
import scipy.sparse as sp
from scipy.spatial import ConvexHull, cKDTree
sys.path.insert(0, "da/tool")
from lib import *
from moc import *

def bong(v, f, may):
    uv, z = may.chieu(v)
    return (raster(uv, z, f, W, H)[0] >= 0).cpu().numpy()

def vien(mask, art):
    """Với mỗi điểm viền của khối, tìm viền tranh dọc pháp tuyến (±22 điểm ảnh) cùng chiều ra ngoài."""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    g = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 4)
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    src, dst = [], []
    for c in cs:
        for x, y in c[::9, 0]:
            n = -np.array([gx[y, x], gy[y, x]]); L = np.linalg.norm(n)
            if L < 1e-3: continue
            n /= L
            t = np.arange(-22, 22.5, 0.5)
            px = np.clip(x + n[0] * t, 0, W - 1).astype(int); py = np.clip(y + n[1] * t, 0, H - 1).astype(int)
            inside = art[py, px]
            edge = np.flatnonzero(inside[:-1] & ~inside[1:])  # trong -> ngoài theo pháp tuyến
            if not len(edge): continue
            d = t[edge[np.argmin(np.abs(t[edge]))]]
            src.append((x + .5, y + .5)); dst.append((x + .5 + n[0] * d, y + .5 + n[1] * d))
    return np.array(src), np.array(dst)

may_all = json.load(open("da/out/may.json"))
may_all.update(json.load(open("da/out/may34.json")))
CHAM = {"den": [(262, 742), (330, 762), (418, 766), (510, 748), (305, 845)], "trang": [(975, 742), (1032, 762), (1108, 768), (1215, 748), (985, 848)]}
for ten in (sys.argv[1:] or ["trang", "den"]):
    m = trimesh.load("da/out/nen-dung.glb" if ten == "dung" else "da/out/nen.glb", force="mesh"); m.merge_vertices()
    v, f = np.array(m.vertices), np.array(m.faces)
    may = May(may_all[ten]["p"], may_all[ten]["ctr"])
    art = cv2.imread(f"da/out/alpha-{ten}.png", 0) > 127
    src = ve_tranh(ten, [a for a, _ in MOC[ten]]); dst = ve_tranh(ten, [b for _, b in MOC[ten]])
    iou = lambda s: (s & art).sum() / (s | art).sum()
    print(ten, "trước nắn", round(float(iou(bong(v, f, may))), 4))
    # vòng 0: mốc mặt + neo đứng yên quanh khung; các vòng sau: thêm viền bóng
    khung = np.array([(x, y) for x in np.linspace(0, W, 7) for y in (0, H)] + [(x, y) for x in (0, W) for y in np.linspace(0, H, 5)[1:-1]])
    head = dst.mean(0)
    v0 = v.copy()
    for it in range(5):
        uv, z = may.chieu(v)
        if it == 0:
            s = np.vstack([src, khung]); d = np.vstack([dst - src, khung * 0]); sm = np.r_[np.full(len(src), 0.3), np.full(len(khung), 1.0)]
        else:
            cs, cd = vien(bong(v, f, may), art)
            keep = np.linalg.norm(cs[:, None] - dst[None], axis=2).min(1) > 22  # không để viền đè mốc mặt
            cs, cd = cs[keep], cd[keep]
            # mốc mặt đã đúng chỗ: giữ yên
            s = np.vstack([dst, cs, khung]); d = np.vstack([dst * 0, cd - cs, khung * 0])
            sm = np.r_[np.full(len(dst), 0.3), np.full(len(cs), 300.0 if ten == "dung" else 90.0), np.full(len(khung), 1.0)]
        rbf = RBFInterpolator(s, d, smoothing=sm, kernel="thin_plate_spline")
        uv2 = uv + np.concatenate([rbf(c) for c in np.array_split(uv, 20)])
        v = may.nguoc(uv2, z)
        print(ten, "vòng nắn", it, round(float(iou(bong(v, f, may))), 4), flush=True)
    # làm mượt độ dời trên mặt lưới: nắn theo ảnh phẳng hay để lại nếp gãy ở chỗ các bộ phận chồng nhau
    e_ = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    G = sp.coo_matrix((np.ones(len(e_)), (e_[:, 0], e_[:, 1])), (len(v), len(v))).tocsr(); G = ((G + G.T) > 0).astype(np.float64)
    G = sp.diags(1 / np.asarray(G.sum(1)).ravel()) @ G
    doi = v - v0
    tho = doi.copy()
    for _ in range(25): doi = 0.3 * doi + 0.7 * (G @ doi)
    if ten == "dung":   # sừng chẻ nhánh nhỏ: làm mượt là mất nhánh, giữ độ dời gốc ở đó
        giu = (np.clip((v0[:, 1] - .80) / .04, 0, 1) * np.clip((.22 - np.abs(v0[:, 0])) / .03, 0, 1))[:, None]
        for _ in range(4): tho = 0.5 * tho + 0.5 * (G @ tho)
        doi = doi * (1 - giu) + tho * giu
    if ten == "dung":   # cánh đứng yên: khối gốc đã khớp và mép cánh mỏng bị nắn thì răng cưa
        doi *= 1 - (np.clip((np.abs(v0[:, 0]) - .34) / .16, 0, 1) * np.clip((v0[:, 1] - .22) / .08, 0, 1))[:, None]
    v = v0 + doi
    print(ten, "sau làm mượt độ dời", round(float(iou(bong(v, f, may))), 4))
    if ten == "dung":   # khối đứng được duỗi thẳng và lật gương sau khi nướng, không chỉnh mặt đất ở đây
        trimesh.Trimesh(v, f, process=False).export(f"da/out/nan-{ten}.glb"); may_all[ten] = may_all[ten]
        continue
    # mặt đất: chỉ xoay (không bóp méo khối), chọn mặt đỡ làm bàn chân cao nhất gần đất nhất; máy quay xoay theo nên ảnh không đổi
    uv, z = may.chieu(v)
    cham = []
    for p in CHAM[ten]:
        gan = np.flatnonzero(np.linalg.norm(uv - p, axis=1) < 22)
        cham.append(v[gan[np.argsort(v[gan, 1])[:max(8, len(gan) // 20)]]].mean(0))
    cham = np.array(cham); bao = v[ConvexHull(v).vertices]; k = len(cham)
    x = linprog([0, 0, 0, 1], A_ub=np.vstack([np.c_[bao[:, 0], bao[:, 2], np.ones(len(bao)), np.zeros(len(bao))], np.c_[-cham[:, 0], -cham[:, 2], -np.ones(k), -np.ones(k)]]),
                b_ub=np.r_[bao[:, 1], -cham[:, 1]], bounds=[(-1, 1), (-1, 1), (None, None), (0, None)]).x
    n = np.array([-x[0], 1, -x[1]]); n /= np.linalg.norm(n)
    truc = np.cross(n, [0, 1, 0]); sn = np.linalg.norm(truc) + 1e-12; cs = n[1]
    K_ = np.array([[0, -truc[2], truc[1]], [truc[2], 0, -truc[0]], [-truc[1], truc[0], 0]]) / sn
    Q = np.eye(3) + sn * K_ + (1 - cs) * K_ @ K_
    R2 = may.R @ Q.T                                            # R2 = Rz Rx Ry
    pitch = np.degrees(np.arcsin(np.clip(R2[2, 1], -1, 1)))
    yaw = np.degrees(np.arctan2(-R2[2, 0], R2[2, 2])); roll = np.degrees(np.arctan2(-R2[0, 1], R2[1, 1]))
    p2, ctr = [yaw, pitch, roll, may.D, may.f, may.cx, may.cy], Q @ may.ctr
    v2 = v @ Q.T
    assert np.abs(May(p2, ctr).chieu(v2)[0] - may.chieu(v)[0]).max() < 1e-6
    san = float(v2[:, 1].min()) + 0.05                          # mông và đuôi mềm lún nhẹ xuống nền
    ho = (cham @ Q.T)[:, 1] - san
    print(ten, "mặt đất nghiêng", round(float(np.degrees(np.arccos(n[1]))), 1), "độ; điểm chạm hở", np.round(ho, 3).tolist())
    may_all[ten] = dict(may_all[ten], p=p2, ctr=ctr.tolist(), san=san)
    trimesh.Trimesh(v2, f, process=False).export(f"da/out/nan-{ten}.glb")
try: cu = json.load(open("da/out/may-dung.json"))
except FileNotFoundError: cu = {}
cu.update({k: may_all[k] for k in (sys.argv[1:] or ["trang", "den"])})
json.dump(cu, open("da/out/may-dung.json", "w"))
