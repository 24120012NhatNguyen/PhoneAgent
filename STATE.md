# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 11:47
- **Mốc đang mở:** A. Đợt nền đã vào `main` ngày 26/12 (PR 1)
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/A-01`
- **Máy thử:** một máy ảo `Pixel6_API35`, bật chỉ đọc qua `ops/may_ao.sh`. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-009 | Bộ nạp harness cho Dot | Claude | Codex | đạt ở `872b7d0`. Phần nối tiếp sang máy mới: **block**, hai lỗi, `tasks/ket-qua/T-009-noi-tiep.kiem.md`. Có câu dán để tránh, Dot đang chạy không bị ảnh hưởng. Đề T-037: **đạt** |
| T-010, T-016 | Nguồn thú nổi, bảng gu | Gemini | Codex | **đạt**, đã gom |
| T-021 | Sáu hợp đồng chung | Codex | Gemini | **đạt**, đã gom |
| T-020 | Khung app và khung lõi | Codex | Gemini | đã gộp. Phiên chính cài và mở thử debug, release trên máy ảo: chạy được, không sập. **Chưa có phiếu kiểm chéo**, Gemini cạn tới 15:15 |
| T-022 | Danh mục kỹ năng, cổng quyền | Codex | Gemini | đã gộp vào nhánh T-020, **chưa kiểm chéo**, chờ 15:15 |
| T-038 | Ba con 3D A, B, C | — | Chủ | **chủ loại cả ba**: "nhìn như móc khóa". Bản C dừng. Giữ xưởng mã và bộ so sánh `task-2a3fd577` |
| Vẽ rồng | Tranh rồng đen, trắng cho chủ duyệt, `art/phac-thao/` | Phiên phụ `ve-rong` | Chủ | đang vẽ vòng 1 |
| T-039 | Dựng 3D con đã duyệt | chưa giao | Gemini | **khóa** tới khi chủ ưng tranh |
| T-029 | Kho lưu trên máy | Codex, `task-f75146e6` | Gemini | đã nộp, 14 test đạt, 909 điểm cắt. Chưa gộp, chưa kiểm chéo |
| T-041 | Sửa phần nối tiếp của harness | Codex `gpt-02` | Gemini | đang làm |
| T-030 | Thú nổi, bám mép, hất, bắt | Codex `gpt-01`, `task-833e27aa` | Gemini, chạy máy ảo | đang làm, dùng tạm hình con A |
| Dot 1 | T-012 → T-025 → T-026 | Dot | Gemini | đang chạy, có bản cất tới 11:40, chưa nộp |
| Dot 2 | T-013 → T-027 → T-028 | Dot | Gemini | như trên |
| Dot 3 | T-023 → T-014 → T-036 | Dot | Gemini | như trên |
| Dot 4 | T-035 → T-037 (thú 3D) | Dot | Gemini | chủ đã dán câu chuyển việc trưa 26/12: cất T-037, làm T-035 trước. T-037 chờ tranh chủ duyệt, **không nhận** bài T-037 theo dáng cũ |
| Dot PC (cloud) | T-034 → T-015 | Dot | Gemini | như trên |

## Tiếp theo

1. Chủ ưng tranh ở phiên `ve-rong` → viết lại T-039 theo ảnh duyệt, giao hai đường nền và tạc, rồi T-011, rồi Dot 4 làm lại T-037.
2. 15:19 Gemini có lại hạn mức: kiểm T-020 và T-022, rồi T-029, T-030. Tuần của Gemini còn ít tới 12:02 ngày 27/12, ưu tiên T-022.
3. T-030 nộp thì phiên chính chạy `ops/tests/test_thu_noi.sh` trên máy ảo và quay clip gửi chủ.
4. Nhận bài Dot bằng `ops/nhan_dot.sh`, giao Gemini kiểm.
5. T-041 sửa hai lỗi nối tiếp của harness, Codex `gpt-02`, Gemini kiểm. Xong mới đóng gói Dot đợt sau.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Trí nhớ Dot: đã xin 3 ngày, cần nhất cho Dot 4.
- Duyệt tranh rồng ở phiên phụ.
- Mua máy Android cũ, tốt nhất trước 02/01.
