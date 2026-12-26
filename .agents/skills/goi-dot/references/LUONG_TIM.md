# Luồng TÌM · chọn nguồn, so công nghệ, tra cách làm

Dùng khi câu trả lời là một **lựa chọn**. Vòng có chữ `c` là vòng chốt, một người làm. Trong một vòng **không ai cần bài của người cùng vòng**.

Vì sao nhiều vòng: quét một lượt chỉ ra thứ dễ thấy. Soi chéo loại link sai và lời quảng cáo. Quét lần hai bằng đường khác mới ra thứ hiếm. Chấm độc lập chặn việc cả nhóm hùa theo nhau. Chạy thử, bị chê, rồi đối chất mới là bằng chứng cuối.

## V0 · Hiểu đề từ sáu phía
<!-- cong: min=1200 nguon=3 muc="Hiểu đề" muc="Thước đề xuất" muc="Bản đồ tìm" muc="Tự phá" doclap -->

Mỗi người đề xuất thước chấm và bản đồ tìm **theo phía của mình**: ít nhất 15 cụm từ khóa Anh, Trung, Nhật, Hàn, Việt, và ba nơi tìm mà người khác khó nghĩ ra. Đã thử vài cụm để biết cụm nào ra hàng.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Phía độ đúng: câu hỏi thật là gì, 3 cách trả lời trông đúng mà sai. Kiểm `source _trao-doi/moi-truong.sh` rồi `chay_nang true`. Riêng S1 ở vòng này được sửa file `moi-truong.sh` nếu hỏng, ghi rõ đã sửa gì | `V0/S1.md` |
| S2 | Phía tốc độ, RAM, dung lượng, pin. Viết **phép thử chung** chạy được cho mọi ứng viên: đầu vào, lệnh, thước, ca phải trả về "không" | `V0/S2.md` |
| S3 | Phía giấy phép, ABI, phiên bản hệ điều hành, chạy không mạng. Danh sách điều kiện loại ngay | `V0/S3.md` |
| S4 | Phía bảo trì: sáu tháng nữa chỗ nào đau, dấu hiệu repo sắp chết, giá phải trả khi gỡ ra | `V0/S4.md` |
| S5 | Phía người dùng Việt: họ cảm nhận được gì khi chọn khác đi. 30 đầu vào thật mà ứng viên phải xử được | `V0/S5.md` |
| S6 | Phía ghép vào dự án: chi phí, chỗ đề mơ hồ hoặc tự mâu thuẫn, phương án "tự viết bản nhỏ nhất" tốn bao nhiêu | `V0/S6.md` |

## V0c · Khóa kế hoạch và thước đo
<!-- cong: min=1500 vai="S1" muc="Điều kiện loại" muc="Thước" muc="Sáu mảng" muc="Nhóm chấm" muc="Bộ thử đã khóa" muc="Góp ý không nhận" -->

Khóa thước **trước khi** thấy ứng viên. Từ đây thước không đổi. **Mảng** là chỗ mỗi người đi tìm. **Nhóm chấm** là câu hỏi của đề: đề hỏi ba câu thì ba nhóm, đề hỏi một câu thì một nhóm. Mỗi dòng một nhóm, `- <tên ngắn>: <câu hỏi>`.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Gộp sáu bài V0 thành kế hoạch: điều kiện loại ngay, 5–7 tiêu chí có trọng số và cách chấm từng mức 0, 50, 100, phép thử chung, sáu mảng tìm không trùng nhau phủ hết các nhóm chấm. Mục "Bộ thử đã khóa": danh sách đầu vào có mã, nguồn, giấy phép, đáp án, tập chỉnh và tập báo số, để mọi người đo trên **cùng một thứ** | `V0c/S1.md` |

## V1 · Quét rộng
<!-- cong: min=5000 nguon=12 muc="Thẻ ứng viên" muc="Đã tìm mà không ra" muc="Tự phá" doclap -->

Xem qua ít nhất 20 thứ, viết thẻ đầy đủ cho **ít nhất 8**. Mỗi thẻ có link, SHA thật, ngày, giấy phép mã và model, file đã đọc, và **một điều chỉ biết được khi mở mã**. Tìm tới khi ba cách tìm mới liên tiếp không ra gì mới.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Mảng 1 | `V1/S1.md` |
| S2 | Mảng 2 | `V1/S2.md` |
| S3 | Mảng 3 | `V1/S3.md` |
| S4 | Mảng 4 | `V1/S4.md` |
| S5 | Mảng 5 | `V1/S5.md` |
| S6 | Mảng 6 | `V1/S6.md` |

## V2 · Soi chéo vòng tròn
<!-- cong: min=2500 nguon=8 muc="Sai hoặc thiếu" muc="Lý do không nên dùng" muc="Chỗ chưa tìm" muc="Tự phá" -->

Mở lại **nguồn gốc**, không tin thẻ. Kiểm từng SHA bằng cách lấy đúng commit đó về, từng giấy phép bằng chính file `LICENSE`. Đọc issue đang mở và lời chê. Mỗi thẻ một kết luận: giữ, sửa, bỏ.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Soi mọi thẻ của S2 ở V1, thêm 3 ứng viên bị bỏ sót | `V2/S1.md` |
| S2 | Soi mọi thẻ của S3, thêm 3 ứng viên bị bỏ sót | `V2/S2.md` |
| S3 | Soi mọi thẻ của S4, thêm 3 ứng viên bị bỏ sót | `V2/S3.md` |
| S4 | Soi mọi thẻ của S5, thêm 3 ứng viên bị bỏ sót | `V2/S4.md` |
| S5 | Soi mọi thẻ của S6, thêm 3 ứng viên bị bỏ sót | `V2/S5.md` |
| S6 | Soi mọi thẻ của S1, thêm 3 ứng viên bị bỏ sót | `V2/S6.md` |

## V3 · Quét lần hai bằng đường khác
<!-- cong: min=3000 nguon=8 muc="Tìm được thêm" muc="Đường đã đi" muc="Tự phá" doclap -->

Chỉ tính thứ **chưa có** trong V1 và V2. Mỗi người bị ép một đường đi mà vòng trước ít ai đi. Đi cho **mọi** mảng, không chỉ mảng của mình. Không ra gì mới thì chứng minh đã tìm kỹ.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bài báo và báo cáo kỹ thuật 18 tháng gần nhất có kèm mã hoặc model, lần theo trích dẫn hai chiều | `V3/S1.md` |
| S2 | Bản nhỏ và nhanh: bản lượng tử hóa, bản cắt gọn, bản port sang C, Rust, WASM của những thứ đã biết | `V3/S2.md` |
| S3 | Nguồn Trung, Nhật, Hàn: Gitee, ModelScope, Zenn, Qiita, Naver, blog kỹ thuật của hãng điện thoại | `V3/S3.md` |
| S4 | Fork còn sống của repo đã chết, nhánh chưa ghép, pull request bị bỏ quên | `V3/S4.md` |
| S5 | App mã mở đang có người dùng thật: họ dùng gì cho việc này, đổi từ gì sang gì và vì sao, đọc trong lịch sử commit | `V3/S5.md` |
| S6 | Không lấy gì cả: viết **bản nhỏ nhất tự làm** cho phần cốt lõi, chạy thử trong thư mục tạm, ghi được bao nhiêu phần trăm nhu cầu với bao nhiêu dòng. Đặt mã `local/<tên>` để đem chấm như mọi ứng viên | `V3/S6.md` |

## V4 · Bù lỗ và chạy thử lần đầu
<!-- cong: min=2500 chay=4 muc="Trả lời bản soi" muc="Đã chạy" muc="Ba cái tốt nhất" muc="Tự phá" -->

Ai cũng nhận lại mảng của mình ở V1, cộng những thứ V3 tìm được thuộc mảng đó. Dùng đúng phép thử chung đã khóa ở V0c.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Mảng 1: **trả lời từng điểm** bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S1.md` |
| S2 | Mảng 2: trả lời từng điểm bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S2.md` |
| S3 | Mảng 3: trả lời từng điểm bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S3.md` |
| S4 | Mảng 4: trả lời từng điểm bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S4.md` |
| S5 | Mảng 5: trả lời từng điểm bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S5.md` |
| S6 | Mảng 6: trả lời từng điểm bản soi, đọc trọn file lõi của 3 ứng viên tốt nhất, chạy ít nhất một phép thử trên mỗi cái | `V4/S6.md` |

## V5 · Chấm độc lập
<!-- cong: min=1200 muc="Bảng điểm" muc="Kịch bản phá" muc="Tự phá" doclap diem -->

Cùng thước, nhưng mỗi người chấm với một nỗi lo riêng. Chấm **mọi** ứng viên đã qua điều kiện loại, ít nhất năm cái mỗi nhóm. Không đủ thì tìm thêm bằng ba đường mới, vẫn thiếu thì chấm hết số có và ghi rõ là thiếu, không hạ điều kiện loại. Kết thúc mục "Bảng điểm" bằng khối ba cột cách nhau bằng dấu tab: `nhóm` (đúng tên ở mục "Nhóm chấm" của V0c), mã ứng viên `chu-kho/ten-kho` hoặc `chu-kho/ten-kho-bien-the` viết thường, `điểm 0-100`. Script tính trung vị và độ lệch, chọn UV1…UV6: mỗi nhóm có ứng viên thì có ít nhất một suất, phần còn lại lấy cái cao nhất và cái bị chấm lệch nhau nhất.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Lo kết quả sai. Viết kịch bản khiến ứng viên dẫn đầu cho ra kết quả sai | `V5/S1.md` |
| S2 | Lo chậm và nặng trên máy 6 GB RAM. Viết kịch bản làm nó tràn bộ nhớ | `V5/S2.md` |
| S3 | Lo giấy phép, ABI, bản Android. Viết kịch bản bị buộc gỡ bỏ | `V5/S3.md` |
| S4 | Lo bị bỏ rơi, không ai bảo trì. Viết kịch bản phải tự vá | `V5/S4.md` |
| S5 | Lo người dùng Việt thấy kỳ. Viết kịch bản họ tắt tính năng | `V5/S5.md` |
| S6 | Lo ghép vào tốn hơn viết mới. Viết kịch bản kẹt ở chỗ nối | `V5/S6.md` |

## V6 · Bênh: đọc sâu và chạy phép thử chung
<!-- cong: min=2500 chay=5 muc="Đã chạy" muc="Số đo" muc="Vì sao nên chọn" muc="Tự phá" -->

Đối chiếu ứng viên của mình với `XEP_HANG.md` trước khi đo. Bênh hết sức nhưng không giấu số xấu. Mã thử, cấu hình gốc và cấu hình đã chỉnh, hạt giống, số đo thô để ở chỗ để mã thử của bạn, kèm một lệnh dựng lại từ đầu. Người chê ở vòng sau chạy lại từ đúng những thứ đó.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | UV1: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S1.md` |
| S2 | UV2: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S2.md` |
| S3 | UV3: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S3.md` |
| S4 | UV4: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S4.md` |
| S5 | UV5: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S5.md` |
| S6 | UV6: đọc trọn lõi, chạy phép thử chung ở V0c, chỉnh cấu hình cho nó đạt mức tốt nhất, rồi bênh | `V6/S6.md` |

## V7 · Chê: người khác chạy lại để bác
<!-- cong: min=2000 chay=4 muc="Đã chạy lại" muc="Chê" muc="Đổi ý" muc="Tự phá" -->

Chạy lại từ thư mục sạch, theo đúng lệnh người bênh ghi. Số lệch quá 20% thì tìm cho ra vì sao.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bác bài bênh UV2 ở `V6/S2.md`: chạy lại số đo, tìm 3 ca làm nó hỏng | `V7/S1.md` |
| S2 | Bác bài bênh UV3 ở `V6/S3.md`: chạy lại số đo, tìm 3 ca làm nó hỏng | `V7/S2.md` |
| S3 | Bác bài bênh UV4 ở `V6/S4.md`: chạy lại số đo, tìm 3 ca làm nó hỏng | `V7/S3.md` |
| S4 | Bác bài bênh UV5 ở `V6/S5.md`: chạy lại số đo, tìm 3 ca làm nó hỏng | `V7/S4.md` |
| S5 | Bác bài bênh UV6 ở `V6/S6.md`: chạy lại số đo, tìm 3 ca làm nó hỏng | `V7/S5.md` |
| S6 | Bác bài bênh UV1 ở `V6/S1.md`: chạy lại số đo, tìm 3 ca làm nó hỏng. Viết đoạn mã nhỏ nhất cho thấy ghép nó vào Kotlin ra sao | `V7/S6.md` |

## V8 · Đối chất và điều kiện xấu
<!-- cong: min=2000 chay=4 muc="Trả lời bản chê" muc="Điều kiện xấu" muc="Xếp hạng của tôi" muc="Tự phá" -->

Trước hết trả lời từng lời chê nhắm vào ứng viên mình đã bênh ở V6: nhận, hoặc cãi bằng phép thử. Rồi lấy **hai ứng viên còn đứng vững nhất** theo bạn (đề có nhiều câu hỏi thì mỗi câu một cái), thử dưới một điều kiện xấu. Cuối cùng xếp hạng lại, nói rõ điều gì đã làm mình đổi ý.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Đầu vào **phải bị từ chối**: ít nhất 50 ca, đếm số lần nó nhận bừa | `V8/S1.md` |
| S2 | Bó tài nguyên: 1 rồi 2 luồng CPU (`taskset`), trần bộ nhớ (`ulimit -v` hoặc cgroup), chạy 30 phút liên tục xem có rò | `V8/S2.md` |
| S3 | Rút mạng (`unshare -n`), dựng lại từ nguồn sạch ở phiên bản khóa cứng, soi `.so` bằng `readelf` cho cả `arm64-v8a` và `x86_64` | `V8/S3.md` |
| S4 | Đường rút lui: gỡ nó ra và thay bằng ứng viên thứ hai mất bao nhiêu chỗ sửa. Viết giao diện chung mà cả hai cùng cắm vừa, chạy thử | `V8/S4.md` |
| S5 | Đầu vào tiếng Việt thật và khó: giọng vùng miền, không dấu, chen tiếng Anh, tên tự đặt, ít nhất 50 ca | `V8/S5.md` |
| S6 | Bị hủy giữa chừng, gọi 1.000 lần liên tiếp, gọi song song, file model hỏng một byte | `V8/S6.md` |

## V9c · Viết kết quả
<!-- cong: min=800 vai="S1" muc="Đã viết" muc="Bất đồng còn lại" muc="Điều sẽ khiến đổi ý" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Viết **mọi file trong `write_set`** đúng dạng đề đòi, chỉ dùng điều có trong V1 tới V8. Hai bên còn bất đồng thì ghi cả hai ý và số của mỗi bên. ADR theo `docs/quyet-dinh/_MAU.md`, báo cáo theo `tasks/ket-qua/_MAU_BAO_CAO.md`. Commit vào nhánh của đề | `V9c/S1.md` |

## V10 · Soát trên bản đã commit
<!-- cong: min=800 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" muc="Tự phá" -->

Mỗi chỗ phải sửa ghi: câu nào, sai gì, **câu thay thế viết sẵn**.

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Mở lại từng link, SHA, giấy phép trong kết quả | `V10/S2.md` |
| S3 | Chạy lại từng lệnh trong kết quả từ thư mục sạch | `V10/S3.md` |
| S4 | Đối chiếu từng dòng của đề: đủ chưa, đúng dạng chưa | `V10/S4.md` |
| S5 | Viết lập luận mạnh nhất rằng kết luận này sai. Đọc như một người dùng Việt chưa biết gì: câu nào khó hiểu | `V10/S5.md` |
| S6 | Đóng vai người sẽ ghép nó vào app ngày mai: còn thiếu gì để bắt tay làm ngay | `V10/S6.md` |

## V10c · Sửa và chốt
<!-- cong: min=400 vai="S1" muc="Đã sửa" muc="Không sửa và vì sao" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V10, commit, ghi điều chưa kiểm được | `V10c/S1.md` |
