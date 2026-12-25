---
name: nang-cap-ma
description: Dùng khi đem mã nguồn người khác vào PhoneAgent, khi refactor, tối ưu, đổi thuật toán, port sang Rust, C hay Kotlin, hoặc khi nghe "viết lại cho nhanh hơn", "đổi sang Rust", "mã này nặng quá", "dọn lại".
---
# Đem mã về và làm nó tốt hơn hẳn

Mục tiêu không phải chép về cho chạy, mà là **giữ đúng hành vi tốt, bỏ phần thừa, và hơn bản gốc ở điều mình cần**. Nói "nhanh gấp ba" thì phải có lệnh đo cho ra số đó.

## 1. Khóa hành vi trước khi động vào

1. Chép bản gốc ở đúng SHA vào worktree, chưa sửa gì. Commit riêng, ghi URL, SHA và giấy phép. Nhờ vậy diff về sau chỉ còn phần của mình.
2. Viết **test giữ hành vi**: đầu vào thật, đầu ra của bản gốc lưu làm chuẩn. Ít nhất 20 ca, gồm ca biên. Hành vi sai của bản gốc thì ghi rõ là cố ý đổi.
3. Đo nền: thời gian (p50, p95), RAM đỉnh, dung lượng thêm vào APK, số lần cấp phát nếu nằm trong đường vẽ. Lưu lệnh đo vào `ops/do/`.

## 2. Nâng theo bậc, dừng khi đủ

Đi từ rẻ tới đắt. Phần lớn lợi ích nằm ở ba bậc đầu.

| Bậc | Làm gì | Ví dụ |
|---|---|---|
| 1. Bỏ | Quyền thừa, tính năng không dùng, analytics, thư viện kéo theo | Bỏ tự khởi động, bỏ đo thời gian dùng app |
| 2. Đổi thuật toán | Giảm số việc phải làm | Tìm vector: từ quét hết sang chỉ mục. Đường chạy: tính theo công thức thay vì mô phỏng từng bước |
| 3. Đổi cách bố trí dữ liệu | Mảng phẳng, dùng lại bộ đệm, số nhỏ hơn | Vector int8 thay float32, không tạo đối tượng mỗi khung hình |
| 4. Đổi cách chạy | Gộp lô, chạy khi rảnh, song song có giới hạn, hủy được | Lập chỉ mục ảnh theo lô, dừng khi người dùng chạm |
| 5. Đổi ngôn ngữ | Rust hoặc C cho đoạn nóng | Xử lý âm thanh, giải mã, khoảng cách vector |
| 6. Đổi cách thiết kế | Tách trách nhiệm, thay giao diện lập trình | Renderer chỉ nhận trạng thái, không tự quyết việc đã xong |

Mỗi bậc một commit, chạy lại test giữ hành vi và lệnh đo. Bậc nào không đem lại gì đáng thì bỏ commit đó, đừng giữ vì tiếc công.

## 3. Khi nào mới port sang Rust hay C

Cần **cả ba**: đoạn đó là chỗ nóng (đã đo bằng profiler), bậc 1–4 chưa đủ, và chi phí qua ranh giới JVM–native nhỏ hơn phần tiết kiệm.

- Truyền theo lô: gọi native một lần cho cả khối dữ liệu. Gọi hàng nghìn lần nhỏ thì thường chậm hơn bản Kotlin.
- Dùng `ByteBuffer.allocateDirect` hoặc mảng nguyên thủy, tránh chuyển đổi đối tượng.
- Rust: bắt `panic` ở ranh giới, vì panic lọt qua FFI là sập cả app. `unsafe` nào cũng có một câu giải thích vì sao an toàn.
- Build cho `arm64-v8a` và `x86_64`. Thiếu `x86_64` thì máy ảo không chạy được.
- Bật `lto`, `opt-level="z"` hoặc `3` tùy đo, `strip`, và ghi dung lượng `.so` mỗi ABI.
- Giữ bản Kotlin làm đường lùi, chuyển bằng một cờ, tới khi bản native qua hết test trên máy ảo.
- **Kiểm tương đương:** cùng bộ đầu vào ngẫu nhiên có hạt giống cố định, so đầu ra hai bản. Số thực thì ghi rõ sai số cho phép.

## 4. Dọn lại cho hợp nhà mình

- Đổi tên theo từ vựng của dự án, bỏ mã chết, bỏ chú thích thừa. Giữ thông báo bản quyền ở đầu file.
- Đưa đồng hồ, ngẫu nhiên, mạng từ ngoài vào.
- Logic đưa vào `core/`, phần gọi Android ở `app/`.
- Rà lại manifest hợp nhất: `./gradlew :app:processDebugMainManifest` rồi xem quyền nào mới xuất hiện.
- Refactor và đổi hành vi nằm ở hai commit khác nhau. Trộn vào nhau thì người kiểm không thể tách.

## 5. Trả bài

Thêm vào báo cáo bảng này, số lấy từ lệnh chạy được:

| Thước | Bản gốc | Bản của mình | Lệnh đo |
|---|---|---|---|

Và: giữ gì, bỏ gì, đổi gì, chỗ nào tệ hơn bản gốc (thường có, nói ra). Cập nhật `docs/reuse.md`.

## Bẫy

- Tối ưu chỗ không nóng. Đo trước.
- Đo ở bản debug rồi kết luận. Bản release mới đáng tin.
- Đo một lần. Lặp ít nhất 5 lần, bỏ lần đầu, báo cả khoảng dao động.
- Số trên máy ảo x86_64 chỉ để so hai bản với nhau, không đại diện cho điện thoại.
