"""Xoay lưới thô về hướng chuẩn (Y lên, mặt nhìn +Z), đo chồng khít bóng với tranh ở góc trước, ngang, trên.
Dùng: bong.py vào.glb ra-chuan.glb [--giu-huong]. Chạy từ thư mục tranh-ra-3d. In một dòng JSON.
Chồng khít = giao/hợp sau khi khớp MỘT tỉ lệ chung cho cả hai trục và dịch chuyển, nên sai tỉ lệ thân vẫn bị trừ."""
import sys, json, numpy as np, cv2, trimesh, fast_simplification

GOC = {  # tên: (ảnh, trục phải, trục lên) trong hệ chuẩn
    "truoc": ("in/truoc.png", (1, 0, 0), (0, 1, 0)),
    "ngang": ("in/ngang.png", (0, 0, -1), (0, 1, 0)),
    "tren":  ("in/tren.png", (0, 0, -1), (-1, 0, 0)),
}
N = 320

def bong_tranh(path):
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)[..., 3] > 127
    ys, xs = np.nonzero(a)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    s = N / max(a.shape)
    return cv2.resize(a, (max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))), interpolation=cv2.INTER_NEAREST)

def bong_luoi(v, f, right, up):
    p = np.stack([v @ np.array(right, float), -(v @ np.array(up, float))], 1)
    p -= p.min(0); p *= (N * 4) / p.max()
    tris = p[f].astype(np.int32)
    img = np.zeros((int(p[:, 1].max()) + 1, int(p[:, 0].max()) + 1), np.uint8)
    for t in tris: cv2.fillConvexPoly(img, t, 1)
    return img

def iou(ref, m):
    """m ở độ phân giải cao (cạnh dài 1280); thử tỉ lệ quanh cỡ khớp khung rồi tìm dịch chuyển bằng tương quan."""
    base = max(ref.shape) / max(m.shape)
    pad = N // 3
    canvas = np.zeros((ref.shape[0] + 2 * pad, ref.shape[1] + 2 * pad), np.float32)
    canvas[pad:pad + ref.shape[0], pad:pad + ref.shape[1]] = ref
    best = 0.0
    for k in np.linspace(0.8, 1.2, 17):
        s = base * k
        t = cv2.resize(m, (max(1, round(m.shape[1] * s)), max(1, round(m.shape[0] * s))), interpolation=cv2.INTER_AREA).astype(np.float32)
        if t.shape[0] > canvas.shape[0] or t.shape[1] > canvas.shape[1]: continue
        inter = cv2.matchTemplate(canvas, t, cv2.TM_CCORR).max()
        best = max(best, float(inter / (ref.sum() + t.sum() - inter)))
    return best

def quay(yaw):
    return trimesh.transformations.rotation_matrix(np.radians(yaw), (0, 1, 0))[:3, :3]

if __name__ == "__main__":
    mesh = trimesh.load(sys.argv[1], force="mesh")
    v, f = np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.int64)
    if len(f) > 30000: v, f = fast_simplification.simplify(v, f, 1 - 30000 / len(f))
    refs = {k: bong_tranh(g[0]) for k, g in GOC.items()}
    def diem(yaw, views):
        w = v @ quay(yaw).T
        return {k: iou(refs[k], bong_luoi(w, f, *GOC[k][1:])) for k in views}
    if "--giu-huong" in sys.argv: best = 0
    else:
        coarse = sorted(range(0, 360, 10), key=lambda y: -sum(diem(y, GOC).values()))[0]
        best = max(range(coarse - 8, coarse + 9, 2), key=lambda y: sum(diem(y, GOC).values()))
    scores = diem(best, GOC)
    out = mesh.copy()
    out.vertices = out.vertices @ quay(best).T
    out.vertices -= [out.bounds[:, 0].mean(), out.bounds[0, 1], out.bounds[:, 2].mean()]  # chân chạm mặt đất, giữa gốc
    out.export(sys.argv[2])
    print(json.dumps(dict(file=sys.argv[1], yaw=best % 360, **{k: round(100 * s, 1) for k, s in scores.items()})))
