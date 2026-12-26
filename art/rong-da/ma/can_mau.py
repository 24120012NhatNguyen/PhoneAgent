"""Cân màu: so trung vị màu tuyến tính trong vùng da (và cánh) giữa tranh và ảnh kết xuất, ghi hệ số nhân cho vòng nướng sau."""
import sys, json, numpy as np, cv2
sys.path.insert(0, "da/tool")
from moc import *
src = open("da/tool/nuong.py").read(); exec(src[src.index("CANH = {"):src.index("S = 2048")])
ART = "da/ngoi.jpg"   # bản chép art/phac-thao/vong-2/ngoi.jpg
def tuyen(c): c = c / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
art = cv2.imread(sys.argv[2] if len(sys.argv) > 2 else ART).astype(float)
for ten in sys.argv[1].split(","):
    r = cv2.imread(f"da/xem/tho/{ten}-tranh.png", cv2.IMREAD_UNCHANGED).astype(float)
    a = cv2.imread(f"da/out/alpha-{ten}.png", 0) > 127
    m = a & (r[..., 3] > 250)
    ex = np.zeros(a.shape, np.uint8)
    for p in MI[ten]: cv2.fillPoly(ex, [ve_tranh(ten, p).astype(np.int32)], 1)
    m &= cv2.dilate(ex, np.ones((15, 15))) == 0
    g = np.median(tuyen(art[m]), 0) / np.maximum(np.median(tuyen(r[..., :3][m]), 0), 1e-4)
    cu = 1
    try: cu = np.array(json.load(open(f"da/out/gain-{ten}.json")))
    except FileNotFoundError: pass
    moi = np.clip(cu * g ** 0.9, 0.5, 2.2)
    json.dump(moi.tolist(), open(f"da/out/gain-{ten}.json", "w"))
    print(ten, "tỉ số tranh/khối", g.round(3), "hệ số", moi.round(3))
