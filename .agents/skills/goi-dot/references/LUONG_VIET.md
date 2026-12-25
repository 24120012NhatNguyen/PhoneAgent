# Luồng VIẾT · làm ra mã

Phần khó nhất được viết **hai bản độc lập** rồi cho thi, vì sáu người cùng model mà cùng viết một bản thì chỉ có một ý. Vòng có chữ `c` là vòng chốt ngắn. Trong một vòng **không ai cần bài của người cùng vòng**.

## V0 · Hiểu đề, dựng máy, xem ai làm chưa
<!-- cong: min=600 muc="Phát hiện" muc="Dễ sai" doclap -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Kiểm `source _trao-doi/moi-truong.sh` và thử `chay_nang`, sửa nếu hỏng. Chạy `check` hoặc `acceptance` của đề một lần để biết nó đang đỏ thế nào | `V0/S1.md` |
| S2 | Viết lại câu "Xong khi" thành danh sách hành vi đánh số, mỗi hành vi một cách kiểm | `V0/S2.md` |
| S3 | Tìm ai làm chưa ở GitHub tiếng Anh theo `.agents/skills/tim-co-san/SKILL.md`: 3 nguồn gần nhất, lấy được gì | `V0/S3.md` |
| S4 | Tìm ở nguồn tiếng Trung, Nhật, Hàn và kho gói. Giấy phép từng thứ | `V0/S4.md` |
| S5 | 30 ca khó nhất người thật có thể gây ra, kèm kết quả đúng | `V0/S5.md` |
| S6 | Chỗ đề mơ hồ hoặc sai, cách hiểu đề xuất, phần nào khó nhất và vì sao | `V0/S6.md` |

## V1 · Sáu thiết kế khác cấu trúc
<!-- cong: min=900 muc="Thiết kế" muc="Đánh đổi" doclap -->

Mỗi người bị ép một cấu trúc để không ra sáu bản giống nhau. Kèm một đoạn mã nhỏ chạy được cho ý chính.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bảng luật khai báo: dữ liệu quyết định, mã chỉ đọc bảng | `V1/S1.md` |
| S2 | Chuỗi bước bất biến: mỗi bước vào ra rõ, không trạng thái ẩn | `V1/S2.md` |
| S3 | Kiểu dữ liệu chặt: trạng thái sai thì không biên dịch được | `V1/S3.md` |
| S4 | Chuyển thể lõi của nguồn tốt nhất tìm được ở V0 | `V1/S4.md` |
| S5 | Nhẹ và nhanh nhất: ít cấp phát, ít lớp, đo bằng số | `V1/S5.md` |
| S6 | Kế hoạch kiểm thử: tầng nào, sinh ngẫu nhiên gì, đo gì, điều gì chứng minh là xong | `V1/S6.md` |

## V1c · Chốt thiết kế
<!-- cong: min=900 vai="S1" muc="Chọn" muc="Hai hướng cho phần khó" muc="Chia file" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Chọn hướng, lấy ý hay nhất từ mỗi bản. Ghi **hai thuật toán khác nhau** cho phần khó nhất (hướng A, hướng B). Chia file không trùng cho S1–S6. Dựng khung build và kiểu dữ liệu chung, commit vào nhánh của đề | `V1c/S1.md` |

## V2 · Thử dùng hợp đồng
<!-- cong: min=500 muc="Đã thử" muc="Phải đổi" chay=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soạn nháp nội dung các file tài liệu trong `write_set` (`docs/co-san/…`) từ kết quả V0, để trong file nộp | `V2/S1.md` |
| S2 | Viết 20 dòng gọi hợp đồng như người ghép vào app | `V2/S2.md` |
| S3 | Viết ít nhất 5 bài test với hợp đồng: một ca đúng, một ca thiếu dữ liệu, một ca sai kiểu, một ca biên, một ca phải đỏ khi chưa có mã. Chạy hết, ghi mã thoát | `V2/S3.md` |
| S4 | Diễn tả 10 ca khó nhất của V0 bằng hợp đồng, ca nào không diễn tả được | `V2/S4.md` |
| S5 | Đo khung rỗng: thời gian, cấp phát, dung lượng | `V2/S5.md` |
| S6 | Đối chiếu hợp đồng với từng dòng đề | `V2/S6.md` |

## V2c · Khóa hợp đồng
<!-- cong: min=300 vai="S1" muc="Đã đổi" muc="Không đổi và vì sao" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa hợp đồng theo V2, đưa bản nháp tài liệu ở `V2/S1.md` vào `write_set`, commit. Từ đây không ai tự đổi hợp đồng | `V2c/S1.md` |

## V3 · Viết song song
<!-- cong: min=500 muc="Đã làm" muc="Đã chạy" doclap chay=1 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Phần khó nhất, **hướng A** | `V3/S1.md` |
| S2 | Phần khó nhất, **hướng B**, không đọc bản A | `V3/S2.md` |
| S3 | Phần thứ hai trong bảng chia file | `V3/S3.md` |
| S4 | Phần thứ ba trong bảng chia file | `V3/S4.md` |
| S5 | Test hành vi viết từ đề, **không nhìn mã**. Phải đỏ khi chưa có mã | `V3/S5.md` |
| S6 | Test ngẫu nhiên có hạt giống, test phá, bài đo thời gian và bộ nhớ | `V3/S6.md` |

## V4 · Soi chéo và cho thi
<!-- cong: min=700 muc="Kết quả" muc="Hơn kém" chay=1 -->

Ai cần chạy nhiều nhánh thì ghép chúng trong worktree của mình, không đụng nhánh của đề.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soi bản B: 3 điều bản B hơn bản mình, 3 ca làm nó hỏng | `V4/S1.md` |
| S2 | Soi bản A, như trên | `V4/S2.md` |
| S3 | Soi phần của S4 | `V4/S3.md` |
| S4 | Soi phần của S3 | `V4/S4.md` |
| S5 | Chạy mọi test trên hướng A (nhánh `--s1`) và hướng B (nhánh `--s2`), lập bảng so từng ca | `V4/S5.md` |
| S6 | Đo hướng A và hướng B cùng điều kiện: thời gian, bộ nhớ, số dòng | `V4/S6.md` |

## V4c · Quyết và ghép
<!-- cong: min=400 vai="S6" muc="Quyết định" muc="Đã chạy" chay=1 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Chọn hướng A hay B theo **số**, không theo ai viết. Lấy thêm ý hay của bản kia. Ghép mọi phần vào nhánh của đề, chạy toàn bộ test | `V4c/S6.md` |

## V5 · Phá theo sáu trục
<!-- cong: min=700 muc="Đã thử" muc="Tranh cãi" chay=1 -->

Lỗi nào cũng có mã và lệnh tái hiện. Làm trên bản đã ghép ở V4c.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đầu vào xấu: rỗng, rất dài, sai mã chữ, biên số, không dấu | `V5/S1.md` |
| S2 | Gọi hai lần, song song, hủy giữa chừng, thứ tự lạ | `V5/S2.md` |
| S3 | Thời gian và trạng thái: đổi múi giờ, đồng hồ lùi, dữ liệu cũ | `V5/S3.md` |
| S4 | Nặng: 100 lần dữ liệu thường, cấp phát, rò bộ nhớ | `V5/S4.md` |
| S5 | Riêng tư, quyền, giấy phép, chuỗi lộ trong nhật ký | `V5/S5.md` |
| S6 | Đối chiếu từng câu của đề và của đặc tả được trỏ tới | `V5/S6.md` |

## V5c · Chia lỗi
<!-- cong: min=200 vai="S1" muc="Chia theo file" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đọc `TRANH_CAI.md`. Gộp trùng, chia lỗi cho S1–S4 **theo file**, không ai chung file. Không còn lỗi CHẶN và NÊN thì ghi "Không còn lỗi" | `V5c/S1.md` |

## V6 · Sửa và nâng
<!-- cong: min=400 muc="Đã làm" muc="Đã chạy" chay=1 -->

Mỗi người commit vào nhánh của mình. Không có gì để sửa thì nói rõ, không commit cho có.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa nhóm lỗi 1. Mỗi lỗi một bài test **đỏ trước khi sửa, xanh sau khi sửa**, ghi cả hai mã thoát | `V6/S1.md` |
| S2 | Sửa nhóm lỗi 2, như trên | `V6/S2.md` |
| S3 | Sửa nhóm lỗi 3, như trên | `V6/S3.md` |
| S4 | Sửa nhóm lỗi 4, như trên. Ít lỗi thì làm gọn mã phần mình, không đổi hành vi | `V6/S4.md` |
| S5 | Thử nâng một bậc theo `.agents/skills/nang-cap-ma/SKILL.md` trên nhánh riêng, có số đo trước và sau. Không hơn thì bỏ | `V6/S5.md` |
| S6 | Viết thêm ca kiểm cho chỗ V5 chưa ai chạm | `V6/S6.md` |

## V6c · Ghép bản sửa
<!-- cong: min=300 vai="S6" muc="Đã ghép" muc="Đã chạy" chay=1 commit=1 -->

`TRANH_CAI.md` còn mã CHẶN ở trạng thái MỞ thì phiên chính chạy lại V5 tới V6c với `--lan 2`, chỉ trên phần đã đổi. Tối đa hai lần.

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Ghép từng nhánh sửa, chạy lại toàn bộ test sau mỗi lần ghép. Cập nhật trạng thái từng mã lỗi | `V6c/S6.md` |

## V7c · Viết báo cáo
<!-- cong: min=300 vai="S1" muc="Đã viết" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Viết `tasks/ket-qua/<mã>.md` theo `tasks/ket-qua/_MAU_BAO_CAO.md`, kiểm đủ mọi file trong `write_set`, commit | `V7c/S1.md` |

## V8 · Soát trên bản đã commit
<!-- cong: min=300 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" -->

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Clone sạch nhánh của đề ra chỗ mới, chạy `check` hoặc `acceptance` từ đầu | `V8/S2.md` |
| S3 | Đọc toàn bộ diff như người ngoài: file lạ, chú thích thừa, chuỗi giống khóa | `V8/S3.md` |
| S4 | So file đã đổi với `write_set`, so nguồn ngoài với giấy phép | `V8/S4.md` |
| S5 | Kiểm báo cáo: mỗi câu có bằng chứng không | `V8/S5.md` |
| S6 | Viết phần "chưa kiểm được" và việc nên làm tiếp trên PC | `V8/S6.md` |

## V8c · Sửa và chốt
<!-- cong: min=200 vai="S1" muc="Đã sửa" muc="Đã chạy" chay=1 commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V8, chạy `check` lần cuối, commit | `V8c/S1.md` |
