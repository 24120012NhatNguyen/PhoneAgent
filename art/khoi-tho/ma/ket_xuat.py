"""Blender: kết xuất đất sét xám 8 hướng + trên xuống cho các .glb đã xoay chuẩn.
Dùng: blender -b -t 6 -P ket_xuat.py -- thư_mục_ra a.glb b.glb ...   (máy quay trực giao, mượn cách đặt của art/thu-3d-c/scene.py)"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0]); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = scene.render.resolution_y = 1100
scene.render.film_transparent = True
sh = scene.display.shading
sh.light, sh.color_type, sh.single_color = "STUDIO", "SINGLE", (0.55, 0.53, 0.52)
sh.show_cavity, sh.cavity_type = True, "BOTH"
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = "ORTHO"

for path in args[1:]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs if o.type == "MESH" for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    mid, size = (lo + hi) / 2, hi - lo
    span = math.hypot(size.x, size.y) * 1.02
    span = max(span, size.z * 1.1)
    for o in objs:
        if o.type == "MESH":
            for p in o.data.polygons: p.use_smooth = True
    stem = Path(path).stem
    # glTF Y-lên → Blender Z-lên: mặt con rồng (+Z glTF) quay về -Y
    views = [(str(a), a, 8) for a in range(0, 360, 45)] + [("36", 36, 0)]  # 36° là góc máy của tranh ngồi
    for name, az, pitch in views + [("tren", 90, 90)]:
        a, p = math.radians(az), math.radians(pitch)
        ray = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
        cam.location = mid + ray * 10
        if name == "tren":  # đầu quay sang trái, khớp tranh góc trên
            cam.rotation_euler = (0, 0, math.radians(90))
            cam.location = mid + Vector((0, 0, 10))
        else:
            cam.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = span
        scene.render.filepath = str(out / f"{stem}-{name}.png")
        bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o)
