"""Blender: giảm lưới bằng Decimate (giữ lưới kín tốt hơn fast-simplification). Dùng: blender -b -t 6 -P giam_luoi.py -- vào.glb ra.glb số_tam_giác"""
import bpy, sys
src, dst, target = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src, merge_vertices=True)
o = next(o for o in bpy.context.scene.objects if o.type == "MESH")
bpy.context.view_layer.objects.active = o
mod = o.modifiers.new("giam", "DECIMATE")
mod.ratio = min(1.0, int(target) / len(o.data.polygons))
mod.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=mod.name)
for p in o.data.polygons: p.use_smooth = True
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_materials="NONE", export_texcoords=False)
