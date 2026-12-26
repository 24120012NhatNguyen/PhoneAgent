"""Blender: kết xuất cận để soi mặt, sừng, chân. Dùng: blender -b -t 6 -P can_canh.py -- thư_mục_ra a.glb ..."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
exec(open(Path(__file__).with_name("ket_xuat.py")).read().split("for path in args[1:]:")[0])
scene.render.resolution_x = scene.render.resolution_y = 700
for path in args[1:]:
    bpy.ops.import_scene.gltf(filepath=path)
    objs = list(bpy.context.selected_objects)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs if o.type == "MESH" for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    size = hi - lo
    for o in objs:
        if o.type == "MESH":
            for p in o.data.polygons: p.use_smooth = True
    for name, az in (("a", 0), ("b", 35), ("c", 90)):
        # đầu: nửa trên, phần trước (−Y là phía mặt)
        mid = Vector(((lo.x + hi.x) / 2, lo.y + size.y * (0.5 if "ngoi" in path else 0.15), lo.z + size.z * 0.72))
        a = math.radians(az); ray = Vector((math.sin(a), -math.cos(a), 0.12)).normalized()
        cam.location = mid + ray * 10
        cam.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = max(size.z * 0.75, size.x * 0.8)
        scene.render.filepath = str(out / f"{Path(path).stem}-can{name}.png")
        bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o)
