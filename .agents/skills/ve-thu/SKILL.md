---
name: ve-thu
description: Dùng cho mọi việc về hình dáng, biểu cảm, rig, động tác, đạo cụ và renderer của rồng mây, hoặc khi nghe "vẽ thú", "thú chưa có hồn", "chuyển động cứng", "thêm động tác", "Rive hay Canvas", "nhìn không ra nó đang làm gì".
---
# Vẽ và cho thú sống

Thú là lý do người ta giữ app. Mọi tính năng khác có thể ngang app khác, riêng con rồng phải khiến người ta muốn khoe. Phần này **không có "tạm được"**.

## Nó là ai

Rồng mây nhỏ, thích lượm nhặt thứ chủ hay bỏ qua. Tò mò, hơi vụng khi đáp đất, rất nghiêm túc khi giữ lời hẹn. Mỗi động tác phải lộ ra ít nhất một nét đó. Động tác đúng kỹ thuật mà con thú nào làm cũng vậy thì chưa đạt.

Thân kem `#FFFAF0`, sừng xanh ngọc `#146662`, má đào `#FFAE9B`, chuông vàng `#FFCB48`, nét tối `#303344`. Khăn đổi màu theo chủ. Đuôi hình lá và hai tai là dấu nhận diện, giữ rõ ở cỡ nhỏ.

Đọc mục 3 của đặc tả (dòng 97–147) và các mục 4 về chuyển động trước khi vẽ lần đầu.

## 1. Bóng trước, chi tiết sau

1. Vẽ **bóng đen đặc** ở 40 dp. Người lạ có nhìn ra một con rồng nhỏ đang ôm mép không? Chưa thì chưa vẽ tiếp.
2. Mỗi trạng thái một bóng khác nhau: ngủ, đậu, nghe, nghĩ, làm việc, xong, lỗi, chạy, bị bắt, chơi. Đặt cạnh nhau, che màu, phải phân biệt được.
3. Rồi mới thêm màu, mắt, khăn. Ở 40 dp bỏ vảy, hạt, nét mảnh. Bản lớn mới thêm.
4. Thử trên nền trắng, đen, ảnh rối, trang chữ, video. Cần viền hay bóng mềm thì thêm ở đây.

Luôn làm **hai hoặc ba phương án khác hẳn nhau** rồi mới chọn. Một phương án duy nhất thì không biết nó đẹp so với cái gì.

## 2. Chuyển động có trọng lượng

| Nguyên tắc | Ở con rồng này |
|---|---|
| Lấy đà | Hạ trọng tâm trước khi nhảy, phồng má trước khi phun lửa |
| Trễ theo | Tai, khăn, đuôi đến sau thân 2–4 khung, mỗi thứ một nhịp |
| Nén và giãn | Đáp đất thì bẹp một chút rồi bật lại, giữ thể tích |
| Đi theo cung | Đầu và đuôi vẽ đường cong, không trượt thẳng |
| Vào ra mềm | Không gì khởi động hay dừng đột ngột, trừ khi hắt xì |
| Lệch nhịp | Chớp mắt không trùng nhịp thở. Hai tai không giật cùng lúc |
| Mắt đi trước | Nhìn rồi mới quay đầu, quay đầu rồi mới xoay thân |
| Bất ngờ nhỏ | Mỗi động tác dài có một chi tiết vụng về dễ thương |

Phần theo quán tính (đuôi, tai, khăn) nên dùng lò xo tính theo thời gian thật, không vẽ cứng từng khung. Bị bắt giữa đường thì lò xo tự nối, không bị giật.

## 3. Ngắt được ở mọi khung

Người chơi chạm lúc nào thú cũng phải phản ứng ngay. Mỗi động tác khai: ngắt được từ khung nào, trộn sang tư thế nào, bao lâu. Bảng ưu tiên: dừng và riêng tư → chạm trực tiếp → phản hồi việc → bất ngờ → tự chơi. Đã thu gọn thì không diễn nốt.

Renderer chỉ nhận trạng thái: tư thế, hướng, pha, màu khăn, đạo cụ. Nó **không** tự kết luận việc đã xong. Thú chỉ mừng khi có kết quả thật.

## 4. Chọn cách vẽ

So **ba đường** bằng cùng một cảnh 15 giây, theo đề T-011. Chưa chốt thì viết phần trạng thái và lò xo độc lập với renderer để đổi được.

- **Rive:** dụng cụ dòng lệnh có bản Linux, tạo và build cục bộ không cần đăng nhập (theo tài liệu, chưa cài thử). Giữ file nguồn sửa được cạnh file đã build.
- **Canvas:** toàn quyền, nhẹ, không phụ thuộc. Đường và màu để thành dữ liệu, không rải hằng số trong mã vẽ. Không tạo đối tượng trong hàm vẽ.
- **Dải khung (sprite):** sinh hình bằng model ảnh rồi cắt thành dải khung. Có sẵn quy trình và script ở `tham-khao/skill-ngoai/hatch-pet/` (Apache-2.0): giữ nhân vật đồng nhất, tách nền, bảng xem khung, bảng chấm. Đẹp nhanh, nhưng khăn đổi màu, ngắt giữa chừng và dung lượng là chỗ phải thử kỹ. Có thể trộn: hình từng bộ phận sinh bằng model, khớp nối bằng lò xo.
- Nền khóa dùng bản tĩnh hoặc rất ít chuyển động của cùng con thú, không phải con khác.

## 5. Vòng trau chuốt

Mỗi vòng:

1. Quay clip ở **cỡ thật và tốc độ thật**, thêm một bản chậm 4 lần để soi nối khung.
2. Xuất dải khung (`ffmpeg -i clip.mp4 -vf "fps=12,scale=160:-1,tile=8x4" dai.png`) để thấy cung chuyển động trong một ảnh.
3. Tự chấm bảng dưới, mỗi dòng 0–2.
4. Sửa **hai dòng thấp nhất**, không sửa lan man.
5. Quay lại từ đầu.

| Chấm | 0 | 2 |
|---|---|---|
| Nhận ra ở 40 dp | Không rõ con gì | Nhìn thoáng là biết |
| Đọc được trạng thái khi tắt tiếng | Phải đoán | Gọi đúng ngay |
| Có trọng lượng | Trượt như giấy | Tin là nó có da có thịt |
| Có tính cách | Con nào cũng vậy | Chỉ con này mới thế |
| Ngắt mượt | Giật | Không thấy chỗ nối |
| Hợp mọi nền | Chìm hoặc chói | Rõ mà không cản mắt |
| Muốn xem lại | Không | Có |

**Đạt khi:** tổng từ 12/14, không dòng nào 0, và người xem mù qua được bài dưới.

**Loại ngay, khỏi chấm:** cục tròn mềm với nụ cười có sẵn, phụ kiện dán lên một con thú chung chung, tư thế chỉ đổi mỗi một tay, màu bệt không có hướng sáng, nét biến mất ở cỡ nhỏ, nảy đều đều không nghỉ, khung đầu và cuối của vòng lặp bị giật, con thú đổi tỉ lệ giữa các động tác.

**Sửa phạm vi nhỏ nhất trước:** một khung hỏng thì sửa khung đó, rồi mới tới cả động tác, chỉ vẽ lại toàn bộ khi nhân vật sai từ gốc.

## 6. Người xem mù

Gửi clip **tắt tiếng, cỡ thật**, không kèm tên dự án hay giải thích, cho một chat Neon mới (chủ dán) hoặc `consult_model` với một model chưa tham gia vẽ. Hỏi đúng hai câu: "Con này đang làm gì?" và "Nó đang cảm thấy gì?". Ít nhất 5 lượt cho mỗi trạng thái chính, gọi đúng từ 4 lượt.

Sai thì sửa **dáng**, không thêm chữ hay hiệu ứng để giải thích.

Cuối mỗi đợt gửi chủ một clip dài 20–30 giây. Máy đoán được trạng thái, nhưng có thương hay không thì chỉ người mới biết.

## Khi kẹt

Ba vòng mà điểm không nhúc nhích: đừng chỉnh tiếp cái cũ. Làm phương án mới từ bóng, hoặc đổi người vẽ sang họ model khác, hoặc quay lại `docs/gu/` tìm mẫu. **Không** báo xong.
