---
name: nghiem-thu-may
description: Dùng khi cần chứng minh một tính năng PhoneAgent đạt hay chưa, khi điền docs/nghiem-thu/BANG.md, khi đo khung hình, RAM, pin, dung lượng, độ lệch báo thức, hoặc khi nghe "đạt chưa", "đo thử đi", "có mượt không".
---
# Nghiệm thu và đo

Test xanh chưa chắc màn hình nói đúng. Nghiệm thu là mở app thật, làm như người dùng, và để lại thứ người khác xem lại được.

## Bốn trạng thái

**Đạt** · **Lỗi** · **Chưa thử** · **Máy không hỗ trợ**. Hai loại cuối không tính là đạt. Đang chỉ có máy ảo nên cột **Máy thật** giữ nguyên "Chưa thử" cho tới khi có điện thoại, dù máy ảo chạy đẹp cỡ nào.

## Máy ảo chứng minh được gì

| Được | Không được |
|---|---|
| Luồng màn hình, quyền bị từ chối, thu quyền | Cảm giác tay khi hất, chạm nhầm lúc cuộn |
| Lịch sống qua khởi động lại, chống trùng | Hãng máy giết app nền, pin, nhiệt |
| Không còn mic, dịch vụ, hoạt ảnh khi đã dừng | Nghe gọi tên trong phòng ồn |
| So hai bản với nhau về khung hình, RAM | Con số mượt tuyệt đối |
| Không có request mạng trước khi duyệt | Màn khóa riêng của từng hãng |

## Làm một ID

1. Đọc đúng dòng của ID đó: `grep -n '^| UX03' docs/san-pham/proposal.md`.
2. Viết kịch bản vào `ops/kich-ban/<ID>.sh`, chạy lại được, thoát khác 0 khi hỏng. Bước cần mắt người thì quay clip và nêu rõ cần nhìn gì.
3. Chạy trên bản cài mới **và** trên bản đã có dữ liệu.
4. Chạy ở cấu hình khó: nền tối, chữ 1.5, điều hướng ba nút, giảm chuyển động.
5. Lưu bằng chứng vào `_bang-chung/<ID>/<SHA ngắn>/`: clip, ảnh, nhật ký, số đo. Thư mục này không vào git.
6. Điền `docs/nghiem-thu/BANG.md`: trạng thái, đường dẫn bằng chứng, SHA. Mã đổi ở phần liên quan thì trạng thái cũ hết giá trị.

Người chạy nghiệm thu không phải người viết tính năng đó.

So ảnh, cây giao diện và clip theo thời gian ảo trên JVM: `tham-khao/skill-ngoai/roborazzi/`. Nó không thấy cửa sổ nổi thật, phần đó vẫn cần máy ảo. Với con thú 40 dp thì **cắt riêng vùng thú** rồi mới so: lỗi 4 điểm ảnh là 0,25% của vùng thú nhưng gần như bằng không trên cả màn hình.

## Đo cho đáng tin

- Bản release, không phải debug. Ghi máy, API, ABI, RAM, tần số màn hình, SHA, gói model.
- Lặp ít nhất 5 lần, bỏ lần đầu. **Trừ** bộ 60 câu để dành: mỗi cấu hình chỉ chấm một lần.
- Đặc tả dòng 494–504 có cỡ mẫu riêng, theo đúng: 50 lượt chạm, 10 vòng chạy ở 60 Hz đo cả cửa sổ nổi, pin 30 phút cho mỗi cấu hình, RAM sau 5 phút bám mép, ảnh đúng trong 3 kết quả đầu.
- Báo p50, p95 và khoảng dao động, không báo một con số đẹp nhất.
- Giữ nguyên kịch bản giữa hai bản cần so. Đổi hai thứ cùng lúc thì không biết nhờ cái nào.
- Chưa đạt mục tiêu thì báo số thật kèm hướng sửa. Không đổi mục tiêu cho vừa số.
- Độ trễ hiện chưa phải lý do để giảm độ đẹp. Cứ đo và ghi lại.

Mục tiêu ban đầu nằm ở mục 10 của đặc tả, phần "Đo trên cùng thiết bị".

## Khi có điện thoại thật

Chạy lại **toàn bộ** dòng có chữ "Máy" ở cột "Loại kiểm" của `BANG.md`, bắt đầu từ UX02, UX03, OS01, OS02, FN02 vì đây là chỗ máy thật hay khác máy ảo nhất. Ghi tên máy, bản Android, ROM vào đầu bảng.

## Báo chủ

Bản bàn giao cuối cần video 60–90 giây trên điện thoại, và nhật ký chủ dùng 7 ngày. Báo hằng ngày thì ba dòng: đạt mấy trên 20, lỗi nặng nhất đang là gì, clip 30 giây để xem. Đừng gửi bảng dài.
