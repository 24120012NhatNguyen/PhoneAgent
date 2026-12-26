# Luồng VIẾT · làm ra mã

Phần khó nhất được viết **hai bản độc lập** rồi cho thi, vì sáu người cùng model mà cùng viết một bản thì chỉ có một ý. Vòng có chữ `c` là vòng chốt. Trong một vòng **không ai cần bài của người cùng vòng**.

## V0 · Hiểu đề, dựng máy, xem ai làm chưa
<!-- cong: min=1500 muc="Phát hiện" muc="Dễ sai" muc="Tự phá" doclap -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Kiểm `source _trao-doi/moi-truong.sh` rồi `chay_nang true`. Riêng S1 ở vòng này được sửa file `moi-truong.sh` nếu hỏng, ghi rõ đã sửa gì. Dựng một dự án Kotlin/JVM trống đúng quy ước trong "Cách làm", chạy `test` hai lần, ghi thời gian. Viết lại đề thành danh sách hành vi đánh số H1, H2…, mỗi hành vi một cách kiểm | `V0/S1.md` |
| S2 | Bên gọi cần gì: ai gọi module này, bao nhiêu lần, trên luồng nào, chịu được bao nhiêu mili giây và bộ nhớ. Viết 5 đoạn mã gọi mẫu theo ý người dùng nó | `V0/S2.md` |
| S3 | Tìm ai làm chưa ở nguồn tiếng Anh, theo mục "Đã có sẵn" của đề. Đọc **mã** của 5 nguồn gần nhất, ghi cách mỗi nguồn giải chỗ khó nhất, lấy được gì, giấy phép | `V0/S3.md` |
| S4 | Tìm ở nguồn tiếng Việt, Trung, Nhật, Hàn và kho gói, 5 nguồn. Thêm: lỗi người ta hay gặp với loại này, lấy từ issue | `V0/S4.md` |
| S5 | 60 ca khó nhất người Việt thật có thể gây ra, kèm kết quả đúng và vì sao. Ghi dạng bảng tab để dùng thẳng làm dữ liệu test | `V0/S5.md` |
| S6 | Chỗ đề mơ hồ, sai hoặc tự mâu thuẫn, cách hiểu đề xuất cho từng chỗ. Phần nào khó nhất, vì sao, và phép thử nhỏ chứng minh nó khó | `V0/S6.md` |

## V1 · Sáu thiết kế khác cấu trúc
<!-- cong: min=2000 chay=1 muc="Thiết kế" muc="Giao diện gọi" muc="Đánh đổi" muc="Tự phá" doclap -->

Mỗi người bị ép một cấu trúc để không ra sáu bản giống nhau. Kèm mã **chạy được** cho phần khó nhất, qua được ít nhất 10 ca của V0. Nói thẳng cấu trúc này thua ở đâu.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bảng luật khai báo: dữ liệu quyết định, mã chỉ đọc bảng | `V1/S1.md` |
| S2 | Chuỗi bước bất biến: mỗi bước vào ra rõ, không trạng thái ẩn | `V1/S2.md` |
| S3 | Kiểu dữ liệu chặt: trạng thái sai thì không biên dịch được | `V1/S3.md` |
| S4 | Chuyển thể lõi của nguồn tốt nhất tìm được, hoặc của một ngành khác đã giải bài này | `V1/S4.md` |
| S5 | Nhẹ và nhanh nhất: ít cấp phát, ít lớp, đo bằng số | `V1/S5.md` |
| S6 | Kế hoạch kiểm thử: tầng nào, sinh ngẫu nhiên gì, tính chất nào phải luôn đúng, đo gì, điều gì chứng minh là xong. Kèm bộ kiểm mẫu chạy được trên một bản giả | `V1/S6.md` |

## V1c · Chốt thiết kế
<!-- cong: min=1800 vai="S1" muc="Chọn" muc="Hợp đồng" muc="Hai hướng cho phần khó" muc="Chia file" muc="Ý không nhận" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Chọn hướng, lấy ý hay nhất từ mỗi bản, ghi ý nào không nhận và vì sao. Viết hợp đồng: mọi kiểu và hàm `public`, từng kết quả trả về, từng lỗi. Ghi **hai thuật toán khác nhau** cho phần khó nhất (hướng A, hướng B). Chia file không trùng cho S1–S6, có đường dẫn, **mỗi người một file test riêng**. Đề có dữ liệu mẫu thì ghép thành một bản duy nhất, khóa nhãn, tách phần dành cho vòng chốt. Dựng khung build và kiểu dữ liệu chung, commit vào nhánh của đề | `V1c/S1.md` |

## V2 · Thử dùng hợp đồng trước khi có mã
<!-- cong: min=1200 chay=2 muc="Đã thử" muc="Phải đổi" muc="Tự phá" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soạn nháp nội dung các file tài liệu trong `write_set` từ kết quả V0, để trong file nộp | `V2/S1.md` |
| S2 | Viết 40 dòng gọi hợp đồng như người ghép vào app Android: xoay máy, app bị giết rồi mở lại, gọi từ hai luồng | `V2/S2.md` |
| S3 | Viết ít nhất 10 bài test với hợp đồng: ca đúng, thiếu dữ liệu, sai kiểu, ca biên, và ca phải đỏ khi chưa có mã. Chạy hết, ghi mã thoát | `V2/S3.md` |
| S4 | Diễn tả 60 ca khó của V0 bằng hợp đồng. Ca nào không diễn tả được, phải thêm gì | `V2/S4.md` |
| S5 | Đo khung rỗng: thời gian, cấp phát, dung lượng `.jar`. Hợp đồng này có ép phải cấp phát ở đường nóng không | `V2/S5.md` |
| S6 | Đối chiếu hợp đồng với từng hành vi H1, H2… và từng dòng đặc tả được trỏ tới | `V2/S6.md` |

## V2c · Khóa hợp đồng
<!-- cong: min=500 vai="S1" muc="Đã đổi" muc="Không đổi và vì sao" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa hợp đồng theo V2, đưa bản nháp tài liệu ở `V2/S1.md` vào `write_set`, **chép lại bảng chia file bản cuối** vào file nộp, commit. Từ đây không ai tự đổi hợp đồng: cần đổi thì mở một mã tranh cãi | `V2c/S1.md` |

## V3 · Viết song song
<!-- cong: min=1000 chay=3 muc="Đã làm" muc="Đã chạy" muc="Tự phá" doclap commit=1 -->

Theo bảng chia file ở `V2c/S1.md`. Test trước, thấy đỏ, rồi mới mã.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Phần khó nhất, **hướng A**, kèm test riêng của mình | `V3/S1.md` |
| S2 | Phần khó nhất, **hướng B**, không đọc bản A, kèm test riêng của mình | `V3/S2.md` |
| S3 | Phần thứ hai trong bảng chia file, kèm test | `V3/S3.md` |
| S4 | Phần thứ ba trong bảng chia file, kèm test | `V3/S4.md` |
| S5 | Test hành vi viết từ đề cho H1, H2…, **không nhìn mã**. Phải đỏ khi chưa có mã | `V3/S5.md` |
| S6 | Test ngẫu nhiên có hạt giống theo các tính chất ở V1/S6, test phá, bài đo thời gian và bộ nhớ | `V3/S6.md` |

## V4 · Soi chéo và cho thi
<!-- cong: min=1500 chay=4 muc="Kết quả" muc="Hơn kém" muc="Tự phá" -->

Ghi lại sáu SHA của V3 trước khi làm. Muốn chạy hướng A và hướng B thì dựng **hai bản sạch riêng** bằng `git clone` vào hai thư mục tạm: mỗi bản lấy nhánh của đề, ghép phần của S3, S4, S5, S6 và **chỉ một** hướng. Ghép cả hai vào một chỗ là số đo vô nghĩa. Không đụng nhánh của đề, không ghép gì vào nhánh của mình.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soi bản B: 3 điều bản B hơn bản mình, 5 ca làm nó hỏng, có lệnh | `V4/S1.md` |
| S2 | Soi bản A: 3 điều bản A hơn bản mình, 5 ca làm nó hỏng, có lệnh | `V4/S2.md` |
| S3 | Soi phần của S4: đọc trọn mã, 5 ca phá, đột biến 10 chỗ xem test của họ có đỏ không | `V4/S3.md` |
| S4 | Soi phần của S3: đọc trọn mã, 5 ca phá, đột biến 10 chỗ xem test của họ có đỏ không | `V4/S4.md` |
| S5 | Chạy **mọi** test trên hướng A (nhánh `--s1`) và hướng B (nhánh `--s2`), lập bảng so từng ca | `V4/S5.md` |
| S6 | Đo hướng A và hướng B cùng điều kiện, 10 lượt: thời gian, cấp phát, số dòng, độ phức tạp với đầu vào dài dần | `V4/S6.md` |

## V4c · Quyết và ghép
<!-- cong: min=800 vai="S6" muc="Quyết định" muc="Lấy thêm từ bản thua" muc="Đã chạy" chay=2 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Chọn hướng A hay B theo **số**, không theo ai viết. Lấy thêm ý hay và các bài test hữu ích của bản kia. Ghép từ nhánh gốc của V3, không ghép bản thử của ai ở V4. Chạy toàn bộ test sau mỗi lần ghép. Trong nhánh cuối chỉ còn một thuật toán | `V4c/S6.md` |

## V5 · Phá theo sáu trục
<!-- cong: min=1500 chay=5 muc="Đã thử" muc="Tranh cãi" muc="Tự phá" -->

Lỗi nào cũng có mã và lệnh tái hiện. Làm trên bản đã ghép. Mỗi trục ít nhất **15 phép thử khác nhau**. Ca nào không áp dụng được cho module này thì thay bằng ca cùng trục và nói vì sao. Không ra lỗi thì phép thử đang quá hiền: đổi cách phá, rồi mới được ghi 0 lỗi.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đầu vào xấu: rỗng, rất dài, sai mã chữ, biên số, không dấu, ký tự lạ, hai ý trong một câu | `V5/S1.md` |
| S2 | Gọi hai lần, song song, hủy giữa chừng, thứ tự lạ, gọi lại từ bên trong chính nó | `V5/S2.md` |
| S3 | Thời gian và trạng thái: đổi múi giờ, đồng hồ lùi, qua nửa đêm, cuối tháng, năm nhuận, dữ liệu của phiên bản cũ | `V5/S3.md` |
| S4 | Nặng: 100 lần dữ liệu thường, cấp phát, rò bộ nhớ, thời gian nổ theo độ dài | `V5/S4.md` |
| S5 | Người dùng thật: 60 tình huống mới chưa có ở V0. Riêng tư, quyền, giấy phép, chuỗi lộ trong nhật ký hay thông báo lỗi | `V5/S5.md` |
| S6 | Đối chiếu từng câu của đề và đặc tả được trỏ tới: câu nào chưa có test giữ | `V5/S6.md` |

## V5c · Chia lỗi
<!-- cong: min=300 vai="S1" muc="Chia theo file" -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đọc `TRANH_CAI.md`. Tự chạy lại từng lỗi CHẶN. Gộp lỗi cùng gốc, chia cho S1–S4 **theo file** mã và file test, không ai chung file. Dành file test riêng cho S5 và S6. Không còn lỗi CHẶN và NÊN thì ghi "Không còn lỗi" | `V5c/S1.md` |

## V6 · Sửa
<!-- cong: min=800 chay=3 muc="Đã làm" muc="Đã chạy" muc="Tự phá" -->

Mỗi người commit vào nhánh của mình. Sửa ở **gốc**, rồi tìm chỗ khác cùng kiểu sai. Nhóm của mình trống thì chạy lại ba phép kiểm khó nhất của V5, ghi kết quả, không commit cho có.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa nhóm lỗi 1. Mỗi lỗi một bài test **đỏ trước khi sửa, xanh sau khi sửa**, ghi cả hai mã thoát | `V6/S1.md` |
| S2 | Sửa nhóm lỗi 2. Mỗi lỗi một bài test **đỏ trước khi sửa, xanh sau khi sửa**, ghi cả hai mã thoát | `V6/S2.md` |
| S3 | Sửa nhóm lỗi 3. Mỗi lỗi một bài test **đỏ trước khi sửa, xanh sau khi sửa**, ghi cả hai mã thoát | `V6/S3.md` |
| S4 | Sửa nhóm lỗi 4. Mỗi lỗi một bài test **đỏ trước khi sửa, xanh sau khi sửa**, ghi cả hai mã thoát | `V6/S4.md` |
| S5 | Tìm mọi chỗ khác trong mã cùng kiểu sai với các lỗi đã báo, viết test cho từng chỗ | `V6/S5.md` |
| S6 | Viết thêm ca kiểm cho hành vi mà `V5/S6.md` nói chưa có test giữ | `V6/S6.md` |

## V6c · Ghép bản sửa
<!-- cong: min=500 vai="S6" muc="Đã ghép" muc="Đã chạy" chay=2 commit=1 lap="V5" -->

Còn mã CHẶN đang mở thì script tự quay lại V5, tối đa hai lần, chỉ trên phần đã đổi.

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Ghép từng nhánh sửa, chạy lại toàn bộ test sau mỗi lần ghép. Cập nhật trạng thái **từng** mã lỗi ở mục "Tranh cãi" | `V6c/S6.md` |

## V7 · Làm cho hơn hẳn
<!-- cong: min=1200 chay=3 muc="Đã làm" muc="Trước và sau" muc="Tự phá" -->

Bài đã đúng, giờ làm cho nó **tốt**. Mỗi người một trục, commit vào nhánh của mình, mỗi ý một commit. Không đổi hành vi đã có test. Ý nào không đo được là hơn thì bỏ, ghi lại vì sao bỏ.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Gọn hơn: bỏ lớp thừa, trạng thái thừa, nhánh chết. Mục tiêu ít dòng hơn mà đọc dễ hơn | `V7/S1.md` |
| S2 | Nhanh và nhẹ hơn: đo đoạn nóng, đổi thuật toán hoặc cách bố trí dữ liệu, số trước và sau 10 lượt | `V7/S2.md` |
| S3 | Test mạnh hơn: đột biến ít nhất 40 chỗ trong mã, chỗ nào test vẫn xanh thì thêm ca bắt được nó | `V7/S3.md` |
| S4 | Dễ gọi hơn: đọc giao diện `public` như người mới, bỏ bớt khái niệm, `README.md` của module có mã mẫu chạy được | `V7/S4.md` |
| S5 | Hợp người Việt hơn: thêm 100 ca đời thường nữa, sửa mọi câu chữ người dùng nhìn thấy | `V7/S5.md` |
| S6 | Dễ ghép hơn: nạp module như một dự án con của một Gradle khác, gọi thử từ một module giả, soi `.jar` xem có lớp nào lộ thừa, bytecode đúng Java 17 | `V7/S6.md` |

## V7c · Ghép bản nâng
<!-- cong: min=500 vai="S6" muc="Đã ghép" muc="Không ghép và vì sao" muc="Đã chạy" chay=2 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Ghép từng ý có số hoặc lý do rõ, theo thứ tự S3, S1, S2, S4, S5, S6. Chạy toàn bộ test sau mỗi lần ghép. Hỏng thì bỏ đúng ý đó | `V7c/S6.md` |

## V8c · Viết báo cáo
<!-- cong: min=400 vai="S1" muc="Đã viết" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Viết `tasks/ket-qua/<mã>.md` theo `tasks/ket-qua/_MAU_BAO_CAO.md`, kiểm đủ mọi file trong `write_set`, commit | `V8c/S1.md` |

## V9 · Soát trên bản đã commit
<!-- cong: min=700 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" muc="Tự phá" -->

Mỗi chỗ phải sửa ghi file, dòng, và **bản thay thế viết sẵn**.

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Clone sạch nhánh của đề ra chỗ mới, bộ nhớ đệm Gradle mới, chạy `check` từ đầu, rồi chạy lại 3 lần xem có lúc xanh lúc đỏ | `V9/S2.md` |
| S3 | Đọc toàn bộ diff như người ngoài: file lạ, chú thích thừa, chuỗi giống khóa, mã chết, tên khó hiểu | `V9/S3.md` |
| S4 | So file đã đổi với `write_set`, so nguồn ngoài với giấy phép, soi phụ thuộc lúc chạy | `V9/S4.md` |
| S5 | Kiểm báo cáo và tài liệu: mỗi câu có bằng chứng không, chạy lại từng lệnh ghi trong đó | `V9/S5.md` |
| S6 | Viết phần "chưa kiểm được" và việc nên làm tiếp trên PC. Thử đóng vai người ghép: chỉ đọc README, gọi được module trong 10 phút không | `V9/S6.md` |

## V9c · Sửa và chốt
<!-- cong: min=300 vai="S1" muc="Đã sửa" muc="Không sửa và vì sao" muc="Đã chạy" chay=1 commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V9, chạy `check` lần cuối **sau** lần sửa cuối, commit | `V9c/S1.md` |
