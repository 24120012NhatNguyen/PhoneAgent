"""Trải UV, chiếu từng điểm ảnh về đúng tam giác của da gốc."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from source import ROOT, WORK, white

bpy.ops.wm.read_factory_settings(use_empty=True)
source, normals, tex, faces = white.mesh(2)
tree = BVHTree.FromPolygons(source.tolist(), faces.tolist(), all_triangles=True)
quad = np.load(ROOT / "quad.npz")
v = quad["points"].copy()
q = quad["faces"]
for i, p in enumerate(v):
    v[i] += 0.8 * (np.array(tree.find_nearest(p)[0]) - p)
mesh = bpy.data.meshes.new("Body")
mesh.from_pydata(v.tolist(), [], q.tolist())
obj = bpy.data.objects.new("Body", mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(
    angle_limit=1.03, island_margin=0.0022, scale_to_bounds=True, margin_method="FRACTION"
)
bpy.ops.object.mode_set(mode="OBJECT")
mesh.calc_loop_triangles()
mesh.calc_tangents()
# Chỉ tách đỉnh ở đường UV. Hai bên đường nối vẫn dùng chung pháp tuyến và trọng số.
loops = np.array([t.loops[:] for t in mesh.loop_triangles])
uv = np.array([l.uv[:] for l in mesh.uv_layers.active.data])
index, select, back = np.unique(
    np.column_stack([q.ravel(), uv]), axis=0, return_index=True, return_inverse=True
)
idx = q.ravel()[select]
f = back.reshape(-1)[loops]
n = np.array([a.normal[:] for a in mesh.vertices])[idx]
t = np.array([(*a.tangent, a.bitangent_sign) for a in mesh.loops])[select]
uv = uv[select]
np.savez(WORK / "surface.npz", v=v, f=f, idx=idx, n=n, t=t, uv=uv)
print("surface", len(v), len(f), len(idx), flush=True)

size = 1536
xy = uv[f] * size - 0.5
lo = np.maximum(0, np.ceil(xy.min(1)).astype(int))
hi = np.minimum(size, np.floor(xy.max(1)).astype(int) + 1)
w, h = np.maximum(hi - lo, 0).T
count = w * h
ids = np.repeat(np.arange(len(f)), count)
offset = np.arange(len(ids)) - np.repeat(np.cumsum(count) - count, count)
pixels = lo[ids] + np.column_stack([offset % w[ids], offset // w[ids]])
mat = np.linalg.pinv(xy[:, 1:] - xy[:, :1])
b = np.einsum("ij,ijk->ik", pixels - xy[ids, 0], mat[ids])
b = np.column_stack([1 - b.sum(1), b])
ok = b.min(1) >= -1e-6
ids, pixels, b = ids[ok], pixels[ok], b[ok]
pos = np.einsum("ij,ijk->ik", b, v[idx[f[ids]]])
hit = np.empty((len(pos), 3), "f")
tri = np.empty(len(hit), "i")
for i, p in enumerate(pos):
    hit[i], _, tri[i], _ = tree.find_nearest(p)
a, c, d = source[faces].transpose(1, 0, 2)
matrix = np.linalg.pinv(np.stack([c - a, d - a], 1))
bar = np.einsum("ij,ijk->ik", hit - a[tri], matrix[tri])
bar = np.column_stack([1 - bar.sum(1), bar])


def sample(data):
    return np.einsum("ij,ijk->ik", bar, data[faces[tri]])


np.savez(
    WORK / "projection.npz",
    pixels=pixels.astype("H"),
    ids=ids,
    b=b.astype("f"),
    pos=pos.astype("f"),
    normal=sample(normals),
    tex=sample(tex),
)
