"""Khối đứng: duỗi thân và đuôi đang cong về x = 0 theo đường sống chọn tay, lấy nửa gần (+x) lật gương."""
import sys, numpy as np, trimesh
# đường sống nhìn từ trên (x, z) của dung34 hạt 3, từ ngực ra chóp đuôi
SONG = [(0, .24), (0, .16), (0, .08), (.025, -.02), (.07, -.12), (.125, -.21), (.20, -.30), (.29, -.37), (.40, -.402), (.52, -.402), (.70, -.413), (1.08, -.425)]

def duoi_thang(v):
    p = np.array(SONG)
    s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.linspace(0, s0[-1], 1500)
    c = np.stack([np.interp(s, s0, p[:, 0]), np.interp(s, s0, p[:, 1])], 1)
    k = np.exp(-0.5 * (np.arange(-90, 91) / 35.0) ** 2); k /= k.sum()
    c = np.stack([np.convolve(np.pad(c[:, i], 90, mode="reflect", reflect_type="odd"), k, "valid") for i in range(2)], 1)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    x, y, z = v.T
    canh = (z > .02) & (y > .24) & (((y > .34) & (np.abs(x) > .25)) | (np.abs(x) > .44))       # cánh đứng yên
    chon = (z < .22) & ~canh & ((np.abs(x) < .62) | ((y < .36) & (z < -.1)))
    q = v[chon][:, [0, 2]]
    i = np.concatenate([np.argmin(((a[:, None] - c[None]) ** 2).sum(2), axis=1) for a in np.array_split(q, 100)])
    d = q - c[i]; ti = t[i]
    lat = d[:, 0] * -ti[:, 1] + d[:, 1] * ti[:, 0]      # thành phần vuông góc, dương về +x khi đường đi về -z
    doc = (d * ti).sum(1)
    moi = v.copy()
    m = np.clip((.22 - v[chon, 2]) / .08, 0, 1)
    moi[chon, 0] = v[chon, 0] * (1 - m) + lat * m
    moi[chon, 2] = v[chon, 2] * (1 - m) + (.24 - s[i] - doc) * m
    # chân sau nằm gần tâm khúc cua, ánh xạ theo đường cong sẽ kéo vệt: dời cứng cả bàn chân và cẳng
    for tam in ((.36, -.08), (-.17, -.27)):
        j = np.argmin(((c - tam) ** 2).sum(1)); tj = t[j]
        dd = np.array(tam) - c[j]
        dich = np.array([dd @ [-tj[1], tj[0]], .24 - s[j] - dd @ tj])
        r = v[:, [0, 2]] - tam
        cung = np.stack([r @ [-tj[1], tj[0]], -(r @ tj)], 1) + dich
        w = np.clip((.22 - np.linalg.norm(r, axis=1)) / .09, 0, 1) * np.clip((.36 - v[:, 1]) / .14, 0, 1)
        w = w * w * (3 - 2 * w)
        moi[:, 0] = moi[:, 0] * (1 - w) + cung[:, 0] * w
        moi[:, 2] = moi[:, 2] * (1 - w) + cung[:, 1] * w
    return moi

def guong(m):
    """giữ nửa x >= 0 rồi lật sang -x, hàn đường giữa"""
    nua = m.slice_plane(plane_origin=[0, 0, 0], plane_normal=[1, 0, 0], cap=False)
    v = np.array(nua.vertices); v[v[:, 0] < 4e-4, 0] = 0
    f = np.array(nua.faces)
    ra = trimesh.Trimesh(np.vstack([v, v * [-1, 1, 1]]), np.vstack([f, f[:, ::-1] + len(v)]))
    ra.merge_vertices(digits_vertex=5)
    ra.update_faces(ra.nondegenerate_faces()); ra.update_faces(ra.unique_faces()); ra.remove_unreferenced_vertices()
    manh = ra.split(only_watertight=False)
    ra = trimesh.util.concatenate([c for c in manh if len(c.faces) > 0.004 * len(ra.faces)])
    return ra

if __name__ == "__main__":
    m = trimesh.load(sys.argv[1], force="mesh"); m.merge_vertices()
    parts = [c for c in m.split(only_watertight=False) if len(c.faces) > 0.004 * len(m.faces)]
    m = trimesh.util.concatenate(parts)
    m.vertices = duoi_thang(np.array(m.vertices))
    r = guong(m)
    r.apply_translation([0, -r.bounds[0, 1], 0])
    r.export(sys.argv[2])
    print("mảnh", len(r.split(only_watertight=False)), "tam giác", len(r.faces), "kín", r.is_watertight, "kích thước", r.extents.round(3))
