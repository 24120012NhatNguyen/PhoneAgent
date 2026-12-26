"""Ghi glTF 2.0. Lưu các thế tĩnh trong extras, không ghi kênh thời gian."""

import json
import struct

import numpy as np
from poses import faces, poses
from rig import bones, build, names, normals, pose
from source import ROOT, WORK

labels = [
    "Sit",
    "Open",
    "Walk",
    "Crouch",
    "Sleep",
    "Cling",
    "Calm",
    "Curious",
    "Hunt",
    "Doubt",
    "Grin",
    "Laugh",
    "Sad",
    "Sulk",
    "Pet",
]


def presets():
    return {
        name: {k: np.asarray(a).tolist() for k, a in params.items() if k != "curve"}
        for name, params in zip(labels, poses + faces)
    }


def pad(data, fill=b"\0"):
    return data + fill * (-len(data) % 4)


def export(parts, skin):
    doc = {
        "asset": {"version": "2.0"},
        "scenes": [{"nodes": [0]}],
        "scene": 0,
        "extras": {"poses": presets()},
    }
    for key in ["nodes", "materials", "textures", "images", "bufferViews", "accessors", "meshes"]:
        doc[key] = []
    buf = bytearray()

    def append(key, obj):
        doc[key].append(obj)
        return len(doc[key]) - 1

    def block(data, target=None):
        view = {"buffer": 0, "byteLength": len(data), "byteOffset": len(buf)}
        if target:
            view["target"] = target
        buf.extend(pad(data))
        return append("bufferViews", view)

    def accessor(data, dtype="f", target=34962, bounds=False, sparse=False):
        data = np.asarray(data, dtype=dtype).reshape(len(data), -1)
        assert np.isfinite(data).all()
        item = {
            "count": len(data),
            "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}[data.shape[1]],
            "componentType": {"f": 5126, "B": 5121, "H": 5123}[dtype],
        }
        active = np.flatnonzero(np.any(data, axis=1))
        if sparse and 0 < len(active) < len(data) * 0.8:
            item["sparse"] = {
                "count": len(active),
                "indices": {
                    "bufferView": block(active.astype("H").tobytes()),
                    "componentType": 5123,
                },
                "values": {"bufferView": block(data[active].tobytes())},
            }
        else:
            item["bufferView"] = block(data.tobytes(), target)
        if bounds:
            item.update(min=data.min(0).tolist(), max=data.max(0).tolist())
        return append("accessors", item)

    def texture(name):
        view = block((WORK / (name + ".jpg")).read_bytes())
        image = append("images", {"bufferView": view, "mimeType": "image/jpeg"})
        return {"index": append("textures", {"source": image})}

    inv = []
    for name, (parent, pos) in bones.items():
        node = {"name": name, "translation": (pos - bones[parent][1] if parent else pos).tolist()}
        children = [i for i, k in enumerate(names) if bones[k][0] == name]
        if children:
            node["children"] = children
        append("nodes", node)
        m = np.eye(4)
        m[3, :3] = -pos
        inv.append(m)
    doc["skins"] = [
        {
            "joints": list(range(len(names))),
            "skeleton": 0,
            "inverseBindMatrices": accessor(inv, target=None),
        }
    ]

    for part in parts:
        pbr = {"metallicFactor": 0, "roughnessFactor": 0.62 if skin == "black" else 0.56}
        material = {"name": part.name, "pbrMetallicRoughness": pbr, "doubleSided": True}
        normal = normals(part, part.v)
        j = np.argsort(-part.weights, axis=1)[:, :4]
        w = np.take_along_axis(part.weights, j, axis=1)
        w[w < 1e-6] = 0
        j[w == 0] = 0
        w /= w.sum(axis=1, keepdims=True)
        attr = {
            "POSITION": accessor(part.v, bounds=True),
            "NORMAL": accessor(normal),
            "JOINTS_0": accessor(j, "B"),
            "WEIGHTS_0": accessor(w),
        }
        if part.name == "Body":
            attr["TEXCOORD_0"] = accessor(part.uv)
            attr["TANGENT"] = accessor(part.tangents)
            pbr["baseColorTexture"] = texture(skin)
            material.update(
                emissiveTexture=texture(skin + "-light"),
                emissiveFactor=[1, 1, 1],
                normalTexture=dict(**texture("normal"), scale=0.19),
            )
        elif part.name.startswith("Eye"):
            attr["TEXCOORD_0"] = accessor(part.uv)
            eye = texture(skin + part.name[-1])
            pbr.update(baseColorTexture=eye, roughnessFactor=0.25)
            material.update(emissiveTexture=eye, emissiveFactor=[0.3] * 3)
        else:
            pbr["baseColorFactor"] = [a**2.2 for a in part.color[skin]] + [1.0]
        targets = []
        for key, delta in part.morph.items():
            delta = delta.copy()
            delta[np.linalg.norm(delta, axis=1) < 1e-7] = 0
            # Các khóa sửa dáng được dùng cùng khóa gập hoặc bung cánh.
            base = part.v
            if key.endswith("Fit"):
                params = doc["extras"]["poses"][key[:-3]]
                base = base + sum(part.morph[k] * params.get(k, 0) for k in ("Fold", "Spread"))
            dn = normals(part, base + delta) - normals(part, base)
            dn[np.linalg.norm(dn, axis=1) < 0.012] = 0
            target = {"POSITION": accessor(delta, bounds=True, sparse=True)}
            if dn.any():
                target["NORMAL"] = accessor(dn, sparse=True)
            targets.append(target)
        primitive = {
            "attributes": attr,
            "indices": accessor(part.f.ravel(), "H", 34963),
            "material": append("materials", material),
            "targets": targets,
        }
        mesh = append(
            "meshes",
            {
                "name": part.name,
                "primitives": [primitive],
                "extras": {"targetNames": list(part.morph)},
                "weights": [0.0] * len(targets),
            },
        )
        doc["scenes"][0]["nodes"].append(
            append("nodes", {"name": part.name, "mesh": mesh, "skin": 0})
        )
    doc["buffers"] = [{"byteLength": len(buf)}]
    meta = pad(json.dumps(doc, separators=(",", ":")).encode(), b" ")
    raw = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(meta) + len(buf), len(meta), b"JSON") + meta
    raw += struct.pack("<I4s", len(buf), b"BIN\0") + buf
    path = ROOT / ("rong-trang.glb" if skin == "white" else "rong-den.glb")
    print(path.name, len(raw))
    assert len(raw) < 6000000
    path.write_bytes(raw)


if __name__ == "__main__":
    parts = build()
    np.savez(
        WORK / "reference.npz",
        **{key + p.name: pose(p, params) for key, params in presets().items() for p in parts},
    )
    for skin in ["white", "black"]:
        export(parts, skin)
