# Kế hoạch hai tuần · 26/12/2026 → 09/01/2027

Ba mốc A, B, C đã được duyệt. Các mốc **gối lên nhau**: làn nào xong phần mốc A của mình thì đi tiếp, không chờ làn khác.

| Mốc | Khoảng ngày | Đạt khi |
|---|---|---|
| **Nền** | 26/12 | Luật, skill, công cụ, CI trên PC đã kiểm chéo |
| **A · Gỡ rủi ro** | 26–29/12 | Trên máy ảo: thú bám mép, hất qua góc, bắt giữa đường, nhắn → lịch thật → thẻ kết quả → phản ứng. Đã chọn renderer và nguồn nền. Hợp đồng v1 chốt |
| **B · Dùng được** | 29/12–03/01 | Đủ [ba điều kiện](san-pham/proposal.md) ở mục 1 đặc tả, trên máy ảo |
| **C · Trau chuốt** | 01–07/01 | Bốn cạnh, kho động tác, khóa nhẹ, gọi rảnh tay, cloud có xác nhận, cử chỉ, tìm ảnh |
| **Bàn giao** | 07–09/01 | Bảng 20 ID điền đủ, video, APK, hướng dẫn thêm kỹ năng |

**Việc phụ thuộc chủ:** đặc tả đòi chủ dùng thật bảy ngày. Muốn kịp hạn thì máy Android cũ cần có trước **02/01**. Trước đó mọi mục "Máy" ghi **Chưa thử**, không tính là đạt.

## Tám làn chạy song song

| Làn | Phụ trách phần | Module chính | Người viết hợp | Người kiểm |
|---|---|---|---|---|
| L1 Tích hợp | Khung app, hợp đồng, ghép luồng | `app/` khung, `core/hop-dong` | Sonnet | Codex |
| L2 Thú | Hình, rig, động tác, renderer | `app/pet` | Neon thiết kế, Helium hoặc Sonnet viết | Codex, và người xem mù |
| L3 Android | Cửa sổ nổi, hình nền, dịch vụ, quyền | `app/surface` | Sonnet, Codex `leader` cho phần khó | Chéo họ |
| L4 Màn hình và trò chơi | Nhận nuôi, tổ, bảng nhanh, tủ, thiệp, quà | `app/ui`, `core/progression` | Neon, Helium | Codex, và người xem mù |
| L5 Âm thanh và AI | ASR, gọi tên, router tiếng Việt, cloud | `core/router`, `app/voice` | Codex | Sonnet |
| L6 Tác vụ | Danh mục kỹ năng, luật quyền, đọc giờ, nhắc, đếm ngược | `core/skill`, `core/time`, `app/alarm` | Dot, Codex | Sonnet |
| L7 Thị giác | Màu, bàn tay, tìm ảnh | `core/color`, `app/vision` | Dot, Codex | Sonnet |
| L8 Kiểm và đo | Kịch bản máy ảo, đo khung hình, RAM, bảng nghiệm thu | `ops/`, `app/androidTest` | Sonnet, Codex | Chéo họ |

Hai làn không cùng sửa một thư mục. Cần đổi hợp đồng chung thì qua L1.

## Dải mã task

`T-001…009` nền · `T-010…039` mốc A · `T-040…079` mốc B · `T-080…129` mốc C · `T-130…` trau chuốt và việc nền.

## Đợt A0 · Tìm cái có sẵn (chạy hết cùng lúc, không phụ thuộc nhau)

| Mã | Xong khi | Làn | Hợp với |
|---|---|---|---|
| T-010 | Có bảng so ít nhất 6 nguồn thú nổi trên Android, 2 nguồn đã build và chạy trên máy ảo, kèm clip hất và bám mép | L3 | Sonnet trên PC |
| T-011 | Cùng một cảnh 15 giây dựng bằng Rive, Canvas và dải khung (sprite), có số khung trễ, RAM, dung lượng, công sửa một biểu cảm | L2 | Neon và Sonnet |
| T-012 | Có bảng so bộ đọc giờ tiếng Việt sẵn có, 200 câu mẫu và đáp án làm test cho `core/time` | L6 | Dot 1 |
| T-013 | Có bảng so ASR và phát hiện câu gọi tiếng Việt chạy trên máy: giấy phép, dung lượng, API, thử được trên x86_64 không | L5 | Dot 2 |
| T-014 | Có bảng so router: luật, bộ phân loại nhỏ, FunctionGemma, Gemma nhỏ. Kèm giao diện chung để thay qua lại | L5 | Dot 3 |
| T-015 | Có bảng so tìm ảnh cục bộ, nhận bàn tay, chọn màu chủ đạo. Phần chọn màu có mã và test | L7 | Dot 4 |
| T-016 | Có bảng gu: ít nhất 40 mẫu thú ảo và app dễ thương từ mạng xã hội, rút ra 10 điều nên theo, 10 điều nên tránh, 3 hướng hình cho rồng mây | L2, L4 | Neon, Gemini chat |

## Hàng việc của năm Dot (soạn 26/12, mỗi Dot làm lần lượt từ trái sang)

Mười ba việc không phụ thuộc nhau và không đụng file của nhau. Đề ở `tasks/`.

| Dot | Hàng việc |
|---|---|
| 1 · Giờ giấc | **T-012** đọc giờ tiếng Việt → **T-025** lõi lịch nhắc và đếm ngược, cho T-031 → **T-026** sống trên máy Xiaomi |
| 2 · Tai và mắt kiểm | **T-013** nhận giọng và câu gọi → **T-027** bộ chụp giao diện không cần máy ảo → **T-028** lõi phiên nghe, cho T-033 |
| 3 · Chuyển động và hiểu lệnh | **T-023** đường chạy bốn cạnh, cho T-030 → **T-014** khung hiểu lệnh → **T-036** lõi gửi cloud có xác nhận |
| 4 · Con thú | **T-037** dựng trọn bộ rồng mây 3D → **T-035** tìm ảnh, nhận bàn tay |
| PC (chạy cloud) · Tính cách | **T-034** lõi tính cách và quà → **T-015** màu khăn, luật đập tay |

## Đợt A1 · Khung và hợp đồng (bắt đầu ngay, không chờ A0 trừ chỗ ghi)

| Mã | Xong khi | Chờ | Làn |
|---|---|---|---|
| T-020 | `core/` và `app/` build được, `:core:test` chạy trên máy không có Android SDK, CI trên PC xanh | T-010 | L1 |
| T-021 | Sáu hợp đồng ở mục 9 đặc tả có kiểu dữ liệu, ví dụ JSON và test, gồm `AppClock` giả | — | L1 |
| T-022 | `SkillRegistry` và `PolicyGate` chạy được với kỹ năng xúc xắc, từ chối mọi dữ liệu sai ở ca EXT01 | T-021 | L6 |
| T-023 | Đường chạy bốn cạnh tính đúng với tai thỏ, bo góc, bàn phím, xoay máy, trên 10.000 cấu hình sinh ngẫu nhiên. Dot 3 làm, không chờ T-021 | — | L3 |
| T-024 | Ba dáng thú ở 40 dp nhận ra được trên nền sáng, tối, ảnh rối. Người xem mù gọi đúng ít nhất 4/5 lần | T-016 | L2 |

## Đợt A2 · Ghép luồng đầu tiên

| Mã | Xong khi | Chờ | Làn |
|---|---|---|---|
| T-030 | Thú bám mép trên app khác, kéo, hất, bắt giữa đường, Back vẫn dùng được hai bên | T-010, 011, 023 | L3 |
| T-031 | Lịch thật: đặt, sửa, hủy, tới hạn đúng một lần, sống qua khởi động lại | T-012, 021 | L6 |
| T-032 | Nhắn một câu → đề xuất → duyệt → lịch thật → thẻ kết quả → thú buộc nơ. Có cả ca thất bại | T-022, 030, 031 | L1 |
| T-033 | Khóa nhẹ, gọi tên, AI trên máy: mỗi cái một bản thử chạy được, ghi rõ giới hạn | T-013, 014 | L3, L5 |

Đề chi tiết cho mốc B và C viết khi A0 có kết quả, vì chọn nguồn nào sẽ đổi cách chia. Khung phạm vi lấy nguyên từ mục 1, 8 và 10 của đặc tả.

## Kho việc nền

Có chỗ trống mà chưa có task sẵn sàng thì lấy từ đây. Vẫn phải có mã task, có người kiểm.

- Vòng trau chuốt hình thú và từng động tác theo `ve-thu`.
- Vòng chấm điểm từng màn hình theo `giao-dien-dep`.
- Thêm ca khó cho bộ đọc giờ, danh mục kỹ năng, đường chạy.
- Đo và giảm RAM, dung lượng APK, thời gian mở app.
- TalkBack, cỡ chữ lớn, chế độ giảm chuyển động.
- Đọc lại mã đã lấy về, bỏ phần thừa, nâng thuật toán theo `nang-cap-ma`.
- Tìm lỗi bằng cách bấm loạn (`monkey`) trên máy ảo.
- Lời thoại của thú: thêm biến thể, bỏ câu nhạt.
