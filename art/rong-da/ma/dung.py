"""Blender: dựng khối đã nướng, xuất .glb, kết xuất. Dùng: blender -b -t 6 -P dung.py -- trang|den việc[,việc] [thư_mục_glb]
việc: glb | tranh (đúng góc tranh) | mat (cận đầu) | xoay (12 góc) | clip (96 khung, 6 giây ở 16 khung/giây)"""
import bpy, sys, json, math, os
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path

a = sys.argv[sys.argv.index("--") + 1:]
ten, viec = a[0], a[1].split(",")
D = Path.cwd() / "da/out"
d = np.load(D / f"{ten}.npz")
may = json.load(open(D / "may-dung34.json")) if ten == "dung" else json.load(open(D / "may-dung.json"))[ten]
W, H = 1536, 1024
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # glTF (Y lên) -> Blender (Z lên)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def anh(path):
    im = bpy.data.images.load(str(path)); im.pack(); return im

def vat_lieu(name, base, emit, rough, k_emit=1.0, coat=0.0, spec=0.35, k_base=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = base; t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    te = t
    if emit is not None:
        te = nt.nodes.new("ShaderNodeTexImage"); te.image = emit
    nt.links.new(te.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = k_emit
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.04
    return m

def luoi(name, v, f, uv, mat, n=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata((v @ C.T).tolist(), [], f.tolist())
    layer = me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.asarray(uv, np.float32)[f.ravel()].ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    if n is not None:  # pháp tuyến liền qua đường cắt UV
        me.normals_split_custom_set_from_vertices((n @ C.T).tolist())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

nham = 0.62 if ten == "den" else 0.56
obs = [luoi("than", d["v"], d["f"], d["uv"], vat_lieu("da", anh(D / f"{ten}-da.jpg"), anh(D / f"{ten}-phat.jpg"), nham,
             spec=0.28 if ten == "den" else 0.3), d["n"])]
for i, side in enumerate(("mat-a", "mat-b")):
    uv = d[f"eu{i}"].copy(); uv[:, 1] = 1 - uv[:, 1]
    mm = vat_lieu(side, anh(D / f"{ten}-mat{i}.jpg"), None, 0.5, k_emit=0.3, coat=0.6, spec=0.2)
    obs.append(luoi(side, d[f"ev{i}"], d[f"ef{i}"], uv, mm))

if "glb" in viec:
    out = Path(a[2]); out.mkdir(parents=True, exist_ok=True)
    nen_ = may.get("san", float(d["v"][:, 1].min()))
    for o in obs: o.location.z = -nen_          # mặt đất ở y = 0 trong file .glb
    bpy.ops.export_scene.gltf(filepath=str(out / ("rong-dung-34.glb" if ten == "dung" else f"rong-ngoi-{ten}.glb")), export_format="GLB", export_image_format="JPEG", export_jpeg_quality=88)
    for o in obs: o.location.z = 0
if viec == ["glb"]: sys.exit(0)

# ---------- cảnh ----------
for o in obs[1:]:   # trong ảnh kết xuất: mắt sáng chủ yếu bằng chính màu tranh, hai mắt đều nhau dù đèn lệch
    nt_ = o.data.materials[0].node_tree; p_ = nt_.nodes["Principled BSDF"]; tx_ = p_.inputs["Base Color"].links[0].from_node
    toi_ = nt_.nodes.new("ShaderNodeHueSaturation"); toi_.inputs["Value"].default_value = 0.22
    nt_.links.new(tx_.outputs["Color"], toi_.inputs["Color"]); nt_.links.new(toi_.outputs["Color"], p_.inputs["Base Color"])
    p_.inputs["Emission Strength"].default_value = 0.72 if ten == "den" else 0.55
    p_.inputs["Coat Weight"].default_value = 0.35; p_.inputs["Specular IOR Level"].default_value = 0.1
if ten == "den":
    nt = obs[0].data.materials[0].node_tree; bsdf = nt.nodes["Principled BSDF"]
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "POWER"; mu.inputs[1].default_value = 4.0
    nt.links.new(lw.outputs["Facing"], mu.inputs[0])
    goc = bsdf.inputs["Emission Color"].links[0].from_socket
    tron = nt.nodes.new("ShaderNodeMix"); tron.data_type = "RGBA"; tron.blend_type = "ADD"
    nhan = nt.nodes.new("ShaderNodeMix"); nhan.data_type = "RGBA"; nhan.blend_type = "MIX"
    nhan.inputs[6].default_value = (0, 0, 0, 1); nhan.inputs[7].default_value = (0.045, 0.068, 0.115, 1)
    nt.links.new(mu.outputs[0], nhan.inputs[0])
    tron.inputs[0].default_value = 1.0; nt.links.new(goc, tron.inputs[6]); nt.links.new(nhan.outputs[2], tron.inputs[7])
    nt.links.new(tron.outputs[2], bsdf.inputs["Emission Color"])
sc.render.engine = "CYCLES"
if os.environ.get("PA_CPU"):
    sc.cycles.device = "CPU"
else:
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "OPTIX"; pref.get_devices()
    for dev in pref.devices: dev.use = dev.type == "OPTIX"
    sc.cycles.device = "GPU"
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("troi"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.60, 0.555, 0.56, 1); bg.inputs["Strength"].default_value = 1.08

pts = d["v"] @ C.T
san = bpy.data.meshes.new("san"); z0 = may.get("san", pts[:, 2].min()) - 0.004
san.from_pydata([(-20, -20, z0), (20, -20, z0), (20, 20, z0), (-20, 20, z0)], [], [(0, 1, 2, 3)])
san = bpy.data.objects.new("san", san); sc.collection.objects.link(san); san.is_shadow_catcher = True

cam = bpy.data.objects.new("may", bpy.data.cameras.new("may")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width, cam.data.sensor_fit = 36, "HORIZONTAL"
den_ = {}
for name, color, power, angle in (("chinh", (1.0, 0.96, 0.92), 2.25, 40), ("vien", (0.55, 0.70, 1.0), 2.4 if ten == "den" else 2.2, 12), ("vien2", (0.75, 0.82, 1.0), 1.1, 20)):
    l = bpy.data.lights.new(name, "SUN"); l.color = color; l.energy = power; l.angle = math.radians(angle)
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); den_[name] = o
HUONG = {"chinh": (-0.55, 0.75, 0.60), "vien": (0.85, 0.35, -0.55), "vien2": (-0.9, 0.2, -0.6)}  # hệ máy quay: phải, lên, về phía máy

def ma_tran(yaw, pitch, roll):
    x, y, z = np.radians([yaw, pitch, roll])
    Ry = np.array([[np.cos(x), 0, np.sin(x)], [0, 1, 0], [-np.sin(x), 0, np.cos(x)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(y), -np.sin(y)], [0, np.sin(y), np.cos(y)]])
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry

def dat_may(p, rx, ry):
    yaw, pitch, roll, dist, f, cx, cy = p
    R = ma_tran(yaw, pitch, roll)
    M = np.eye(4); M[:3, :3] = C @ R.T
    M[:3, 3] = C @ (np.array([0, 0, dist]) @ R + np.array(may["ctr"]))
    cam.matrix_world = Matrix(M.tolist())
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam.data.lens = f * 36 / rx
    cam.data.shift_x = -(cx - rx / 2) / max(rx, 1); cam.data.shift_y = (cy - ry / 2) / max(rx, 1)
    for name, o in den_.items():
        v = Vector((C @ R.T @ np.array(HUONG[name])).tolist()).normalized()
        o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()

R_ = D.parent / "xem" / "tho"; R_.mkdir(parents=True, exist_ok=True)
def chup(name):
    sc.render.filepath = str(R_ / f"{ten}-{name}.png"); bpy.ops.render.render(write_still=True)

p0 = may["p"]
if "tranh" in viec:
    dat_may(p0, W, H); chup("tranh")
if "mat" in viec:  # cùng máy, phóng 3 lần quanh đầu
    c = np.mean(json.load(open(D / f"{ten}.json"))["mat_tam"], axis=0)
    k, s = (2.5 if ten == "dung" else 3.2), 900
    q = list(p0); q[4] *= k; q[5] = s / 2 - (c[0] - p0[5]) * k; q[6] = s / 2 - (c[1] + 8 - p0[6]) * k
    dat_may(q, s, s); chup("mat")
def quanh(t, s):
    # quay quanh trục đứng qua giữa khối; khối đứng tính góc từ chính diện, khối ngồi tính từ góc tranh
    v = d["v"]; giua = (v.max(0) + v.min(0)) / 2
    tam = np.array(may["ctr"]); may["ctr"] = giua.tolist()
    ban_kinh = np.hypot(v[:, 0] - giua[0], v[:, 2] - giua[2]).max()
    rong = max(2 * ban_kinh, np.ptp(v[:, 1]) * 1.15)
    q = [(0 if ten == "dung" else p0[0]) + t, 9, 0, 8.0, s * 8.0 / rong * 0.96, s / 2, s / 2]
    dat_may(q, s, s); may["ctr"] = tam.tolist()
if "id" in viec:  # chỉ nhãn cầu màu trắng, mọi thứ khác đen: để đo tâm mắt trên ảnh kết xuất
    def phang(c):
        m = bpy.data.materials.new("phang"); m.use_nodes = True; nt = m.node_tree
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (c, c, c, 1)
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
    cu = [o.data.materials[0] for o in obs]
    for o in obs: o.data.materials[0] = phang(0.0 if o.name == "than" else 1.0)
    san.hide_render = True; sc.cycles.use_denoising = False; sc.cycles.samples = 16
    dat_may(p0, W, H); chup("id")
    for o, m in zip(obs, cu): o.data.materials[0] = m
    san.hide_render = False; sc.cycles.use_denoising = True; sc.cycles.samples = 48
if "xoay" in viec:
    for i in range(12):
        quanh(i * 30, 700); chup(f"xoay{i:02d}")
if "tam" in viec:
    for i in range(8):
        quanh(i * 45, 800); chup(f"tam{i}")
if "clip" in viec:
    sc.cycles.samples = 16; sc.render.use_persistent_data = True; sc.render.resolution_percentage = 100
    for i in range(96):
        quanh(i * 3.75, 600); chup(f"clip{i:03d}")
