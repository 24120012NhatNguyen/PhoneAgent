---
name: giao-dien-dep
description: Dùng cho mọi màn hình, bố cục, màu, chữ, chuyển cảnh của PhoneAgent, khi tìm gu người dùng trên mạng xã hội, trước khi báo xong bất kỳ task có giao diện, hoặc khi nghe "chưa đẹp", "nhìn chán", "làm lại giao diện", "tham khảo thử".
---
# Giao diện: lặp tới khi đẹp

Chủ đã dặn thẳng: chưa đẹp thì chưa nghỉ. Skill này biến câu đó thành vòng lặp có điểm số, để "đẹp" không phải là lời tự khen của người làm.

## 1. Hiểu gu trước khi vẽ

Không bắt đầu từ trang trắng, cũng không bắt đầu từ ý thích của model. Xem người thật đang thích gì. Cách tìm, nguồn và mẫu ghi: [references/tim-gu.md](references/tim-gu.md). Đọc khi mở một màn hình mới hoặc khi điểm đứng yên.

Đã có `docs/gu/BANG_GU.md` thì đọc file đó trước, bổ sung chỗ thiếu.

## 2. Hướng chung của app

- Bầu trời giấy ấm, ít lớp. Mắt và chóp sừng của thú là điểm tương phản mạnh nhất trên màn hình.
- Màu khăn là màu nhấn, chạy qua nút đang chọn và vật phẩm. Chủ đổi khăn là cả app đổi theo.
- Vật trong tổ là lối vào: chuông mở lịch, tủ mở đồ, sổ mở thiệp. Mỗi vật vẫn có nhãn và đường vào bằng danh sách.
- Tránh những thứ làm app trông như làm vội: hàng thẻ bo góc giống hệt nhau, chuyển sắc tím xanh, biểu tượng cảm xúc thay cho hình vẽ, chữ xám nhạt trên nền trắng, bảng số liệu ở trang đầu.
- Một màn hình một việc chính. Che hết chữ mà vẫn đoán được phải chạm vào đâu.

## 3. Vòng lặp

1. **Phác hai phương án khác nhau về ý**, không chỉ khác màu. Ví dụ bảng nhanh: "bong bóng mọc ra từ thú" và "tờ giấy kéo ra từ mép".
2. **Dựng thật** bằng Compose với dữ liệu thật: tên dài có dấu, danh sách trống, danh sách 50 mục, lỗi, mất mạng. Ảnh dựng bằng chữ giả luôn đẹp hơn thực tế.
3. **Chụp đủ bộ** trên máy ảo: sáng, tối, chữ 1.0 và 1.5, màn nhỏ và lớn, ba nút và cử chỉ, bàn phím đang mở.
4. **Chấm** theo bảng dưới. Người chấm khác họ model với người làm, chỉ được xem ảnh và clip, không xem mã, không biết phương án nào của ai.
5. **Sửa hai dòng thấp nhất**, chụp lại, chấm lại.

| Chấm, mỗi dòng 0–2 | 0 | 2 |
|---|---|---|
| Nhìn 2 giây biết làm gì | Phải đọc | Biết ngay |
| Có thứ bậc | Cái gì cũng to như nhau | Mắt đi đúng thứ tự |
| Khoảng thở và thẳng hàng | Chen chúc, lệch | Có nhịp |
| Màu và chữ | Rối hoặc nhạt nhòa | Hòa hợp, rõ, đủ tương phản |
| Dính với con thú | Thú như dán vào | Màn hình như nhà của nó |
| Chuyển cảnh | Cắt cụt | Biết thứ này từ đâu tới, đi về đâu |
| Trạng thái trống, lỗi, chờ | Bỏ mặc | Vẫn đẹp và chỉ được đường ra |
| Một tay dùng được | Nút ở góc khó với | Ngón cái tới hết |
| Chữ lớn, nền tối | Vỡ | Vẫn đẹp |
| Khác biệt | App nào cũng thế | Nhớ được sau một lần nhìn |

**Đạt khi:** từ 17/20, không dòng nào 0, và khi đặt cạnh ba app tốt nhất trong bảng gu, người chấm không xếp mình cuối.

## 4. Khi điểm đứng yên

- Ba vòng không tăng: bỏ phương án đang giữ, phác lại từ ý khác, đổi họ model của người làm.
- Người chấm cho điểm cao mà nhìn vẫn thấy chán: tin mắt, chấm lại bằng cách đặt cạnh app mẫu.
- Hết ý: quay lại tìm gu với từ khóa khác.
- Không dừng vì "đủ rồi". Hết giờ trong đề thì ghi điểm hiện tại, mở task vòng tiếp, và nói rõ **chưa đạt**.

## 5. Nền tảng phải đúng

Nút tối thiểu 48 dp. Có mô tả cho TalkBack. Tương phản chữ từ 4,5:1. Không chỉ dùng màu để báo trạng thái. Tôn trọng chế độ giảm chuyển động. Back đóng bàn phím, rồi bảng, rồi về app cũ. Đẹp mà thiếu những thứ này thì vẫn chưa đạt.

## 6. Trả bài

Báo cáo kèm: ảnh trước và sau, bảng điểm từng vòng, phương án bị loại và lý do. Ảnh nằm ở `_bang-chung/giao-dien/<mã>/`. Gửi chủ tối đa ba ảnh hoặc một clip.
