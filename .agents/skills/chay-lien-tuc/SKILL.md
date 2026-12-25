---
name: chay-lien-tuc
description: Dùng khi có worker vừa xong, khi có chỗ trống, khi hàng chờ kiểm đầy, khi cả đội kẹt, trước khi chủ đi ngủ hay rời máy, hoặc khi nghe "chạy 24/7", "chạy qua đêm", "sao rảnh vậy", "tăng tốc".
---
# Giữ đội chạy liên tục

Agent không biết mệt, nên thứ lãng phí nhất là **chỗ trống không ai lấp** và **bài xong không ai kiểm**. Việc của Master là giữ hai thứ đó gần bằng không.

## Vòng lặp mỗi lần tỉnh dậy

Làm đúng thứ tự này. Việc gần xong đi trước, việc mới đi sau, vì bài nằm chờ thì chưa có giá trị gì.

1. **Lấy bài xong.** `plan_status` hoặc `worker_status` một lần. Đọc danh sách file đổi và mã thoát.
2. **Giao kiểm ngay** bài vừa xong, người kiểm khác họ.
3. **Gom** bài đã `pass`. Đủ 3–5 bài thì `gom-pr`.
4. **Gỡ kẹt** bài bị chặn, theo bảng bên dưới.
5. **Lấp chỗ trống** từ `docs/KE_HOACH.md`. Hết task sẵn sàng thì viết đề mới. Vẫn trống thì lấy từ "Kho việc nền".
6. **Dọn** worktree đã lấy bài: `python3 ops/wt.py gc --apply`.
7. Cập nhật `STATE.md`, hẹn lần tỉnh sau.

## Giữ bao nhiêu việc

| Hàng | Giữ ở mức | Vì sao |
|---|---|---|
| Đề sẵn sàng chưa giao | ít nhất 6 | Có chỗ trống là giao được liền |
| Đang viết | theo RAM và người kiểm | Xem dưới |
| Chờ kiểm | tối đa 4 | Quá 4 thì ngừng giao viết, dồn hết sang kiểm |
| Đã `pass` chờ gom | tối đa 5 | Để lâu thì lệch nền, ghép khổ |

**RAM của PC là trần thật.** Trước khi giao thêm việc có build: `free -g`. Còn dưới 6 GB `available` thì chỉ giao việc không build, hoặc đẩy sang Dot. Khởi điểm: 3 build Gradle và 1 máy ảo cùng lúc, đo rồi chỉnh trong `NHAN_SU.md`.

**Trộn loại việc** để không ai giành nhau: vài task build Android, vài task `core/` thuần JVM, vài task tìm nguồn, vài task vẽ và chấm giao diện, vài bài kiểm.

## Chạy qua đêm

Trước khi chủ rời máy:

1. Gom một kế hoạch 8–15 task có thứ tự, `write_set` không trùng, mỗi task có `check` và `max_minutes`. `validate_plan` hết lỗi rồi `start_plan`. Xem trước mục "Sức chứa" trong `NHAN_SU.md`: kế hoạch có trần số người viết, thấy bài nằm chờ vì `Plan writer limit` thì giao lẻ phần không phụ thuộc bằng `dispatch_worker`.
2. Trong kế hoạch có sẵn các nút kiểm khác họ, để sáng ra không dồn đống.
3. Chèn việc không phụ thuộc gì (tìm nguồn, thêm ca kiểm, trau chuốt) để một nhánh hỏng thì chỗ khác vẫn chạy.
4. Giao mỗi Dot một hàng 2–3 việc nối tiếp, chủ chỉ dán một lần.
5. PC không được ngủ: `systemd-inhibit --what=sleep --why="PhoneAgent" sleep 8h` chạy nền, hoặc công cụ giữ máy thức của ứng dụng.
6. Hẹn tự tỉnh. Có kế hoạch của kernel đang chạy thì 20–30 phút một lần là đủ.
7. Nói chủ: đêm nay chạy gì, sáng sẽ thấy gì, có gì cần chủ không.

Sáng ra báo: xong mấy, hỏng mấy và vì sao, xem được gì (ảnh, clip), đang chờ chủ gì.

## Gỡ kẹt

| Thấy | Làm |
|---|---|
| Worker quá `max_minutes` | Xem 40 dòng cuối. Đang tiến thì giao lại phần còn thiếu với thời gian dài hơn. Đang xoay vòng thì cắt nhỏ |
| `check` đỏ hai lần | Đọc lại đề. Đổi họ model, hoặc `tim-co-san` |
| Hết hạn mức một tài khoản | Đổi `profile`. Cả năm Codex cạn thì dồn cho Sonnet, Helium, Dot |
| Antigravity cạn | Để Sonnet và Codex kiểm chéo nhau, dời việc giao diện vài giờ |
| Hai nhánh đụng file | Bài `pass` trước vào trước. Bài sau tự ghép lại rồi chạy `check` |
| PC chậm, RAM cạn | Dừng máy ảo mình bật, giảm build, đẩy việc sang Dot |
| Kẹt thứ chỉ chủ gỡ được | Ghi vào "Đang chờ chủ", làm việc khác. Không ngồi chờ |

## Không nhầm bận với tiến

- Không bịa việc để lấp chỗ. Mỗi task trả lời được: người dùng thấy gì khác, hoặc rủi ro nào giảm.
- Không để ba người làm cùng một thứ, trừ khi cố ý so phương án.
- Mỗi ngày mở app chạy thật ít nhất một lần từ nhánh gom, quay 30 giây gửi chủ. Hàng trăm test xanh không thay được cái nhìn đó.
