# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 10:30
- **Mốc đang mở:** A. Đợt nền đã vào `main` ngày 26/12 (PR 1)
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/A-01`
- **Máy thử:** một máy ảo `Pixel6_API35`, bật chỉ đọc qua `ops/may_ao.sh`. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-009 | Bộ nạp harness cho Dot, một lệnh `tiep` | Claude | Codex | **đạt** ở `872b7d0`, đã gom |
| T-010, T-016 | Nguồn thú nổi, bảng gu | Gemini | Codex | **đạt**, đã gom |
| T-021 | Sáu hợp đồng chung | Codex | Gemini | đã sửa bảy điểm, đang kiểm lại `task-a327150a`, nhánh `task/T-021-hop-dong` |
| T-020 | Khung app và khung lõi | Codex `gpt-05` | Gemini | đang làm `task-3f881848`, nhánh `task/T-020-khung-app` |
| T-038 | Dựng thử thú 3D, hai bản thi nhau, nhánh `task/T-038-thu-3d` | A Codex `task-a63bb0d1`, B Neon `task-a3ea8dba` | Người xem mù, chủ | bản A đã có hình và ba động tác, đang trau chuốt. Bản B ở vòng 5 |
| Dot 1 | T-012 → T-025 → T-026 | Dot | Gemini | gói sẵn, **chờ chủ dán** |
| Dot 2 | T-013 → T-027 → T-028 | Dot | Gemini | gói sẵn, **chờ chủ dán** |
| Dot 3 | T-023 → T-014 → T-036 | Dot | Gemini | gói sẵn, **chờ chủ dán** |
| Dot 4 | T-037 (thú 3D) → T-034 → T-015 → T-035 | Dot | Gemini | gói sẵn, **chờ chủ dán** |

## Tiếp theo

1. T-038 xong thì ghép clip hai con cho chủ xem, sửa skill `dung-thu-3d` theo điều rút ra, rồi giao T-011 (so bốn cách vẽ trên máy ảo).
2. T-020 xong thì chạy trên máy ảo, rồi giao T-030 (thú nổi) và T-022 (danh mục kỹ năng).
3. Nhận bài Dot bằng `ops/nhan_dot.sh`, giao Gemini kiểm.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Dán gói cho **bốn Dot**: `_trao-doi/di/`, mỗi Dot một file zip và một file prompt.
- Xem ba phác `docs/gu/huong-1..3.svg` và hai con 3D khi có.
- Mua máy Android cũ, tốt nhất trước 02/01.
