"""Xương theo trục glTF. Vị trí khớp là tọa độ tuyệt đối ở thế nghỉ."""

from dataclasses import dataclass, field

import numpy as np
from bake import unit
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation
from source import ROOT, WORK, white

bones = {}


def joint(name, parent, *pos):
    bones[name] = (parent, np.array(pos))


joint("Root", None, 0, 0, 0)
joint("Pelvis", "Root", 0, 0.26, -0.255)
joint("Spine", "Pelvis", 0, 0.275, -0.105)
joint("Chest", "Spine", 0, 0.32, 0.113)
joint("Neck", "Chest", 0, 0.42, 0.19)
joint("Head", "Neck", 0, 0.54, 0.238)
joint("Jaw", "Head", 0, 0.576, 0.302)
tail = [
    (-0.37, 0.252),
    (-0.48, 0.211),
    (-0.588, 0.148),
    (-0.69, 0.111),
    (-0.79, 0.087),
    (-0.895, 0.095),
]
for i, (z, y) in enumerate(tail):
    joint("Leaf" if i == 5 else f"Tail{i + 1}", "Pelvis" if i == 0 else f"Tail{i}", 0, y, z)

for side, s in [("L", 1), ("R", -1)]:

    def add(name, parent, x, y, z, side=side, s=s):
        joint(name + side, parent if parent in bones else parent + side, s * x, y, z)

    add("Ear", "Head", 0.207, 0.764, 0.256)
    add("EarTip", "Ear", 0.309, 0.836, 0.28)
    add("Arm", "Chest", 0.114, 0.332, 0.242)
    add("Elbow", "Arm", 0.145, 0.184, 0.291)
    add("Hand", "Elbow", 0.16, 0.08, 0.338)
    add("Thigh", "Pelvis", 0.165, 0.257, -0.234)
    add("Knee", "Thigh", 0.242, 0.15, -0.216)
    add("Foot", "Knee", 0.266, 0.074, -0.268)
    add("Wing", "Chest", 0.158, 0.472, 0.168)
    add("WingElbow", "Wing", 0.345, 0.552, 0.176)
    for i in range(4):
        add(f"Finger{i}", "WingElbow", 0.46, 0.746, 0.216)

names = list(bones)


@dataclass
class Part:
    name: str
    v: np.ndarray
    f: np.ndarray
    uv: np.ndarray
    weights: np.ndarray
    morph: dict = field(default_factory=dict)
    seam: np.ndarray = None
    normals: np.ndarray = None
    tangents: np.ndarray = None


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def adjacency(n, q):
    a = q.ravel()
    b = np.roll(q, 1, axis=1).ravel()
    mat = coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)).tocsr()
    return mat.multiply(1 / np.asarray(mat.sum(axis=1))).tocsr()


def diffuse(data, graph, steps):
    for _ in range(steps):
        data = data * 0.42 + 0.58 * (graph @ data)
    return data


def limit(weights):
    keep = np.argsort(-weights, axis=1)[:, :4]
    w = np.zeros_like(weights)
    np.put_along_axis(w, keep, np.take_along_axis(weights, keep, axis=1), axis=1)
    return w / w.sum(1, keepdims=True)


def body():
    skin = np.load(WORK / "surface.npz")
    v = skin["v"].astype(float)
    q = np.load(ROOT / "quad.npz")["faces"]
    graph = adjacency(len(v), q)
    signed, y, z = v.T
    x = abs(signed)
    sign = np.sign(signed)
    # Hạt giống theo mốc giải phẫu. Lan theo cạnh lưới để không nhảy từ tai sang cánh.
    from scipy.sparse.csgraph import connected_components

    sel = x > 0.18
    _, label = connected_components(graph[sel][:, sel])
    wing = np.zeros(len(v), bool)
    wing[sel] = np.isin(label, label[x[sel] > 0.6])

    # Giữ bốn chóp riêng sau khi giảm mật độ ở màng mỏng.
    def bump(cx, cy, rx, ry):
        return np.exp(-(((x - cx) / rx) ** 2) - ((y - cy) / ry) ** 2) * wing

    v[:, 1] -= 0.055 * bump(0.355, 0.391, 0.031, 0.066) + np.where(signed > 0, 0.023, 0.067) * bump(
        0.56, 0.34, 0.029, 0.078
    )
    v[:, 1] -= 0.072 * bump(0.755, 0.455, 0.032, 0.07)
    v[:, 0] += sign * (
        0.044 * bump(0.866, 0.53, 0.044, 0.05) + 0.091 * bump(0.86, 0.71, 0.049, 0.047)
    )
    x = abs(signed)
    ear = (x > 0.205) & (y > 0.698) & ~wing
    w = np.zeros((len(v), len(names)))

    def put(key, value, alpha):
        w[:] *= (1 - np.asarray(alpha))[:, None]
        if key in bones:
            w[:, names.index(key)] += value * alpha
        else:
            for side, sel in [("L", signed > 0), ("R", signed < 0)]:
                w[:, names.index(key + side)] += value * alpha * sel

    def mix(key, alpha):
        put(key, 1, alpha)

    w[:, names.index("Pelvis")] = 1
    mix("Spine", smooth(-0.235, -0.08, z))
    mix("Chest", smooth(-0.09, 0.13, z))
    mix("Neck", smooth(0.325, 0.49, y))
    mix("Head", smooth(0.442, 0.568, y))
    mix("Jaw", smooth(0.572, 0.53, y) * smooth(0.295, 0.39, z))
    mix(
        "Head",
        smooth(0.43, 0.522, y)
        * smooth(0.09, 0.26, z)
        * (1 - smooth(0.297, 0.396, z) * smooth(0.572, 0.53, y)),
    )
    mix("Ear", ear)
    mix("EarTip", ear * smooth(0.26, 0.355, x))
    for i, (start, _) in enumerate(tail):
        mix("Leaf" if i == 5 else f"Tail{i + 1}", smooth(start + 0.071, start - 0.071, z))
    hind = (z < -0.09) & (z > -0.41) & (x > 0.138) & (y < 0.28)
    arm = (z > 0.215) & (y < 0.30)
    for mask, prefix, elbow, paw in [
        (hind, "Thigh", "Knee", "Foot"),
        (arm, "Arm", "Elbow", "Hand"),
    ]:
        mix(prefix, mask)
        mix(elbow, mask * smooth(0.21, 0.12, y))
        mix(paw, mask * smooth(0.107, 0.058, y))
    mix("Wing", wing)
    mix("WingElbow", wing * smooth(0.25, 0.414, x))
    theta = np.arctan2(0.75 - y, x - 0.46)
    for i in range(4):
        alpha = wing * smooth(0.05, 0.16, np.hypot(y - 0.75, x - 0.46)) * smooth(0.368, 0.5, x)
        if i > 0:
            alpha *= smooth(0.04 + (i - 1) * 0.53, 0.54 + (i - 1) * 0.53, theta)
        mix("Finger" + str(i), alpha)
    w = limit(diffuse(w, graph, 11))
    fold = diffuse(wing.astype(float), graph, 5)
    reach = (x - 0.17) / 0.70
    depth = z - 0.184 - 0.17 * (y - 0.56)
    folded = np.column_stack(
        [
            sign * (0.17 + depth + 0.113 * np.sin(reach * np.pi) + (0.67 - y) * 0.39),
            0.464 + (y - 0.5) * 0.72 + 0.066 * np.sin(reach * np.pi) - 0.193 * reach,
            0.17
            - 0.582 * reach
            + 0.176 * np.exp(-(((x - 0.46) / 0.192) ** 2)) * smooth(0.47, 0.75, y),
        ]
    )
    wide = v.copy()
    wide[:, 0] += sign * 0.427 * reach
    wide[:, 1] += 0.32 * np.minimum(1, reach * 2.1) + 0.7 * (y - 0.64) + 0.34 * reach
    morph = {"Fold": (folded - v) * fold[:, None], "Spread": (wide - v) * fold[:, None]}
    idx = skin["idx"]
    return Part(
        "Body",
        v[idx],
        skin["f"],
        skin["uv"],
        w[idx],
        {k: a[idx] for k, a in morph.items()},
        idx,
        skin["n"],
        skin["t"],
    )


def head_weights(v):
    w = np.zeros((len(v), len(names)))
    w[:, names.index("Head")] = 1
    return w


def eye(side):
    pts, n, uv, _ = white.mesh(side)
    rings = 8
    count = 36
    idx = np.r_[0, (1 + np.arange(0, 72, 2)[None, :] + 72 * np.arange(2, 24, 3)[:, None]).ravel()]
    f = []
    for i in range(rings):
        for j in range(count):
            a = 1 + i * count + j
            b = 1 + i * count + (j + 1) % count
            if i:
                f.extend([(a - count, a, b), (a - count, b, b - count)])
            else:
                f.append((0, a, b))
    v = pts[idx].astype(float)
    return Part(
        "Eye" + str(side),
        v,
        np.array(f)[:, :: (-1 if side else 1)],
        uv[idx],
        head_weights(v),
        normals=n[idx],
    )


def build():
    from correct import corrections
    from face import details

    skin = body()
    corrections(skin)
    return details(skin, [eye(0), eye(1)])


def transforms(params):
    mats = {}
    for name, (parent, p) in bones.items():
        rot = np.eye(4)
        rot[:3, :3] = Rotation.from_euler(
            "xyz", params.get(name, (0, 0, 0)), degrees=True
        ).as_matrix()
        rot[:3, 3] = p - rot[:3, :3] @ p + params.get(name + ".move", np.zeros(3))
        mats[name] = mats[parent] @ rot if parent else rot
    return np.array(list(mats.values()))


def pose(part, params):
    v = part.v.copy()
    for name, delta in part.morph.items():
        v += params.get(name, 0) * delta
    m = (part.weights @ transforms(params).reshape(len(names), 16)).reshape(-1, 4, 4)
    return np.einsum("ijk,ik->ij", m[:, :3, :3], v) + m[:, :3, 3]


def normals(part, v):
    a, b, c = v[part.f].transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    idx = part.seam if part.seam is not None else np.arange(len(v))
    out = np.zeros_like(v)
    for j in range(3):
        np.add.at(out, idx[part.f[:, j]], cross)
    return unit(out[idx])
