"""Khóa sửa khối đặt trước biến dạng xương. Giữ tiết diện khi uốn đuôi ôm chân."""

import numpy as np
from poses import poses
from rig import ROOT, adjacency, names, pose, smooth, transforms, unit
from scipy.interpolate import CubicSpline


def curl(v, points, i):
    x, y, z = v.T
    d = -z
    steps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points[:6], axis=0), axis=1))]
    knots = np.r_[0.37 + 0.53 * steps / steps[-1], 1.17]
    target = CubicSpline(knots, points, bc_type="natural")
    centers = target(d)
    tangent = unit(target(d, 1))
    if i == 4:
        # Ôm lá khi ngủ. Nắn một cung Bézier vào đầu mút để không đổi
        # hướng đột ngột trong đoạn có tiết diện rộng nhất của lá.
        start = 0.8
        tip = d >= start
        t = (d[tip, None] - start) / (1.17 - start)
        u = 1 - t
        a = target(start)
        b = a + target(start, 1) * 0.112
        c = np.array([0.047, 0.033, 0.666])
        end = points[-1]
        centers[tip] = a * u**3 + 3 * b * u * u * t + 3 * c * u * t * t + end * t**3
        tangent[tip] = unit((b - a) * u * u + 2 * (c - b) * u * t + (end - c) * t * t)
    axis = np.tile([0.0, 1.0, 0.0], (len(v), 1))
    if i == 4:
        axis += smooth(0.63, 0.92, d)[:, None] * [0, -1, 1.6]
    if i == 5:
        axis[:] = [1, 0, 0]
    across = unit(np.cross(tangent, axis))
    up = np.cross(across, tangent)
    # Xoay lá từ dựng đến nằm ngang.
    theta = smooth(0.69, 0.986, d) * [2.0, 2.08, 1.97, 2.14, 1.57, 1.57][i]
    rest = CubicSpline(
        [0.25, 0.37, 0.49, 0.59, 0.69, 0.79, 0.89, 0.99, 1.09, 1.17],
        [0.259, 0.252, 0.225, 0.169, 0.12, 0.085, 0.076, 0.102, 0.133, 0.145],
    )
    dy = y - rest(d)
    w = x * np.cos(theta) - dy * np.sin(theta)
    h = x * np.sin(theta) + dy * np.cos(theta)
    return centers + across * w[:, None] + up * h[:, None]


def corrections(body):
    q = np.load(ROOT / "quad.npz")["faces"]
    graph = adjacency(int(q.max()) + 1, q)
    _, first = np.unique(body.seam, return_index=True)
    v = body.v[first]
    weights = body.weights[first]
    tail = smooth(0.34, 0.506, -v[:, 2]) * (1 - smooth(0.117, 0.165, abs(v[:, 0])))
    for i, p in enumerate(poses):
        mat = (weights @ transforms(p).reshape(len(names), 16)).reshape(-1, 4, 4)
        before = pose(body, p)[first]
        corrected = before.copy()
        corrected += (curl(v, p["curve"], i) - before) * tail[:, None]
        # Lọc nếp gấp ở nách và háng theo cạnh, giữ độ cong ban đầu.
        smoothness = (
            smooth(0.085, 0.15, v[:, 1])
            * smooth(0.46, 0.31, v[:, 1])
            * smooth(-0.42, -0.3, v[:, 2])
        )
        smoothness *= smooth(0.32, 0.21, abs(v[:, 0]))
        laplace = v - graph @ v
        offset = np.einsum("ijk,ik->ij", mat[:, :3, :3], laplace)
        for _ in range(8):
            corrected += (graph @ corrected + offset * 0.55 - corrected) * (
                0.52 * smoothness[:, None]
            )
        if i != 5:
            for paw in ("FootL", "FootR", "HandL", "HandR"):
                if i == 2 and paw == "HandR":
                    continue
                contact = weights[:, names.index(paw)] > 0.55
                offset = corrected[contact, 1].min()
                corrected[:, 1] -= offset * smooth(0, 0.6, weights[:, names.index(paw)])
            corrected[:, 1] -= tail * [0.013, 0, 0, 0, 0.026][i]
            corrected[:, 1] = np.maximum(0, corrected[:, 1])
        if i in (3, 4):
            fore = weights[:, [names.index(b + s) for s in "LR" for b in ("Arm", "Elbow")]].sum(1)
            corrected[:, 1] -= (
                fore * smooth(0.038, 0.198, corrected[:, 1]) * (0.091 if i == 3 else 0.064)
            )
        if i == 4:
            # Cuộn hông vào bàn trước, đặt màng sát lưng.
            rear = smooth(0.30, -0.17, v[:, 2]) * (1 - tail)
            corrected[:, 0] += 0.103 * rear
            corrected[:, 2] += 0.198 * rear
            corrected[:, 1] *= 1 - 0.285 * rear
            wing = weights[
                :, [j for j, k in enumerate(names) if k.startswith(("Wing", "Finger"))]
            ].sum(1)
            corrected[:, 0] += (0.029 - 0.045 * np.sign(v[:, 0])) * wing
            corrected[:, 1] -= 0.029 * wing + 0.046 * rear * smooth(0.03, 0.10, corrected[:, 1])
            corrected[:, 2] += 0.062 * wing
        delta = np.linalg.solve(mat[:, :3, :3], (corrected - before)[:, :, None])[:, :, 0]
        key = ["Sit", "Open", "Walk", "Crouch", "Sleep", "Cling"][i] + "Fit"
        body.morph[key] = delta[body.seam]
        p[key] = 1
