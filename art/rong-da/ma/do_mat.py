"""Độ lệch tâm mắt: tâm phần lòng mắt thấy được trong ảnh kết xuất (lượt id) so với tâm viền mí trên tranh. Đơn vị: điểm ảnh tranh 1536×1024."""
import sys, json, numpy as np, cv2
sys.path.insert(0, "da/tool")
from moc import *
ra = {}
for ten in sys.argv[1:]:
    im = cv2.imread(f"da/xem/tho/{ten}-id.png", cv2.IMREAD_UNCHANGED)
    m = ((im[..., 2] > 128) & (im[..., 3] > 128)).astype(np.uint8)
    n, lbl, st, cen = cv2.connectedComponentsWithStats(m)
    blobs = sorted(range(1, n), key=lambda i: -st[i, 4])[:2]
    ket = []
    for p in MI[ten]:
        poly = ve_tranh(ten, p); mm = cv2.moments(poly.astype(np.float32))
        c = np.array([mm["m10"] / mm["m00"], mm["m01"] / mm["m00"]])
        i = min(blobs, key=lambda i: np.linalg.norm(cen[i] - c))
        ve = np.zeros_like(m); cv2.fillPoly(ve, [np.round(poly).astype(np.int32)], 1)
        ket.append(dict(lech=round(float(np.linalg.norm(cen[i] + 0.5 - c)), 1), chong=round(100 * float((ve & (lbl == i)).sum() / (ve | (lbl == i)).sum()), 1),
                        be_ngang=round(float(np.ptp(poly[:, 0])))))
    ra[ten] = ket
print(json.dumps(ra))
