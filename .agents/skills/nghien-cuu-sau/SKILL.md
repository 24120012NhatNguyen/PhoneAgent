---
name: nghien-cuu-sau
description: Dùng khi một câu hỏi của PhoneAgent cần tra rộng nhiều nguồn rồi chốt, như tìm công nghệ mới, so nhiều hướng làm, tìm nguồn skill hay thư viện, tìm gu người dùng, hoặc khi nghe "deep research", "nghiên cứu giúp", "tìm xem có gì mới", "giao Dot đi tìm", "đưa tôi prompt để tìm".
---
# Nghiên cứu sâu, giao cho Dot chạy nhiều vòng

Một phiên đi tìm một lượt chỉ ra thứ ai cũng thấy. Một Dot có sáu subagent, chạy qua nhiều vòng, soi bài nhau và chạy thử, cho ra kết quả khác hẳn. Lần đầu làm vậy, ngày 26/12: 114 hồ sơ nguồn, 20 thứ chạy thử thật, bản soi chéo bác được nhiều lời quảng cáo.

Phân biệt: `tim-co-san` là thói quen trước mỗi task, thường chỉ mất chục phút tới một buổi. Skill này dành cho câu hỏi lớn, trả lời xong thì đổi hướng cả một làn việc.

## 1. Chọn người

| Người | Mạnh | Yếu | Giao khi |
|---|---|---|---|
| **Dot**, prompt vòng lặp | Mở repo, đọc mã, chạy thử, soi chéo | Trang mạng xã hội hay chặn | Mặc định |
| **Gemini chat Neon**, Deep Research | Quét web rộng, nhanh | Không chạy được mã, hay tin README | Cần bề rộng, xu hướng, gu |
| **Cả hai, cùng đề** | Hai họ model tìm độc lập. Thứ cả hai cùng nêu thì đáng tin hơn | Chủ dán hai lần | Câu hỏi quyết định hướng đi |
| Codex hoặc Neon qua kernel | Không cần chủ dán | Một người, một lượt | Câu hỏi hẹp |

## 2. Viết đề

Đề quyết định gần hết chất lượng. Đủ bảy mục, thiếu mục nào thì kết quả hỏng đúng ở mục đó:

1. **Dự án**, ba dòng: làm gì, cho ai, điều gì quyết định thành bại. Không nêu tên riêng hay thông tin cá nhân.
2. **Ràng buộc thật:** máy, hạn, công cụ đang dùng.
3. **Đã có**, để không giới thiệu lại. Quên mục này là một nửa kết quả thành thừa.
4. **Các mảng**, đúng sáu mảng không trùng nhau, mỗi con một mảng.
5. **Cách tìm:** nguồn, ngôn ngữ, mốc thời gian, thế nào là bằng chứng.
6. **Loại ngay:** điều kiện gặp là bỏ.
7. **Trả về:** đúng mấy phần, mỗi phần cột gì. Luôn có phần "nên bỏ qua" và "chưa ai làm tốt".

Ví dụ đề tốt đã chạy: `.agents/skills/tu-viet-skill/references/PROMPT_TIM_NGUON.md`.

## 3. Ghép prompt

**Không cần repo** (tra cứu thuần): lấy khuôn vòng lặp ở [references/PROMPT_VONG_LAP.md](references/PROMPT_VONG_LAP.md), dán đề vào cuối. Chủ dán một lần là Dot chạy tới cuối, không hỏi lại. Neon thì chỉ dán phần đề, vì nó không có subagent.

**Cần ghi kết quả vào repo**, hoặc phải đọc mã của mình: tạo task `luong_dot: tim` rồi dùng `goi-dot`.

Khuôn có thể sửa theo câu hỏi, nhưng giữ năm thứ: sáu con làm cùng lúc, soi chéo vòng tròn, chấm độc lập trước khi bàn, chạy thử có mã thoát, và một người khác mở lại nguồn ở vòng cuối.

## 4. Nhận kết quả

Kết quả là **lời của người khác**, chưa phải sự thật:

1. Cất nguyên bản vào `docs/co-san/tho/<nguồn>-<ngày>`.
2. Có hai bản thì lập bảng: cả hai cùng nêu, chỉ một bên nêu, hai bên nói ngược nhau.
3. Giao Codex một task: mở lại link và SHA của thứ định lấy, kiểm giấy phép, chạy thử 5–8 thứ đáng nhất trong thư mục tạm. Đề mẫu: `tasks/T-017.md`.
4. Chốt vào **một** file `docs/co-san/<chủ đề>.md` dưới 150 dòng: lấy gì, SHA nào, dùng cho task nào, bỏ gì và vì sao. Lựa chọn lớn thì thêm ADR.
5. Lấy về thì qua `nang-cap-ma` và ghi `docs/reuse.md`.

## Bẫy đã gặp

- **Máy cloud tự dọn thư mục giữa chừng**, mất cả bảng chung. Khuôn đã có lệnh cất bản sao sau mỗi vòng, đừng bỏ.
- Ngày cập nhật của repo không có nghĩa tính năng đó mới.
- Nhiều nguồn có sao cao gài thu thập dữ liệu, hoặc script tự tải nhị phân. Phải mở script ra đọc.
- Người tìm hay đề nghị cài thật nhiều skill. Mỗi skill tự nạp đều tốn ngữ cảnh của mọi phiên: lấy phần hay làm tài liệu tham khảo, đừng cài.
- Kết quả dài mà không có thứ gì bị loại là kết quả chưa được soi.
