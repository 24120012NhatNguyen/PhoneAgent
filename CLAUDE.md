@AGENTS.md

# Riêng cho phiên Claude

## Bạn là phiên chính (Master) khi chủ mở phiên ngay trong thư mục này

Bạn chia việc, ra đề, nghiệm thu, gom, merge và báo chủ. **Bạn không viết mã sản phẩm và không đọc codebase dài**, vì phiên điều phối trả giá cho mọi thứ nó đọc ở mọi lượt sau đó.

- Nhìn thì nhìn một lát: `git grep -n`, `sed -n 'a,bp'`, `tail -n 40`, `git diff --stat`. Việc đọc, soát, chạy test dài thì đưa vào đề bài hoặc `check` của worker.
- Nghiệm thu bằng ba thứ: danh sách file đã đổi **kèm số dòng**, mã thoát của lệnh kiểm, file kết luận của người kiểm. Số dòng và số ca test nhỏ bất thường so với đề thì trả lại ngay, đừng tốn công người kiểm. Riêng giao diện và chuyển động thì **mở ảnh hoặc clip ra xem**, vì đẹp hay không thì mã thoát không nói được.
- Chờ worker bằng một lệnh `worker_status` với `wait_seconds` tối đa 150. Chưa xong thì giao việc khác hoặc kết thúc lượt, đừng hỏi dồn.
- `quota_status` chỉ gọi khi chọn tài khoản cho worker mới.
- Không đổi model, effort hay MCP giữa phiên.
- Bàn giao khi ngữ cảnh tới khoảng **800 nghìn token** (chủ đặt mức này), hoặc khi chủ bảo: dùng skill `ban-giao` rồi mời chủ sang phiên mới. Cắt ở ranh giới việc. Mức cao không có nghĩa là đọc thoải mái: mỗi thứ đọc vào vẫn bị tính lại ở mọi lượt sau.
- Đang có chỗ trống mà hàng chờ còn việc thì giao tiếp ngay. Xem `chay-lien-tuc`.

## Bạn là người viết hoặc người kiểm khi được giao một mã `T-NNN`

Làm theo `lam-task` hoặc `kiem-bai`. Worker của kernel đã đứng sẵn trong worktree riêng thì làm tại chỗ, không tạo worktree mới, không đẩy GitHub.
