"""Bước 2: từ tranh đã tách nền (cut.py) dựng bộ mảnh cho app.

    <venv>/bin/python art/roi/build_sprites.py <thư mục tách nền> app/src/main/assets/pet [<ảnh soi>]

Mỗi dáng ra: hình thân đã làm sạch viền (đã lấy con ngươi ra để app vẽ lại), mi mắt
của từng mắt, lớp phát sáng ban đêm, và một dòng khai báo mắt, khớp, chỗ đứng trong
sprites.json. Toạ độ khai dưới đây là toạ độ trên khung cắt của cut.py.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

ART = Path(__file__).resolve().parents[1] / "phac-thao" / "vong-2" / "4-mau-nho"


def sig(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spread(values, weight, s):
    """Tích chập chuẩn hoá: lan màu từ chỗ có trọng số ra chỗ trống."""
    w = cv2.GaussianBlur(weight, (0, 0), s)
    v = cv2.GaussianBlur(values * weight[..., None], (0, 0), s)
    return v / np.maximum(w, 1e-6)[..., None], w


def decontaminate(img, a):
    """Bỏ màu nền lem vào viền: ước lượng nền quanh con vật rồi giải ngược phép trộn."""
    img = img.astype(np.float32)
    a = a.astype(np.float32) / 255
    nen_w = (ndimage.maximum_filter(a, 9) < 0.03).astype(np.float32)
    nen = None
    for s in (8, 24, 80, 240):
        v, w = spread(img, nen_w, s)
        nen = v if nen is None else np.where((du < 1e-3)[..., None], v, nen)
        du = w if s == 8 else np.maximum(du, w)
    aa = np.maximum(a, 0.25)[..., None]
    f = np.clip((img - (1 - aa) * nen) / aa, 0, 255)
    # Điểm mờ lấy màu của ruột sát bên, tránh quầng hồng nhạt của phông.
    loi_w = (a > 0.97).astype(np.float32)
    loi_w = cv2.erode(loi_w, np.ones((3, 3)))
    loi, lw = spread(img, loi_w, 2.5)
    k = sig(a, 0.55, 0.97)[..., None]
    f = np.where((lw > 0.02)[..., None], f * k + loi * (1 - k), f)
    # Gọt nửa điểm ảnh và làm gọn dải mờ.
    a2 = np.minimum(a, cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 0.8) * 0.5 + a * 0.5)
    a2 = sig(a2, 0.06, 0.94)
    return np.clip(f, 0, 255).astype(np.uint8), a2


def drop_strays(a):
    lab, n = ndimage.label(a > 0.08)
    if n <= 1:
        return a
    s = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    giu = np.isin(lab, 1 + np.flatnonzero(s > s.max() * 0.04))
    return a * giu


def row_mask(h, ranges):
    k = np.zeros(h, np.float32)
    for y0, y1 in ranges:
        k[y0:y1] = 1
    return cv2.GaussianBlur(k[:, None], (1, 11), 0)[:, 0]


def hug_edge(img, a, cfg):
    """Tranh bám mép có viền điện thoại phía sau: bỏ viền, nối thân vào tới mép màn thật."""
    b, es = cfg["bezel"], cfg["edge"]
    h, w = a.shape
    goc_img, goc_a = img.astype(np.float32), a.copy()
    lap = row_mask(h, cfg["behind"])  # hàng mà thân nằm sau lớp móng, chạy tới sát mép
    bo = row_mask(h, cfg["drop"])    # hàng chỉ còn viền máy, không có con vật
    ria = b - cfg["frame"]          # bên trái cột này là màn hình trong tranh
    # Móng có vắt qua viền máy ở hàng này không: nhìn ngay trước viền.
    mong = sig(ndimage.minimum_filter1d(goc_a[:, ria - 3], 3), .3, .9)
    out_img, out_a = goc_img.copy(), a.copy()
    for x in range(es, b + 2):
        xm = min(w - 1, 2 * b + 4 - x)
        than = goc_img[:, xm] * (0.50 + 0.50 * sig(x, es, b + 4))  # càng sát mép càng khuất
        tren = goc_a[:, x] * (1 if x < ria else mong)              # lớp móng ở trước
        duoi = goc_a[:, xm] * lap                                  # lớp thân ở sau
        tong = tren + duoi * (1 - tren)
        tron_mau = (goc_img[:, x] * tren[:, None] + than * (duoi * (1 - tren))[:, None]) / \
            np.maximum(tong, 1e-4)[:, None]
        thay = lap if x >= ria else np.ones(h) * (lap > .5)
        out_img[:, x] = goc_img[:, x] * (1 - thay[:, None]) + tron_mau * thay[:, None]
        out_a[:, x] = goc_a[:, x] * (1 - thay) + tong * thay
    out_a[:, :b + 3] *= (1 - bo)[:, None]
    out_a[:, :es] = 0
    # Móng nằm trước mép nên giữ sáng; phần thân còn lại tối dần vào khe mép, móng đổ bóng
    # lên nó. Nhờ thế mới thấy móng đang bấu ra ngoài mép chứ không phải thân bị cắt.
    paw = np.zeros((h, w), np.float32)
    for cx, cy, rx, ry in cfg["paws"]:
        paw = np.maximum(paw, sig(-radial(h, w, cx, cy, rx, ry, 0), -1.12, -0.92))
    xx = np.arange(w, dtype=np.float32)[None, :]
    deep = 1 - sig(xx, es, b + 26)
    shadow = np.roll(cv2.GaussianBlur(paw, (0, 0), 7), (7, 9), axis=(0, 1))
    dim = (1 - .72 * deep * lap[:, None]) * (1 - .55 * shadow)
    dim = dim * (1 - paw) + paw * 1.06
    out_img = out_img * dim[..., None]
    return np.clip(out_img, 0, 255).astype(np.uint8), out_a


def radial(h, w, cx, cy, rx, ry, rot):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = np.cos(rot), np.sin(rot)
    u = (xx - cx) * c + (yy - cy) * s
    v = -(xx - cx) * s + (yy - cy) * c
    return np.sqrt((u / rx) ** 2 + (v / ry) ** 2)


def find_eye(img, seed, green, ng=None):
    """Tìm hốc mắt quanh điểm gợi ý: vùng tròng (hổ phách hay ngọc) cùng con ngươi."""
    cx, cy, r = seed
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hh, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    if green:
        iris = (hh > 30) & (hh < 100) & (s > 22) & (v > 45)
    else:
        iris = (hh > 6) & (hh < 36) & (s > 110) & (v > 80)
    gan = radial(*img.shape[:2], cx, cy, r * 1.25, r * 1.25, 0) < 1
    m = (iris & gan) | ((v < 50) & (radial(*img.shape[:2], cx, cy, r * .7, r * .7, 0) < 1))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3)))
    lab, n = ndimage.label(iris & gan & (m > 0))
    pts = np.column_stack(np.nonzero(iris & gan & (m > 0)))[:, ::-1].astype(np.float32)
    if ng is not None:  # con ngươi che mất một góc tròng: cho nó vào bao lồi
        px, py, prx, pry, prot = ng
        vien = cv2.ellipse2Poly((int(px), int(py)), (int(prx), int(pry)), int(np.degrees(prot)), 0, 360, 12)
        pts = np.vstack([pts, vien.astype(np.float32)])
    hull = cv2.convexHull(pts)
    el = cv2.fitEllipse(hull) if len(hull) >= 5 else ((cx, cy), (2 * r, 2 * r), 0)
    (ex, ey), (dw, dh), ang = el
    # Không tin kết quả lệch xa gợi ý.
    if np.hypot(ex - cx, ey - cy) > r * .45 or not .65 * r < (dw + dh) / 4 < 1.3 * r:
        ex, ey, dw, dh, ang = cx, cy, 2 * r, 2 * r, 0
    return ex, ey, dw / 2, dh / 2, np.radians(ang)


def remove_pupil(img, mo, ng, hoc):
    """Lấp chỗ con ngươi và đốm sáng bằng vân tròng kéo theo tia, giữ được sợi vân."""
    px, py, prx, pry, prot = ng
    h, w = mo.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = np.cos(prot), np.sin(prot)
    u = (xx - px) * c + (yy - py) * s
    v = -(xx - px) * s + (yy - py) * c
    t = np.sqrt((u / (prx * 1.2)) ** 2 + (v / (pry * 1.16)) ** 2)
    goc = np.arctan2(v / (pry * 1.16), u / (prx * 1.2))
    trong = radial(h, w, *hoc)
    nhan = cv2.GaussianBlur(img, (0, 0), 0.6)
    sang_v = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[..., 2]
    # Vành tròng dùng được: trong hốc, ngoài con ngươi, không phải da đen hay đốm sáng.
    dung_duoc = ((trong < 0.88) & (t > 1.05) & (sang_v > 70)).astype(np.float32)
    lan, _ = spread(img.astype(np.float32), dung_duoc, max(prx, pry) * .55)
    ra = 1.12 + 0.36 * np.clip(t, 0, 1)
    du, dv = np.cos(goc) * prx * 1.2 * ra, np.sin(goc) * pry * 1.16 * ra
    mx = (px + du * c - dv * s).astype(np.float32)
    my = (py + du * s + dv * c).astype(np.float32)
    keo = cv2.remap(nhan, mx, my, cv2.INTER_LINEAR).astype(np.float32)
    ok = cv2.remap(dung_duoc, mx, my, cv2.INTER_LINEAR)
    ok = cv2.GaussianBlur(ok, (0, 0), 2.0)[..., None]
    lap = keo * ok + lan * (1 - ok)
    lap *= (0.80 + 0.20 * np.clip(t, 0, 1))[..., None]
    k = cv2.GaussianBlur((sig(-t, -1.12, -0.98) * (trong < 1.0)).astype(np.float32), (0, 0), 1.0)
    # Đốm sáng nằm lấn ra ngoài con ngươi cũng phải đi.
    dom = (sang_v > 150) & (radial(h, w, px - prx * .1, py - pry * .75, prx * .75, pry * .55, prot) < 1) & mo
    dom = cv2.dilate(dom.astype(np.uint8), np.ones((5, 5))).astype(np.float32)
    k = np.maximum(k, cv2.GaussianBlur(dom, (0, 0), 1.0))[..., None]
    return np.clip(img * (1 - k) + lap * k, 0, 255).astype(np.uint8)


def eyes(img, a, spec, green, move_pupil=True):
    """Trả hình đã lấy con ngươi ra, các mi mắt, và khai báo mắt."""
    h, w = a.shape
    out = img.copy()
    lids, meta = [], []
    for seed, pupil in spec:
        ex, ey, rx, ry, rot = find_eye(img, seed, green, pupil)
        px, py, prx, pry, prot = pupil
        mo = (radial(h, w, ex, ey, rx, ry, rot) < 0.98)
        if move_pupil:
            out = remove_pupil(out, mo, (px, py, prx, pry, prot), (ex, ey, rx, ry, rot))
        v = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[..., 2]
        # Mi mắt: da quanh hốc lan vào, thêm vòm sáng trên tối dưới.
        r = max(rx, ry)
        ria = (radial(h, w, ex, ey, rx * 1.55, ry * 1.55, rot) < 1) & \
              (radial(h, w, ex, ey, rx * 1.22, ry * 1.22, rot) > 1) & (a > .9)
        da_mau = np.median(img[ria], axis=0)
        lech = np.abs(img.astype(np.float32) - da_mau).mean(axis=2)
        ria &= lech < np.percentile(lech[ria], 75)
        da, _ = spread(img.astype(np.float32), ria.astype(np.float32), r * .45)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = radial(h, w, ex - r * .10, ey - r * .28, rx * .95, ry * .95, rot)
        vom = 1.16 - .30 * np.clip(d, 0, 1.4)
        hat = np.random.default_rng(7).normal(0, 2.2, (h, w)).astype(np.float32)
        hat = cv2.GaussianBlur(hat, (0, 0), .7)
        lid = np.clip(da * vom[..., None] + hat[..., None], 0, 255)
        alpha = sig(-radial(h, w, ex, ey, rx * 1.06, ry * 1.06, rot), -1.05, -0.93)
        x0, y0 = int(ex - r - 6), int(ey - r - 6)
        side = int(2 * r + 12)
        lids.append(np.dstack([lid[y0:y0 + side, x0:x0 + side],
                             alpha[y0:y0 + side, x0:x0 + side] * 255]).astype(np.uint8))
        iris_px = img[(radial(h, w, ex, ey, rx * .9, ry * .9, rot) < 1) & (v > 90)]
        meta.append(dict(
            x=ex, y=ey, rx=rx, ry=ry, rot=float(np.degrees(rot)),
            px=px, py=py, prx=prx, pry=pry, prot=float(np.degrees(prot)),
            lx=x0, ly=y0, ls=side,
            skin="#%02x%02x%02x" % tuple(int(c) for c in da_mau[::-1]),
            iris="#%02x%02x%02x" % tuple(int(c) for c in np.median(iris_px, axis=0)[::-1])))
    return out, lids, meta


def glow_layer(img, a):
    """Lớp phát sáng ban đêm: vân mây ngọc và mép màng cánh ửng ấm."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    cuc_bo = cv2.GaussianBlur(v, (0, 0), 5)
    noi = sig(v - cuc_bo, 6, 26)
    ngoc = ((h > 55) & (h < 105) & (s > 18) & (v > 55)).astype(np.float32) * noi
    am = ((h > 6) & (h < 28) & (s > 60) & (v > 175)).astype(np.float32) * sig(v, 175, 245)
    ria = 1 - cv2.erode((a > .9).astype(np.float32), np.ones((31, 31)))
    am *= ria
    rgb = ngoc[..., None] * np.array([205, 232, 150], np.float32) + \
        am[..., None] * np.array([95, 165, 255], np.float32)
    k = np.clip(ngoc + am, 0, 1) * (a > .5)
    quang = cv2.GaussianBlur(k, (0, 0), 5) * 2.2
    ra = np.clip(k * .75 + quang * .55, 0, 1)
    mau = cv2.GaussianBlur((rgb * k[..., None]), (0, 0), 3) / \
        np.maximum(cv2.GaussianBlur(k, (0, 0), 3), 1e-4)[..., None]
    return np.dstack([np.clip(mau, 0, 255), ra * 255]).astype(np.uint8)


# Khớp: (tên, tâm vùng x, y, bán kính x, y, trục quay x, y).
SIT = [("head", 392, 205, 185, 165, 372, 335), ("earL", 285, 82, 80, 85, 332, 140),
       ("earR", 533, 322, 58, 85, 505, 255), ("wingL", 135, 300, 150, 200, 285, 390),
       ("wingR", 655, 295, 135, 200, 505, 420), ("tail", 405, 700, 135, 55, 600, 640),
       ("chest", 395, 470, 120, 130, 395, 655)]
FLY = [("head", 250, 345, 160, 130, 285, 440), ("earL", 135, 225, 70, 85, 175, 280),
       ("earR", 355, 390, 55, 70, 325, 345), ("wingL", 150, 150, 160, 170, 255, 345),
       ("wingR", 545, 165, 165, 185, 420, 360), ("tail", 455, 610, 140, 50, 640, 500),
       ("chest", 330, 460, 130, 110, 330, 590)]
WALK = [("head", 215, 205, 185, 135, 270, 300), ("earL", 95, 80, 80, 90, 140, 145),
        ("earR", 355, 290, 55, 70, 325, 240), ("wingL", 500, 260, 200, 110, 330, 235),
        ("tail", 500, 540, 140, 50, 700, 450), ("chest", 340, 330, 140, 110, 340, 520)]
SLEEP = [("head", 265, 270, 190, 150, 300, 380), ("earL", 80, 300, 75, 110, 150, 230),
         ("earR", 465, 345, 70, 100, 420, 270), ("wingL", 500, 120, 180, 110, 560, 260),
         ("chest", 420, 300, 260, 230, 370, 560)]
CLING_BLACK = [("head", 250, 150, 130, 125, 215, 250), ("earL", 185, 55, 60, 75, 215, 110),
               ("earR", 355, 230, 50, 75, 320, 190), ("wingL", 370, 385, 70, 100, 300, 320),
               ("tail", 110, 560, 75, 50, 210, 560), ("chest", 230, 340, 90, 110, 170, 340)]
CLING_WHITE = [("head", 140, 190, 125, 130, 110, 285), ("earL", 90, 60, 55, 80, 110, 125),
               ("earR", 215, 315, 55, 80, 180, 260), ("chest", 90, 320, 70, 80, 60, 330)]
PEEK_SMALL = [("head", 190, 180, 160, 150, 120, 300), ("earL", 70, 60, 60, 90, 90, 130),
              ("earR", 290, 290, 50, 80, 250, 240)]
SIT_SMALL = [("head", 190, 150, 170, 140, 180, 270), ("earL", 70, 60, 70, 80, 110, 110),
             ("tail", 250, 490, 100, 50, 290, 440), ("chest", 185, 360, 90, 90, 185, 500)]

# Mắt: ((x, y, bán kính gợi ý), (con ngươi x, y, rx, ry, góc radian))
POSES = {
    "sit-black": dict(joints=SIT, anchor=(392, 655), tall=730,
                      eyes=[((338, 190, 31), (349, 195, 14, 20, .50)), ((455, 263, 31), (449, 256, 14, 20, .50))]),
    "sit-white": dict(joints=SIT, anchor=(390, 652), tall=728, green=True,
                      eyes=[((277, 186, 31), (290, 189, 16, 22, .45)), ((391, 255, 29), (384, 249, 15, 20, .45))]),
    "fly-black": dict(joints=FLY, anchor=(330, 565),
                      eyes=[((219, 304, 24), (226, 304, 13, 17, .35)), ((317, 337, 23), (313, 335, 13, 16, .35))]),
    "fly-white": dict(joints=FLY, anchor=(330, 568), green=True,
                      eyes=[((196, 304, 25), (204, 306, 14, 17, .35)), ((297, 338, 24), (294, 335, 14, 17, .35))]),
    "walk-black": dict(joints=WALK, anchor=(330, 535),
                       eyes=[((117, 219, 29), (127, 222, 16, 21, .40)), ((248, 261, 29), (242, 259, 15, 20, .40))]),
    "walk-white": dict(joints=WALK, anchor=(330, 535), green=True,
                       eyes=[((102, 217, 31), (115, 217, 17, 22, .40)), ((231, 262, 29), (223, 259, 16, 20, .40))]),
    "sleep-black": dict(joints=SLEEP, anchor=(385, 553), eyes=[]),
    "sleep-white": dict(joints=SLEEP, anchor=(385, 553), eyes=[]),
    # Bám mép: bezel là viền điện thoại trong tranh, edge là cột thành mép màn thật,
    # behind là những hàng thân nằm sau móng, drop là chỗ chỉ còn viền máy.
    "cling-black": dict(joints=CLING_BLACK, anchor=(108, 330), tall=505, bezel=170, edge=108, frame=24,
                        behind=[(262, 548)], drop=[(590, 602)],
                        paws=[(138, 233, 42, 36), (146, 310, 40, 36), (156, 462, 42, 40)],
                        eyes=[((200, 155, 26), (204, 158, 14, 17, .45)), ((286, 223, 26), (281, 217, 15, 18, .45))]),
    "cling-white": dict(joints=CLING_WHITE, anchor=(28, 260), bezel=62, edge=28, frame=22, green=True,
                        behind=[(300, 352)], drop=[(398, 420)],
                        paws=[(48, 288, 34, 32), (50, 368, 34, 36)],
                        eyes=[((101, 176, 26), (106, 180, 16, 19, .40)), ((169, 257, 26), (168, 251, 15, 18, .40))]),
    # Cỡ gọn 40 dp: mẫu vẽ riêng cho cỡ nhỏ, gọt vòng viền kiểu hình dán.
    "peek-black": dict(small="he-den", trim=5, joints=PEEK_SMALL, anchor=(0, 260),
                       eyes=[((95, 190, 34), (100, 192, 24, 28, .3)), ((210, 248, 34), (207, 245, 24, 28, .3))]),
    "peek-white": dict(small="he-trang", trim=7, joints=PEEK_SMALL, anchor=(0, 260), green=True,
                       eyes=[((95, 188, 32), (98, 190, 22, 26, .3)), ((205, 245, 32), (202, 242, 22, 26, .3))]),
}


def load(name, cfg, source):
    """Trả (ảnh BGR, alpha 0..1) đã sạch viền."""
    if "small" in cfg:
        rgba = cv2.imread(str(ART / (cfg["small"] + ".png")), -1)
        a = rgba[..., 3].astype(np.float32) / 255
        trim = cfg["trim"]
        a = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * trim + 1,) * 2))
        a = cv2.GaussianBlur(a, (0, 0), .9)
        return rgba[..., :3].copy(), a
    img = cv2.imread(str(source / f"{name}-rgb.png"))
    img, a = decontaminate(img, cv2.imread(str(source / f"{name}-a.png"), 0))
    a = drop_strays(a)
    if "bezel" in cfg:
        img, a = hug_edge(img, a, cfg)
    return img, a


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*"):
        f.unlink()
    table, proofs = {}, []
    for name, cfg in POSES.items():
        img, a = load(name, cfg, source)
        img, lids, meta = eyes(img, a, cfg["eyes"], cfg.get("green", False), "small" not in cfg)
        ys, xs = np.nonzero(a > .02)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        x0 = cfg["edge"] if "edge" in cfg else max(0, x0 - 2)
        y0, x1, y1 = max(0, y0 - 2), min(a.shape[1], x1 + 2), min(a.shape[0], y1 + 2)
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        rgba = np.dstack([img, (a * 255).round().astype(np.uint8)])[y0:y1, x0:x1]
        cv2.imwrite(str(out / f"{name}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 92])
        for i, lid in enumerate(lids):
            cv2.imwrite(str(out / f"{name}-lid{i}.webp"), lid, [cv2.IMWRITE_WEBP_QUALITY, 95])
        if "small" not in cfg:
            glow = glow_layer(img[y0:y1, x0:x1], a[y0:y1, x0:x1])
            glow = cv2.resize(glow, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(out / f"{name}-glow.webp"), glow, [cv2.IMWRITE_WEBP_QUALITY, 80])
        for m in meta:
            for k in ("x", "px", "lx"):
                m[k] -= x0
            for k in ("y", "py", "ly"):
                m[k] -= y0
        ax = 0 if "small" in cfg and cfg["anchor"][0] == 0 else int(cfg["anchor"][0]) - x0
        table[name] = dict(
            w=x1 - x0, h=y1 - y0, anchor=[ax, int(cfg["anchor"][1]) - y0],
            tall=int(cfg.get("tall", y1 - y0)), small="small" in cfg,
            joints=[[n, cx - x0, cy - y0, rx, ry, px - x0, py - y0]
                    for n, cx, cy, rx, ry, px, py in cfg["joints"]],
            eyes=[{k: (v if isinstance(v, str) else round(float(v), 2)) for k, v in m.items()} for m in meta])
        proofs.append((name, rgba, lids, table[name]))
        print(name, x1 - x0, y1 - y0)
    (out / "sprites.json").write_text(json.dumps(table, separators=(",", ":")))
    if len(sys.argv) > 3:
        proof_sheet(proofs, sys.argv[3])


def proof_sheet(proofs, out):
    """Tờ soi: mỗi dáng trên nền tối, nền trắng, và khi nhắm mắt."""
    rows = []
    for name, rgba, lids, meta in proofs:
        al = rgba[..., 3:4] / 255
        closed = rgba[..., :3].copy()
        for lid, m in zip(lids, meta["eyes"]):
            x0, y0, s = int(m["lx"]), int(m["ly"]), lid.shape[0]
            la = lid[..., 3:4] / 255
            area = closed[y0:y0 + s, x0:x0 + s]
            area[...] = (lid[..., :3] * la + area * (1 - la)).astype(np.uint8)
        t = np.hstack([(rgba[..., :3] * al + np.array(bg) * (1 - al)).astype(np.uint8)
                       for bg in ((22, 16, 14), (255, 255, 255))] +
                      [(closed * al + np.array((150, 120, 90)) * (1 - al)).astype(np.uint8)])
        t = cv2.resize(t, (int(t.shape[1] * 360 / t.shape[0]), 360), interpolation=cv2.INTER_AREA)
        cv2.putText(t, name, (6, 18), 0, .55, (0, 200, 255), 1)
        rows.append(t)
    width = max(t.shape[1] for t in rows)
    rows = [cv2.copyMakeBorder(t, 0, 0, 0, width - t.shape[1], cv2.BORDER_CONSTANT) for t in rows]
    half = (len(rows) + 1) // 2
    cols = [np.vstack(rows[:half]), np.vstack(rows[half:])]
    height = max(c.shape[0] for c in cols)
    cols = [cv2.copyMakeBorder(c, 0, height - c.shape[0], 0, 12, cv2.BORDER_CONSTANT) for c in cols]
    cv2.imwrite(out, np.hstack(cols))


if __name__ == "__main__":
    main()
