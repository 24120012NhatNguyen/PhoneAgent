---
name: ban-giao
description: Dùng khi kết thúc phiên Master, khi ngữ cảnh tới khoảng 800 nghìn token, khi sắp hết hạn mức, khi đổi người, hoặc khi nghe "bàn giao", "handoff", "mở phiên mới", "tổng kết".
---
# Bàn giao

Người sau không thấy cuộc trò chuyện này. Thứ gì không nằm trong file thì coi như mất.

## Các bước

1. **Vét lời dặn.** Rà lại phiên này: chủ có dặn điều gì chưa nằm trong `docs/doi/LOI_DAN.md` không? Thêm vào, kèm ngày. Đây là bước hay quên nhất và thiệt nhất.
2. **Không để gì lơ lửng.** `python3 ops/wt.py gc`: worktree ghi `GIỮ` thì lấy bài hoặc ghi rõ vì sao chưa. Việc đang làm dở của chính bạn thì làm nốt, không đẩy sang phiên sau.
3. **Vét chỗ vấp.** Cái gì mất thời gian hơn đáng ra phải mất: ghi `docs/doi/VUONG.md`. Lần thứ hai thì `tu-viet-skill`.
4. **Sửa `STATE.md`.** Đúng với thực tế ngay lúc này, dưới 60 dòng.
5. **Viết `.claude/handoff.md`** theo mẫu dưới. File này không vào git.
6. **Commit, đẩy** nhánh gom nếu có gì mới.
7. **Báo chủ** ba câu và một câu mời mở phiên mới.

## Mẫu `.claude/handoff.md`

```markdown
# Bàn giao · <ngày giờ>

**Đang ở:** mốc …, nhánh … @ <SHA ngắn>

**Vừa xong:** tối đa 5 dòng, mỗi dòng một kết quả kèm mã task.

**Đang chạy:** mã task · task_id hoặc plan_id của kernel · người viết · dự kiến xong.

**Làm tiếp ngay:** 3 việc theo thứ tự, mỗi việc đủ để bắt đầu mà không hỏi.

**Đang chờ chủ:** …

**Cẩn thận:** điều dễ làm hỏng, kèm lý do.
```

Dưới 40 dòng. Trỏ tới file, đừng chép lại nội dung.

## Khi nào thì cắt

Cắt ở ranh giới việc: sau khi gom một đợt, trước khi giao đợt mới. Worker của kernel vẫn chạy khi phiên này đóng, nên không cần chờ chúng xong, chỉ cần ghi lại mã.
