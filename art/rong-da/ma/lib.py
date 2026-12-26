"""Dùng chung: rasterize trên GPU bằng torch và máy quay phối cảnh khớp được với Blender.
Hệ toạ độ lưới là glTF (Y lên). Điểm ảnh tính trên tranh ngoi.jpg 1536×1024."""
import os, numpy as np, torch

W, H = 1536, 1024
DEV = "cpu" if os.environ.get("PA_CPU") else "cuda"   # PA_CPU=1 khi GPU đang có việc của người khác
if DEV == "cpu": torch.set_num_threads(6)

def ma_tran(yaw, pitch, roll):
    a, b, c = np.radians([yaw, pitch, roll])
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry

class May:
    """p = [yaw, pitch, roll, D, f, cx, cy]; tâm quay ctr cố định. Xc = R (X - ctr) + (0, 0, -D)."""
    def __init__(self, p, ctr):
        self.p, self.ctr = np.array(p, float), np.array(ctr, float)
        self.R = ma_tran(*self.p[:3]); self.D, self.f, self.cx, self.cy = self.p[3:]
    def cam(self, X):
        return (X - self.ctr) @ self.R.T - [0, 0, self.D]
    def chieu(self, X):
        """-> (N,2) điểm ảnh, (N,) độ sâu dương"""
        c = self.cam(X); z = -c[:, 2]
        return np.stack([self.f * c[:, 0] / z + self.cx, -self.f * c[:, 1] / z + self.cy], 1), z
    def nguoc(self, uv, z):
        """điểm ảnh + độ sâu -> toạ độ lưới"""
        c = np.stack([(uv[:, 0] - self.cx) * z / self.f, -(uv[:, 1] - self.cy) * z / self.f, -z], 1)
        return (c + [0, 0, self.D]) @ self.R + self.ctr
    def mat(self):  # vị trí máy trong hệ lưới
        return np.array([0, 0, self.D]) @ self.R + self.ctr

def raster(uv, z, faces, w, h):
    """uv (N,2), z (N,) nhỏ = gần; -> face id (h,w) (-1 = trống), bary (h,w,3), depth (h,w)."""
    uv = torch.as_tensor(np.asarray(uv), dtype=torch.float32, device=DEV)
    z = torch.as_tensor(np.asarray(z), dtype=torch.float32, device=DEV)
    f = torch.as_tensor(np.asarray(faces), dtype=torch.long, device=DEV)
    tri = uv[f]; tz = z[f]
    lo = tri.amin(1).floor().long(); hi = tri.amax(1).ceil().long()
    lo[:, 0].clamp_(0, w - 1); lo[:, 1].clamp_(0, h - 1); hi[:, 0].clamp_(0, w - 1); hi[:, 1].clamp_(0, h - 1)
    size = (hi - lo + 1).amax(1)
    zmin, zr = float(z.min()), float(z.max() - z.min()) + 1e-6
    buf = torch.full((h * w,), torch.iinfo(torch.int64).max, device=DEV)
    prev = 0
    for s in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048):
        ids = torch.nonzero((size > prev) & (size <= s)).squeeze(1); prev = s
        if not len(ids): continue
        gy, gx = torch.meshgrid(torch.arange(s, device=DEV), torch.arange(s, device=DEV), indexing="ij")
        off = torch.stack([gx.flatten(), gy.flatten()], 1)
        for chunk in ids.split(max(1, 4_000_000 // (s * s))):
            p = lo[chunk][:, None, :] + off[None]                      # (n, s*s, 2)
            a, b, c = tri[chunk, 0][:, None], tri[chunk, 1][:, None], tri[chunk, 2][:, None]
            q = p.float() + 0.5
            def e(u, v): return (v[..., 0] - u[..., 0]) * (q[..., 1] - u[..., 1]) - (v[..., 1] - u[..., 1]) * (q[..., 0] - u[..., 0])
            w0, w1, w2 = e(b, c), e(c, a), e(a, b)
            area = w0 + w1 + w2
            ok = (((w0 >= -1e-5) & (w1 >= -1e-5) & (w2 >= -1e-5)) | ((w0 <= 1e-5) & (w1 <= 1e-5) & (w2 <= 1e-5))) & (area.abs() > 1e-9)
            ok &= (p[..., 0] < w) & (p[..., 1] < h)
            d = (w0 * tz[chunk, 0:1] + w1 * tz[chunk, 1:2] + w2 * tz[chunk, 2:3]) / torch.where(area == 0, 1, area)
            key = (((d - zmin) / zr).clamp(0, 1) * (2 ** 30)).long() * (2 ** 32) + chunk[:, None]
            pix = p[..., 1] * w + p[..., 0]
            buf.scatter_reduce_(0, pix[ok], key[ok], "amin")
    hit = buf != torch.iinfo(torch.int64).max
    fid = torch.where(hit, buf & 0xffffffff, -1)
    bary = torch.zeros((h * w, 3), device=DEV); depth = torch.full((h * w,), float("inf"), device=DEV)
    idx = torch.nonzero(hit).squeeze(1); t = tri[fid[idx]]
    q = torch.stack([(idx % w).float() + 0.5, (idx // w).float() + 0.5], 1)
    def e(u, v): return (v[:, 0] - u[:, 0]) * (q[:, 1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (q[:, 0] - u[:, 0])
    ws = torch.stack([e(t[:, 1], t[:, 2]), e(t[:, 2], t[:, 0]), e(t[:, 0], t[:, 1])], 1)
    ws = ws / ws.sum(1, keepdim=True)
    bary[idx] = ws; depth[idx] = (ws * tz[fid[idx]]).sum(1)
    return fid.view(h, w), bary.view(h, w, 3), depth.view(h, w)
