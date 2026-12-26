# GPU: cách đẩy job và sổ các đợt

Công cụ: `ops/kaggle_day.py`, bọc quanh lệnh `kaggle` 2.2.5. Khi nào cần GPU thì xem skill `day-gpu`.

## Dùng

```bash
python3 ops/kaggle_day.py thu  dot.json    # xem sẽ đẩy gì, không gửi
python3 ops/kaggle_day.py day  dot.json    # đẩy MỘT job dò đường
python3 ops/kaggle_day.py day  dot.json    # chạy lại: job dò đường xong tốt thì đẩy phần còn lại
python3 ops/kaggle_day.py xem              # trạng thái mọi job
python3 ops/kaggle_day.py lay  ten-dot     # tải về _bang-chung/gpu/<đợt>/<job>/
python3 ops/kaggle_day.py dung ten-dot     # huỷ job còn chờ
```

- `day` không tự canh. Job còn chờ thì **chạy lại `day`** khi có token rảnh. Chạy lại không đẩy trùng.
- `day ... --tat-ca` bỏ bước dò đường. Đợt đã mở thì các lần `day` sau đẩy tiếp. `day ... --lai` xếp lại job lỗi hoặc đã hủy.
- Sửa file đợt hay mã gốc thì phải `thu` lại. Đợt đã có job chạy hoặc xong thì đổi tên đợt.
- `thu` với một file chưa có sẽ in ra mẫu file đợt.
- Đừng thêm, bớt, đổi tên file token khi còn job đang chạy: số `k01`…`k10` tính theo thứ tự tên file.

## Trạng thái

| Trạng thái | Nghĩa |
|---|---|
| `cho` | chưa gửi |
| `dang-day` | đã ghi sổ, **chưa rõ** đã tới Kaggle hay chưa |
| `dang-chay` | Kaggle đã nhận |
| `xong`, `loi`, `huy` | ngã ngũ |

`chua-ro` trên màn hình nghĩa là lần này không đọc được trạng thái. Công cụ không đoán.

## Khi có trục trặc

- **Xem lỗi** trong `~/.local/share/phoneagent/kaggle.log`. Công cụ đặt quyền `0600` trước khi ghi, kể cả với tệp có sẵn. Nhật ký có tên tài khoản, đừng chép ra ngoài.
- **Khi gặp `dang-day`**, chạy lại `day` để hỏi đúng mã kernel đã ghi. Nếu vẫn chưa rõ, chờ lệnh đẩy cũ kết thúc rồi kiểm tra trang Kaggle của tài khoản đó. Chỉ khi chắc chưa có kernel mới chạy `day dot.json --day-lai <job>`. Lệnh này dùng lại tài khoản và mã cũ, trả 1 nếu tiến trình con vẫn đang đẩy.
- **Khi job lỗi vì hết giờ**, chạy `lay` trước `day` để lấy các tệp còn dùng được. `lay` giữ mã kernel cũ và trả 1 dù tải được tệp. `day` chỉ thay mã khi có tài khoản đủ giờ để đẩy tiếp.
- **Nếu bị ngắt giữa hai lần đổi tên**, lần `lay` tiếp theo khôi phục bản cũ khi thiếu thư mục đích. Bản tải thiếu `ket_qua.json` hợp lệ sẽ không thay bản cũ.
- **Để dừng job đang chạy**, dùng `dung` để xem số tài khoản và mã kernel rồi bấm dừng trên web. Khi Kaggle xác nhận, job giữ trạng thái `huy` kể cả khi hết giờ. Chỉ `day ... --lai` mở lại job đã hủy, kể cả khi sửa nội dung đợt cùng tên.
- **Khi sổ đang bận**, chờ lệnh đang giữ sổ kết thúc rồi chạy lại.

## File đợt

```json
{
  "ten": "thu-router",
  "goc": "train_router.py",
  "cau_hinh": [{"ten": "lr1", "lr": 0.001, "hat_giong": 1}, {"ten": "lr2", "lr": 0.0003, "hat_giong": 1}],
  "gio_uoc_tinh": 1.5,
  "gio_toi_da": 3,
  "internet": false
}
```

| Trường | Nghĩa |
|---|---|
| `ten` | a-z, 0-9, gạch nối, tối đa 24 ký tự |
| `goc` | `.py` hoặc `.ipynb`, đường dẫn tính từ chỗ để file đợt |
| `cau_hinh` | mỗi object là một job; `ten` của job tối đa 14 ký tự |
| `gio_uoc_tinh` | giờ GPU dự kiến mỗi job |
| `gio_toi_da` | tuỳ chọn: Kaggle tự cắt phiên sau chừng đó giờ |
| `internet` | tuỳ chọn, mặc định tắt |

Trong mã gốc đọc cấu hình bằng `json.loads(os.environ["PA_CAU_HINH"])` (cũng có trong file `cau_hinh.json`). Cuối job **phải ghi `ket_qua.json`** ở thư mục làm việc, thiếu thì coi như hỏng.

## An toàn

- Token ở `~/.kaggle/tokens/` (đổi bằng `PA_KAGGLE_TOKENS`), chỉ đưa cho tiến trình `kaggle` con qua biến môi trường.
- Token mà `kaggle` không nhận đúng kiểu access token thì nghỉ, để không lỡ đẩy bằng tài khoản khác trên máy.
- Trước khi gán token, công cụ hỏi `kaggle quota`; còn ít hơn `gio_uoc_tinh` thì token đó nghỉ.
- Kernel luôn riêng tư. Đầu ra cũ trong notebook do chính lệnh `kaggle` xoá trước khi gửi.
- Từ chối đẩy khi thấy thứ giống khóa hoặc nhắc tới thư mục kín. Đây là lưới lọc theo mẫu, **không thay được việc tự xem** trước khi đẩy. Chỉ soát `goc` và cấu hình.

## Sổ các đợt

Không có quyết định đi kèm thì lần đó phí.

| Ngày | Câu hỏi cần trả lời | Nơi chạy | Số job | Giờ GPU | Kết quả | Quyết định |
|---|---|---|---|---|---|---|
| 26/12 | Tranh đã duyệt có ra được khối 3D đúng con không (T-043) | PC, 5060 Ti | 24 lần sinh | khoảng 0,2 | TripoSG ra đúng con (chồng khít tranh ngồi 91%, ngang 93%); TRELLIS nhiều ảnh vỡ hình | Giao `art/khoi-tho/*.glb` cho T-039 nắn |
| 26/12 | Chiếu tranh lên khối có ra đúng con không, mắt trùng chỗ không (T-046) | PC, 5060 Ti (một đoạn chạy CPU) | khoảng 12 vòng nướng và kết xuất, thêm 10 lần sinh khối đứng | khoảng 1 | Tâm mắt ngồi lệch 0,1–0,2 điểm ảnh; khối đứng đối xứng, kín | Giao `art/rong-da/` cho chủ xem rồi gắn xương bằng `rong-dung-34.glb` |
