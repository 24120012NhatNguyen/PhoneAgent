---
name: lam-task
description: Dùng khi nhận một task PhoneAgent có mã T-NNN để viết hoặc sửa mã, khi nhận bản kiểm về bài của mình, hoặc khi nghe "làm T-NNN", "sửa theo bản kiểm", "làm tiếp đi". Kể cả khi task trông rất nhỏ.
---
# Làm một task

Bạn là người chịu trách nhiệm chính về đoạn mã này và có tiếng nói cao nhất về nó. Đi kèm quyền đó là: tự chứng minh nó chạy đúng.

## 1. Hiểu trước khi gõ

1. Đọc `tasks/T-NNN.md` và đúng những file nó trỏ tới. Đọc thêm khi cần, đừng quét cả repo.
2. Tự trả lời: xong khi nào, không làm gì, máy mình không thử được gì.
3. Đề mâu thuẫn, thiếu, hoặc có cách tốt hơn hẳn: **nói ra ngay** trong báo cáo, kèm đề xuất. Đề là do người viết, cũng có thể sai. Phần không bị ảnh hưởng thì cứ làm tiếp.
4. Mục "Đã có sẵn" trống mà việc này trông như ai cũng từng làm: bỏ 10 phút tìm theo `tim-co-san` mục "Tìm nhanh".

## 2. Đứng đúng chỗ

- Worker của kernel: đã ở worktree riêng, làm tại chỗ. Không tạo worktree, không đẩy GitHub.
- Phiên riêng: `python3 ops/wt.py new T-NNN`, rồi làm trong thư mục nó in ra.
- `python3 ops/wt.py check` để chắc không xuất phát từ bản cũ.

## 3. Viết

- **Test trước với phần lõi.** Viết ca kiểm từ câu "Xong khi", chạy cho thấy đỏ, rồi mới viết mã. Được giao riêng phần mã thì không sửa test. Test sai thì báo.
- **Làm đường mỏng nhất chạy được từ đầu tới cuối**, rồi dày lên. Không dựng khung to rồi để rỗng.
- **Nhẹ:** dùng cái nền tảng có sẵn trước khi thêm thư viện. Thêm thì ghi dung lượng vào báo cáo.
- **Ổn định:** mọi thứ có thể thất bại đều có đường ra: mất quyền, hết bộ nhớ, bị hủy giữa chừng, app bị giết. Không `catch` rồi im lặng.
- **Đo được:** đồng hồ, ngẫu nhiên, mạng đưa từ ngoài vào để test cố định được.
- Không để lại chỗ "làm sau" ẩn trong mã. Phần chưa làm ghi vào báo cáo.
- Chỉ sửa trong `write_set`. Cần sửa ngoài thì dừng và báo, vì người khác có thể đang sửa đúng file đó.

## 4. Tự rà trước khi trả

Đọc lại toàn bộ `git diff` như thể người khác viết:

- Mỗi dòng đổi có phục vụ câu "Xong khi" không? Bỏ dòng không phục vụ.
- Thử ba thứ dễ làm nó hỏng nhất: đầu vào rỗng hoặc rất dài, gọi hai lần, bị hủy ở giữa.
- Có nhánh nào in ra "thành công" trước khi việc thật sự xong không? Đây là lỗi nặng nhất của sản phẩm này.
- Chạy `check` lần cuối **sau** lần sửa cuối.
- Việc có giao diện: chụp ảnh hoặc quay clip, tự xem, rồi so với `giao-dien-dep` hoặc `ve-thu`.

## 5. Chốt bài

**Worker của kernel không tự commit.** Kernel gói thay đổi thành commit sau khi bạn xong. Việc của bạn là để lại cây làm việc đúng: không file tạm, không file ngoài `write_set`. Trong báo cáo ghi `sha_nen` bằng `git rev-parse HEAD`, ô `sha` để trống cho Master điền.

**Phiên riêng và Dot thì tự commit:**

- Lời commit tiếng Việt, một câu nêu kết quả, ví dụ `Đặt lại lịch sau khi khởi động máy`. Không thêm dòng ký tên công cụ.
- Commit khi `check` xanh. Vài commit có nghĩa tốt hơn một cục hay hai mươi mẩu.

Cả hai: `python3 ops/guard.py --task tasks/T-NNN.md --base <SHA nền>` phải thoát 0.

## 6. Báo cáo

Ghi `tasks/ket-qua/T-NNN.md` theo `tasks/ket-qua/_MAU_BAO_CAO.md`. Phân biệt **đã chạy** với **nghĩ là đúng**. Phần không thử được thì nói thẳng và nêu ai thử được.

## 7. Khi có bản kiểm

Đọc hết mọi điểm trước khi sửa điểm nào, vì các điểm có thể dính nhau. Điểm nào chưa hiểu thì hỏi lại. Tự chạy lệnh tái hiện rồi mới tin, đừng gật cho phải phép. Sửa từng điểm, điểm CHẶN trước, chạy test sau mỗi điểm. Với mỗi điểm, chọn một trong ba:

| Bạn thấy | Làm |
|---|---|
| Đúng | Sửa, thêm test giữ chỗ đó, commit mới |
| Sai | Phản bác bằng lệnh và mã thoát, ghi vào mục "Phản bác" trong báo cáo của bạn. Không phải sửa cho xong chuyện |
| Đúng nhưng ngoài phạm vi | Đề nghị thành task riêng, nêu lý do |

Nên phản bác khi góp ý làm hỏng chỗ đang chạy, đòi thêm thứ chưa ai dùng, trái ADR hoặc lời dặn của chủ, hay người kiểm thiếu bối cảnh. Đừng nhượng bộ khi bạn có chứng cứ, và đừng cố giữ khi lệnh tái hiện cho thấy mã sai. Cách phân xử ở `kiem-bai`.

## 8. Lặp hay vấp

Làm cùng một chuỗi thao tác lần thứ hai, hoặc vấp chỗ người trước từng vấp: ghi `docs/doi/VUONG.md` hoặc nêu trong báo cáo để Master chạy `tu-viet-skill`.
