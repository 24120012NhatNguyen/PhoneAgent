"""Dựng đồ của Tổ bằng Blender: cành rêu cho rồng ngồi và chùm lá rủ góc trời.

    blender -b -t 6 -P art/roi/nest_scene.py -- <thư mục ra> [số mẫu]

Kết xuất PNG nền trong, ánh sáng trên trái giống tranh đã duyệt.
"""
import math
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 64
rng = random.Random(1226)


def mesh_object(name, verts, faces, material, colors=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if colors:
        attr = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(colors):
            attr.data[i].color = c
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def lin(hex_color, a=1.0):
    def f(c):
        c /= 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return (f(hex_color >> 16 & 255), f(hex_color >> 8 & 255), f(hex_color & 255), a)


def blend(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def material(name, color=None, rough=.6, emit=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    if color is None:
        col = nt.nodes.new("ShaderNodeAttribute")
        col.attribute_name = "col"
        out = col.outputs["Color"]
        nt.links.new(out, bsdf.inputs["Base Color"])
        if emit:
            nt.links.new(out, bsdf.inputs["Emission Color"])
    else:
        bsdf.inputs["Base Color"].default_value = color
    if emit:
        bsdf.inputs["Emission Strength"].default_value = emit
    if sss:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Scale"].default_value = .05
    return m


def bark_material():
    m = bpy.data.materials.new("bark")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeAttribute")
    uv.attribute_name = "col"  # (dọc cành, quanh cành, 0)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.3, 11.0, 1.0)
    nt.links.new(uv.outputs["Color"], mapping.inputs["Vector"])
    ridge = nt.nodes.new("ShaderNodeTexNoise")
    ridge.inputs["Scale"].default_value = 2.0
    ridge.inputs["Detail"].default_value = 10
    ridge.inputs["Roughness"].default_value = .64
    ridge.inputs["Distortion"].default_value = .7
    nt.links.new(mapping.outputs["Vector"], ridge.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = .38, lin(0x2B1B16)
    els[1].position, els[1].color = .70, lin(0xA98260)
    els.new(.51).color = lin(0x604436)
    nt.links.new(ridge.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = .14
    nt.links.new(ridge.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = .82
    return m


def tube(path, radius, mat, segments=40, rough=.10, seed=0):
    """Cành: ống theo đường cong, mặt gồ ghề và có rãnh theo nhiễu."""
    n = len(path)
    verts, faces, uvs = [], [], []
    length = 0.0
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 1, 0))).normalized()
        up = side.cross(t).normalized()
        if i:
            length += (p - path[i - 1]).length
        r = radius(i / (n - 1))
        for k in range(segments):
            a = k / segments * math.tau
            d = side * math.cos(a) + up * math.sin(a)
            bumps = noise.noise(Vector((length * 1.9 + seed, math.cos(a) * 1.8, math.sin(a) * 1.8)))
            groove = max(0, .22 - abs(noise.noise(Vector((length * .5 + seed, math.cos(a) * 4.5, math.sin(a) * 4.5))))) / .22
            verts.append(p + d * r * (1 + rough * (bumps * 1.7 - groove * .7)))
            f = k / segments
            uvs.append((length * .35, min(f, 1 - f), 0, 1))
    for i in range(n - 1):
        for k in range(segments):
            a, b = i * segments + k, i * segments + (k + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    for end in (0, n - 1):
        c = len(verts)
        verts.append(path[end])
        uvs.append((0, 0, 0, 1))
        for k in range(segments):
            a, b = end * segments + k, end * segments + (k + 1) % segments
            faces.append((c, b, a) if end == 0 else (c, a, b))
    return mesh_object("tube", verts, faces, mat, uvs)


def curve(points, steps):
    """Catmull-Rom qua các điểm mốc."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (Vector(pts[j]) for j in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                             + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(points[-1]))
    return out


def leaf(mat, base, direction, normal, length, dark, light, curl=.18):
    """Lá dáng như lá đuôi của rồng: sống lá, gân bên, hơi khum."""
    d = Vector(direction).normalized()
    nrm = Vector(normal).normalized()
    nrm = (nrm - d * nrm.dot(d)).normalized()
    side = d.cross(nrm)
    cols, rows = 46, 22
    verts, faces, colors = [], [], []
    bend = rng.uniform(-.10, .10)
    pale = lin(0xD8E9A8)
    for i in range(cols + 1):
        u = i / cols
        half = length * .30 * max(0, math.sin(math.pi * u ** .72)) ** .9 * (1 - .12 * u)
        for j in range(rows + 1):
            v = j / rows * 2 - 1
            lift = curl * length * (v * v * .55 - .35 * (u - .45) ** 2)
            main = math.exp(-(v / .06) ** 2) * (1 - u * .7)
            phase = (u * 6.5 - abs(v) * 2.4) % 1.0
            ribs = math.exp(-((phase - .5) / .075) ** 2) * max(0, 1 - abs(v) * 1.1) * (abs(v) > .05)
            p = Vector(base) + d * (u * length) + side * (v * half + bend * length * u * u) + nrm * (lift + .008 * length * main)
            verts.append(p)
            mix = min(1, max(0, .2 + .55 * u + .22 * abs(v) + .12 * noise.noise(p * 3)))
            colors.append((*blend(blend(dark, light, mix), pale, min(1, main + ribs * .55) * .55), 1))
    for i in range(cols):
        for j in range(rows):
            a = i * (rows + 1) + j
            faces.append((a, a + rows + 1, a + rows + 2, a + 1))
    mesh_object("leaf", verts, faces, mat, colors)


def moss(mat, path, radius, lo, hi, count):
    """Rêu: hàng nghìn hạt nhỏ bám mặt trên cành, chụm theo mảng."""
    base_v = [Vector(v).normalized() for v in ((0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33))]
    base_f = ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2))
    verts, faces, colors = [], [], []
    n = len(path)
    made = 0
    dark, light = lin(0x3E5626), lin(0xBCD15E)
    while made < count:
        i = rng.randrange(int(lo * (n - 1)), int(hi * (n - 1)))
        t = (path[i + 1] - path[i]).normalized()
        front = Vector((0, -1, 0))
        up = t.cross(front).normalized()
        if up.z < 0:
            up = -up
        a = abs(rng.gauss(0, .62))
        d = (up * math.cos(a) + front * math.sin(a)).normalized()
        p = path[i].lerp(path[i + 1], rng.random()) + d * radius(i / (n - 1)) * 1.03
        patch = noise.noise(p * 1.5)
        if patch < -.05:
            continue
        made += 1
        s = rng.uniform(.012, .034) * (1 + patch * 1.3)
        o = len(verts)
        rot = d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(rng.random() * math.tau, 3, "Z")
        c = blend(dark, light, rng.random() * .6 + max(0, patch) * .6)
        for v in base_v:
            verts.append(p + rot @ Vector((v.x * s, v.y * s, v.z * s * .9)))
            colors.append((*c, 1))
        faces += [tuple(o + k for k in f) for f in base_f]
    mesh_object("moss", verts, faces, mat, colors, smooth=False)


def dome(mat, center, rx, ry, rz, color, half=True, segments=24):
    verts, faces, colors = [], [], []
    rings = 12
    for i in range(rings + 1):
        th = i / rings * (math.pi * .55 if half else math.pi)
        for k in range(segments):
            ph = k / segments * math.tau
            verts.append(Vector(center) + Vector((rx * math.sin(th) * math.cos(ph), ry * math.sin(th) * math.sin(ph),
                                                  rz * math.cos(th))))
            colors.append(color)
    for i in range(rings):
        for k in range(segments):
            a, b = i * segments + k, i * segments + (k + 1) % segments
            faces.append((a, a + segments, b + segments, b))
    mesh_object("dome", verts, faces, mat, colors)


def blossom(petal, core, center, size):
    for k in range(5):
        a = k / 5 * math.tau + rng.random()
        leaf(petal, center, (math.cos(a), -.3, math.sin(a)), (0, -1, .15), size, lin(0xF2CF8E), lin(0xFFF9EA), curl=.4)
    dome(core, Vector(center) + Vector((0, -size * .14, 0)), size * .18, size * .18, size * .18, lin(0xF2A93B), half=False)


def studio(width, height, ortho, center, tilt_deg):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = ortho
    ob = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(ob)
    tilt = math.radians(tilt_deg)
    ob.location = Vector(center) + Vector((0, -20 * math.cos(tilt), 20 * math.sin(tilt)))
    ob.rotation_euler = (math.radians(90) - tilt, 0, 0)
    sc.camera = ob
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.75, .72, .80, 1)
    bg.inputs["Strength"].default_value = .55
    for direction, energy, color, angle in (((-.55, -.55, .65), 3.6, (1, .92, .80), 14),
                                             ((.8, .35, .45), 2.8, (.62, .75, 1), 8),
                                             ((.1, -.9, .05), .7, (1, .9, .85), 30)):
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy, sun.color, sun.angle = energy, color, math.radians(angle)
        light = bpy.data.objects.new("sun", sun)
        bpy.context.collection.objects.link(light)
        light.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()


def branch_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = bark_material()
    leafy = material("leafy", rough=.52, sss=.25)
    mossy = material("mossy", rough=.9)
    glow = material("glow", rough=.4, emit=.7)
    soft = material("soft", rough=.5, sss=.3)
    stem = material("stem", color=lin(0xEFE2C8))
    main = curve([(-4.7, .1, -.30), (-3.3, 0, -.03), (-1.2, 0, -.09), (1.0, 0, -.05),
                  (3.1, .05, -.02), (4.6, .1, .30), (6.6, .2, 1.0)], 30)

    def radius(t):
        return .09 + .36 * min(1, t * 1.5) ** .7 + .2 * max(0, t - .78) * 3

    tube(main, radius, bark, segments=96, rough=.19)
    tube(curve([(-2.9, 0, -.15), (-3.7, -.2, -.62), (-4.2, -.3, -1.05)], 20),
         lambda t: .13 * (1 - t) + .022, bark, segments=24, seed=3)
    tube(curve([(3.8, 0, .1), (4.35, -.15, .85), (4.45, -.2, 1.55)], 20),
         lambda t: .17 * (1 - t) + .028, bark, segments=24, seed=7)
    moss(mossy, main, radius, .05, .97, 16000)

    green = (lin(0x1F4A39), lin(0x93B85A))
    jade = (lin(0x154346), lin(0x66AC92))
    for base, direction, length, pair in (
            ((-4.2, -.3, -1.04), (-.45, -.3, -.85), .95, green),
            ((-4.05, -.3, -.86), (-1, -.3, .05), .85, jade),
            ((-3.8, -.3, -.7), (.3, -.5, -.85), .72, green),
            ((-4.62, -.1, -.26), (-.9, -.3, .5), .66, jade),
            ((4.45, -.22, 1.52), (.15, -.25, 1), 1.0, green),
            ((4.42, -.22, 1.38), (-.9, -.35, .45), .9, jade),
            ((4.38, -.22, 1.12), (.95, -.35, .2), .95, green),
            ((4.3, -.45, -.28), (.25, -.6, -.75), 1.15, jade),
            ((4.7, -.5, -.18), (.85, -.5, -.3), .95, green)):
        leaf(leafy, base, direction, (.05, -1, .25), length, *pair)
    blossom(soft, mossy, (4.05, -.66, .34), .33)
    blossom(soft, mossy, (4.5, -.56, .02), .25)
    blossom(soft, mossy, (-3.5, -.5, .08), .22)
    for x, z, s in ((3.28, .42, 1.0), (3.58, .38, .62), (3.06, .40, .46)):
        tube(curve([(x, -.14, z - .12), (x + .025, -.16, z + .16 * s), (x - .02, -.17, z + .30 * s)], 8),
             lambda t: .052 * s * (1 - .35 * t), stem, segments=14, rough=0)
        dome(glow, (x - .02, -.17, z + .28 * s), .21 * s, .21 * s, .19 * s, lin(0xF59A52))
        for k in range(5):
            a = k * 1.3 + .4
            dome(soft, (x - .02 + math.cos(a) * .13 * s, -.17 - abs(math.sin(a)) * .14 * s,
                        z + .28 * s + .12 * s + .03 * s * math.sin(a)), .028 * s, .028 * s, .02 * s, lin(0xFFF3DC), half=False, segments=10)
    studio(1500, 560, 11.0, (0, 0, .2), 10)
    bpy.context.scene.render.filepath = f"{OUT}/branch.png"
    bpy.ops.render.render(write_still=True)


def vine_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = bark_material()
    leafy = material("leafy", rough=.5, sss=.3)
    pairs = ((lin(0x1C4436), lin(0x86B45E)), (lin(0x133E44), lin(0x58A08C)), (lin(0x36531F), lin(0xB0C45E)))
    for points, count, seed in (([(-2.9, 0, 3.6), (-1.9, 0, 2.2), (-1.55, 0, .7), (-1.9, 0, -.7)], 13, 1),
                                ([(-2.0, .3, 3.6), (-.9, .3, 2.6), (.3, .2, 2.25)], 7, 2),
                                ([(-3.2, -.2, 2.3), (-2.65, -.2, .6), (-2.8, -.2, -1.6)], 9, 5)):
        path = curve(points, 26)
        tube(path, lambda t: .07 * (1 - t) + .012, bark, segments=14, seed=seed)
        for k in range(count):
            t = (k + .7) / (count + .3)
            i = int(t * (len(path) - 1))
            tangent = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            across = tangent.cross(Vector((0, 1, 0))).normalized() * (1 if k % 2 else -1)
            d = across * .85 + tangent * .65 + Vector((0, rng.uniform(-.5, 0), rng.uniform(-.25, .1)))
            leaf(leafy, path[i], d, (rng.uniform(-.35, .35), -1, rng.uniform(-.1, .5)),
                 rng.uniform(.7, 1.05) * (1 - .38 * t), *pairs[(k + seed) % 3], curl=.3)
        leaf(leafy, path[-1], path[-1] - path[-4], (0, -1, .2), .55, *pairs[0])
    studio(700, 900, 7.0, (-1.1, 0, .9), 0)
    bpy.context.scene.render.filepath = f"{OUT}/vine.png"
    bpy.ops.render.render(write_still=True)


def egg(mat, base, speck, swirl):
    """Trứng rồng: đầu trên thon hơn, đốm và một dải mây ngọc như vân trên người nó."""
    rings, segments = 200, 240
    verts, faces, colors = [], [], []
    for i in range(rings + 1):
        th = i / rings * math.pi
        z = math.cos(th)
        r = math.sin(th) * (1 - .12 * z)
        for k in range(segments):
            ph = k / segments * math.tau
            p = Vector((r * math.cos(ph), r * math.sin(ph), z * 1.3))
            verts.append(p)
            dots = noise.noise(p * 5.5) + .35 * noise.noise(p * 17)
            c = blend(base, speck, min(1, max(0, (dots - .3) * 4)))
            band = math.exp(-(((z + .12 * math.sin(ph * 3 + z * 4) + .18) / .045) ** 2))
            c = blend(c, swirl, min(1, band * (.6 + noise.noise(p * 3))))
            colors.append((*c, 1))
    for i in range(rings):
        for k in range(segments):
            a, b = i * segments + k, i * segments + (k + 1) % segments
            faces.append((a, a + segments, b + segments, b))
    mesh_object("egg", verts, faces, mat, colors)


def cup(bark, leafy):
    """Ổ cành con quấn quanh đáy trứng."""
    for n in range(34):
        phase = rng.random() * math.tau
        radius = rng.uniform(.82, 1.12)
        height = rng.uniform(-1.42, -.86)
        points = []
        for k in range(9):
            a = phase + k / 8 * rng.uniform(1.8, 3.2)
            points.append((radius * math.cos(a) * (1 + rng.uniform(-.05, .05)), radius * math.sin(a),
                           height + rng.uniform(-.09, .09) + .08 * math.sin(a * 2)))
        tube(curve(points, 8), lambda t: .05 * (1 - .6 * abs(t - .5) * 2) + .012, bark, segments=10, seed=n, rough=.08)
    for angle, size in ((-2.6, .75), (-.55, .66), (-1.9, .5)):
        base = (math.cos(angle) * .95, math.sin(angle) * .95, -1.05)
        leaf(leafy, base, (math.cos(angle), -.25, -.05 + rng.uniform(-.2, .2)), (0, -.5, 1), size,
             lin(0x1F4A39), lin(0x93B85A), curl=.3)


def egg_scene(name, base, speck, swirl, glint):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = bark_material()
    leafy = material("leafy", rough=.52, sss=.25)
    shell = material("shell", rough=.34, sss=.15)
    egg(shell, base, speck, swirl)
    cup(bark, leafy)
    studio(360, 360, 3.5, (0, 0, -.16), 14)
    sun = bpy.data.lights.new("kiss", "SUN")
    sun.energy, sun.color = 1.6, glint
    light = bpy.data.objects.new("kiss", sun)
    bpy.context.collection.objects.link(light)
    light.rotation_euler = Vector((-.9, .1, .1)).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.render.filepath = f"{OUT}/egg-{name}.png"
    bpy.ops.render.render(write_still=True)


if len(ARGS) < 3:
    branch_scene()
    vine_scene()
egg_scene("black", lin(0x23252F), lin(0xD99A3E), lin(0x5FB7A4), (1, .62, .3))
egg_scene("white", lin(0xD6CBBB), lin(0x9C8266), lin(0x6FB8A2), (.7, .85, 1))
