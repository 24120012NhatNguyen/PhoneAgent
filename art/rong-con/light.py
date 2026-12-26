"""Cảnh tĩnh Cycles cho ảnh đối chiếu, không thêm vật dụng vào tài sản."""

from math import radians

import bpy
import numpy as np
from mathutils import Matrix, Vector
from source import WORK

views = {
    "Sit": (14, 12),
    "Open": (20, 9),
    "Walk": (52, 11),
    "Crouch": (15, 6),
    "Sleep": (16, 9),
    "Cling": (83, 5),
}


def create():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 6
    scene.cycles.max_bounces = 3
    scene.render.film_transparent = True
    scene.view_settings.exposure = 0.13
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (0.78, 0.715, 0.705)
    camera = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    lights = []
    for energy, angle, color, vec in [
        (2.18, 48, (1, 0.92, 0.85), (-0.6, 0.83, 0.67)),
        (2.38, 55, (0.61, 0.78, 1.0), (0.76, 0.54, -0.68)),
        (1.27, 62, (0.81, 0.86, 1.0), (-0.69, 0.26, -0.75)),
    ]:
        sun = bpy.data.lights.new("Light", "SUN")
        sun.color = color
        sun.energy = energy
        sun.angle = radians(angle)
        obj = bpy.data.objects.new("Light", sun)
        scene.collection.objects.link(obj)
        lights.append((obj, Vector(vec)))
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.004))
    plane = bpy.context.object
    plane.is_shadow_catcher = True
    return scene, camera, lights, plane


def shoot(studio, skin, name, verts, draft):
    scene, camera, lights, plane = studio
    close = name not in views
    yaw, pitch = views.get(name, (0, 2))
    R = Matrix.Rotation(radians(pitch), 3, "X") @ Matrix.Rotation(radians(-yaw), 3, "Y")
    if name == "Sulk":
        R = Matrix.Rotation(radians(2), 3, "X") @ Matrix.Rotation(radians(71), 3, "Y")
    points = verts @ np.array(R).T
    center = (points.min(0) + points.max(0)) * 0.5
    span = max(np.ptp(points[:, 0]), np.ptp(points[:, 1])) * 1.13
    if close:
        center = R @ Vector((0, 0.711, 0.286))
        span = 1.025
        if name == "Sulk":
            center = R @ Vector((-0.103, 0.692, 0.269))
    plane.hide_render = close or name == "Cling"
    C = Matrix.Rotation(radians(90), 3, "X") @ R.transposed()
    camera.matrix_world = C.to_4x4()
    camera.location = C @ (Vector(center) + Vector((0, 0, 6)))
    camera.data.ortho_scale = span
    for obj, direction in lights:
        obj.rotation_euler = (C @ direction).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x = scene.render.resolution_y = (
        448 if draft else (544 if close else 720)
    )
    scene.cycles.samples = 4 if draft else 10
    props = []
    if name == "Cling":
        for width, depth, color in [
            (0.93, -0.113, (0.018, 0.016, 0.017, 1)),
            (0.885, -0.096, (0.8, 0.732, 0.69, 1)),
        ]:
            bpy.ops.mesh.primitive_cube_add(size=1)
            obj = bpy.context.object
            props.append(obj)
            obj.dimensions = (width, 2.25, 0.049)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            obj.matrix_world = C.to_4x4()
            obj.location = C @ Vector((-0.46, 0.441, depth))
            bevel = obj.modifiers.new("Round", "BEVEL")
            bevel.width = 0.016
            bevel.segments = 5
            mat = bpy.data.materials.new("Phone")
            mat.diffuse_color = color
            obj.data.materials.append(mat)
    scene.render.filepath = str(WORK / f"{name}-{skin}.png")
    bpy.ops.render.render(write_still=True)
    for obj in props:
        bpy.data.objects.remove(obj, do_unlink=True)
