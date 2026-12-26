Mã đã chạy cho T-046. Đặt vào thư mục làm việc ngoài repo: `*.py` thành `da/tool/`, `chay.sh`, `chay34.sh` vào `da/`, `gain-*.json` vào `da/out/` (hệ số cân màu đã dùng). Chạy từ thư mục làm việc của T-043 (có `tool/`, `venv/`, `weights/`). Thứ tự:

1. chép `art/phac-thao/vong-2/ngoi.jpg` thành `da/ngoi.jpg`, `tach.py da/ngoi.jpg`, `khop.py`, `nan.py trang den`, `bash da/chay.sh trang den`
2. Khối đứng: `git show 47dfc3a:art/phac-thao/vong-3/dung-34-canh-dang.jpg > da/dung/canh-dang.jpg` (và bản `-du-phong`), `tach34.py`, `tool/chay_triposg.py dung34:0,1,2,3,4,5`, `truc.py out/triposg_dung34_s3.glb da/ung/dung34_s3.glb`, giảm còn 160 nghìn tam giác thành `da/out/nen-dung.glb` (`tool/giam_luoi.py`), chép `da/out/alpha-dung34.png` thành `alpha-dung.png`, `khop34.py`, `nan.py dung`, `bash da/chay34.sh`
3. `ghep.py canh|mat|xoay|dung <ra.jpg>`, `do_mat.py trang den dung`; `.glb`: `blender -b -t 6 -P da/tool/dung.py -- <con> glb <thư mục>`

Mốc mặt, viền mí, đa giác cánh và đường sống đuôi là số chọn tay cho đúng ba tranh và hạt giống này. `PA_CPU=1` chạy không đụng GPU.
