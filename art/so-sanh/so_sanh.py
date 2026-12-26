"""blender -b -t 6 -P art/so-sanh/so_sanh.py -- --con A=a.glb --con B=b.glb --ra out"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import traceback

import bpy
from mathutils import Vector
import numpy as np

FPS = 30
TURN = 6 * FPS
ANGLES = (35, 0, 90)
HEIGHT = 3
PITCH = math.radians(9)


def options():
    parser = argparse.ArgumentParser()
    parser.add_argument("--con", action="append", required=True)
    parser.add_argument("--ra", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if len(args.con) not in (2, 3):
        parser.error("Cần hai hoặc ba lần --con NHÃN=tệp.glb")
    models = {}
    for item in args.con:
        label, _, filename = item.partition("=")
        path = Path(filename).resolve()
        if not re.fullmatch("[A-Za-z0-9]{1,4}", label) or label in models:
            parser.error(f"Nhãn trùng hoặc sai (1–4 chữ cái Latin hoặc số): {label}")
        if not path.is_file() or path.suffix.lower() != ".glb":
            parser.error(f"{label}: không tìm thấy tệp GLB hợp lệ: {filename}")
        models[label] = path
    return models, args.ra.resolve()


def caption(name):
    # Chỉ dịch tên hiển thị. Luôn lấy danh sách và thời lượng từ tệp.
    for pattern, title in [
        ("perch|idle|breath|thở", "Thở khi đậu"),
        ("corner|hop|jump|nhảy", "Nhảy qua góc"),
        ("follow|look|wag|nhìn", "Ngẩng nhìn và vẫy đuôi"),
        ("fly|flight|bay", "Bay lên"),
        ("wing|flap|spread|cánh", "Bung cánh"),
        ("soar|glide", "Lượn trên cao"),
        ("wave", "Vẫy chào"),
        ("sleep", "Ngủ"),
    ]:
        if re.search(pattern, name, re.I):
            return title
    return "Động tác " + name.replace("_", " ")


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 6
    bpy.ops.import_scene.gltf(filepath=str(path))
    for obj in scene.objects:
        if obj.type == 'LIGHT':
            obj.hide_render = True
    tracks = {}
    for obj in [*scene.objects, *bpy.data.shape_keys]:
        data = obj.animation_data
        if not data:
            continue
        data.action = None
        for track in data.nla_tracks:
            track.mute = True
            tracks.setdefault(track.name, []).append((data, track.strips[0]))
    if not tracks:
        raise ValueError(f"Không có hoạt ảnh trong {path}")
    return scene, tracks


def select(tracks, name):
    for group in tracks.values():
        for data, _ in group:
            data.action = None
    for data, strip in tracks[name]:
        data.action = strip.action
        data.action_slot = strip.action_slot


def pose(scene, time):
    scene.frame_set(int(time), subframe=time % 1)


def vertices(scene, time):
    pose(scene, time)
    graph = bpy.context.evaluated_depsgraph_get()
    chunks = []
    for obj in graph.objects:
        if obj.type == 'MESH' and not obj.hide_render:
            points = np.empty((len(obj.data.vertices), 3), dtype=np.float32)
            obj.data.vertices.foreach_get("co", points.ravel())
            matrix = np.asarray(obj.matrix_world)
            chunks.append(points @ matrix[:3, :3].T + matrix[:3, 3])
    return np.concatenate(chunks)


def axes(angle):
    a = math.radians(angle)
    right = Vector((math.cos(a), math.sin(a), 0))
    ray = Vector((math.sin(a)*math.cos(PITCH), -math.cos(a)*math.cos(PITCH), math.sin(PITCH)))
    return right, ray.cross(right), ray


def bounds(points, angle):
    right, up, _ = axes(angle)
    x, y = points @ np.asarray(right), points @ np.asarray(up)
    return [float(x.min()), float(y.min()), float(x.max()), float(y.max())]


def measure(path):
    scene, tracks = load(path)
    clips = []
    for name, group in reversed(tracks.items()):
        actions = {s.action for _, s in group}
        start = min(a.frame_range[0] for a in actions)
        end = max(a.frame_range[1] for a in actions)
        count = max(1, round(end - start))
        clips.append(dict(name=name, title=caption(name), start=start, end=end, count=count))
    # Đặt các màn tương ứng cạnh nhau dù thứ tự xuất của từng tệp khác nhau.
    priority = {"Thở khi đậu": 0, "Nhảy qua góc": 1, "Ngẩng nhìn và vẫy đuôi": 2}
    clips.sort(key=lambda c: priority.get(c["title"], 3))
    select(tracks, clips[0]["name"])
    rest = vertices(scene, clips[0]["start"])
    scale = HEIGHT / float(np.ptp(rest[:, 2]))
    views = [bounds(rest * scale, a) for a in ANGLES]
    turn = [bounds(rest * scale, ANGLES[0]+360*i/TURN) for i in range(TURN)]
    motion = []
    for clip in clips:
        select(tracks, clip["name"])
        # Đo cả các khóa gốc (kể cả khóa giữa hai khung xuất) và mọi khung phim.
        times = {clip["start"]+i for i in range(clip["count"])} | {clip["end"]}
        for _, strip in tracks[clip["name"]]:
            for layer in strip.action.layers:
                for part in layer.strips:
                    for bag in part.channelbags:
                        for curve in bag.fcurves:
                            times.update(float(k.co.x) for k in curve.keyframe_points)
        for time in sorted(times):
            motion.append(bounds(vertices(scene, time)*scale, ANGLES[0]))
        print(path.name, clip, len(times), flush=True)
    box = [min(b[i] for b in motion) if i < 2 else max(b[i] for b in motion) for i in range(4)]
    print("Tỉ lệ, góc, chuyển động", scale, views, box, flush=True)
    return dict(scale=scale, views=views, turn=turn, box=box, clips=clips)


def studio(scene, scale):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 3
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.cycles.denoising_quality = "FAST"
    scene.cycles.denoising_prefilter = "NONE"
    scene.render.use_persistent_data = True
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.compression = 12
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (0.42, 0.39, 0.42)

    def link(data):
        obj = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(obj)
        return obj

    camera = link(bpy.data.cameras.new("Lens"))
    camera.data.type = "ORTHO"
    camera.data.clip_end = 100/scale
    camera.data.clip_start = 0.01/scale
    scene.camera = camera
    # Dàn đèn của mẫu A, đổi khoảng cách và công suất theo đơn vị mô hình.
    for name, pos, power, color, size in [
        ("Paper", (-3, -4, 6), 360, (1, .89, .76), 5),
        ("Pearl", (4, -3, 3), 145, (.72, .86, 1), 4),
        ("Sunset", (0, 4, 5), 365, (1, .78, .55), 3),
        ("Bounce", (0, -3, -4), 145, (1, .95, .86), 6),
    ]:
        lamp = link(bpy.data.lights.new(name, "AREA"))
        lamp.location = Vector(pos)/scale
        lamp.rotation_euler = (Vector((0, 0, 1.3))-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        lamp.data.energy, lamp.data.color, lamp.data.size = power/scale**2, color, size/scale


def render(path, info, folder, spans):
    scene, tracks = load(path)
    scale = info["scale"]
    studio(scene, scale)
    folder.mkdir()

    def shoot(name, angle, box, span, size):
        right, up, ray = axes(angle)
        x, y = (box[0]+box[2])/2, (box[1]+box[3])/2
        camera = scene.camera
        camera.location = (right*x + up*y + ray*12)/scale
        camera.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
        camera.data.ortho_scale = span/scale
        scene.render.resolution_x = scene.render.resolution_y = size
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    idle = info["clips"][0]
    select(tracks, idle["name"])
    pose(scene, idle["start"])
    for i, angle in enumerate(ANGLES):
        shoot(f"view{i}", angle, info["views"][i], spans[0], 720)
    for i, box in enumerate(info["turn"]):
        shoot(f"turn{i}", ANGLES[0]+360*i/TURN, box, spans[1], 720)
    for index, clip in enumerate(info["clips"]):
        select(tracks, clip["name"])
        for i in range(clip["count"]):
            pose(scene, clip["start"]+i)
            shoot(f"{index}-{i}", ANGLES[0], info["box"], spans[1], 720)


def span(boxes):
    return max(max(b[2]-b[0], b[3]-b[1]) for b in boxes)*1.12


def framing(data):
    # Căn chân theo đáy dáng nghỉ. Cùng khoảng trống phía trên và dưới
    # cho mọi con, kể cả lúc một con bật cao hay sải cánh lệch sang bên.
    bottom = min(m["box"][1]-m["views"][0][1] for m in data)
    top = max(m["box"][3]-m["views"][0][1] for m in data)
    width = max(b[2]-b[0] for m in data for b in m["turn"])
    width = max(width, top-bottom, *(m["box"][2]-m["box"][0] for m in data))
    motion_width = width
    for m in data:
        left, base, right, _ = m["views"][0]
        low, _, high, _ = m["box"]
        x = min(max((left+right)/2, high-motion_width/2), low+motion_width/2)
        y = base + (bottom+top)/2
        m["box"] = (x, y, x, y)
        # Khép vòng xoay đúng vào khung diễn, không nhảy máy ở giây thứ sáu.
        for box in m["turn"]:
            cx = (box[0]+box[2])/2 + x-(left+right)/2
            cy = box[1] + (bottom+top)/2
            width = max(width, 2*(cx-box[0]), 2*(box[2]-cx),
                        2*(cy-box[1]), 2*(box[3]-cy))
            box[:] = [cx, cy, cx, cy]
    return span(b for m in data for b in m["views"]), width*1.12


def main():
    models, output = options()
    unique = list(dict.fromkeys(models.values()))
    data = [measure(p) for p in unique]
    spans = framing(data)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for i, path in enumerate(unique):
            data[i]["folder"] = str(work / str(i))
            render(path, data[i], work / str(i), spans)
        manifest = {label: data[unique.index(path)] for label, path in models.items()}
        subprocess.run(["python3", Path(__file__).with_name("ghep.py"), work, output],
                       input=json.dumps(manifest), text=True, check=True)


try:
    main()
except SystemExit as error:
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(error.code)
except BaseException:
    # Blender mặc định trả 0 kể cả khi Python lỗi nếu thiếu --python-exit-code.
    traceback.print_exc()
    sys.stderr.flush()
    os._exit(1)
