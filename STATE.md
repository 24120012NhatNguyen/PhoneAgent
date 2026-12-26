# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 10:55
- **Mốc đang mở:** A. Đợt nền đã vào `main` ngày 26/12 (PR 1)
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/A-01`
- **Máy thử:** một máy ảo `Pixel6_API35`, bật chỉ đọc qua `ops/may_ao.sh`. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-009 | Bộ nạp harness cho Dot, một lệnh `tiep` | Claude | Codex | **đạt** ở `872b7d0`, đã gom. Phần nối tiếp sang máy mới và đề T-037 bản cuối **chưa kiểm chéo** |
| T-010, T-016 | Nguồn thú nổi, bảng gu | Gemini | Codex | **đạt**, đã gom |
| T-021 | Sáu hợp đồng chung | Codex | Gemini | **đạt**, đã gom |
| T-020 | Khung app và khung lõi | Codex `gpt-05` | Gemini, chạy máy ảo | đang sửa bản debug `task-feb1d5a6`, nhánh `task/T-020-khung-app` |
| T-022 | Danh mục kỹ năng, cổng quyền | Codex `gpt-02` | Gemini | đang làm `task-810a15cf` |
| T-038 | Dựng thử thú 3D, nhánh `task/T-038-thu-3d` | A xong, B Neon `task-a3ea8dba`, C Codex `gpt-03` theo hướng mới | Người xem mù, chủ | C là hướng chủ chọn: chất rồng như thú cưng |
| Dot 1 | T-012 → T-025 → T-026 | Dot | Gemini | gói mới sẵn, chờ chủ đưa lên Drive |
| Dot 2 | T-013 → T-027 → T-028 | Dot | Gemini | như trên |
| Dot 3 | T-023 → T-014 → T-036 | Dot | Gemini | như trên |
| Dot 4 | T-037 (thú 3D) → T-035 | Dot | Gemini | như trên |
| Dot PC (cloud) | T-034 → T-015 | Dot | Gemini | như trên |

## Tiếp theo

1. T-038 bản C xong thì gửi chủ xem, rồi giao T-011 (so bốn cách vẽ trên máy ảo) bằng con đó.
2. T-020 nộp lại thì giao Gemini chạy trên máy ảo, đạt thì gom. T-022 nộp thì giao Gemini kiểm. Rồi viết đề T-030 (thú nổi).
3. Nhận bài Dot bằng `ops/nhan_dot.sh`, giao Gemini kiểm.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Đưa gói cho **năm Dot**: `_trao-doi/di/`, mỗi Dot một file zip và một file prompt. Gói tên có `_cu` là bản cũ, giữ để nhận bài nếu Dot đã lỡ chạy.
- Trí nhớ Dot: đã xin 3 ngày, cần nhất cho Dot 4.
- Xem ba phác `docs/gu/huong-1..3.svg` và hai con 3D khi có.
- Mua máy Android cũ, tốt nhất trước 02/01.
