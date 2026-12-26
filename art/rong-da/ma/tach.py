"""Tách nền cả hai con trong ngoi.jpg (chạy BiRefNet trên từng nửa), ghi alpha cỡ ảnh gốc."""
import sys, numpy as np, cv2
sys.path.insert(0, "tool")
from cat_nen import mo_hinh, tach
img = cv2.imread(sys.argv[1]); net = mo_hinh()
for ten, x0, x1 in (("den", 0, 778), ("trang", 770, 1536)):
    a = np.zeros(img.shape[:2], np.uint8)
    a[100:900, x0:x1] = tach(net, img[100:900, x0:x1])
    cv2.imwrite(f"da/out/alpha-{ten}.png", a)
