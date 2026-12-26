# Đang ở đâu

Master sửa file này mỗi khi gom một đợt. Giữ dưới 60 dòng. Lịch sử nằm trong git.

- **Cập nhật:** 26/12/2026, 23:30. **ĐANG TẠM NGỪNG** theo lời chủ, chủ sẽ refactor, xóa bỏ và làm lại. Không giao việc mới
- **Phần quan trọng đã gom vào `gom/A-01`:** xem [docs/TIEN_DO.md](docs/TIEN_DO.md). App lấy bản `0492109`, lõi `ef2fd84`, rồng 3D `e31117a` và `95c8c78`. Bảng dưới là trạng thái lúc 20:10, chỗ nào ghi "chưa gộp" thì nay đã gom
- **Mốc đang mở:** A. Đợt nền đã vào `main` ngày 26/12 (PR 1)
- **Mốc đã duyệt:** A, B, C
- **Nhánh gom đang mở:** `gom/A-01`
- **Máy thử:** `Pixel6_API35` chỉ đọc. Hồ sơ `redmi` tốn 7,6 GB, `yeu` 3,9 GB. **Chỉ một máy một lúc** khi đang build hoặc khi dự án khác của chủ chạy: 15:57 ngày 26/12 PC đã hết RAM. Chưa có máy thật

## Đang làm

| Mã | Việc | Người viết | Người kiểm | Trạng thái |
|---|---|---|---|---|
| T-009 | Bộ nạp harness cho Dot | Claude | Codex | đạt ở `872b7d0`. Phần nối tiếp sang máy mới: **block**, hai lỗi, `tasks/ket-qua/T-009-noi-tiep.kiem.md`. Có câu dán để tránh, Dot đang chạy không bị ảnh hưởng. Đề T-037: **đạt** |
| T-010, T-016 | Nguồn thú nổi, bảng gu | Gemini | Codex | **đạt**, đã gom |
| T-021 | Sáu hợp đồng chung | Codex | Gemini | **đạt**, đã gom |
| T-020, T-030 | Khung app, thú nổi | Codex, Sonnet | Gemini | **đạt cả hai**. Thêm bản nhỏ cho máy yếu ở `56af00c`: 15/15 ca trên cả hai hồ sơ, phần thêm chưa kiểm chéo |
| T-022 | Danh mục kỹ năng, cổng quyền | Codex | Gemini, Sonnet | **đạt** |
| T-038 | Ba con 3D A, B, C | — | Chủ | **chủ loại cả ba**: "nhìn như móc khóa". Giữ xưởng mã và bộ so sánh `art/so-sanh`, đã gộp vào nhánh T-038 |
| Vẽ rồng | Bộ ảnh rồng con, `art/phac-thao/DUYET.md` | Phiên phụ `ve-rong` | Chủ | **chủ duyệt cả bộ** 13:24, đã ghép vào nhánh T-038 |
| T-043 | Từ tranh ra khối 3D thô, GPU của PC | Sonnet | Codex | **xong**, `art/khoi-tho/`, đã ghép vào nhánh T-038. Dáng ngồi khớp tranh 91%. Chưa kiểm chéo |
| T-046 | Chiếu tranh lên khối: mắt, da, màu | Sonnet | chưa | xong, `task/T-043-tranh-ra-khoi` @ `e31117a`, rất giống tranh. Bản cuối chưa ghép vào nhánh T-038 |
| T-039 | Lưới sạch, xương, dáng cho rồng con | Codex | chưa | nộp, `betterapp/worker-task-aa47178c` @ `95c8c78`, chưa gộp. 41 xương, 24.086 tam giác, 25 vòng. Cử động được, nhưng da xám hơn tranh, dáng ngồi và bám mép còn lệch |
| T-029 | Kho lưu trên máy | Codex | Sonnet | **đạt**, đã ở nhánh T-020. Bốn điểm NÊN trong `tasks/ket-qua/T-029.kiem.md` phải xử **trước khi** nối kho vào cổng quyền |
| T-041 | Sửa phần nối tiếp của harness | Codex, `task-823917d7` | Gemini | đã nộp, 64 test đạt. Chưa gộp, chưa kiểm chéo |
| T-042 | Lõi một lượt trò chuyện | Codex | Sonnet | **đạt** ở `506fd1d`, đã ở nhánh T-020 |
| T-045 | Đường chạy bốn cạnh | Codex | Sonnet | **đạt**, đã gộp vào nhánh T-020. Thay đường chạy tạm trong app sau bản đầu của T-052 |
| T-044 | Nối kho lưu vào cổng quyền và lõi lượt | Codex | chưa kiểm lại | sửa xong hai điểm chặn, `betterapp/worker-task-d9eb83c0` @ `ef2fd84`, `make test` thoát 0, 780 lần giết tiến trình sạch. Chưa gộp |
| **T-052** | Thú thành món trang trí sống trong app thật | Sonnet | chưa | dừng giữa chừng. Bản chạy được cuối: `0492109` (15/15 ca, bản gọn). Bản dở chưa thử: `8fefd55`. Màn Tổ đẹp; thú ngoài màn chính còn chìm, che nút |
| Dot 1 | T-012 (V8c, sắp nộp) → T-054 → T-025 → T-026 | Dot, trực hộp thư | — | vẫn tự chạy trên cloud |
| Dot 2 | T-013 **đã nộp 19:21, chưa nhận** → T-053 (V0c) → T-027 → T-028 | Dot, trực hộp thư | — | vẫn tự chạy |
| Dot 3 | T-050 (V3, lượt lặp thứ hai) → T-014 → T-036 | Dot, trực hộp thư | — | vẫn tự chạy |
| Dot 4 | T-051 (V6c) → T-035 → T-037 | Dot, trực hộp thư | — | vẫn tự chạy |
| Dot PC (cloud) | T-034 (V6, lượt ba) → T-055 → T-015 | Dot, trực hộp thư | — | vẫn tự chạy |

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
