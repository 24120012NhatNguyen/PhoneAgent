---
name: goi-dot
description: Dùng khi muốn giao việc cho Dot 1, 2, 3, 4 hoặc Dot PC, khi soạn gói và prompt cho chủ dán, khi chủ gửi về file bundle, hoặc khi nghe "Dot xong rồi", "Dot rảnh", "giao Dot".
---
# Làm việc với Dot

Mỗi Dot là một máy có sáu subagent rất khỏe, hạn mức thoải mái. **Dot rảnh là lãng phí.** Nhưng chỉ chủ dán được prompt, nên mỗi lần nhờ chủ phải đáng: một lần dán, nhiều việc.

## Máy của Dot

9 CPU, 9,7 GB RAM, không swap, không GPU, Debian 13. Tải được qua HTTPS, không SSH, không đẩy GitHub. Cài được mọi thư viện miễn vừa máy. Sáu subagent **chung** 9,7 GB, nên build nặng chỉ chạy từng cái một.

Bên trong: phiên chính yếu hơn, chỉ chuyển lời. Sáu subagent làm việc thật. Vì vậy đề phải nằm trong file, không nằm trong prompt.

## Việc hợp và không hợp

| Hợp | Không hợp |
|---|---|
| `core/` thuần JVM: đọc giờ, danh mục kỹ năng, luật quyền, đường chạy, chọn màu | Cần máy ảo, điện thoại, GPU |
| Port thuật toán sang Rust, có test tương đương | Đề còn mơ hồ |
| `tim-co-san`: sáu người tìm sáu nguồn | Xong trong vài phút |
| Sinh ca kiểm khó, dò sót hàng loạt | Đụng file người khác đang sửa |
| Đọc mã nguồn lớn và viết mô tả hành vi | Nhìn đẹp hay xấu trên màn hình thật |

Hai bài Dot từng bị trả về ở dự án trước vì đề không nói rõ **cái gì Dot không tự kiểm được**. Mục đó là bắt buộc trong đề cho Dot.

## Giao

1. Viết đề theo `giao-viec`, chia sẵn 2–3 phần không trùng file. Đặt `provider: dot`, `kiem_boi: claude`.
2. Rà `.dotbo`: thứ Dot không được thấy đã nằm trong đó chưa. Script chỉ nhận ra thứ giống khóa, **không** biết dữ liệu nào là kín.
3. Đóng gói một hàng 2–3 việc nối tiếp:

```bash
bash ops/goi_dot.sh dot-1 T-012 T-018 T-026
```

   Gói là ảnh chụp **một commit**, không kèm lịch sử, vì gói cả lịch sử thì file đã xóa vẫn đọc lại được.
4. Báo chủ bốn điều, ngắn: việc gì, người dùng được gì, Dot nào, chủ phải làm gì (đính kèm file nào, dán đoạn nào). Đưa **nguyên văn** prompt script in ra.
5. Ghi `STATE.md`: Dot nào đang giữ mã nào.

Nội dung Dot đọc: [references/CHUYEN_VIEC.md](references/CHUYEN_VIEC.md) cho phiên chính của Dot, [references/VAI.md](references/VAI.md) cho sáu subagent. Đổi cách phối hợp thì sửa hai file này.

## Nhận

1. Chủ gửi file, hoặc thấy `XONG.txt` trong thư mục Drive.
2. ```bash
   bash ops/nhan_dot.sh T-012 dot-1 đường/dẫn/T-012.bundle <sha256>
   ```
   Bài vào một worktree riêng, script so danh sách file với `write_set`.
3. Đưa lên nền mới nhất rồi chạy `check`. Bài của Dot làm trên bản cũ, xanh ở máy Dot chưa chắc xanh ở đây.
4. Giao kiểm: Sonnet, hoặc Neon. Codex **không** được vì cùng họ GPT.
5. Bị trả về: viết đề sửa ngắn, kèm lệnh tái hiện, giao **đúng Dot cũ** nếu chat còn mở, không thì giao Codex.

## Dot 4

Làm chung với ba Dot kia. Khi cần người xem "mù", tức người chưa biết gì về dự án, thì dùng chat Gemini Neon mới. Dot đã làm dự án thì không còn mù.

## Dot PC

Vào được PC nhưng mỗi lần chỉ ở một nơi. Chủ ngồi ở PC thì giao việc cần máy ảo hoặc dữ liệu trên PC. Chủ dùng laptop thì coi như một Dot cloud nữa. Quyền ghi và cách dùng GPU **chưa kiểm**: lần đầu cho làm bài thử chỉ đọc trong [references/HOI_MAY.md](references/HOI_MAY.md).

## Drive

Dot 2 và Dot 4 từng tự tải bài lên được. Dot 1 và Dot 3 chưa. Thư mục Drive mới phải được **chủ chia sẻ quyền sửa** trước. Kết nối Drive của Claude từ chối file trên khoảng 5 MB, file chữ thì cần `disableConversionToGoogleType`. Không có Drive thì chủ gửi file tay.
