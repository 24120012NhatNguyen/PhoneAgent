"""Kiểm lưới, trần, kích thước cánh, dải xoay máy và tám góc đất sét."""

import subprocess

import cv2
import numpy as np
from PIL import Image
from poses import faces, poses
from rig import build, names, pose
from source import OUT, ROOT, WORK, Model
from studio import ground, render


def check(parts):
    quads = np.load(ROOT / "quad.npz")["faces"]
    pairs = np.stack([quads, np.roll(quads, 1, axis=1)], axis=-1).reshape(-1, 2)
    edges, count = np.unique(np.sort(pairs), axis=0, return_counts=True)
    assert np.all(count == 2) and len(np.unique(pairs, axis=0)) == len(pairs)
    assert len(np.unique(quads)) - len(edges) + len(quads) == 2
    body = parts[0]
    length = body.v[:, 2].max() + 0.40
    wing = (
        body.weights[
            :, [j for j, key in enumerate(names) if key.startswith(("Wing", "Finger"))]
        ].sum(1)
        > 0.5
    )
    spread = np.ptp(pose(body, poses[1])[wing, 0]) / length
    fold = np.ptp(pose(body, poses[2])[wing, 2]) / length
    print(
        "quads",
        len(quads),
        "boundary",
        sum(count == 1),
        "length",
        length,
        "span",
        spread,
        "fold",
        fold,
    )
    assert 3.2 < spread < 3.4 and 0.77 < fold < 0.85
    for part in parts:
        assert np.allclose(part.weights.sum(1), 1) and np.all((part.weights > 0).sum(1) <= 4)
        for params in [*poses, *faces]:
            v = pose(part, params)
            assert np.isfinite(v).all()
            if part is body:
                _, back = np.unique(body.seam, return_index=True)
                assert np.allclose(v[back][body.seam], v, atol=1e-6)
                a, b, c = v[body.f].transpose(1, 0, 2)
                assert np.linalg.norm(np.cross(b - a, c - a), axis=1).min() > 1e-9
    for i, params in enumerate(poses[:5]):
        v = pose(body, params)
        for paw in ("FootL", "FootR", "HandL", "HandR"):
            low = v[body.weights[:, names.index(paw)] > 0.55, 1].min()
            if i == 2 and paw == "HandR":
                assert low > 0.025
            else:
                assert abs(low) < 0.002
    for name in ["rong-den", "rong-trang"]:
        file = ROOT / (name + ".glb")
        model = Model(file)
        doc = model.doc
        assert len(doc["extras"]["poses"]) == 15 and "animations" not in doc
        assert len(doc["skins"][0]["joints"]) == len(names) <= 70
        tris = sum(
            doc["accessors"][p["indices"]]["count"] // 3
            for m in doc["meshes"]
            for p in m["primitives"]
        )
        assert tris == sum(len(p.f) for p in parts) <= 25000
        assert file.stat().st_size < 6000000
        print(name, tris, "triangles", len(names), "bones", file.stat().st_size, "bytes")


def eyelid(image):
    # Khóe mắt xa ở dáng rình. Nếu mí rời hốc sẽ có một vùng trong suốt
    # khép kín ở đây, phân biệt với khoảng trống giữa má và vai.
    with Image.open(image) as im:
        assert im.size == (720, 720)
        clear = np.uint8(np.asarray(im.getchannel("A")) < 100)
    stats = cv2.connectedComponentsWithStats(clear)[2]
    for x, y, w, h, area in stats[1:]:
        if 160 <= x < 190 and 390 <= y < 430:
            assert area < 3, (image.name, x, y, w, h, area)


def turntable(parts):
    board = Image.new("RGB", (1600, 800))
    for i in range(8):
        im = render(parts, {"Fold": 1}, i * 45, 10, size=400, clay=True)
        board.paste(ground(im, "#c6bdb8"), (i % 4 * 400, i // 4 * 400))
    board.save(OUT / "dat-set.jpg", quality=82, optimize=True)
    clip = WORK / "xoay.mp4"
    command = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "512x512",
        "-r",
        "16",
        "-i",
        "pipe:0",
        "-filter_threads",
        "1",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        str(clip),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
        for i in range(96):
            image = render(
                parts, {"Fold": 1}, i * 3.75, 11, 512, focus=(0, 0.42, -0.35), scale=1.88
            )
            proc.stdin.write(ground(image).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    seconds = subprocess.check_output(
        ["ffprobe", "-v", "error", "-of", "csv=p=0", "-show_entries", "format=duration", clip],
        text=True,
    )
    assert float(seconds) == 6
    print(clip.name, float(seconds), "s")


if __name__ == "__main__":
    parts = build()
    check(parts)
    for skin in ["den", "trang"]:
        eyelid(WORK / f"Crouch-{skin}.png")
    turntable(parts)
    for file in ["canh-tranh", "dat-set", "bieu-cam", "cap-nho", "hanh-trinh"]:
        with Image.open(OUT / (file + ".jpg")) as im:
            im.verify()
    total = sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file() and p.suffix != ".pyc")
    print("total", total, "bytes")
    assert total < 8000000
