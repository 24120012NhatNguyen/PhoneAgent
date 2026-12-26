# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 10:00
- **Mốc đang mở:** A. Đợt nền đã vào `main` ngày 26/12 (PR 1)
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/A-01`
- **Máy thử:** một máy ảo `Pixel6_API35`, bật chỉ đọc qua `ops/may_ao.sh`. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-009 | Bộ nạp harness cho Dot, bản chi tiết có lệnh `tiep` | Codex `gpt-05` | Neon | đang viết, kernel `task-814be622`, nhánh `task/T-009-harness-chi-tiet` |
| T-010 | Nguồn nền thú nổi, có clip | Helium | Codex | đang chạy, `task-1ee6cc9a` |
| T-016 | Bảng gu và ba hướng hình | Neon | Codex | đang chạy, `task-10827955` |
| T-021 | Sáu hợp đồng chung | Codex `gpt-02` | Neon | vừa giao |
| 12 đề cho bốn Dot | Bảng "Hàng việc của bốn Dot" trong [KE_HOACH](docs/KE_HOACH.md) | Dot 1–4 | Neon, Sonnet | đề xong, chờ T-009 để đóng gói |

## Tiếp theo

Đợt A0 trong [docs/KE_HOACH.md](docs/KE_HOACH.md): bảy task tìm cái có sẵn, chạy hết cùng lúc.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Hỏi máy Dot 1, 3, 4 (Dot 2 đã trả lời). Không gấp.
- Mua máy Android cũ, tốt nhất trước 02/01.
