# Rồng con có xương · T-039

Xem [sáu dáng](../../art/rong-con/xem/canh-tranh.jpg) và [chín nét mặt](../../art/rong-con/xem/bieu-cam.jpg). Trong mỗi cặp, tranh duyệt ở bên trái, ảnh Cycles từ tệp đã xuất ở bên phải. Hai bản [trắng](../../art/rong-con/rong-trang.glb) và [đen](../../art/rong-con/rong-den.glb) dùng cùng lưới và xương.

## Dựng lại

Tại gốc dự án chạy một lệnh.

```sh
python3 -B art/rong-con/build.py
```

Dùng Blender 5.2.6 LTS và môi trường Python có sẵn của T-043. Có thể đặt `BLENDER` và `DRAGON_PYTHON` trỏ đến hai tệp chạy tương ứng. Máy thử có NumPy 2.2.6, SciPy 1.17.1, OpenCV 5.1.0, Pillow 13, ModernGL 5.13, EGL, Lato, Node và FFmpeg. Mỗi lượt chạy một Blender, Cycles CPU, 6 luồng. Trước mỗi ảnh nặng, chờ cột `available` của `free -m` đạt 5.120 MiB.

Lần đầu, lệnh lấy [glTF Validator của Khronos](https://github.com/KhronosGroup/glTF-Validator) 2.0.0-dev.3.10 từ npm và so SHA-512 theo `art/thu-3d-c/build.py`. Muốn dùng gói ngoại tuyến, đặt `GLTF_VALIDATOR_TGZ` trỏ tới gói .tgz cùng bản. Không cần cài thêm thư viện vào app.

Lệnh dựng lại GLB, hai bảng đối chiếu, [tám hướng đất sét](../../art/rong-con/xem/dat-set.jpg), [cỡ nhỏ](../../art/rong-con/xem/cap-nho.jpg) và clip quay máy 6 giây ở `_bang-chung/T-039/xoay.mp4`. [Nhật ký ảnh](../../art/rong-con/xem/hanh-trinh.jpg) là ảnh thật qua các lần sửa. Máy thiếu ảnh thử gốc sẽ giữ bảng lịch sử trong Git. Cạnh điện thoại chỉ có trong cảnh đối chiếu. Clip quay máy quanh thú đứng yên.

## Nguồn hình

| Nguồn trong dự án | SHA-256 | Phần dùng |
|---|---|---|
| `art/rong-da/rong-dung-34.glb` | `0bf94ff129e2332aea1fefecd4565bd91d6a42cffef6ff57876d85c0c06a3ce2` | Khối đứng, màu, phát sáng, mặt và mắt |
| `art/rong-da/rong-ngoi-den.glb` | `3621d7c2ff73f4fb297880923d5a23e6ae38580d72aba0f8e5f95afc25d9a944` | Hai ảnh mắt hổ phách và phân bố màu theo vùng |
| `art/rong-con/quad.npz` | `d7074c5fcede7c631d83d2912ff8b04dc3317768291d28c8c07800ac4d3a8934` | Lưới nguồn bốn cạnh đã chọn, trước khi trải UV |
| `art/phac-thao/vong-2/` | Theo [bản duyệt](../../art/phac-thao/DUYET.md) | Tranh đối chiếu |

Không lấy nhân vật ngoài dự án. Mượn cách đặt đèn của `art/rong-da/ma/dung.py`, cách đặt máy trực giao và kiểm sau khi mở lại của `art/thu-3d-c/`.

## Từ khối dày đến lưới có xương

- `remesh.py` ghi lại cách tạo lưới nguồn. Hàn đỉnh trùng, chỉnh hướng mặt, tăng mật độ ở mõm, giảm bớt tam giác trước khi chạy QuadriFlow trên toàn thân. Lần thử chia đôi đối xứng làm hở cạnh. Lưu riêng lưới kín được chọn để lần dựng lại không đổi thứ tự đỉnh nếu thuật toán song song chọn đường cạnh khác.
- `project.py` nhận lưới nguồn, chiếu lại lên mặt dày và trải UV. Từng điểm ảnh tìm tam giác gần nhất và nội suy trong tam giác. `bake.py` chuyển ảnh màu, vùng phát sáng và nướng pháp tuyến từ bề mặt dày sang hệ tiếp tuyến mới. Bản đứng không kèm sẵn ảnh pháp tuyến.
- Da đen ngồi có dáng và UV khác. Chuyển phân bố màu thân và màng riêng, hòa qua vai, giữ tọa độ vân trên da đứng. Dùng trực tiếp hai ảnh mắt đen đã xoay bù góc đầu. Cách này không chép từng điểm vân từ con ngồi sang con đứng.
- `rig.py` tách vùng ảnh hưởng bằng liên thông cạnh để cánh không kéo tai. Mỗi đỉnh nhận tối đa bốn trọng số đã chuẩn hóa. Mí, viền mí, mắt, lợi, lưỡi và mầm răng là những mặt riêng. Miệng dùng các lớp cong trên khe môi để diễn ở góc duyệt, chưa có khoang họng sâu.
- `correct.py` giữ tiết diện dọc đường cong đuôi, xoay lá và chỉnh vị trí bàn chạm đất. Các khóa có đuôi `Fit` sửa khối trước khi áp xương. `Fold` và `Spread` điều chỉnh màng trên cùng bộ xương. Dùng kèm khóa tương ứng khi đặt lại dáng. Sải đo ngang qua hai chóp. Chiều dài cánh gập đo theo trục trước sau của các đỉnh nhận trên 50% ảnh hưởng từ cánh. Mốc chiều thân từ mõm đến gốc đuôi ước lượng ở z = −0,40 theo lưới đứng.
- Hai bảng lớn dùng Cycles sau khi nhập lại GLB. Bảng đất sét, clip và ảnh nhỏ dùng `studio.py` với cùng công thức biến dạng. Ảnh nhỏ phóng phần đầu thêm 24%, bỏ vân trên thân rồi thêm viền trước khi thu. PNG rời lưu bên cạnh clip.

## Đặt lại dáng tĩnh

Các xương và khóa biến dạng theo [glTF 2.0, phần Skins và Morph Targets](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html). Tên khóa ở `mesh.extras.targetNames`. Trình xem thông thường mở ở thế đứng nghỉ. Mười lăm bộ tham số đặt trong `extras.poses` của tài liệu, xem cách đọc ở `reopen.py`.

| Nhóm | Giá trị |
|---|---|
| Dáng | `Sit Open Walk Crouch Sleep Cling` |
| Nét mặt | `Calm Curious Hunt Doubt Grin Laugh Sad Sulk Pet` |
| Mảng ba số trùng tên xương | Góc XYZ tính theo độ so với tư thế nghỉ |
| Tên xương kèm `.move` | Độ dịch tương đối theo hệ cha |
| Tên khóa hình | Hệ số áp cho từng lưới con có khóa đó |

Đặt lại các góc, độ dịch và hệ số không có trong bộ đã chọn về 0. Áp khóa hình trước, rồi đến ma trận xương. Không có đường thời gian. Các thế đã kiểm riêng, chưa kiểm chuyển tiếp giữa hai thế hoặc phối bất kỳ bộ nét mặt nào với một dáng.
