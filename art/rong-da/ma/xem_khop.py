"""Ảnh đất sét từ máy đã canh, đặt cạnh tranh và chồng lên nhau. Dùng: xem_khop.py tên lưới.glb ra.jpg [x0 y0 x1 y1]"""
import sys, json, numpy as np, trimesh, cv2, torch
sys.path.insert(0, "da/tool")
from lib import *
ART = "da/ngoi.jpg"   # bản chép art/phac-thao/vong-2/ngoi.jpg

def dat_set(m, may, s=1):
    uv, z = may.chieu(m.vertices)
    fid, bary, _ = raster(uv * s, z, m.faces, W * s, H * s)
    n = torch.tensor(np.asarray(m.vertex_normals) @ may.R.T, dtype=torch.float32, device=DEV)
    f = torch.tensor(np.asarray(m.faces), device=DEV)
    hit = fid >= 0
    pn = torch.nn.functional.normalize((n[f[fid[hit]]] * bary[hit][:, :, None]).sum(1), dim=1)
    L = torch.nn.functional.normalize(torch.tensor([-0.5, 0.6, 0.65], device=DEV), dim=0)
    img = torch.full((H * s, W * s), 235.0, device=DEV)
    img[hit] = 40 + 165 * (pn @ L).clamp(0) + 35 * pn[:, 2].clamp(0)
    return cv2.cvtColor(img.clamp(0, 255).byte().cpu().numpy(), cv2.COLOR_GRAY2BGR), hit.cpu().numpy()

if __name__ == "__main__":
    ten, path, out = sys.argv[1:4]
    k = json.load(open("da/out/may.json"))[ten]
    may = May(k["p"], k["ctr"]); m = trimesh.load(path, force="mesh")
    clay, hit = dat_set(m, may)
    art = cv2.imread(ART)
    x0, y0, x1, y1 = map(int, sys.argv[4:8]) if len(sys.argv) > 4 else ((0, 130, 790, 880) if ten == "den" else (765, 130, 1536, 880))
    mix = art.copy(); mix[hit] = (art[hit] * 0.5 + clay[hit] * 0.5).astype(np.uint8)
    edge = cv2.morphologyEx(hit.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3)))
    mix[edge > 0] = (255, 0, 255)
    cv2.imwrite(out, np.hstack([im[y0:y1, x0:x1] for im in (art, clay, mix)]), [1, 90])
