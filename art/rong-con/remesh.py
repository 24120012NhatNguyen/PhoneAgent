"""Chạy trong Blender. Tăng mật độ ở mặt trước khi chia lưới."""

from pathlib import Path

import bmesh
import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path("art/rong-da/rong-dung-34.glb").resolve()))
obj = bpy.data.objects["than"]
bpy.context.view_layer.objects.active = obj
mesh = obj.data
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
print("source", len(bm.verts), sum(not e.is_manifold for e in bm.edges), flush=True)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
print("nonmanifold vertices", sum(not v.is_manifold for v in bm.verts))
for v in bm.verts:
    v.co.y += min(0, v.co.y + 0.30) * 1.5
bm.to_mesh(mesh)
bm.free()
mesh.validate()
mesh.update()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
for other in list(bpy.data.objects):
    if other != obj:
        bpy.data.objects.remove(other, do_unlink=True)
mod = obj.modifiers.new("Simplify", "DECIMATE")
mod.ratio = 0.40
bpy.ops.object.modifier_apply(modifier=mod.name)
bm = bmesh.new()
bm.from_mesh(mesh)
print("check", sum(not e.is_contiguous for e in bm.edges), sum(not v.is_manifold for v in bm.verts))
bm.free()
mesh.use_mirror_x = True
bpy.ops.object.quadriflow_remesh(target_faces=10400, use_mesh_symmetry=False, seed=2)
points = np.array([(p.co.x, p.co.z, -p.co.y) for p in mesh.vertices])
points[:, 2] -= 0.6 * np.maximum(0, points[:, 2] - 0.30)
faces = np.array([p.vertices[:] for p in mesh.polygons])
print("quad", points.shape, faces.shape)
assert faces.shape[1] == 4 and len(faces) < 11200
np.savez_compressed(
    "_bang-chung/T-039/quad.npz", points=points.astype("f"), faces=faces.astype("H")
)
