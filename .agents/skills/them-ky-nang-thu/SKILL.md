---
name: them-ky-nang-thu
description: Dùng khi thêm, sửa hoặc gỡ một kỹ năng của thú trong app PhoneAgent như nhắc việc, hẹn giờ, đổi khăn, tìm ảnh, khi đụng tới SkillRegistry, PolicyGate, SkillResult, PetCue, hoặc khi nghe "cho nó biết làm…", "thêm tính năng…".
---
# Thêm một kỹ năng cho thú

Phân biệt: đây là kỹ năng **trong app** cho người dùng. Skill cho agent thì xem `tu-viet-skill`.

Một kỹ năng tốt có hai mặt: làm được một việc thật, và cho con thú một khoảnh khắc riêng. Thiếu mặt nào cũng chưa nên thêm.

## Ranh giới không được mờ

- Model chỉ **đề xuất**. App giữ ID, thời gian, quyền, xác nhận và kết quả.
- Không tin cờ "đã xác nhận", độ tin cậy, hay ID nằm trong đầu ra của model.
- Thú chỉ diễn "xong" sau khi có `SkillResult` thành công. Hoạt ảnh chạy hết không có nghĩa là việc đã xong.
- Chạy lại cùng lượt không tạo việc thứ hai.
- Người dùng luôn có đường làm bằng tay, kể cả khi AI hỏng.

- Chỉ `call` đã qua `PolicyGate` mới được chạy. Kiểm lại quyền, khóa máy và phiên bản **ngay trước** tác dụng phụ.
- Cùng một lượt chỉ có một tác dụng. Hai lượt có chủ ý với câu giống nhau vẫn là hai yêu cầu.
- Sửa hay hủy thì mọi callback của bản cũ hết hiệu lực.
- Chỉ đăng ký mã biên dịch cùng app. Không tải mã chạy từ mạng.

Bốn thành phần `IntentRouter`, `PolicyGate`, `SkillExecutor`, `PetDirector` mô tả ở `docs/san-pham/proposal.md` dòng 278–288.

## Các bước

1. **Một câu khoảnh khắc.** "Chủ nói …, thú …, chủ thấy …". Không viết ra được thì dừng.
2. **Khai báo** `SkillDefinition` trong `core/`:

| Trường | Nghĩ kỹ điều gì |
|---|---|
| `id`, `version` | ID ổn định mãi. Đổi nghĩa tham số thì tăng version |
| Schema tham số | Đóng, từ chối trường lạ. Giới hạn rõ: nhỏ nhất, lớn nhất, rỗng |
| Quyền | Xin đúng lúc dùng. Từ chối thì còn làm được gì |
| Rủi ro | Tra bảng "Mức tự chủ theo rủi ro" ở mục 7 đặc tả, cho cả hai cột nhắn và rảnh tay |
| Điều kiện hiện, điều kiện mở khóa | Mở khóa chỉ dành cho trò và trang bị, không khóa việc có ích |
| Câu mẫu tiếng Việt | Ít nhất 8: có dấu, không dấu, nói tắt, chen tiếng Anh, và 3 câu **trông giống mà không phải** |
| Phản ứng | `PetCue` cho: bắt đầu, đang làm, xong, lỗi, bị hủy |

3. **Viết handler** trả `SkillResult`: `succeeded`, `handed_off`, `needs_input`, `needs_consent`, `failed`, `cancelled`, `unknown`. Chuyển cho app khác thì là `handed_off`, không phải xong. Không rõ kết quả thì `unknown` rồi đối soát, không thử lại mù.
4. **Test trong `core/`** với đồng hồ và ngẫu nhiên giả:
   - đúng, thiếu tham số, tham số ngoài biên, trường lạ, version lạ;
   - gọi hai lần cùng ID lượt, chỉ một tác dụng;
   - hủy giữa chừng; quyền bị thu ngay trước khi chạy; máy bị khóa;
   - ba câu "trông giống mà không phải" không kích hoạt;
   - ID trùng khi đăng ký bị từ chối, JSON hỏng, ID lạ, cờ xác nhận giả bị từ chối;
   - việc đang chạy tra được theo ID, không gửi lần hai;
   - **rảnh tay**, theo đặc tả dòng 362–377: chỉ hẹn giờ 1 giây tới 15 phút, rõ thời lượng, không lặp, đủ quyền, không có hẹn giờ khác thì mới chạy thẳng. Lời nhắc luôn cần một chạm duyệt. Hủy bằng giọng chỉ hủy đúng hẹn giờ vừa tạo trong phiên.
5. **Nối vào app:** thẻ kết quả có hành động tiếp theo, nút làm tay, đường gỡ.
6. **Phản ứng của thú** theo `ve-thu`. Có bản cho chế độ Gọn và bản giảm chuyển động.
7. **Chứng minh gỡ được:** bỏ đăng ký, build và test vẫn xanh. Phải thêm nhánh `if` theo tên kỹ năng ở router, màn hình chính, renderer hoặc lớp lưu trữ thì thiết kế đang sai, báo làn L1 (Tích hợp).

## Mẫu nhỏ nhất: xúc xắc

`pet.roll_dice`, tham số `sides` là số nguyên 2–20, câu "tung xúc xắc sáu mặt", nguồn ngẫu nhiên đưa từ ngoài, thú lăn một vòng. Chỉ có trong bản thử. Dùng làm khuôn khi thêm kỹ năng thật. Từ chối `sides: 0`, gọi đúng một lần, gỡ ra không ảnh hưởng gì.

## Những thứ mặc định tắt

Gửi tin, mua hàng, xóa dữ liệu, công khai, điều khiển tài khoản. Không dùng quyền trợ năng hay đọc màn hình app khác để làm hộ. Muốn thêm loại này phải hỏi chủ.
