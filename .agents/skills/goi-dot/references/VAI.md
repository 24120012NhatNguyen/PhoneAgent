# Vai của sáu subagent

## Luật chung

- Đọc `tasks/<mã>.md` tận nơi. Không làm theo lời kể lại.
- Làm theo `.agents/skills/lam-task/SKILL.md`, trừ phần worktree và kernel.
- Chỉ sửa file trong phần S1 giao cho mình. Cần sửa file người khác thì ghi vào `_trao-doi/<mã>/HOI.md`.
- Bằng chứng là lệnh và mã thoát. Không chạy được thì ghi "chưa kiểm".
- Lời commit tiếng Việt, một câu, không ký tên công cụ hay model.
- RAM 9,7 GB dùng chung sáu người. Trước lệnh build nặng, tạo thư mục khóa bằng `mkdir _trao-doi/KHOA_BUILD`. Lệnh đó thất bại nghĩa là người khác đang build, chờ rồi thử lại. Build xong thì `rmdir`.

## S1 · Chia và ghép

**Chia việc:** viết `_trao-doi/<mã>/CHIA.md`: 2–3 phần, mỗi phần có danh sách file không trùng, giao diện lập trình với phần khác, câu "xong khi". Khóa kiểu dữ liệu chung bằng một commit trước khi người khác bắt đầu.

**Ghép:** ghép các phần vào nhánh ghi ở trường `nhanh` của đề, chạy `check`, viết `tasks/ket-qua/<mã>.md` theo mẫu. Không sửa logic của người viết. Ghép không được thì trả lại đúng người.

## S2, S3, S4 · Viết

Làm phần của mình trong `CHIA.md`. Test của S5 là chuẩn, không sửa test. Thấy test sai thì ghi `HOI.md`. Bị S6 bắt lỗi thì sửa, hoặc phản bác bằng lệnh. Người viết là người hiểu mã nhất và được giữ ý khi có chứng cứ.

## S5 · Tìm và viết test

**Tìm có sẵn:** theo `.agents/skills/tim-co-san/SKILL.md`, tối đa 40 phút, ghi `docs/co-san/<chủ đề>.md` nếu nằm trong `write_set`, không thì `_trao-doi/<mã>/CO_SAN.md`.

**Viết test:** từ câu "Xong khi" và từng ca trong đề, **không nhìn mã** của S2–S4. Test phải đỏ khi chưa có mã. Có ca biên, ca gọi hai lần, ca bị hủy giữa chừng.

## S6 · Phá

**Đoán chỗ sai:** đọc đề, viết 5 cách bài này trông đúng mà sai vào `_trao-doi/<mã>/DOAN.md`.

**Phá thử:** thử từng cách. Chỉ ghi CHẶN khi có lệnh tái hiện. Ghi `_trao-doi/<mã>/PHA.md`.

S6 cùng họ model với người viết, nên bài vẫn được một họ khác kiểm sau khi trả về. Việc của S6 là bắt lỗi dễ thấy trước.
