# Luồng SOI · tìm lỗi, dò sót, sinh ca kiểm, đọc mã lớn

Dùng khi việc là **tìm ra thứ đang sai hoặc đang thiếu**. Vòng có chữ `c` là vòng chốt ngắn. Trong một vòng **không ai cần bài của người cùng vòng**.

## V0 · Hiểu phạm vi từ sáu phía
<!-- cong: min=1200 muc="Phát hiện" muc="Dễ sót" muc="Tự phá" doclap -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Kiểm `source _trao-doi/moi-truong.sh` và thử `chay_nang`, chạy `check`, ghi trạng thái ban đầu | `V0/S1.md` |
| S2 | Vẽ bản đồ: thành phần, ai gọi ai, dữ liệu đi đâu | `V0/S2.md` |
| S3 | Đánh số mọi lời hứa của đề và đặc tả liên quan | `V0/S3.md` |
| S4 | Liệt kê **giả định ngầm**: điều mã tin là đúng mà không ai viết ra | `V0/S4.md` |
| S5 | Lỗi từng gặp ở loại phần mềm này, lấy từ issue của dự án giống | `V0/S5.md` |
| S6 | Thế nào thì tính là một lỗi, chỗ đề mơ hồ | `V0/S6.md` |

## V1 · Săn độc lập
<!-- cong: min=2500 chay=5 muc="Đã thử" muc="Tranh cãi" muc="Tự phá" doclap -->

Mỗi người đi **toàn bộ** phạm vi bằng một cách nhìn riêng, ít nhất 20 phép thử khác nhau. Chia theo cách nhìn chứ không chia theo thư mục, vì lỗi nặng thường nằm ở chỗ nối.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Theo luồng dữ liệu: từ đầu vào tới nơi lưu | `V1/S1.md` |
| S2 | Theo thời gian: thứ tự, song song, hủy, chết giữa chừng | `V1/S2.md` |
| S3 | Theo lời hứa: từng dòng ở `V0/S3.md`, có mã nào giữ không | `V1/S3.md` |
| S4 | Theo giả định ngầm ở `V0/S4.md`: phá từng cái | `V1/S4.md` |
| S5 | Theo người dùng: thao tác vụng, nóng vội, đổi ý | `V1/S5.md` |
| S6 | Bằng máy: sinh ngẫu nhiên, đo độ phủ, phân tích tĩnh | `V1/S6.md` |

## V2 · Tái hiện chéo
<!-- cong: min=1500 chay=4 muc="Tái hiện được" muc="Không tái hiện" muc="Tự phá" -->

Lỗi chỉ được tính khi **người khác** chạy ra được.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Tái hiện mọi mã lỗi của S2: lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S1.md` |
| S2 | Tái hiện mọi mã lỗi của S3, lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S2.md` |
| S3 | Tái hiện mọi mã lỗi của S4: lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S3.md` |
| S4 | Tái hiện mọi mã lỗi của S5: lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S4.md` |
| S5 | Tái hiện mọi mã lỗi của S6: lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S5.md` |
| S6 | Tái hiện mọi mã lỗi của S1: lập bảng đủ mọi mã, mỗi mã có lệnh, mã thoát, kết luận và lý do | `V2/S6.md` |

## V3 · Săn lần hai, đổi cách nhìn
<!-- cong: min=2000 chay=5 muc="Đã thử" muc="Tranh cãi" muc="Tự phá" doclap -->

Chỗ có lỗi thường có thêm lỗi. Đọc hết V2 trước. Chỉ tính lỗi **chưa có** trong `TRANH_CAI.md`, ít nhất 15 phép thử mới.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Dùng cách nhìn của S4 trên vùng nhiều lỗi nhất | `V3/S1.md` |
| S2 | Dùng cách nhìn của S5 trên vùng nhiều lỗi nhất | `V3/S2.md` |
| S3 | Dùng cách nhìn của S6 trên vùng nhiều lỗi nhất | `V3/S3.md` |
| S4 | Tìm mọi chỗ khác cùng kiểu với lỗi đã xác nhận | `V3/S4.md` |
| S5 | Vùng **chưa ai động tới**: vì sao, có gì ở đó | `V3/S5.md` |
| S6 | Chỗ nối giữa hai thành phần: mỗi chỗ nối một phép thử | `V3/S6.md` |

## V4 · Tái hiện chéo lần hai
<!-- cong: min=1200 chay=4 muc="Tái hiện được" muc="Không tái hiện" muc="Tự phá" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Tái hiện lỗi V3 của S3, bảng như ở V2 | `V4/S1.md` |
| S2 | Tái hiện lỗi V3 của S4, bảng như ở V2 | `V4/S2.md` |
| S3 | Tái hiện lỗi V3 của S5, bảng như ở V2 | `V4/S3.md` |
| S4 | Tái hiện lỗi V3 của S6, bảng như ở V2 | `V4/S4.md` |
| S5 | Tái hiện lỗi V3 của S1, bảng như ở V2 | `V4/S5.md` |
| S6 | Tái hiện lỗi V3 của S2, bảng như ở V2 | `V4/S6.md` |

## V4c · Bảng chính
<!-- cong: min=800 vai="S1" muc="Bảng lỗi" muc="Chia việc" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đọc `TRANH_CAI.md`, gộp trùng, xếp mức theo `.agents/skills/kiem-bai/SKILL.md`, chia lỗi đã xác nhận cho S2, S3, S4 | `V4c/S1.md` |

## V5 · Test, bản sửa và phản biện
<!-- cong: min=1200 chay=3 muc="Đã làm" muc="Đã chạy" muc="Tự phá" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Nguyên nhân gốc chung: hai ba thay đổi thiết kế xóa được cả nhóm lỗi | `V5/S1.md` |
| S2 | Test đỏ và bản sửa nhỏ nhất cho nhóm lỗi của mình, nếu đề cho sửa mã | `V5/S2.md` |
| S3 | Test đỏ và bản sửa nhỏ nhất cho nhóm lỗi của mình, nếu đề cho sửa mã | `V5/S3.md` |
| S4 | Test đỏ và bản sửa nhỏ nhất cho nhóm lỗi của mình, nếu đề cho sửa mã | `V5/S4.md` |
| S5 | Đóng vai người viết mã: phản bác từng lỗi CHẶN bằng chứng cứ | `V5/S5.md` |
| S6 | Phản biện mức xếp: cái nào nói quá, cái nào bị xem nhẹ | `V5/S6.md` |

## V5c · Viết kết quả
<!-- cong: min=500 vai="S1" muc="Đã viết" muc="Điểm đã rút" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Xử phản bác của S5 và S6, ghép bản sửa, viết mọi file trong `write_set`, commit | `V5c/S1.md` |

## V6 · Soát trên bản đã commit
<!-- cong: min=700 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" muc="Tự phá" -->

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Chạy lại mọi lệnh tái hiện từ bản clone sạch | `V6/S2.md` |
| S3 | Phạm vi nào chưa ai soi, ghi thẳng ra | `V6/S3.md` |
| S4 | So file đã đổi với `write_set` | `V6/S4.md` |
| S5 | Kiểm từng câu trong báo cáo có bằng chứng không | `V6/S5.md` |
| S6 | Đọc như người chưa biết gì | `V6/S6.md` |

## V6c · Sửa và chốt
<!-- cong: min=300 vai="S1" muc="Đã sửa" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V6, commit | `V6c/S1.md` |
