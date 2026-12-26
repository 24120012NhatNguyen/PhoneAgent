# Khối đứng: bash da/chay34.sh   (sau khi đã có da/out/nan-dung.glb)
set -e
BL=~/projects/wt/PhoneAgent-nguon/blender/blender-5.2.6-linux-x64/blender
$BL -b -t 6 -P tool/giam_luoi.py -- da/out/nan-dung.glb da/out/gon-dung.glb 80000 2>&1 | grep -E "Error|Trace" || true
venv/bin/python da/tool/nuong.py dung 2>&1 | grep -E "xong|màu|Error|error|line "
cp da/out/dung.npz da/out/dung-nuong.npz
venv/bin/python da/tool/doi_xung.py
$BL -b -t 6 -P da/tool/dung.py -- dung ${VIEC:-tranh,mat} 2>&1 | grep -E "Error|Trace|line [0-9]" || true
