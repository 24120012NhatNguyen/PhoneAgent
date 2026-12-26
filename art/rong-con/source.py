import io
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[1] / "_bang-chung/T-039"
OUT = ROOT / "xem"
ART = ROOT.parent / "phac-thao/vong-2"


class Model:
    def __init__(self, path):
        data = path.read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        self.doc = json.loads(data[20 : 20 + size])
        self.buffer = memoryview(data)[28 + size :]

    def view(self, i):
        view = self.doc["bufferViews"][i]
        pos = view.get("byteOffset", 0)
        return self.buffer[pos : pos + view["byteLength"]]

    def image(self, i):
        from PIL import Image

        return Image.open(io.BytesIO(self.view(self.doc["images"][i]["bufferView"])))

    def read(self, i):
        a = self.doc["accessors"][i]
        dtype = {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[a["componentType"]]
        return np.frombuffer(self.view(a["bufferView"]), dtype).reshape(a["count"], -1)

    def mesh(self, i):
        prim = self.doc["meshes"][i]["primitives"][0]
        return (
            *(self.read(prim["attributes"][k]) for k in ["POSITION", "NORMAL", "TEXCOORD_0"]),
            self.read(prim["indices"]).reshape(-1, 3),
        )


white = Model(ROOT.parent / "rong-da/rong-dung-34.glb")
black = Model(ROOT.parent / "rong-da/rong-ngoi-den.glb")
