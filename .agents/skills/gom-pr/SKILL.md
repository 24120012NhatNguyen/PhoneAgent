---
name: gom-pr
description: Dùng khi có task đã pass cần vào main, khi mở hay merge PR, khi muốn đẩy GitHub, khi CI đỏ, hoặc khi nghe "gom lại", "merge đi", "push lên", "hết phút Actions".
---
# Gom, chạy CI trên PC, merge

GitHub là nơi **cất và xem lại**, không phải nơi chạy máy. Tài khoản của chủ từng dùng tới 90% phút Actions trong tháng, vượt là tính tiền. Vì vậy repo này tắt Actions, và mỗi thứ đẩy lên phải đáng để người ta nhìn.

## Cái gì được lên GitHub

| Lên | Không lên |
|---|---|
| `main` | Nhánh từng task `task/…` |
| Đúng một nhánh `gom/<đợt>` đang mở | Nhánh của kernel `betterapp/…` |
| Một PR cho mỗi đợt | PR cho từng task, PR nháp, issue tự sinh, bình luận của máy |

Đẩy nhánh gom sau **mỗi** task ghép vào. Như vậy bài luôn có bản cất ngoài PC mà không sinh rác. Merge xong xóa nhánh gom ngay.

## Các bước

1. **Mở đợt.** Từ `main` mới nhất: `git switch -c gom/A-01`. Tên theo mốc và số đợt.
2. **Ghép từng bài đã `pass`.** File kết luận nằm ở nhánh của người kiểm, nên chép về trước: `git show <nhánh người kiểm>:tasks/ket-qua/T-NNN.kiem.md > tasks/ket-qua/T-NNN.kiem.md`. Kiểm: `verdict: pass`, `reviewed` đúng SHA của nhánh task. Bài của kernel: `python3 ops/wt.py adopt <nhánh> T-NNN -m "<lời commit>"`. Mỗi task thành một commit gọn.
3. **Chạy nhanh sau mỗi lần ghép:** `bash ops/ci.sh nhanh`. Đỏ thì bài vừa ghép là thủ phạm, trả lại người viết, không tự sửa trong nhánh gom.
4. **Đẩy:** `git push origin gom/A-01`.
5. **Đủ 3–5 task:** `bash ops/ci.sh day-du`, chạy đủ mọi tầng ở SHA cuối. Hết ngày mà mới có 1–2 bài thì vẫn chạy đủ và đẩy nhánh gom, nhưng chưa mở PR. Chỉ mở PR ít bài khi chốt mốc.
6. **Người kiểm PR gom**, họ nào cũng được miễn không phải Master: chạy lại `ops/ci.sh day-du` ở đúng SHA, so danh sách file với tổng `write_set`. Không đọc lại mã.
7. **Mở PR** với mô tả bên dưới, rồi merge đúng SHA đã kiểm:

```bash
gh pr merge <số> --squash --delete-branch --match-head-commit <SHA>
```

8. Sửa `STATE.md`, dọn worktree.

Có đụng độ khi ghép: người viết bài vào sau tự ghép lại trên nhánh gom rồi chạy `check`. Sửa đụng độ mà đổi hành vi thì kiểm lại phần đó.

## Mô tả PR

```markdown
Một câu: người dùng hoặc đội có gì mới.

- T-023 Thú chạy qua đủ bốn góc, né tai thỏ
- T-031 Lịch sống qua khởi động lại máy

**Xem thử:** ảnh hoặc clip, lệnh chạy.
**Đã kiểm:** ops/ci.sh day-du thoát 0 ở <SHA ngắn>, trên máy ảo API 35.
**Chưa kiểm:** máy thật.
```

Không ký tên công cụ. `python3 ops/guard.py --message <file>` phải thoát 0.

## CI trên PC

Cách cài, các tầng và nơi xem nhật ký: `ops/ci/README.md`. Quy tắc:

- Tầng **nhanh** chạy sau mỗi lần ghép: luật repo, test công cụ, test `core/`. Tầng **đầy đủ** thêm lint, build APK debug và release, kiểm giao diện trên máy ảo.
- Mỗi lúc một lượt CI nặng. Có SHA mới thì bỏ lượt cũ còn chờ.
- Kết quả gắn với SHA. Mã đổi thì kết quả cũ hết giá trị, trừ khi chỉ đổi `tasks/ket-qua/`.
- CI đỏ là việc ưu tiên số một. Không ghép thêm bài khi đang đỏ.
- Test lúc xanh lúc đỏ: không chạy lại cho tới khi xanh. Ghi `VUONG.md`, giao người tìm nguyên nhân.

## Muốn bật lại Actions

Chỉ khi chủ bảo. Hạn mức đặt lại ngày 01/01/2027.
