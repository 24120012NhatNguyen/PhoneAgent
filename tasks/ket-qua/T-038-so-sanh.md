---
task: T-038-so-sanh
sha_nen: bdf41269af2373696e6ae9e5510d4606086c1793
sha:
author_family: gpt
check_exit: 0
---

**Xong** — Bộ so sánh lấy hai hoặc ba GLB, xuất bảng ảnh, phim chung, WebP và phim riêng. Bằng chứng nằm trong `_bang-chung/T-038-so-sanh/`, Git đã bỏ qua.

**File đã đổi** theo `git status --short -uall` bên dưới. `git diff --stat` trống vì cả ba tệp đều mới.

```
?? art/so-sanh/ghep.py
?? art/so-sanh/so_sanh.py
?? tasks/ket-qua/T-038-so-sanh.md
```

**Đã chạy** từ gốc dự án, Blender 5.2.6 LTS, Cycles CPU, giới hạn sáu luồng.

```bash
B=~/projects/wt/PhoneAgent-nguon/blender/blender-5.2.6-linux-x64/blender
D=_bang-chung/T-038-so-sanh
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=1
run_compare() {
  taskset -c 2-7 "$B" -b -t 6 -P art/so-sanh/so_sanh.py -- \
    --con A=art/thu-3d/rong-may.glb --con B=art/thu-3d-b/rong-may.glb "$@"
}
time run_compare --ra "$D"
time run_compare --con C=art/thu-3d/rong-may.glb --ra "$D/ba-mau"
run_compare --con C=art/thu-3d-c/rong-may.glb --ra "$D"
python3 "$D/kiem.py" "$D" "$D/ba-mau"
python3 ops/guard.py --task tasks/T-038.md --base "$(git rev-parse HEAD)"
python3 ops/guard.py --task "$D/pham-vi.md" --base "$(git rev-parse HEAD)"
```

Khi có C, lệnh thứ ba sẽ xuất đủ ba cột thật. Có thể thay `--ra` bằng một thư mục mới để giữ bản hai cột.

## Mã thoát và dung lượng

| Lệnh trên | Mã | Thời gian thực |
|---|---:|---:|
| A, B | 0 | 6 phút 24,748 giây |
| A, B, C dùng lại A | 0 | 7 phút 51,933 giây |
| Thiếu tệp C | 2 | Báo đúng nhãn và đường dẫn |
| kiem.py dùng ffprobe và Pillow | 0 | Kiểm cả hai thư mục |
| guard theo T-038 gốc | 1 | Phiếu gốc chỉ cho sửa bản A và tài liệu của A, cả ba tệp mới nằm ngoài danh sách đó |
| guard theo pham-vi.md | 0 | Danh sách ba đường dẫn kernel giao riêng cho phần so sánh |

| Tệp | A/B, byte | A/B/A, byte |
|---|---:|---:|
| ba-con.jpg | 405041 | 630398 |
| ba-con.mp4 | 3204792 | 2424004 |
| ba-con.webp | 1028596 | 1009338 |
| A.mp4 | 3236067 | 3236067 |
| B.mp4 | 2600329 | 2600329 |
| C.mp4 | — | 3237082 |

Mỗi MP4 có 433 khung, 14,433 giây, H.264 yuv420p, 30 khung/giây. Phim chung 1080 × 684 hoặc 1080 × 504, phim riêng 720 × 864. WebP có 135 khung, 8,999 giây. Đã thử riêng hàm timeline với bốn động tác giả lập, mẫu hết ba động tác lặp thở ở lượt thứ tư, mã 0.

## Đối chiếu

- Vòng 1, `vong-1/` — mở bảng và đối chiếu với `tam-huong.jpg`, `ch3-4-8-huong.jpg`. A đúng khăn chàm, sừng ngọc. B tối dưới cằm và bụng. Chân ở khung thở chưa ngang vì căn giữa hai hộp nhảy riêng. Chữ nền sát nhãn cỡ. Đã thêm ánh hắt cho cả hai, giảm đèn sau, căn theo đáy dáng nghỉ và dọn chữ quanh nhãn.
- Vòng 2, `ba-mau/` — A và C cùng dáng, hai chân trước của B đã rõ. Tăng chữ tiêu đề góc và thêm viền kem mỏng cho ô nhỏ để thấy sừng xanh trên nền tối.
- Vòng 3, thư mục gốc — chữ có dấu, chân ngang nhau lúc nghỉ, sừng và đuôi trọn khung. B còn đậm hơn ảnh mẫu B chụp đèn riêng, nhưng thấy được khối bụng. Ở khung 320 A đã thở lại khi B còn nhảy. Tất cả ảnh trong suốt đều qua kiểm mép tối thiểu 2 px trước khi ghép.

Trích và mở `khung.jpg` ở cả hai thư mục, mỗi lệnh thoát 0.

```bash
for dir in "$D" "$D/ba-mau"; do
  ffmpeg -loglevel error -threads 2 -i "$dir/ba-con.mp4" -filter_threads 1 \
    -vf "select='eq(n,50)+eq(n,180)+eq(n,294)+eq(n,320)+eq(n,398)',scale=540:-2,tile=1x5" \
    -frames:v 1 -threads 1 -y "$dir/khung.jpg"
done
```

Ba lượt đo tốc độ ban đầu dừng chủ động, mã 130. Hệ thống chặn dọn bằng `rm -rf`, còn khoảng 23 MB ảnh thử trong /tmp ngoài Git.

**Chưa kiểm được** — Chưa có GLB C thật để xem cánh. Chưa xem trên điện thoại thật hoặc kiểm chéo khác họ model.

**Nặng thêm** — Không thêm thư viện hay quyền. Dùng NumPy của Blender, Python 3 có Pillow, phông Lato và FFmpeg có libx264, libwebp_anim trên máy.

**Lấy từ nguồn ngoài** — Không. Dựa vào dàn đèn và góc chụp trong `art/thu-3d/scene.py` và ánh hắt của `art/thu-3d-b/xem_thu.py`.

**Chỗ tôi phân vân** — Quy chiều cao theo đáy chân đến đỉnh cao nhất kể cả sừng khi bắt đầu thở. Cỡ 40 và 96 dp là ô 40 và 96 px ở mật độ 1×, xem ảnh 100%. Trên màn hình khác mật độ hoặc khi thu cả bảng vào màn hình, kích thước vật lý sẽ đổi. Động tác chưa có bản dịch sẽ hiện “Động tác” kèm tên gốc.
