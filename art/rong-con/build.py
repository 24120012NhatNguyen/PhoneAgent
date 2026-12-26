"""Từ gốc dự án chạy python3 -B art/rong-con/build.py."""

import base64
import hashlib
import os
import subprocess
import tarfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
WORK = BASE / "_bang-chung/T-039"
TOOLS = Path.home() / "projects/wt/PhoneAgent-nguon"
PYTHON = os.environ.get("DRAGON_PYTHON", TOOLS / "tranh-ra-3d/venv/bin/python")
BLENDER = os.environ.get("BLENDER", TOOLS / "blender/blender-5.2.6-linux-x64/blender")


def available():
    while True:
        info = subprocess.check_output(["free", "-m"], text=True)
        print(info, flush=True)
        if int(info.splitlines()[1].split()[-1]) >= 5120:
            return
        time.sleep(20)


def validator():
    # Gói và hàm băm đã khóa trong art/thu-3d-c/build.py.
    digest = (
        "odJ4k0tRkGXiDGn78yDBg+fBbAIvBnXxh3RwAta0emSxGtyagFE8B4xELB1oYe3S5RD8Ci3uZAsZaascH2LAEQ=="
    )
    url = "https://registry.npmjs.org/gltf-validator/-/gltf-validator-2.0.0-dev.3.10.tgz"
    archive = Path(os.getenv("GLTF_VALIDATOR_TGZ", WORK / "validator.tgz"))
    if not archive.exists():
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
        archive = WORK / "validator.tgz"
        archive.write_bytes(data)
    if hashlib.sha512(archive.read_bytes()).digest() != base64.b64decode(digest):
        raise ValueError("Gói glTF Validator sai SHA-512")
    with tarfile.open(archive) as package:
        package.extractall(WORK, filter="data")
    subprocess.run(["node", ROOT / "validate.cjs"], check=True)


def run():
    os.chdir(BASE)
    WORK.mkdir(exist_ok=True, parents=True)
    (ROOT / "xem").mkdir(exist_ok=True)
    os.environ.update(
        TMPDIR=str(WORK),
        PYTHONDONTWRITEBYTECODE="1",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="5",
        LP_NUM_THREADS="4",
        MESA_SHADER_CACHE_DISABLE="true",
    )

    def python(name):
        subprocess.run([PYTHON, "-B", ROOT / name], check=True)

    def blender(name, *args):
        available()
        subprocess.run(
            [
                BLENDER,
                "-b",
                "-t",
                "6",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "-P",
                ROOT / name,
                "--",
                *args,
            ],
            check=True,
        )

    blender("project.py")
    python("bake.py")
    python("export.py")
    validator()
    blender("reopen.py", "all")
    available()
    python("sheets.py")
    available()
    python("verify.py")


if __name__ == "__main__":
    run()
