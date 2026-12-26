"""Mở GLB bằng Blender, thử từng thế từ extras và đối chiếu tọa độ sau khi gắn da."""

import subprocess
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from source import ROOT, WORK, Model

# Chuyển từ glTF sang trục của Blender.
axis = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
from light import create, shoot

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for skin in ("trang", "den"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = ROOT / f"rong-{skin}.glb"
    model = Model(path)
    bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=False, bone_heuristic="BLENDER")
    rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    assert len(rig.data.bones) == len(model.doc["skins"][0]["joints"])
    references = np.load(WORK / "reference.npz")
    err = 0
    meshes = [bpy.data.objects[m["name"]] for m in model.doc["meshes"]]
    studio = create() if args else None
    for name, params in model.doc["extras"]["poses"].items():
        for bone in rig.pose.bones:
            from mathutils import Euler, Vector

            delta = (
                Euler([np.deg2rad(x) for x in params.get(bone.name, [0, 0, 0])], "XYZ")
                .to_matrix()
                .to_4x4()
            )
            delta.translation = Vector(params.get(bone.name + ".move", [0, 0, 0]))
            basis = bone.bone.matrix_local.to_3x3().to_4x4()
            bone.matrix_basis = basis.inverted() @ axis @ delta @ axis.inverted() @ basis
        for o in meshes:
            for key in o.data.shape_keys.key_blocks[1:]:
                key.slider_min = -1
                key.value = params.get(key.name, 0)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        for o in meshes:
            mesh = o.evaluated_get(deps).data
            v = np.empty((len(mesh.vertices), 3), "f")
            mesh.vertices.foreach_get("co", v.ravel())
            expected = references[name + o.name]
            err = max(err, float(np.max(abs(v[:, [0, 2, 1]] * [1, 1, -1] - expected))))
        if name in args or "all" in args:
            while (
                int(subprocess.check_output(["free", "-m"], text=True).splitlines()[1].split()[-1])
                < 5120
            ):
                time.sleep(20)
            shoot(studio, skin, name, references[name + "Body"], "draft" in args)
    print(skin, "max_abs_error", err, flush=True)
    assert err < 0.0001
