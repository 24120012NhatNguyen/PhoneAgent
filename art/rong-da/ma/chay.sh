# Cả đường ống cho từng con: bash da/chay.sh trang den   (chạy từ thư mục tranh-ra-3d; VIEC chọn việc kết xuất)
set -e
BL=~/projects/wt/PhoneAgent-nguon/blender/blender-5.2.6-linux-x64/blender
for t in "$@"; do
  $BL -b -t 6 -P tool/giam_luoi.py -- da/out/nan-$t.glb da/out/gon-$t.glb 80000 2>&1 | grep -E "Error|Trace" || true
  venv/bin/python da/tool/nuong.py $t 2>&1 | grep -E "xong|màu|Error|error|line " || true
  $BL -b -t 6 -P da/tool/dung.py -- $t ${VIEC:-tranh,mat} 2>&1 | grep -E "Error|Trace|line [0-9]" || true
done
