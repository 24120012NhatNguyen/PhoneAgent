"""Bản không cánh để model dựng riêng thân: đa giác chọn tay theo toạ độ ảnh đã cắt. Chạy từ thư mục tranh-ra-3d."""
import numpy as np, cv2

def mask(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255); return m > 0

def luu(name, erase, keep=None):
    im = cv2.imread(f"in/{name}.png", cv2.IMREAD_UNCHANGED)
    bgr, a = im[..., :3].copy(), im[..., 3].copy()
    h, w = a.shape
    wing = np.zeros((h, w), bool)
    for p in erase: wing |= mask((h, w), p)
    fill = wing & mask((h, w), keep) & (a > 127) if keep else np.zeros_like(wing)
    bgr = cv2.inpaint(bgr, cv2.dilate(fill.astype(np.uint8), np.ones((5, 5))), 9, cv2.INPAINT_TELEA)
    a[wing & ~fill] = 0
    n, lbl, st, _ = cv2.connectedComponentsWithStats((a > 127).astype(np.uint8))
    a[~cv2.dilate((lbl == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3))).astype(bool)] = 0  # bỏ vụn cánh
    cv2.imwrite(f"in/{name}-khongcanh.png", np.dstack([bgr, a]))

trai_truoc = [(15,162),(75,160),(128,150),(148,180),(140,235),(125,272),(112,300),(96,322),(15,335)]
luu("truoc", [trai_truoc, [(404 - x, y) for x, y in trai_truoc]])
trai_sau = [(20,320),(35,235),(80,165),(125,125),(158,122),(178,148),(163,160),(152,172),(149,196),(155,204),(150,218),(138,234),(126,252),(117,275),(115,298),(105,312),(102,348),(30,350)]
luu("sau", [trai_sau, [(425 - x, y) for x, y in trai_sau]])
canh = [(219,188),(216,160),(232,140),(262,134),(310,128),(362,128),(425,145),(478,172),(507,203),(526,232),(521,244),(536,268),(556,316),(540,322),(500,292),(470,280),(440,290),(420,272),(380,246),(330,224),(285,208),(250,200)]
than = [(215,190),(262,197),(300,200),(345,205),(385,216),(412,232),(435,252),(475,265),(530,279),(570,287),(570,400),(200,400)]
luu("ngang", [canh], than)
