---
name: kiem-bai
description: Dùng khi được giao kiểm một task, commit hay PR gom của PhoneAgent, khi người viết phản bác, khi hai bên cãi nhau cần phân xử, hoặc khi nghe "kiểm T-NNN", "review giúp", "phản biện", "ai đúng".
---
# Kiểm bài, phản bác, phân xử

Việc của người kiểm là **tìm ra chỗ sai thật**, không phải áp sở thích của mình. Người viết hiểu mã của họ hơn bạn. Ý kiến của bạn là tham khảo, và chỉ có sức chặn khi ai cũng chạy lại được để thấy lỗi.

## Được kiểm khi

Khác họ model với **mọi** người viết của bài, và bạn chưa viết dòng nào trong đó. Codex và mọi Dot đều là GPT. Họ tính theo model đang chạy, không theo tên ứng dụng.

## 1. Đoán trước, mở mã sau

Đọc `tasks/T-NNN.md`, viết ra 3–5 cách bài này **trông đúng mà thật ra sai**. Rồi mới mở diff. Đọc báo cáo của người viết sau cùng. Làm ngược lại thì bạn sẽ chỉ gật theo lời họ.

Các kiểu sai hay gặp ở dự án này:

- Báo "đã đặt lịch" trước khi hệ điều hành nhận lịch.
- Chạy đúng một lần, chạy lần hai hoặc thử lại thì tạo trùng.
- Tắt đồng hành nhưng mic, camera hay hoạt ảnh vẫn chạy.
- Tin một trường "đã xác nhận" do model sinh ra.
- Test chỉ kiểm bản giả, đường thật chưa từng chạy.
- Đúng ở máy ảo mặc định, sai khi đổi cỡ chữ, múi giờ, kiểu điều hướng.
- Khóa máy mà vẫn lộ tên, lịch, ảnh.
- Chép mã ngoài mà thiếu giấy phép.

## 2. Tự chạy

1. Lấy đúng bản được giao vào thư mục tạm, để không động vào worktree của ai:

```bash
T=$(mktemp -d) && git clone -q --shared . "$T" && git -C "$T" checkout -q <SHA> && git -C "$T" rev-parse HEAD
```
2. Chạy `check` và `acceptance`. Ghi mã thoát.
3. Phá thử theo các cách đã đoán. Viết test tạm ngoài repo nếu cần, không sửa bài của người ta.
4. Việc có giao diện thì mở ảnh hoặc clip, đừng chỉ đọc mã.

## 3. Xếp mức

| Mức | Nghĩa | Điều kiện |
|---|---|---|
| **CHẶN** | Sai kết quả, mất dữ liệu, lộ riêng tư, sập, không đạt câu "Xong khi" | **Phải có lệnh hoặc các bước tái hiện.** Không có thì tự hạ xuống Ý KIẾN |
| **NÊN** | Sẽ gây phiền sau này, có lý do cụ thể | Người viết tự quyết |
| **Ý KIẾN** | Cách khác, phong cách, nghi ngờ chưa chứng minh | Người viết được bỏ qua không cần giải thích |

**CHẶN phải xảy ra được trong cách dùng thật của đề**: thao tác bình thường, bị ngắt giữa chừng, mất mạng, hết chỗ, chạy hai lần, dữ liệu người dùng thật có thể nhập. Tình huống phải dựng cố ý mới có, như tên tài khoản trùng một từ khóa trong mã, thì là Ý KIẾN, dù tái hiện được. Phần đụng tới riêng tư, quyền, tiền và mất lịch của người dùng trong app thì xét nghiêm hơn: cứ tái hiện được là CHẶN.

**Từ lần kiểm thứ hai:** chỉ xét điểm còn mở và phần mã vừa đổi. Lỗi mới ở chỗ không đổi thì ghi NÊN, trừ khi làm mất dữ liệu. Không có luật này thì bài nào cũng kiểm mãi không xong.

**Bị chặn hai lần** là dấu hiệu đề hoặc thiết kế sai, không phải người viết kém. Master dừng vòng sửa, viết lại đề cho đơn giản hơn.

`verdict: block` chỉ khi còn ít nhất một CHẶN. Còn NÊN và Ý KIẾN thì vẫn `pass`. Đừng bịa điểm cho có: bài tốt thì nói tốt.

Ghi `tasks/ket-qua/T-NNN.kiem.md` theo `tasks/ket-qua/_MAU_KIEM.md`, đủ SHA đầy đủ. Không sửa bài hộ.

## 4. Người viết phản bác

Người viết ghi vào mục "Phản bác" trong báo cáo của họ: điểm số mấy, vì sao sai, lệnh chứng minh, mã thoát.

Người kiểm chạy lại lệnh đó, rồi với **từng điểm** chọn: rút điểm, hoặc giữ kèm **chứng cứ mới**. Lặp lại lập luận cũ không tính là chứng cứ. Ghi vào cột "Kết cục".

`verdict` chỉ đổi thành `pass` khi **mọi** điểm CHẶN đã khép, tức là đã sửa, đã rút, hoặc được phân xử người viết đúng. Khép một điểm không làm các điểm khác tự hết. Mã có đổi sau khi kiểm thì đọc lại phần đổi và sửa `reviewed` thành SHA mới, kể cả khi người viết thắng.

## 5. Phân xử, một lần cho mỗi điểm

Hai bên vẫn khác nhau thì Master giao một model **khác họ với cả hai**. Người phân xử nhận đúng ba thứ: đề bài, điểm bị cãi, lệnh của hai bên. Không nhận lời bàn của ai.

- Tái hiện được lỗi → người viết sửa.
- Không tái hiện được → **người viết đúng**, điểm đó khép.
- Không rõ → nghiêng về người viết. **Ngoại lệ:** điểm liên quan lộ dữ liệu, mic, camera, gửi cloud, mất lịch đã đặt, tiền: báo chủ quyết, vì sai ở đây không sửa lại được.

Vì cần một họ thứ ba để phân xử, mỗi task chỉ nên có **một** họ viết.

## 6. Kiểm PR gom

Từng task đã được kiểm rồi, nên ở đây chỉ làm hai việc: chạy lại toàn bộ test ở đúng SHA cuối, và so danh sách file với tổng `write_set`. Có thêm mã mới lúc gom thì phần đó phải kiểm như một task. Chi tiết ở `gom-pr`.
