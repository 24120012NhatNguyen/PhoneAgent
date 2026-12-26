"""Phóng to một vùng của tranh và đất sét cạnh nhau, kẻ lưới toạ độ tranh. Dùng: luoi_toa_do.py tên ra.jpg x0 y0 x1 y1 [phóng] [lưới.glb]"""
import sys, json, numpy as np, trimesh, cv2
sys.path.insert(0, "da/tool")
from lib import *
from xem_khop import dat_set, ART
ten, out = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7])
k = float(sys.argv[7]) if len(sys.argv) > 7 else 4
path = sys.argv[8] if len(sys.argv) > 8 else "da/out/nen.glb"
c = json.load(open("da/out/may34.json" if ten == "dung" else "da/out/may.json"))[ten]
clay, _ = dat_set(trimesh.load(path, force="mesh"), May(c["p"], c["ctr"]), 1)
ims = []
for im in (cv2.imread("da/dung/canh-dang.jpg" if ten == "dung" else ART), clay):
    z = cv2.resize(im[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    for x in range((x0 // 20 + 1) * 20, x1, 20):
        X = int((x - x0) * k); cv2.line(z, (X, 0), (X, 10), (0, 0, 255), 1); cv2.putText(z, str(x), (X - 14, 22), 0, 0.38, (0, 0, 255), 1)
    for y in range((y0 // 20 + 1) * 20, y1, 20):
        Y = int((y - y0) * k); cv2.line(z, (0, Y), (10, Y), (0, 0, 255), 1); cv2.putText(z, str(y), (12, Y + 4), 0, 0.38, (0, 0, 255), 1)
    ims.append(z)
cv2.imwrite(out, np.hstack([ims[0], np.zeros((ims[0].shape[0], 8, 3), np.uint8), ims[1]]), [1, 92])
