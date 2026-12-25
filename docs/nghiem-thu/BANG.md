# Bảng nghiệm thu

Nguồn: [proposal mục 10](../san-pham/proposal.md). Cách điền: skill `nghiem-thu-may`.

Trạng thái chỉ có bốn loại: **Đạt**, **Lỗi**, **Chưa thử**, **Máy không hỗ trợ**. Hai loại cuối không tính là đạt. Kết quả trên máy ảo ghi ở cột riêng và **không** thay được phần Máy.

| ID | Loại kiểm | Tình huống rút gọn | CI/UI/máy ảo | Máy thật | Xem | Bằng chứng | SHA |
|---|---|---|---|---|---|---|---|
| UX01 | UI + Máy | Cài mới, đặt tên có dấu, từ chối mọi quyền, thoát và mở lại | Chưa thử | Chưa thử | — | | |
| UX02 | Máy + Xem | Bám cạnh trên trang chữ 5 phút, cuộn sát thú 30 lần. Thử Back từ hai cạnh, cả trên và… | Chưa thử | Chưa thử | Chưa thử | | |
| UX03 | UI + Máy + Xem | Hất, bắt giữa đường, đi đủ bốn góc, xoay màn hình, mở bàn phím và đổi cỡ chữ. Thử cử… | Chưa thử | Chưa thử | Chưa thử | | |
| UX04 | CI + Máy + Xem | Chơi chút, chạm bụng, phun lửa, gọn lại khi đang diễn, tạm ẩn | Chưa thử | Chưa thử | Chưa thử | | |
| OS01 | Máy | Khóa máy khi đang xem nội dung riêng, mở khóa rồi thu hồi overlay | Chưa thử | Chưa thử | — | | |
| OS02 | Máy + Xem | Thử khóa riêng, nền kết hợp, hủy trước khi áp dụng, mất URI nền, tắt màn hình | Chưa thử | Chưa thử | Chưa thử | | |
| AI01 | CI + Máy | Máy bay sau khi tải gói, nhắn và nói câu ở mục 7, thử “mai nhắc tớ mang nước”, “thôi… | Chưa thử | Chưa thử | — | | |
| AI02 | CI + Máy | Tên khác câu gọi, câu gọi phát từ video, từ chối mic, hết phiên, đóng app và khóa máy | Chưa thử | Chưa thử | — | | |
| AI03 | CI + Máy | Ép thiếu RAM, từ chối cloud, sửa văn bản rồi duyệt, thử lại sau timeout | Chưa thử | Chưa thử | — | | |
| FN01 | CI + Máy | Một lịch sau 2 phút, sửa giờ, retry cùng ID rồi hủy. Thử lại với lịch thứ hai để tới hạn | Chưa thử | Chưa thử | — | | |
| FN02 | Máy | Chặn thông báo, chặn báo thức chính xác, reboot, chỉnh giờ, giết tiến trình rồi mở lại | Chưa thử | Chưa thử | — | | |
| GM01 | CI + UI | Ghép hai kỹ năng, gieo hạt, đóng app, sang ngày mới, mở hai lần | Chưa thử | — | — | | |
| CV01 | CI + Máy | Ảnh xám, tay giữ liên tục, mất quyền URI, xóa chỉ mục | Chưa thử | Chưa thử | — | | |
| EXT01 | CI | Đăng ký và tháo `pet.roll_dice`, đưa JSON lỗi, ID lạ và trường xác nhận giả | Chưa thử | — | — | | |
| GM02 | CI + UI + Xem | Phun lửa ba lần, ngắt giữa chừng, mở lại, tắt chuyển động và chuyển về Gọn | Chưa thử | — | Chưa thử | | |
| GM03 | CI + Máy + Xem | Nhuộm khăn, ghim 90 giây, mở lại hôm sau, nói “Nghỉ như hôm qua”, thử 60 giây một lần… | Chưa thử | Chưa thử | Chưa thử | | |
| FN03 | CI + Máy | Phiên nghe đang bật. Chỉ nói câu gọi, sau đó thử “90 giây”, “Hủy đếm ngược”, hai thời… | Chưa thử | Chưa thử | — | | |
| FN04 | CI + UI | Sửa “lùi 15 phút” trên nháp, lịch đã tạo, lịch vừa bị thay đổi và khi có hai lịch. Kiểm… | Chưa thử | — | — | | |
| AI04 | CI + Máy | Lập chỉ mục ảnh rồi gọi thú, đặt lịch, chuyển cảnh camera và mô phỏng thiếu bộ nhớ | Chưa thử | Chưa thử | — | | |
| CV02 | Máy | Chọn ảnh tìm kiếm, khởi động lại máy, rút quyền một ảnh, tái cấp và xóa chỉ mục | Chưa thử | Chưa thử | — | | |
