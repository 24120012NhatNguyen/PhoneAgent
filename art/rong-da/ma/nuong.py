"""Khoét hốc mắt, đặt nhãn cầu, mở UV rồi nướng màu từ tranh lên khối. Dùng: nuong.py trang|den. Ra da/out/{tên}.npz và ảnh da."""
import sys, json, numpy as np, trimesh, cv2, xatlas, scipy.sparse as sp, torch
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree
sys.path.insert(0, "da/tool")
from lib import *
from moc import *
from xem_khop import ART

CANH = {  # đa giác vùng cánh trên tranh (điểm ảnh ngoi.jpg)
    "trang": [[(780,322),(836,276),(905,260),(955,256),(976,300),(975,385),(990,440),(990,505),(980,556),(958,588),(945,598),(924,606),(905,594),(892,600),(880,660),(858,660),(830,564),(798,535),(780,470)],
              [(1317, 258), (1367, 266), (1452, 298), (1514, 326), (1522, 461), (1487, 486), (1487, 566), (1457, 576), (1412, 661), (1392, 656), (1362, 596), (1317, 606), (1307, 607), (1290, 594), (1267, 566), (1242, 526), (1225, 496), (1282, 484), (1317, 488), (1334, 461), (1332, 426), (1317, 376), (1307, 326)]],
    "den":   [[(5, 325), (55, 278), (140, 258), (235, 252), (258, 295), (262, 385), (288, 445), (292, 500), (295, 555), (280, 590), (272, 602), (235, 610), (200, 590), (175, 590), (162, 645), (145, 645), (110, 555), (55, 530), (30, 465), (10, 450), (5, 390)],
              [(575, 252), (625, 260), (710, 292), (772, 320), (780, 455), (745, 480), (745, 560), (715, 570), (670, 655), (650, 650), (620, 590), (575, 600), (565, 601), (548, 588), (525, 560), (500, 520), (483, 490), (540, 478), (575, 482), (592, 455), (590, 420), (575, 370), (565, 320)]],
    "dung": [[(58,372),(110,318),(200,268),(300,238),(322,252),(330,300),(368,372),(400,450),(448,500),(520,512),(510,522),(440,572),(418,560),(380,592),(330,622),(290,560),(250,556),(194,592),(158,510),(92,505),(118,428)],
             [(1396,358),(1345,310),(1260,268),(1150,238),(1070,238),(1040,268),(1028,310),(996,378),(962,448),(912,500),(860,516),(866,522),(950,562),(990,548),(1026,586),(1086,610),(1120,546),(1180,556),(1246,586),(1292,500),(1356,490),(1336,420)]],
}
S = 2048
ten = sys.argv[1]
if ten == "dung": ART = "da/dung/canh-dang.jpg"
may_j = json.load(open("da/out/may-dung.json"))[ten]; may = May(may_j["p"], may_j["ctr"])
art = cv2.imread(ART).astype(np.float32)
alpha = cv2.imread(f"da/out/alpha-{ten}.png", 0) > 127
polys = [ve_tranh(ten, p) for p in MI[ten]]

def mat_na(pts_list, k=1):
    m = np.zeros((H * k, W * k), np.uint8)
    for p in pts_list: cv2.fillPoly(m, [np.round(np.array(p) * k * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    return m

def lay(img, uv, inter=cv2.INTER_LINEAR):
    """lấy mẫu ảnh tại toạ độ điểm ảnh liên tục"""
    uv = np.asarray(uv, np.float32)
    n = len(uv); w = 4096; pad = (-n) % w
    mx = np.pad(uv[:, 0] - .5, (0, pad)).reshape(-1, w); my = np.pad(uv[:, 1] - .5, (0, pad)).reshape(-1, w)
    out = cv2.remap(img, mx, my, inter, borderMode=cv2.BORDER_REPLICATE)
    return out.reshape((-1,) + img.shape[2:])[:n]

def chia(v, f, chon):
    """chia đỏ-xanh các mặt được chọn, không để hở lưới"""
    e = np.sort(np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=2)
    key = e[..., 0] * len(v) + e[..., 1]
    moi = np.unique(key[chon])
    mid = np.searchsorted(moi, key).clip(0, len(moi) - 1); co = moi[mid] == key
    v2 = np.vstack([v, (v[moi // len(v)] + v[moi % len(v)]) / 2])
    idx = np.where(co, len(v) + mid, -1)
    out = [f[~co.any(1)]]
    for i in np.flatnonzero(co.any(1)):
        a, b, c = f[i]; ab, bc, ca = idx[i]; n = co[i].sum()
        if n == 3: out.append(np.array([[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]])); continue
        r = 0
        while not (co[i][r] and (n == 1 or co[i][(r + 1) % 3])): r += 1
        t = [f[i][(r + k) % 3] for k in range(3)]; ids = [idx[i][(r + k) % 3] for k in range(3)]
        a, b, c = t; ab, bc = ids[0], ids[1]
        out.append(np.array([[a, ab, c], [ab, b, c]] if n == 1 else [[a, ab, c], [ab, bc, c], [ab, b, bc]]))
    return v2, np.vstack(out)

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- hốc mắt ----------
m = trimesh.load(f"da/out/gon-{ten}.glb", force="mesh"); m.merge_vertices()
v, f = np.array(m.vertices, np.float64), np.array(m.faces, np.int64)
sdf = []
for p in polys:
    ms = mat_na([p], 4)
    d = cv2.distanceTransform(255 - ms, cv2.DIST_L2, 5) - cv2.distanceTransform(ms, cv2.DIST_L2, 5)
    sdf.append(cv2.GaussianBlur(d / 4, (0, 0), 3))
sd_tai = lambda i, uv: lay(sdf[i], uv * 4)
uv, z = may.chieu(v)
dep = raster(uv, z, f, W, H)[2].cpu().numpy(); dep[~np.isfinite(dep)] = 1e3
front = z <= lay(dep, uv, cv2.INTER_NEAREST) + 0.05
fits = []
for i, p in enumerate(polys):
    sd = sd_tai(i, uv)
    ring = (sd > 9) & (sd < 26) & front
    A = lambda q, c=p.mean(0): np.stack([np.ones(len(q)), *(q - c).T / 60, ((q - c)[:, 0] / 60) ** 2, ((q - c)[:, 0] * (q - c)[:, 1]) / 3600, ((q - c)[:, 1] / 60) ** 2], 1)
    W_ = np.ones(ring.sum())
    for _ in range(8):
        coef = np.linalg.lstsq(A(uv[ring]) * W_[:, None], z[ring] * W_, rcond=None)[0]
        W_ = 1 / (1 + (np.abs(A(uv[ring]) @ coef - z[ring]) / 0.012) ** 2)
    R = np.sqrt(cv2.contourArea(p.astype(np.float32)) / np.pi)
    zref = (lambda q, A=A, coef=coef: A(q) @ coef)
    fits.append((zref, R))
for _ in range(2):
    uv, z = may.chieu(v)
    chon = np.zeros(len(f), bool)
    for i, (zref, R) in enumerate(fits):
        near = (sd_tai(i, uv) < 14) & (np.abs(z - zref(uv)) < 0.22)
        chon |= near[f].any(1)
    v, f = chia(v, f, chon)
uv, z = may.chieu(v)
zmoi = z.copy()
for i, (zref, R) in enumerate(fits):
    sd = sd_tai(i, uv); zr = zref(uv); near = (sd < 18) & (np.abs(z - zr) < 0.22)
    Ru = R * np.median(zr[near]) / may.f
    tren = smooth((polys[i][:, 1].mean() - uv[:, 1]) / R, -0.2, 0.8)
    mep = zr - Ru * (0.07 + 0.07 * tren) * np.sin(np.pi * np.clip(sd / 10, 0, 1))
    zm = np.where(sd > 0, mep + (z - mep) * smooth(sd, 9, 18), zr + 0.38 * Ru * smooth(-sd, 0, 7))
    zmoi = np.where(near, zm, zmoi)
v = may.nguoc(uv, zmoi)

# làm mượt đường miệng bị răng cưa (Taubin: mượt mà không co)
mieng = ve_tranh(ten, [b for _, b in MOC[ten][10:]])
mieng = np.vstack([np.linspace(a, b, 40) for a, b in zip(mieng[:-1], mieng[1:])])
uv, z = may.chieu(v)
gan = (cKDTree(mieng).query(uv)[0] < 9) & (z < np.percentile(z, 30))

e_ = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
G_ = sp.coo_matrix((np.ones(len(e_)), (e_[:, 0], e_[:, 1])), (len(v), len(v))).tocsr(); G_ = ((G_ + G_.T) > 0).astype(np.float64)
d_ = np.asarray(G_.sum(1)).ravel()
for it in range(40):
    v[gan] += 0.6 * ((G_ @ v) / d_[:, None] - v)[gan]

if ten == "dung":   # mô hình sinh thêm một cục giữa mũi mà tranh không có: san phẳng
    uv, z = may.chieu(v)
    cuc = (np.linalg.norm((uv - (674, 392)) / (1.25, 1.0), axis=1) < 30) & (z < np.percentile(z, 30))
    for it in range(150): v[cuc] = ((G_ @ v) / d_[:, None])[cuc]

# ---------- nhãn cầu ----------
mat = []
for i, ((zref, R), p) in enumerate(zip(fits, polys)):
    c = p.mean(0)
    ang = np.arctan2(*(p - c).T[::-1]); order = np.argsort(ang)
    nt, nr = 72, 24
    th = np.linspace(-np.pi, np.pi, nt, endpoint=False)
    rad = np.interp(th, ang[order], np.linalg.norm(p - c, axis=1)[order], period=2 * np.pi)
    pts = [c[None]] + [c + (np.stack([np.cos(th), np.sin(th)], 1) * (rad * r)[:, None]) for r in np.linspace(0, 1.12, nr + 1)[1:]]
    q = np.vstack(pts); rr = np.r_[0, np.repeat(np.linspace(0, 1.12, nr + 1)[1:], nt)]
    Ru = R * zref(c[None])[0] / may.f
    zq = zref(q) + Ru * (0.20 - 0.46 * np.sqrt(np.clip(1 - (rr / 1.13) ** 2, 0, 1)))
    ev = may.nguoc(q, zq)
    fc = [[0, 1 + k, 1 + (k + 1) % nt] for k in range(nt)]
    for j in range(nr - 1):
        a, b = 1 + j * nt, 1 + (j + 1) * nt
        for k in range(nt):
            k2 = (k + 1) % nt; fc += [[a + k, b + k, b + k2], [a + k, b + k2, a + k2]]
    fc = np.array(fc)
    n = np.cross(ev[fc[:, 1]] - ev[fc[:, 0]], ev[fc[:, 2]] - ev[fc[:, 0]])
    if (n @ (may.mat() - ev.mean(0))).sum() < 0: fc = fc[:, ::-1]
    half = 1.25 * rad.max()
    euv = (q - (c - half)) / (2 * half)
    # ảnh mắt: đúng điểm ảnh của tranh trong viền mí, ngoài viền tối dần
    k = 512 / (2 * half)
    M = np.float32([[k, 0, -(c[0] - half) * k], [0, k, -(c[1] - half) * k]])
    tex = cv2.warpAffine(art.astype(np.uint8), M, (512, 512), flags=cv2.INTER_LANCZOS4).astype(np.float32)
    msk = np.zeros((512, 512), np.uint8); cv2.fillPoly(msk, [np.round((p - (c - half)) * k).astype(np.int32)], 255)
    msk = cv2.GaussianBlur(cv2.erode(msk, np.ones((5, 5))), (0, 0), 3)[..., None] / 255
    ria = np.array([10, 16, 34.]) if ten == "den" else np.array([34, 40, 38.])  # BGR
    tex = tex * msk + ria * (1 - msk)
    cv2.imwrite(f"da/out/{ten}-mat{i}.jpg", tex.astype(np.uint8), [1, 93])
    mat.append((ev, fc, euv))

# bỏ tam giác rời
manh = trimesh.Trimesh(v, f, process=False).split(only_watertight=False)
if len(manh) > 1:
    lon = max(manh, key=lambda c: len(c.faces)); v, f = np.array(lon.vertices, np.float64), np.array(lon.faces, np.int64)

# ---------- UV ----------
m = trimesh.Trimesh(v, f, process=False); vn = np.asarray(m.vertex_normals).copy()
vmap, fu, uvt = xatlas.parametrize(v.astype(np.float32), f.astype(np.uint32))
fu = fu.astype(np.int64)
print("uv xong", len(vmap), len(fu), flush=True)

# ---------- ảnh tham chiếu ở góc tranh ----------
uv, z = may.chieu(v)
fid2, bar2, dep2 = raster(uv * 2, z, f, W * 2, H * 2)
fid2, bar2, dep2 = fid2.cpu().numpy(), bar2.cpu().numpy(), dep2.cpu().numpy()
dep2[~np.isfinite(dep2)] = 1e3
dmin = cv2.erode(dep2.astype(np.float32), np.ones((11, 11)))
ncam = vn @ may.R.T
nimg = np.zeros((H, W, 3), np.float32)
hit = fid2[::2, ::2] >= 0
nimg[hit] = (ncam[f[fid2[::2, ::2][hit]]] * bar2[::2, ::2][hit][:, :, None]).sum(1)
canh = mat_na(CANH[ten]) > 0
DUOI = {"trang": [(940,868),(940,800),(1040,768),(1180,775),(1245,690),(1285,615),(1380,715),(1350,790),(1200,830),(1080,868)],
        "den":   [(265,868),(265,800),(360,768),(495,775),(535,690),(575,615),(665,715),(640,790),(500,830),(385,868)], "dung": []}
duoi = mat_na([DUOI[ten]]) > 0 if DUOI[ten] else np.zeros((H, W), bool)
TAI = {"den": [(508,372),(548,385),(588,432),(592,482),(568,486),(522,452)], "trang": [(1252,378),(1292,392),(1332,438),(1336,488),(1312,492),(1266,458)]}
if ten in TAI: duoi |= mat_na([TAI[ten]]) > 0
mi = mat_na(polys) > 0
mi_to = cv2.dilate(mi.astype(np.uint8), np.ones((3, 3))) > 0
al_in = cv2.erode(alpha.astype(np.uint8), np.ones((5, 5))) > 0
skin = al_in & hit & ~canh & ~(cv2.dilate(mi.astype(np.uint8), np.ones((15, 15))) > 0)

# khử đèn: khớp hàm cầu điều hoà bậc 2 của pháp tuyến vào độ sáng da
def sh(n):
    x, y, zz = n[:, 0], n[:, 1], n[:, 2]
    return np.stack([np.ones_like(x), x, y, zz, x * y, y * zz, 3 * zz * zz - 1, x * zz, x * x - y * y], 1)
lum = np.log(art.mean(2) + 6)
A, b = sh(nimg[skin]), lum[skin]
wt = np.ones(len(b))
for _ in range(10):
    c = np.linalg.lstsq(A * wt[:, None], b * wt, rcond=None)[0]; wt = 1 / (1 + ((A @ c - b) / 0.18) ** 2)
shade = np.ones((H, W), np.float32)
shade[hit] = np.exp(sh(nimg[hit]) @ c - np.median(sh(nimg[skin]) @ c))
alb = art / (np.clip(shade, 0.6, 1.8) ** np.where(canh, 0.15, 0.4 if ten == "den" else 0.7))[..., None]
base = np.median(alb[skin], 0)
def mo(img, mask, s):
    mf = mask.astype(np.float32)
    return cv2.GaussianBlur(img * mf[..., None], (0, 0), s) / (cv2.GaussianBlur(mf, (0, 0), s)[..., None] + 1e-5)
low = mo(alb, skin, 14)
alb = np.where((~canh & al_in)[..., None], alb - (0.25 if ten == "den" else 0.55) * np.where(skin[..., None], low - base, 0), alb)
alb = np.clip(alb, 0, 255).astype(np.float32)
# tràn màu ra ngoài viền tranh để lấy mẫu sát mép không dính nền
out_al = (~al_in).astype(np.uint8)
alb = cv2.inpaint(alb.astype(np.uint8), out_al, 4, cv2.INPAINT_NS).astype(np.float32)
cv2.imwrite(f"da/log/{ten}-albedo.jpg", alb.astype(np.uint8))
print("màu da gốc BGR", base.round(), flush=True)

# ---------- nhãn bộ phận theo đỉnh ----------
tree = cKDTree(v)
def mong(P, N, r=0.11):
    """mỏng = có mặt quay ngược lại ngay phía sau"""
    d, idx = tree.query(P, k=192, distance_upper_bound=r)
    ok = np.isfinite(d); idx = np.where(ok, idx, 0)
    q = v[idx] - P[:, None]
    return (ok & ((vn[idx] * N[:, None]).sum(2) < -0.4) & ((q * N[:, None]).sum(2) < -0.002) & (np.abs((q * N[:, None]).sum(2)) > 0.6 * d)).any(1)
canh_to = cv2.dilate(canh.astype(np.uint8), np.ones((9, 9))) > 0
e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
Adj = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(np.float64)
deg = np.asarray(Adj.sum(1)).ravel()
# cánh = lõi màng rất mỏng nằm trong vùng cánh, nới vài vòng đỉnh cho đủ gân; chân và ức dày hơn nên không lọt
trong_vung = lay(canh_to.astype(np.float32), uv) > 0.5
vw = trong_vung & mong(v, vn, 0.05)
nhom = sp.csgraph.connected_components(Adj[vw][:, vw], directed=False)[1]
vw[np.flatnonzero(vw)[np.bincount(nhom)[nhom] < 60]] = False   # bỏ mảnh lẻ (ngón chân, tai)
manh_ = trong_vung & mong(v, vn, 0.07)      # gân và màng; ức, đùi dày hơn nên không bị nới vào
for _ in range(9): vw = (vw | (Adj @ vw.astype(float) > 0)) & manh_

_c8 = canh.astype(np.uint8)
dai = (cv2.dilate(_c8, np.ones((13, 13))) > 0) & (cv2.erode(_c8, np.ones((13, 13))) == 0)
loi_canh = cv2.erode(_c8, np.ones((13, 13))) > 0
# vá lỗ: đỉnh nằm giữa màng mà phép đo bỏ sót (đa số láng giềng là cánh) thì cũng là cánh
for _ in range(6): vw = vw | (((Adj @ vw.astype(float)) / deg > 0.55) & trong_vung)
# chỉ màng thật mỏng mới phát sáng: chỗ màng dính vào thân dày hơn nên không loang đốm cam
mang = trong_vung & mong(v, vn, 0.05)
for _ in range(4): mang = (mang | (Adj @ mang.astype(float) > 0)) & vw

def chieu_mau(P, N, la_canh):
    """màu chiếu từ tranh và độ tin cậy"""
    q, zz = may.chieu(P)
    view = may.mat() - P; view /= np.linalg.norm(view, axis=1, keepdims=True)
    cos = (N * view).sum(1)
    vis = zz <= lay(dep2.astype(np.float32), q * 2, cv2.INTER_NEAREST) + 0.012
    sach = zz <= lay(dmin, q * 2, cv2.INTER_NEAREST) + 0.06   # không sát mép vật che phía trước
    trong = lay(al_in.astype(np.float32), q)
    xien = lay(duoi.astype(np.float32), q)
    w = vis * sach * trong * (smooth(cos, 0.42, 0.72) * (1 - xien) + smooth(cos, 0.06, 0.3) * xien) * (1 - lay(mi_to.astype(np.float32), q))
    col = lay(alb, q)
    # cánh và lá đuôi mỏng, sáng xuyên: mặt sau mang cùng hoa văn với mặt trước
    # đa giác cánh đã chừa thân, nên mọi điểm cánh rơi vào đó lấy thẳng màu tranh
    xuyen = la_canh & (lay(canh.astype(np.float32), q) > 0.5)
    w = np.where(xuyen, 1.0, w)       # mép màng rơi ngoài alpha đã được tràn màu, không để lộ màu lấp
    w = np.where(la_canh, np.maximum(w, vis * sach * trong * smooth(cos, 0.05, 0.25)), w)   # cánh nhìn xiên vẫn lấy đúng màu đang thấy trên tranh
    w = np.where(~la_canh, w * (1 - lay(dai.astype(np.float32), q)), w)   # da thân không lấy màu ở dải mép vùng cánh; giữa vùng, mặt nhìn thấy chính là cánh
    return col, w

# ---------- lấp phần khuất: lan màu trên mặt lưới ----------
pv, wv = chieu_mau(v, vn, vw)
e1, e2 = Adj.nonzero()
we = np.where(vw[e1] == vw[e2], 1.0, 0.03)
G = sp.coo_matrix((we, (e1, e2)), (len(v), len(v))).tocsr()
L = sp.diags(np.asarray(G.sum(1)).ravel()) - G
nen = np.tile(base, (len(v), 1))
if (vw & (wv > 0.6)).any(): nen[vw] = np.median(pv[vw & (wv > 0.6)], 0)
lam, mu = 3.0 * np.where(wv > 0.3, wv, 0) ** 2, np.where(vw, 0.0004, 0.002)
Msys = (L + sp.diags(lam + mu)).tocsr(); Pre = sp.diags(1 / Msys.diagonal())
fill = np.stack([cg(Msys, lam * pv[:, k] + mu * nen[:, k], x0=nen[:, k], rtol=1e-6, maxiter=4000, M=Pre)[0] for k in range(3)], 1)
for _ in range(2): wv = 0.5 * wv + 0.5 * (Adj @ wv) / deg
print("lấp xong", flush=True)

# ---------- nướng từng điểm ảnh UV ----------
tuv = uvt * S
tfid, tbar, _ = raster(tuv, np.zeros(len(tuv)), fu, S, S)
tfid, tbar = tfid.cpu().numpy(), tbar.cpu().numpy()
tm = tfid >= 0
tri = f[tfid[tm]]; bw = tbar[tm][:, :, None]          # mặt của xatlas giữ nguyên thứ tự mặt gốc
assert np.array_equal(vmap[fu], f)
interp = lambda a: (a[tri] * bw).sum(1)
P = interp(v); N = interp(vn); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
tw = interp(vw.astype(float)[:, None])[:, 0] > 0.5
col, w = chieu_mau(P, N, tw)
# mặt nhìn thấy nằm giữa vùng cánh cũng là cánh, dù phép đo độ mỏng bỏ sót: cho cùng cách xử lý để không loang lổ
_q, _z = may.chieu(P)
thay = (_z <= lay(dep2.astype(np.float32), _q * 2, cv2.INTER_NEAREST) + 0.012) & (lay(loi_canh.astype(np.float32), _q) > 0.5)
tw = tw | thay
w = np.where(tw & (w > 0.5), w, w * smooth(interp(wv[:, None])[:, 0], 0.02, 0.5))   # làm mềm mối nối giữa phần chiếu và phần lấp
def nhieu(P, freq, seed):
    g = np.random.default_rng(seed).random(64 ** 3).astype(np.float32).reshape(64, 64, 64)
    x = P * freq; i = np.floor(x).astype(int); t = x - i; t = t * t * (3 - 2 * t)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                out = out + g[(i[:, 0] + dx) % 64, (i[:, 1] + dy) % 64, (i[:, 2] + dz) % 64] * (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
    return out - 0.5
# vân da li ti: hạt sần kiểu kỳ nhông
hat = nhieu(P, 95, 1) + 0.6 * nhieu(P, 190, 2)
amp = 10.0 if ten == "den" else 9.0
lap = interp(fill) + (hat * amp * np.where(tw, 0.3, 1.0))[:, None]
mau = col * w[:, None] + lap * (1 - w[:, None])
# trong hốc mắt: màu mí tối
q, zz = may.chieu(P)
hoc = np.zeros(len(P))
for i, (zref, R) in enumerate(fits):
    hoc = np.maximum(hoc, smooth(-sd_tai(i, q), 0.5, 2.5) * (np.abs(zz - zref(q)) < 0.22))
mau = mau * (1 - hoc[:, None]) + (base * (0.55 if ten == "den" else 0.45)) * hoc[:, None]
mau = np.clip(mau, 0, 255)
if ten != "den":   # vân mây ngọc chìm quá thì mắt không thấy: tách sắc xanh ra thêm một chút
    ngoc = (~tw) * smooth((mau[:, 1] - mau[:, 2]) - (base[1] - base[2]), 7, 16)
    mau = np.clip(mau + ngoc[:, None] * np.array([4.0, 5.0, -13.0]), 0, 255)
# cánh: phần vàng cam là sáng xuyên qua
glow = tw * smooth(mau[:, 2] - mau[:, 0], 6, 70)
glow = glow * np.where(thay | (lay(canh.astype(np.float32), _q) > 0.5), 1.0, 0.3)
glow = glow * np.where(thay, 1.0, interp(mang.astype(float)[:, None])[:, 0])
# sát thân thì tắt dần: chỗ màng dính vào ức, đùi không được sáng thành đốm cam ở góc nghiêng
dac = ~vw & ~mong(v, vn, 0.09)
gan_than = 1 - smooth(cKDTree(v[dac]).query(P, workers=4)[0], 0.015, 0.13)
glow = glow * (1 - gan_than)
if ten == "den":
    # góc nhìn khác: gốc cánh sát thân trả về màu da, chỗ tranh có nhìn thấy thì giữ nguyên
    # màng khuất trên tranh được chiếu xuyên có thể mang màu sáng của màng phía trước: càng gần thân càng sẫm như gốc cánh
    xa = cKDTree(v[dac]).query(P, workers=4)[0]
    q_, z_ = may.chieu(v)
    vt = ((z_ <= lay(dep2.astype(np.float32), q_ * 2, cv2.INTER_NEAREST) + 0.012) & (lay(loi_canh.astype(np.float32), q_) > 0.5)).astype(float)
    for _ in range(10): vt = 0.4 * vt + 0.6 * (Adj @ vt) / deg      # ranh giới thấy/khuất chuyển mềm, không thành mảng loang
    k_ = ((1 - smooth(xa, 0.025, 0.14)) * (1 - interp(vt[:, None])[:, 0]) * (tw | (mau[:, 2] - mau[:, 0] > 14)) * (P[:, 1] > np.percentile(v[:, 1], 12)))[:, None]
    mau = mau * (1 - 0.9 * k_) + base * 0.9 * k_
    glow = glow * (1 - k_[:, 0])
    # chấm sáng vẽ sẵn trên trán đè lên ánh đèn thật thành mảng bạc: chặn độ sáng da (trừ vân ngọc, móng)
    sang, tran = mau.mean(1), 1.6 * base.mean()
    da_ = ~tw & (mau[:, 2] - mau[:, 0] < 10) & (mau[:, 1] - mau[:, 2] < 9) & (sang > tran)
    mau[da_] *= ((tran + 0.25 * (sang[da_] - tran)) / sang[da_])[:, None]
if ten == "den": mau = np.where(tw[:, None], mau * (1 + 0.45 * glow[:, None]), mau)   # viền màng con đen sáng cam như tranh
def tuyen(c): c = c / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return 255 * np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
try: gain = np.array(json.load(open(f"da/out/gain-{ten}.json")))     # cân màu theo ảnh kết xuất vòng trước, BGR
except FileNotFoundError: gain = np.ones(3)
noi = ~tw & (((mau[:, 2] - mau[:, 0]) > 24) | ((mau[:, 1] - mau[:, 2]) > 9)) if ten == "den" else np.zeros(len(mau), bool)
lin = tuyen(mau) * np.where(noi[:, None], np.maximum(gain, 1.0), gain)
mong_ = (~tw) & (q[:, 1] > 715) & (q[:, 1] < 790) & (mau[:, 2] - mau[:, 0] > 10) & (mau.mean(1) > 52) if ten == "den" else np.zeros(len(mau), bool)
lin[mong_] *= 2.4
k = (0.42 if ten == "den" else 0.42) * glow[:, None]
goc_mau = srgb(lin * (1 - k)); phat = srgb(lin * k)

def day_le(img, mask):
    out = img.copy(); m_ = mask.astype(np.float32)
    for _ in range(8):
        k = np.ones((3, 3), np.float32)
        s = cv2.filter2D(out * m_[..., None], -1, k); n = cv2.filter2D(m_, -1, k)
        moi = (n > 0) & (m_ == 0); out[moi] = s[moi] / n[moi][:, None]; m_[moi] = 1
    return out
for name, val in (("da", goc_mau), ("phat", phat)):
    img = np.zeros((S, S, 3), np.float32); img[tm] = val
    img = day_le(img, tm)
    if name == "phat": img = cv2.resize(img, (1024, 1024), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"da/out/{ten}-{name}.jpg", img[::-1].astype(np.uint8), [1, 92])   # hàng 0 của UV nằm đáy ảnh
np.savez(f"da/out/{ten}.npz", v=v[vmap], n=vn[vmap], f=fu, uv=uvt, **{f"ev{i}": x[0] for i, x in enumerate(mat)},
         **{f"ef{i}": x[1] for i, x in enumerate(mat)}, **{f"eu{i}": x[2] for i, x in enumerate(mat)})
json.dump(dict(mat_tam=[p.mean(0).tolist() for p in polys], da=base.tolist(), tam_giac=int(len(fu))), open(f"da/out/{ten}.json", "w"))
print("xong", ten, len(fu))
