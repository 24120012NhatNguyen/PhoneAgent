"""Tách nền ảnh đứng 3/4, ghi RGBA cắt sát vào in/ (cho TripoSG) và alpha cỡ gốc vào da/out/."""
import sys, numpy as np, cv2
sys.path.insert(0, "tool")
from cat_nen import mo_hinh, tach
net = mo_hinh()
for nguon, ten in (("canh-dang", "dung34"), ("canh-dang-du-phong", "dung34dp")):
    img = cv2.imread(f"da/dung/{nguon}.jpg"); a = tach(net, img)
    cv2.imwrite(f"da/out/alpha-{ten}.png", a)
    ys, xs = np.nonzero(a > 127); c = (slice(max(0, ys.min() - 8), ys.max() + 9), slice(max(0, xs.min() - 8), xs.max() + 9))
    cv2.imwrite(f"in/{ten}.png", np.dstack([img[c], a[c]]))
