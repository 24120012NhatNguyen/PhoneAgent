"""Bỏ vụn rời, giảm lưới, ghi .glb để giữ trong git và đo lại trên chính file đó.
Dùng (từ thư mục tranh-ra-3d): dong_goi.py <thư mục ra>. Sửa bảng CHON nếu đổi bản được chọn."""
import sys, json, subprocess, tempfile, numpy as np, trimesh
from pathlib import Path
from bong import GOC, bong_tranh, bong_luoi, iou, quay

CHON = {  # tên giao: (lưới đã xoay chuẩn, hệ số nới ngang)
    "dung": ("chuan/triposg_ngang_s5.glb", 1.2),  # một ảnh ngang không biết bề rộng; 1.2 cho chồng khít góc trước cao nhất
    "ngoi": ("chuan/triposg_ngoi_s0.glb", 1.0),
}
TRAN = 80_000
BLENDER = Path.home() / "projects/wt/PhoneAgent-nguon/blender/blender-5.2.6-linux-x64/blender"

def chong_khit(v, f):
    return {k: round(100 * iou(bong_tranh(g[0]), bong_luoi(v, f, *g[1:])), 1) for k, g in GOC.items()}

def dang_ngoi(v, f):
    """Dáng ngồi khác dáng đứng nên so thêm với chính tranh ngồi: quét góc quay và góc nhìn chếch."""
    ref, best = bong_tranh("in/ngoi.png"), (0, 0, 0)
    for pitch in (0, 8, 16):
        p = np.radians(pitch)
        for yaw in range(-90, 91, 3):
            w = v @ quay(yaw).T
            s = iou(ref, bong_luoi(w, f, (1, 0, 0), (0, np.cos(p), -np.sin(p))))
            if s > best[0]: best = (s, yaw, pitch)
    return dict(iou=round(100 * best[0], 1), quay=best[1], chech=best[2])

def luoi_kin(m):
    canh = np.sort(m.edges, axis=1)
    _, dem = np.unique(canh, axis=0, return_counts=True)
    return dict(kin=bool(m.is_watertight), canh_ho=int((dem == 1).sum()), canh_nhieu_mat=int((dem > 2).sum()))

out = Path(sys.argv[1])
for ten, (src, kx) in CHON.items():
    m = trimesh.load(src, force="mesh")
    m.merge_vertices()
    goc = dict(tam_giac=len(m.faces), **luoi_kin(m))
    manh = m.split(only_watertight=False)
    giu = [c for c in manh if len(c.faces) > 0.005 * len(m.faces)]
    m = trimesh.util.concatenate(giu)
    m.vertices = m.vertices * [kx, 1, 1]
    with tempfile.TemporaryDirectory() as tam:
        m.export(f"{tam}/vao.glb")
        subprocess.run([BLENDER, "-b", "-t", "6", "-P", Path(__file__).with_name("giam_luoi.py"), "--",
                        f"{tam}/vao.glb", f"{tam}/ra.glb", str(TRAN)], check=True, capture_output=True)
        m = trimesh.load(f"{tam}/ra.glb", force="mesh")
    m.merge_vertices()
    m.fix_normals()
    s = 1.0 / m.extents[1]  # cao đúng 1 đơn vị, chân ở y = 0, mặt nhìn +Z
    m.apply_scale(s)
    m.apply_translation([-m.bounds[:, 0].mean(), -m.bounds[0, 1], -m.bounds[:, 2].mean()])
    p = out / f"rong-{ten}.glb"
    m.export(p)
    r = trimesh.load(p, force="mesh"); r.merge_vertices()
    info = dict(file=p.name, nguon=src, noi_ngang=kx, byte=p.stat().st_size, tam_giac=len(r.faces), manh=len(giu),
                manh_vun_bo=len(manh) - len(giu), ban_goc=goc, **luoi_kin(r),
                chong_khit=chong_khit(np.asarray(r.vertices), np.asarray(r.faces)))
    if ten == "ngoi": info["so_voi_tranh_ngoi"] = dang_ngoi(np.asarray(r.vertices), np.asarray(r.faces))
    print(json.dumps(info, ensure_ascii=False))
