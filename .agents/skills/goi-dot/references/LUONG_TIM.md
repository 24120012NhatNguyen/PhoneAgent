# Luồng TÌM · chọn nguồn, so công nghệ, tra cách làm

Dùng khi câu trả lời là một **lựa chọn**. Vòng có chữ `c` là vòng chốt ngắn, một hai người làm. Trong một vòng **không ai cần bài của người cùng vòng**.

Vì sao nhiều vòng: quét một lượt chỉ ra thứ dễ thấy. Soi chéo loại link sai và lời quảng cáo. Chấm độc lập chặn việc cả nhóm hùa theo nhau. Chạy thử mới là bằng chứng cuối.

## V0 · Hiểu đề từ sáu phía
<!-- cong: min=700 muc="Hiểu đề" muc="Thước đề xuất" muc="Bản đồ tìm" doclap -->

Mỗi người đề xuất thước chấm và bản đồ tìm **theo phía của mình**, kèm từ khóa Anh, Trung, Nhật, Hàn.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Phía độ đúng: câu hỏi thật là gì, 3 cách trả lời trông đúng mà sai. Kiểm `source _trao-doi/moi-truong.sh` và thử `chay_nang` | `V0/S1.md` |
| S2 | Phía tốc độ, RAM, dung lượng, pin. Viết phép thử 15 phút dùng chung cho mọi ứng viên | `V0/S2.md` |
| S3 | Phía giấy phép, ABI, phiên bản hệ điều hành, chạy không mạng | `V0/S3.md` |
| S4 | Phía bảo trì: sáu tháng nữa chỗ nào đau, dấu hiệu repo sắp chết | `V0/S4.md` |
| S5 | Phía người dùng cuối: họ cảm nhận được gì khi chọn khác đi | `V0/S5.md` |
| S6 | Phía ghép vào dự án: chi phí, chỗ đề mơ hồ hoặc tự mâu thuẫn | `V0/S6.md` |

## V0c · Khóa kế hoạch và thước đo
<!-- cong: min=900 vai="S1" muc="Điều kiện loại" muc="Thước" muc="Sáu mảng" muc="Góp ý không nhận" -->

Khóa thước **trước khi** thấy ứng viên. Từ đây thước không đổi.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Gộp sáu bài V0 thành kế hoạch: điều kiện loại ngay, 5–7 tiêu chí có trọng số, sáu mảng tìm không trùng nhau. Đề có nhiều câu hỏi tách riêng thì chia mảng theo từng câu | `V0c/S1.md` |

## V1 · Quét rộng
<!-- cong: min=2500 muc="Thẻ ứng viên" muc="Đã tìm mà không ra" doclap -->

Mỗi thẻ có: link, SHA đã xem, ngày cập nhật, giấy phép mã và model, file đã đọc, và **một điều chỉ biết được khi mở mã**.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Mảng 1, tối thiểu 12 ứng viên | `V1/S1.md` |
| S2 | Mảng 2, như trên | `V1/S2.md` |
| S3 | Mảng 3, như trên | `V1/S3.md` |
| S4 | Mảng 4, như trên | `V1/S4.md` |
| S5 | Mảng 5, như trên | `V1/S5.md` |
| S6 | Mảng 6, như trên | `V1/S6.md` |

## V2 · Soi chéo vòng tròn
<!-- cong: min=1500 muc="Sai hoặc thiếu" muc="Lý do không nên dùng" muc="Chỗ chưa tìm" -->

Mở lại **nguồn gốc**, không tin thẻ. Đọc issue đang mở và lời chê.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soi mọi thẻ của S2 ở V1, thêm 2 ứng viên bị bỏ sót | `V2/S1.md` |
| S2 | Soi thẻ của S3, như trên | `V2/S2.md` |
| S3 | Soi thẻ của S4, như trên | `V2/S3.md` |
| S4 | Soi thẻ của S5, như trên | `V2/S4.md` |
| S5 | Soi thẻ của S6, như trên | `V2/S5.md` |
| S6 | Soi thẻ của S1, như trên | `V2/S6.md` |

## V3 · Bù lỗ và chạy thử lần đầu
<!-- cong: min=1200 muc="Trả lời bản soi" muc="Đã chạy" muc="Ba cái tốt nhất" chay=1 -->

Ai cũng làm mảng của mình ở V1.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đọc bản soi về mảng 1, **trả lời từng điểm**, tìm bù, đọc mã 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái nếu máy cho phép | `V3/S1.md` |
| S2 | Như trên, mảng 2 | `V3/S2.md` |
| S3 | Như trên, mảng 3 | `V3/S3.md` |
| S4 | Như trên, mảng 4 | `V3/S4.md` |
| S5 | Như trên, mảng 5 | `V3/S5.md` |
| S6 | Như trên, mảng 6 | `V3/S6.md` |

## V4 · Chấm độc lập
<!-- cong: min=800 muc="Bảng điểm" muc="Kịch bản phá" doclap diem -->

Cùng thước, nhưng mỗi người chấm với một nỗi lo riêng. Kết thúc mục "Bảng điểm" bằng khối ba cột cách nhau bằng dấu tab: `nhóm` (đúng tên nhóm ghi ở V0c), `chu-kho/ten-kho` viết thường, `điểm 0-100`. Script tính trung vị và độ lệch, chọn UV1…UV6: bốn cái cao nhất và hai cái bị chấm lệch nhau nhất.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Lo kết quả sai. Viết kịch bản khiến ứng viên dẫn đầu cho ra kết quả sai | `V4/S1.md` |
| S2 | Lo chậm và nặng trên máy 6 GB RAM | `V4/S2.md` |
| S3 | Lo giấy phép, ABI, bản Android | `V4/S3.md` |
| S4 | Lo bị bỏ rơi, không ai bảo trì | `V4/S4.md` |
| S5 | Lo người dùng Việt thấy kỳ | `V4/S5.md` |
| S6 | Lo ghép vào tốn hơn viết mới | `V4/S6.md` |

## V5 · Bênh: đọc sâu và chạy phép thử chung
<!-- cong: min=1500 muc="Đã chạy" muc="Số đo" muc="Vì sao nên chọn" chay=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | UV1: đọc lõi, chạy phép thử chung ở `V0/S2.md`, bênh hết sức | `V5/S1.md` |
| S2 | UV2, như trên | `V5/S2.md` |
| S3 | UV3, như trên | `V5/S3.md` |
| S4 | UV4, như trên | `V5/S4.md` |
| S5 | UV5, như trên | `V5/S5.md` |
| S6 | UV6, như trên | `V5/S6.md` |

## V6 · Chê: người khác chạy lại để bác
<!-- cong: min=900 muc="Đã chạy lại" muc="Chê" muc="Đổi ý" chay=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bác bài bênh UV2: chạy lại số đo, tìm ca làm nó hỏng | `V6/S1.md` |
| S2 | Bác UV3 | `V6/S2.md` |
| S3 | Bác UV4 | `V6/S3.md` |
| S4 | Bác UV5 | `V6/S4.md` |
| S5 | Bác UV6 | `V6/S5.md` |
| S6 | Bác UV1, và viết bản mã nhỏ nhất chứng minh UV1 chạy được | `V6/S6.md` |

## V7c · Viết kết quả
<!-- cong: min=500 vai="S1" muc="Đã viết" muc="Bất đồng còn lại" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Viết **mọi file trong `write_set`** đúng dạng đề đòi, chỉ dùng điều có trong V1–V6. Hai bên còn bất đồng thì ghi cả hai ý. Commit vào nhánh của đề | `V7c/S1.md` |

## V8 · Soát trên bản đã commit
<!-- cong: min=400 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" -->

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Mở lại từng link, SHA, giấy phép trong kết quả | `V8/S2.md` |
| S3 | Chạy lại từng lệnh trong kết quả | `V8/S3.md` |
| S4 | Đối chiếu từng dòng của đề: đủ chưa | `V8/S4.md` |
| S5 | Viết lập luận mạnh nhất rằng kết luận này sai | `V8/S5.md` |
| S6 | Đọc như người chưa biết gì: câu nào khó hiểu, câu nào nói quá bằng chứng | `V8/S6.md` |

## V8c · Sửa và chốt
<!-- cong: min=300 vai="S1" muc="Đã sửa" muc="Không sửa và vì sao" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V8, commit, ghi điều chưa kiểm được | `V8c/S1.md` |
