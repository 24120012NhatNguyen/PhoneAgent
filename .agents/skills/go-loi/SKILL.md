---
name: go-loi
description: Dùng khi app PhoneAgent sập, treo, làm sai, chậm bất thường, khi test đỏ mà chưa rõ vì sao, khi test lúc xanh lúc đỏ, khi đã sửa một lần mà lỗi quay lại, hoặc khi nghe "bị lỗi", "sao nó không chạy", "hồi nãy còn được".
---
# Gỡ lỗi

Đoán rồi sửa thử nhìn thì nhanh, nhưng thường chỉ dời lỗi sang chỗ khác. Thứ quyết định là có **một lệnh làm lỗi hiện ra**. Có lệnh đó rồi thì tìm nguyên nhân chỉ còn là việc máy móc.

## 1. Có một lệnh đỏ

Dồn công nhiều nhất ở đây. Thử theo thứ tự, từ rẻ tới đắt:

1. Test trong `core/` gọi thẳng đoạn nghi ngờ.
2. Test Android trên máy ảo.
3. Kịch bản `adb` ngắn: mở app, thao tác, đọc `logcat` hoặc `dumpsys`.
4. Phát lại dữ liệu đã ghi: chuỗi chạm, câu nhập, trạng thái cơ sở dữ liệu.
5. Sinh 1.000 đầu vào ngẫu nhiên có hạt giống cố định, tìm cái làm hỏng.
6. So bản cũ với bản mới trên cùng đầu vào. Biết khoảng hỏng thì `git bisect run`.

Lệnh tốt thì **đỏ đúng vì lỗi này**, không phải vì chuyện khác, chạy lại vẫn đỏ, và nhanh. Ba mươi giây mà chập chờn thì hãy bỏ công làm nó ngắn và chắc: cố định đồng hồ, ngẫu nhiên, tắt hoạt ảnh.

Lỗi chập chờn: đừng cố làm nó hiện 100%, hãy **tăng tần suất**. Lặp 100 lần, chạy song song, chèn trễ vào giữa hai bước nghi ngờ, bóp RAM.

Không dựng nổi lệnh nào thì nói thẳng, liệt kê đã thử gì. Đừng nhảy sang đoán.

## 2. Thu nhỏ

Bỏ dần từng bước, từng dữ liệu mà lỗi vẫn còn. Khi bỏ thêm gì cũng hết lỗi thì phần còn lại chính là chỗ cần nhìn.

## 3. Ba giả thuyết, rồi mới thử

Viết ra 3 nguyên nhân có thể, mỗi cái kèm: "nếu đúng thì khi làm X sẽ thấy Y". Thử cái rẻ nhất trước. Mỗi lần **đổi một thứ**. Kết quả trái dự đoán thì bỏ giả thuyết, đừng vá thêm cho nó đúng.

Chỗ hay có lỗi trong dự án này:

- Vòng đời: xoay máy, app bị giết, dịch vụ sống lâu hơn màn hình.
- Hai nơi cùng tin mình là chủ của một trạng thái.
- Kết quả về muộn ghi đè sau khi người dùng đã hủy.
- Đồng hồ thực và đồng hồ đơn điệu bị lẫn.
- `PendingIntent` trùng định danh, hoặc cờ `UPDATE_CURRENT` thiếu.
- Chạy trên luồng vẽ.
- Khác nhau giữa bản debug và bản đã thu gọn bằng R8.

## 4. Sửa gốc

1. Biến lệnh đỏ thành test ở lại trong repo.
2. Sửa ở nơi sinh ra giá trị sai, không phải nơi nó làm sập.
3. Lệnh ban đầu xanh, và toàn bộ `check` xanh.
4. Tìm chỗ khác có cùng kiểu lỗi: `git grep` theo mẫu vừa sửa.
5. Gỡ hết dòng in và đoạn thử tạm.

**Đã sửa ba lần mà chưa hết:** dừng. Có thể thiết kế sai chứ không phải một dòng sai. Viết lại điều đã biết, nhờ một họ model khác nhìn, hoặc `tim-co-san` xem người khác tránh chỗ này thế nào.

## 5. Ghi lại

Trong báo cáo: triệu chứng, nguyên nhân gốc, lệnh tái hiện, vì sao test cũ không bắt được. Vấp lần thứ hai thì thêm vào `docs/doi/VUONG.md`. Che khóa và dữ liệu cá nhân trước khi dán nhật ký.
