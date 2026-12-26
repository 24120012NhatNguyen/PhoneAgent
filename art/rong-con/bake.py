"""Nướng lại da và chi tiết lưới dày, hệ trục glTF, UV gốc trên trái."""

import cv2
import numpy as np
from PIL import Image
from source import WORK, black, white

cv2.setNumThreads(4)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def sample(model, uv, i):
    image = np.array(model.image(i))
    chunks = np.array_split(uv, 1 + len(uv) // 30000)
    return np.concatenate(
        [
            cv2.remap(
                image,
                (part * len(image) - 0.5).astype("f").reshape(-1, 1, 2),
                None,
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REPLICATE,
            ).reshape(-1, 3)
            for part in chunks
        ]
    )


def dark_skin(pos, base, glow):
    # Hai bản không có chung UV hoặc dáng. Chuyển phân bố màu riêng màng, thân
    # từ mẫu ngồi, giữ vân và chỗ gấp theo tọa độ bản đứng.
    bp, _, bu, _ = black.mesh(2)
    col = sample(black, bu, 3)
    light = sample(black, bu, 2)
    wing = (bp[:, 0] < -0.56) & (bp[:, 1] > 0.5)
    x, y, z = pos.T
    membrane = (
        (abs(x) > 0.255) & (y < 0.84) & (z > 0) & (y < 0.63 + np.maximum(0, abs(x) - 0.28) * 1.8)
    )
    result = np.zeros_like(base, float)
    emission = np.zeros_like(glow, float)
    for region, src in [(~membrane, ~wing), (membrane, wing)]:
        a = base[region].astype(float)
        intensity = a.mean(1)
        levels = np.array([0, 3, 10, 25, 50, 75, 90, 96, 99, 100])
        src_levels = np.percentile(intensity, levels)
        palette = np.percentile(col[src], levels * 0.94, axis=0)
        for i in range(3):
            result[region, i] = np.interp(intensity, src_levels, palette[:, i])
            emission[region, i] = np.interp(
                glow[region, i], [0, 65, 120, 160], np.percentile(light[src, i], [0, 65, 90, 98])
            )
        jade = np.clip((a[:, 1] - a[:, 0] + 5) / 14, 0, 1)[:, None]
        result[region] += jade * [17, 37, 38]
    # Vùng chuyển ở vai, tránh đường sơn thẳng khi gập cánh.
    fade = np.clip((abs(x) - 0.265) / 0.28, 0, 1) * np.clip((0.875 - y) * 8, 0, 1)
    fade *= np.clip((0.284 - z) * 20, 0, 1)
    fade *= np.clip((0.78 - y + 0.33 * (abs(x) - 0.36)) * 8, 0, 1)
    a = base.astype(float)
    ink = np.maximum(6, (a.mean(1) - 140) * 0.41)[:, None] * [0.96, 1.0, 1.2]
    blend = (membrane * (1 - fade * 0.79))[:, None]
    result += blend * (ink - result)
    emission *= 1 - blend
    return result, emission


def bake():
    s = np.load(WORK / "surface.npz")
    data = np.load(WORK / "projection.npz")
    ids = s["f"][data["ids"]]
    bar = data["b"]

    def field(key):
        return np.einsum("ij,ijk->ik", bar, s[key][ids])

    n = unit(field("n"))
    t = field("t")
    b = np.cross(n, t[:, :3]) * t[:, 3:]
    normal = unit(data["normal"])
    tangent = unit(np.einsum("ijk,ik->ij", np.stack([t[:, :3], b, n], 1), normal))
    tangent[tangent[:, 2] < 0.25] = (0, 0, 1)
    x, y = data["pixels"].T
    mask = np.ones((1536, 1536), np.uint8)
    mask[y, x] = 0
    _, index = cv2.distanceTransformWithLabels(mask, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)

    def write(name, colors, scale=1):
        lut = np.zeros((index.max() + 1, 3), "uint8")
        lut[index[y, x]] = np.clip(colors, 0, 255)
        pic = Image.fromarray(lut[index])
        if scale != 1:
            pic = pic.resize((int(1536 * scale),) * 2, Image.Resampling.LANCZOS)
        pic.save(WORK / (name + ".jpg"), quality=84, subsampling=0, optimize=True)

    write("normal", 127.5 * (1 + tangent), 2 / 3)
    uv = data["tex"]
    base = sample(white, uv, 3)
    glow = sample(white, uv, 2)
    write("white", base)
    write("white-light", glow, 1 / 3)
    dark, emission = dark_skin(data["pos"], base, glow)
    write("black", dark)
    write("black-light", emission, 1 / 3)
    for name, model in [("white", white), ("black", black)]:
        for side in [0, 1]:
            eye = model.image(side)
            if name == "black":
                eye = eye.rotate(28, Image.Resampling.BICUBIC, fillcolor="#160e0b")
            eye.resize((384, 384), Image.Resampling.LANCZOS).save(
                WORK / f"{name}{side}.jpg", quality=94
            )


if __name__ == "__main__":
    bake()
