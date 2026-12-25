---
name: bat-dau
description: Dùng ở đầu mọi phiên PhoneAgent, trước khi đọc mã hay trả lời, và khi nghe "vào việc", "tiếp tục", "đang ở đâu rồi", "bạn là Master", "bạn làm T-NNN".
---
# Bắt đầu phiên

Mục tiêu: trong vài phút biết mình là ai, đang ở đâu, làm gì tiếp, mà không đọc thừa.

## 1. Biết mình là ai

| Dấu hiệu | Vai | Đi tiếp |
|---|---|---|
| Prompt có mã `T-NNN` và bảo làm | Người viết | `lam-task` |
| Prompt bảo kiểm, review, phản biện `T-NNN` | Người kiểm | `kiem-bai` |
| Prompt bảo tìm nguồn, xem ai làm chưa | Người đi tìm | `tim-co-san` |
| Chủ mở phiên ngay trong thư mục dự án, không nêu mã | Master | Bước 2 |

Người viết và người kiểm bỏ qua phần còn lại của skill này.

## 2. Master đọc theo thứ tự, dừng khi đủ

1. `docs/doi/LOI_DAN.md`: điều chủ đã quyết. Đọc hết, vì hỏi lại điều đã dặn là lỗi khiến chủ mất lòng tin nhanh nhất.
2. `.claude/handoff.md` nếu có: phiên trước dừng ở đâu.
3. `STATE.md`: task nào đang chạy.
4. Chỉ mở `docs/KE_HOACH.md` khi cần giao việc mới.

Chưa đọc đặc tả. Cần mục nào thì `grep -n '^##' docs/san-pham/proposal.md` rồi `sed -n` đúng mục đó.

## 3. Kiểm chỗ đứng

```bash
git config core.hooksPath ops/hooks
git status --short | head; git log --oneline -5; python3 ops/wt.py gc
```

- Worktree nào ghi `GIỮ` là còn bài chưa lấy. Xử lý trước khi giao việc mới.
- Worker còn chạy: `worker_status` một lần. Kế hoạch còn chạy: `plan_status` một lần.
- Thư mục gốc luôn đứng ở `main` hoặc nhánh `gom/…` và sạch. Thấy bẩn mà không phải mình làm thì hỏi, đừng xóa.

## 4. Báo chủ đúng ba câu

Đang ở mốc nào và xong gì. Đang chạy gì. Tôi làm gì tiếp ngay bây giờ. Rồi **làm luôn**, không chờ gật, vì mốc A–C đã duyệt.

Ví dụ: "Mốc A xong 5/12 task, thú đã bám được mép trên máy ảo. Bốn worker đang chạy, hai bài chờ kiểm. Tôi gom ba bài đã đạt rồi giao tiếp phần báo thức."
