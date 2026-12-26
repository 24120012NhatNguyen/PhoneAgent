"""Máy quay trực giao và ánh sáng xem nhanh trên Mesa, không cần GPU."""

import cv2
import moderngl as gl
import numpy as np
from PIL import Image
from rig import normals, pose
from scipy.spatial.transform import Rotation
from source import WORK

ctx = gl.create_standalone_context(backend="egl")
shader = ctx.program(
    vertex_shader="""#version 330
in vec3 pos, norm;
in vec2 tex;
out vec3 n;
out vec2 uv;
void main(){
  gl_Position=vec4(pos.xy,-pos.z*.3,1.);
  n=norm;
  uv=tex;
}
""",
    fragment_shader="""#version 330
in vec3 n;
in vec2 uv;
uniform sampler2D albedo, glow;
uniform int mode;
uniform vec3 pigment;
out vec4 color;
void main(){
  vec3 N=normalize(n);
  float key=max(0.,dot(N,normalize(vec3(-.55,.78,.62))));
  float rim=max(0.,dot(N,normalize(vec3(.84,.52,-.5))));
  float sky=0.5+0.5*N.y;
  vec3 base=texture(albedo,uv).rgb;
  vec3 light=texture(glow,uv).rgb;
  if(mode==1) {color=vec4(base*(.86+.21*sky)+.08*pow(key,10.),1.);return;}
  if(mode==2) {base=vec3(.65,.63,.62); light=vec3(0.);}
  if(mode==3) {base=pigment;light=vec3(0.);}
  vec3 flux=vec3(.54+.48*sky+.71*key)+rim*vec3(.38,.55,.92);
  vec3 rgb=base*base*flux+light*light+.008*key+.09*pow(rim,3.)*vec3(.44,.68,1.);
  color=vec4(sqrt(rgb),1.);
}
""",
)
shader["albedo"] = 0
shader["glow"] = 1
textures = {}


def texture(key, loc):
    if key not in textures:
        im = Image.open(WORK / (key + ".jpg"))
        t = ctx.texture(im.size, 3, im.tobytes())
        t.repeat_x = t.repeat_y = False
        t.build_mipmaps()
        textures[key] = t
    textures[key].use(loc)


def render(
    parts,
    params,
    angle=0,
    pitch=7,
    size=464,
    skin="white",
    clay=False,
    focus=None,
    scale=None,
    small=False,
):
    w, h = size if isinstance(size, tuple) else (size, size)
    w *= 2
    h *= 2
    R = Rotation.from_euler("yx", [-angle, pitch], degrees=True).as_matrix()
    world = [pose(p, params) for p in parts]
    if small:
        for p, pts in zip(parts, world):
            from rig import names

            weight = p.weights[
                :, [i for i, n in enumerate(names) if n.startswith(("Head", "Ear", "Jaw"))]
            ].sum(1)
            center = world[1].mean(0) * 0.5 + world[2].mean(0) * 0.5
            pts += (pts - center) * 0.24 * weight[:, None]
    coords = [v @ R.T for v in world]
    cloud = np.vstack(coords)
    center = (cloud.max(0) + cloud.min(0)) / 2 if focus is None else np.array(focus) @ R.T
    scale = scale or max(np.ptp(cloud[:, 0]) * h / w, np.ptp(cloud[:, 1])) * 1.11
    depth = ctx.depth_texture((w, h))
    img = ctx.texture((w, h), 4)
    fb = ctx.framebuffer([img], depth)
    fb.use()
    fb.clear(0, 0, 0, 0)
    ctx.enable(gl.DEPTH_TEST)
    texture(skin, 0)
    texture(skin + "-light", 1)
    for p, v in zip(parts, coords):
        n = normals(p, v)
        mode = 0
        if p.name == "Body" and small:
            mode = 3
            shader["pigment"] = (0.825, 0.762, 0.714) if skin == "white" else (0.14, 0.146, 0.175)
        elif p.name.startswith("Eye"):
            texture(skin + p.name[-1], 0)
            mode = 1
        elif p.name != "Body":
            mode = 3
            shader["pigment"] = p.color[skin]
        shader["mode"] = 2 if clay else mode
        xyz = (v - center) * [2 * h / (w * scale), 2 / scale, 1]
        buf = ctx.buffer(np.column_stack([xyz, n, p.uv]).astype("f").tobytes())
        ix = ctx.buffer(p.f.astype("i").tobytes())
        vao = ctx.vertex_array(shader, [(buf, "3f 3f 2f", "pos", "norm", "tex")], ix)
        vao.render()
        for item in (vao, ix, buf):
            item.release()
    pixels = np.frombuffer(img.read(), np.uint8).reshape(h, w, 4)[::-1].copy()
    z = np.frombuffer(depth.read(), np.float32).reshape(h, w)[::-1]
    # Tính vùng khuất trong các nếp gấp ở ba bán kính.
    ao = np.zeros_like(z)
    for radius in [0.008, 0.023, 0.06]:
        r = max(1, round(h * radius / scale))
        for axis in [0, 1]:
            d1 = z - np.roll(z, r, axis)
            d2 = z - np.roll(z, -r, axis)
            for d in (d1, d2):
                ao += np.clip(d / (0.15 * radius), -1, 1) * np.clip(
                    1 - abs(d) / (0.015 + radius * 0.4), 0, 1
                )
    factor = 1 - np.clip(cv2.GaussianBlur(ao, (9, 9), 2) * 0.037, 0, 0.35)
    pixels[:, :, :3] = (pixels[:, :, :3] * factor[:, :, None]).astype("uint8")
    for item in (fb, depth, img):
        item.release()
    return Image.fromarray(pixels).resize((w // 2, h // 2), Image.Resampling.LANCZOS)


def ground(im, bg="#c6bcba"):
    a = Image.new("RGB", im.size, bg)
    a.paste(im, mask=im.getchannel("A"))
    return a
