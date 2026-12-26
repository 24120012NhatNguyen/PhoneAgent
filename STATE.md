# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 15:40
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
| T-020 | Khung app và khung lõi | Codex | Gemini | đã gộp, chạy được trên máy ảo. Giao kiểm cùng T-030 ngay sau T-022 |
| T-022 | Danh mục kỹ năng, cổng quyền | Codex | Gemini | **block** một điểm ở `SkillExecutor.execute`, phiếu `tasks/ket-qua/T-022.kiem.md`. Đang trả lại người viết |
| T-038 | Ba con 3D A, B, C | — | Chủ | **chủ loại cả ba**: "nhìn như móc khóa". Giữ xưởng mã và bộ so sánh `art/so-sanh`, đã gộp vào nhánh T-038 |
| Vẽ rồng | Bộ ảnh rồng con, `art/phac-thao/DUYET.md` | Phiên phụ `ve-rong` | Chủ | **chủ duyệt cả bộ** 13:24, đã ghép vào nhánh T-038 |
| T-043 | Từ tranh ra khối 3D thô, GPU của PC | Sonnet | Codex | **xong**, `art/khoi-tho/`, đã ghép vào nhánh T-038. Dáng ngồi khớp tranh 91%. Chưa kiểm chéo |
| T-046 | Chiếu tranh lên khối: mắt, da, màu | Sonnet, nhánh `task/T-043-tranh-ra-khoi` | Codex | đang làm |
| T-039 | Lưới sạch, xương, dáng cho rồng con | — | Gemini | **lượt đầu bị trả về** (mắt lệch hốc, da xám). Chờ T-046 và ảnh đứng góc 3/4 từ phiên `ve-rong` |
| T-029 | Kho lưu trên máy | Codex | Sonnet | **đạt**, đã ở nhánh T-020. Bốn điểm NÊN trong `tasks/ket-qua/T-029.kiem.md` phải xử **trước khi** nối kho vào cổng quyền |
| T-041 | Sửa phần nối tiếp của harness | Codex, `task-823917d7` | Gemini | đã nộp, 64 test đạt. Chưa gộp, chưa kiểm chéo |
| T-042 | Lõi một lượt trò chuyện | Codex | Sonnet | **đạt** ở `506fd1d`, đã ở nhánh T-020 |
| T-045 | Đường chạy bốn cạnh, làm nốt T-023 | Codex | Sonnet | **block** ba điểm: nhảy tức thì khi chạm lúc đang lướt về mép, mất cú hất khi đổi màn, bò 3 dp/giây. Đang trả lại người viết |
| T-030 | Thú nổi, bám mép, hất, bắt | Codex, Sonnet | Gemini | **chạy tốt trên máy ảo**, ba lượt liền 14/14, đã gộp vào nhánh T-020 ở `53272ac`. Chờ kiểm chéo 15:19. Vẫn mượn hình con A |
| Dot 1 | T-012 → T-025 → T-026 | Dot | Gemini | đang chạy, có bản cất tới 11:40, chưa nộp |
| Dot 2 | T-013 → T-027 → T-028 | Dot | Gemini | như trên |
| Dot 3 | ~~T-023~~ → T-014 → T-036 | Dot | Gemini | chủ đã dán câu chữa máy (tải Gradle từ GitHub) khoảng 15:00. Thấy bản cất T-014 mới trên Drive thì tìm `BUILD SUCCESSFUL` để chắc nó biên dịch thật |
| Dot 4 | T-035 → T-037 (thú 3D) | Dot | Gemini | chủ đã dán câu chuyển việc trưa 26/12: cất T-037, làm T-035 trước. T-037 chờ tranh chủ duyệt, **không nhận** bài T-037 theo dáng cũ |
| Dot PC (cloud) | T-034 → T-015 | Dot | Gemini | như trên |

## Tiếp theo

1. 14:42 giao T-039 cho `gpt-05`. Chủ gật bản tĩnh rồi mới làm động tác, T-011, và soạn gói mới cho Dot 4 làm T-037.
2. 15:19 Gemini có lại hạn mức: kiểm T-020 và T-022, rồi T-029, T-030. Tuần của Gemini còn ít tới 12:02 ngày 27/12, ưu tiên T-022.
3. T-030 nộp lại thì phiên chính chạy `ops/tests/test_thu_noi.sh` trên máy ảo lần nữa.
4. Nhận bài Dot bằng `ops/nhan_dot.sh`, giao Gemini kiểm.
5. T-041 qua kiểm mới đóng gói Dot đợt sau. Lời dặn cần chép vào skill `goi-dot` nằm trong `tasks/ket-qua/T-041.md` của nhánh đó.
6. T-044 nối kho với cổng quyền và lõi lượt, đề đã viết. Giao khi T-022 có phiếu và T-042 sửa xong.

## Nợ nhỏ

- `ops/wt.py gc`: cây đã commit riêng rồi `rebase` bị ghi "mới tạo" nên không tự dọn (điểm 14, `tasks/ket-qua/T-001.kiem.md`). Không mất gì. Sửa khi đụng tới file này lần sau, trong lúc chờ thì `git worktree remove` tay.

## Đang chờ chủ

- Trí nhớ Dot: đã xin 3 ngày, cần nhất cho Dot 4.
- Mua máy Android cũ, tốt nhất trước 02/01.
