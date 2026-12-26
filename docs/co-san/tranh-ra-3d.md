# Tranh ra khối 3D thô (T-043, 26/12/2026)

**Chọn: TripoSG** (VAST-AI, một ảnh), mã `a2fce335`, trọng số `VAST-AI/TripoSG@2c1c516d`. Hai file ở `art/khoi-tho/`.

## So model

| Model | Giấy phép (mã / trọng số) | Kết quả | Quyết |
|---|---|---|---|
| TripoSG | MIT / MIT, DINOv2 kèm theo Apache 2.0 | Đúng con trong tranh, bề mặt sạch. 36–49 giây, 5,4 GB | **Dùng** |
| TRELLIS-image-large (`193e0502`, `@25e0d31f`) | MIT / MIT. FlexiCubes Apache 2.0, DINOv2 Apache 2.0 | Nhận nhiều ảnh nhưng không biết góc máy: thân bị co, cánh và đuôi vỡ (chồng khít ngang 52–63%). 10–31 giây, 10,6 GB | Loại |
| TRELLIS.2-4B | MIT / MIT, **cần DINOv3 khóa** (phải bấm nhận điều khoản Meta, khai thông tin) | Chưa chạy. README đòi 24 GB | Không dùng |
| Hunyuan3D-2mv (nhận đúng 4 góc) | Tencent Community, **giới hạn vùng** | Chưa chạy | Loại |
| Step1X-3D, Direct3D-S2 | Apache 2.0, MIT (theo thẻ model) | Chưa chạy, cũng chỉ một ảnh | Để dành |

## Giấy phép, nguyên văn đoạn quyết định

TripoSG, `README.md`: "**TripoSG Code & Model Weights**: Released under the [MIT License](LICENSE) (including the released checkpoints at [VAST-AI/TripoSG] …)".

`LICENSE` (MIT): "to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software". Điều kiện: "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."

- MIT **không nhắc tới kết quả sinh ra**, không giới hạn vùng, doanh thu hay số người dùng. Ghi công chỉ bắt buộc khi phát lại mã hoặc trọng số; app không chứa chúng. Đây là đọc văn bản, không phải ý kiến luật sư.
- Vì sao loại Hunyuan3D: "You must not use, reproduce, modify, distribute, or display the Tencent Hunyuan 3D 2.0 Works, Output or results of the Tencent Hunyuan 3D 2.0 Works outside the Territory", mà "Territory" trừ Liên minh châu Âu, Anh, Hàn Quốc. Kèm ngưỡng 1 triệu người dùng tháng.
- **Không được dùng** các món đi kèm sau (đã không cài, không chạy): `briaai/RMBG-1.4` (phi thương mại), `triposg/flashvdm` (Tencent), `diso` (CC BY-NC), `nvdiffrast`, `diffoctreerast`.
- Tách nền dùng `ZhengPeng7/BiRefNet@ee8863f3` (MIT).

## Chạy lại (từ repo, GPU rảnh)

Các lệnh đã chạy trên máy này; **chưa** dựng lại từ thư mục trống.

```bash
R=$PWD; D=~/projects/wt/PhoneAgent-nguon/tranh-ra-3d; mkdir -p $D/{src,weights,in,out,chuan,render,log,giao}; cd $D
cp -r $R/art/khoi-tho/ma tool
git clone https://github.com/VAST-AI-Research/TripoSG src/TripoSG && git -C src/TripoSG checkout a2fce335
export UV_CACHE_DIR=$D/uv-cache UV_PYTHON_INSTALL_DIR=$D/python; uv venv -p 3.11 venv
uv pip install -p venv/bin/python -r tool/requirements-da-chay.txt --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match
P=venv/bin/python
$P -c 'from huggingface_hub import snapshot_download as s; s("VAST-AI/TripoSG", revision="2c1c516d22d58db486a058d98d31bb6177344e06", local_dir="weights/TripoSG"); s("ZhengPeng7/BiRefNet", revision="ee8863f3d5a45cee9a24359528309b5b8b8ced06", local_dir="weights/BiRefNet")'
nvidia-smi; $P tool/cat_nen.py $R/art/phac-thao/vong-2 in        # BiRefNet có mã tự viết (trust_remote_code), đã đọc bản này
$P tool/xoa_canh.py                                               # bản xóa cánh, đa giác chọn tay
$P tool/chay_triposg.py ngang:0,1,2,3,4,5 ngoi:0,1,2,3
for f in out/*.glb; do $P tool/bong.py $f chuan/$(basename $f); done
B=~/projects/wt/PhoneAgent-nguon/blender/blender-5.2.6-linux-x64/blender
$B -b -t 6 -P tool/ket_xuat.py -- render chuan/*.glb
PYTHONPATH=tool $P tool/dong_goi.py giao                          # chọn bản ở bảng CHON trong file này
rm -f render/rong-*; $B -b -t 6 -P tool/ket_xuat.py -- render giao/*.glb
$P tool/bang.py giao/bang-tam-huong.jpg render "rong-dung:đứng" "rong-ngoi:ngồi"
```

TRELLIS (chỉ khi muốn thử lại): `chay_trellis.py`, ba gói giả ở `ma/stub/` thay `rembg`, `kaolin`, `open3d`; thêm `spconv-cu121`, `xformers`, `mslk`, `utils3d@9a4eb15e`.

## Chỗ hỏng thường gặp

- RTX 50: `xformers` không có nhân float32 → DINOv2 chết; đặt `XFORMERS_DISABLED=1`.
- Ảnh ngang không biết bề rộng: lưới hẹp hơn tranh, nới trục X 1,2 lần (đã đo 1,0–1,4).
- Tách nền theo màu làm thủng con trắng trên nền hồng nhạt; phải dùng model tách nền.
- Ảnh trước (`truoc`) ra đầu và tai đúng nhất (chồng khít trước 96%) nhưng thân cụt phía sau (ngang 43%). Người dựng có thể mượn đầu: `out/triposg_truoc_s0.glb` ngoài repo.
- Lưới gốc 0,5–1,3 triệu tam giác; `fast-simplification` làm hở lưới, dùng Decimate của Blender.

Bản gốc nặng (ngoài repo): `~/projects/wt/PhoneAgent-nguon/tranh-ra-3d/out/*.glb`, bảng mọi lần thử ở `log/vong{1,2,3}.jpg`.

## Đưa mắt, da, màu từ tranh lên khối (T-046)

Mã ở `art/rong-da/ma/` (chạy từ thư mục làm việc ngoài repo, chép thành `da/tool`, `da/chay.sh`, `da/chay34.sh`):

```bash
python da/tool/tach.py art/phac-thao/vong-2/ngoi.jpg   # alpha hai con
python da/tool/khop.py                                # canh máy quay theo bóng (90-93%)
python da/tool/nan.py trang den                        # nắn trong mặt phẳng ảnh theo mốc mặt + viền: 98%
bash da/chay.sh trang den                              # khoét hốc mắt, nhãn cầu, UV, nướng màu, kết xuất
# khối đứng: tach34.py, chay_triposg.py dung34:0,1,2,3,4,5, khop34.py, nan.py dung
bash da/chay34.sh                                      # nướng rồi duỗi đuôi, lật gương (doi_xung.py)
```

- Phần khuất **lấp bằng lan màu trên mặt lưới + vân da tự sinh**, màng cánh và lá đuôi chiếu xuyên. Không dùng model tô nhiều góc nào và **chưa so** bằng mắt với cách đó: Hunyuan3D-Paint bị loại vì giấy phép vùng, model khác chưa đọc giấy phép.
- Công cụ thêm: `xatlas` (MIT, mở UV), `shapely` (BSD, cắt lưới). Không thêm trọng số.
- Vấp: chiếu tranh lên khối chỉ đúng khi bóng khớp tới vài điểm ảnh, nên phải nắn; `trimesh.geometry.align_vectors` kèm xoắn tùy ý quanh trục, dùng Rodrigues; kéo đuôi dọc tia nhìn cho chạm đất làm bẹp mông, đã bỏ.
