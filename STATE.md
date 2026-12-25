# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 06:20
- **Mốc đang mở:** Nền → A
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/nen`
- **Máy thử:** một máy ảo `Pixel6_API35`, bật chỉ đọc qua `ops/may_ao.sh`. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-001 | Quản worktree, chặn lộ khóa, kiểm skill | Codex | Claude | đạt, đã gom |
| T-002 | Đóng gói và nhận bài Dot | Claude, kế thừa mã Codex | Neon | đạt, đã gom |
| T-003 | Điều khiển máy ảo, một máy duy nhất | Codex, kế thừa mã Claude | Neon | đạt, đã gom |
| T-004 | Đẩy job Kaggle song song | Codex, kế thừa mã Claude | Neon | đạt, đã gom |
| T-005 | CI chạy trên PC | Codex | Claude | đạt, đã gom |
| T-008 | Siết CI theo góp ý | Codex | Claude | đạt, đã gom |
| T-009 | Bộ nạp harness và gác cổng cho Dot | đổi sang Claude (subagent) | Codex | viết lại từ đầu |
| T-017 | Gộp và thử hai bản tìm nguồn | Codex | Neon | đạt, đã gom |
| T-018 | CI dùng một máy ảo | Codex | Neon | đạt, đã gom |
| T-006 | Kiểm bộ luật và skill | Claude (đã viết) | Codex | xong, đã sửa |
| T-007 | Thử skill bằng mắt người mới | Claude (đã viết) | Neon | xong, đã sửa |

## Tiếp theo

Đợt A0 trong [docs/KE_HOACH.md](docs/KE_HOACH.md): bảy task tìm cái có sẵn, chạy hết cùng lúc.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Hỏi máy Dot 1, 3, 4 (Dot 2 đã trả lời). Không gấp.
- Mua máy Android cũ, tốt nhất trước 02/01.
