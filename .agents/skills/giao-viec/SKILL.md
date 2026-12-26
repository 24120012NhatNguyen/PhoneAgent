---
name: giao-viec
description: Dùng khi một ý muốn cần thành việc cho agent khác, khi chuẩn bị đợt task mới, khi phân vân giao cho ai, khi một bài bị trả về hai lần, hoặc khi nghe "làm cái này đi", "sửa chỗ kia", "chia việc ra", "giao cho Codex".
---
# Từ ý muốn tới đề bài

Worker hỏng thì **xem lại đề trước khi trách model**. Phần lớn bài hỏng vì đề ôm quá nhiều, thiếu ranh giới, hoặc đòi thứ máy của worker không thử được.

## 1. Viết câu "Xong khi…"

Một câu, kiểm được bằng lệnh hoặc bằng mắt trên một ảnh cụ thể. Không viết nổi thì đó mới là ý tưởng: cho đi `tim-co-san` hoặc hỏi chủ một câu.

| Kém | Tốt |
|---|---|
| Làm phần nhắc việc | Đặt lịch 2 phút, sửa giờ, hủy, đặt lịch thứ hai: chỉ một thông báo cho lịch thứ hai, ghi độ lệch giây |
| Thú đẹp hơn | Người xem mù gọi đúng 6 trạng thái ít nhất 4/5 lần ở cỡ 40 dp |
| Tối ưu tìm ảnh | Lập chỉ mục 1.000 ảnh mẫu nhanh gấp 2 lần bản ở `main`, kết quả top 3 không đổi |

## 2. Hỏi: ai làm cái này chưa?

Việc nhiều hơn nửa buổi, hoặc có thuật toán, hoặc nhiều app khác đã có: giao một task `tim-co-san` trước, hoặc cùng lúc nếu phần khung không phụ thuộc kết quả. Ghi kết quả vào mục "Đã có sẵn" của đề.

## 3. Cắt để chạy song song

Cắt theo **ranh giới file và hợp đồng**, không cắt theo thời gian.

1. Khóa hợp đồng trước: kiểu dữ liệu, ví dụ JSON, tên hàm. Ai cũng dựa vào nó thì không ai phải chờ ai.
2. Mỗi mảnh một `write_set` không trùng. Hai mảnh cùng cần sửa một file thì gộp lại, hoặc tách file đó ra ở một task nhỏ đi trước.
3. Mảnh phụ thuộc mã của mảnh khác thì cho dùng bản giả có nhãn trong test, rồi một task ghép ở cuối.
4. Cỡ vừa: một worker làm xong trong 30–90 phút, sửa không quá khoảng 10 file. Dot nhận gói lớn hơn, chia sẵn 2–3 phần.
5. Phần lõi dễ sai (giờ, quyền, lưu dữ liệu) tách ba người: **A viết test từ đề** và test phải đỏ, **B viết mã** và không được sửa test, **C khác họ kiểm**.

## 4. Chọn người

Bảng đầy đủ, tên model và ví dụ lệnh giao: [references/nguoi-va-lenh.md](references/nguoi-va-lenh.md). Đọc khi giao lần đầu trong phiên.

Nhớ nhanh:

- Chọn **người kiểm cùng lúc với người viết**. Không còn người kiểm rảnh khác họ thì đổi người viết.
- Việc khó giao Codex phải đặt `role: leader`, `effort: high`. Để `worker` thì kernel hạ về `medium`.
- Việc nặng CPU, tự chứa, không cần máy ảo: ưu tiên Dot để PC còn chỗ.
- Luôn ghi rõ `model`. Kernel không báo khi gõ sai tên.

## Mỗi nghề một quy trình

Cùng một model, đưa đúng quy trình của nghề thì bài khác hẳn. Nhưng quy trình không thay được công cụ và con mắt: việc phải **đẹp** mà người làm không mở được ảnh ra xem thì giao cho người khác.

| Việc | Người làm phải có | Biết là xong nhờ |
|---|---|---|
| Mã lõi | Test chạy được tại chỗ | Lệnh và mã thoát |
| Chọn công nghệ | Mạng, chỗ chạy thử | Số đo chạy lại được, có người cãi |
| Màn hình | Chụp ảnh được và xem được ảnh | `giao-dien-dep`, người xem mù |
| Nhân vật, hoạt ảnh | Blender, kết xuất, xem được ảnh | `dung-thu-3d`, `ve-thu`, đoán mù |
| Lời thoại | Đọc to lên được, nhiều bản để chọn | Người đọc mù chấm, chủ gật |

## 5. Viết file đề

Chép `tasks/_MAU.md` thành `tasks/T-NNN.md`, điền đủ. Ba mục hay bị bỏ mà lại cứu bài:

- **Không làm**: chặn worker lan sang việc khác.
- **Bạn không tự kiểm được**: để worker không báo nhầm là đã xong.
- **Dừng và báo khi**: để worker không cố chữa một cái đề sai.

Đọc lại đề với mắt người chưa biết gì về dự án. Worker không thấy cuộc trò chuyện này, chỉ thấy file đã commit.

## 6. Giao

1. Commit đề và mọi file đề nhắc tới. Worker không thấy file chưa commit.
2. Claude thì giao bằng subagent, vì qua kernel nó không chạy được lệnh. Codex và Gemini, nhiều task có thứ tự: `validate_plan` với `tasks_path`, hết lỗi thì `start_plan`. Một task: `dispatch_worker`.
3. Ghi vào `STATE.md`: mã, người viết, người kiểm, trạng thái.
4. Giao tiếp việc khác. Đừng ngồi chờ.

## Khi bài bị trả về hai lần

Dừng giao lại nguyên đề cũ. Chọn một: viết lại đề vì mơ hồ, cắt nhỏ, đổi họ model, hoặc `tim-co-san` xem người khác qua chỗ này bằng cách nào. Ghi vào `docs/doi/VUONG.md`.
