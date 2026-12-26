# Luồng HÌNH · dựng nhân vật, hoạt ảnh, thứ phải đẹp

Khác luồng viết mã ở một điểm: **không có test nào nói được là đẹp**. Nên sáu người dựng sáu con độc lập, chấm mù, giữ hai con, đấu tiếp, rồi cả nhóm dồn sức vào một. Vòng có chữ `c` là vòng chốt. Trong một vòng **không ai cần bài của người cùng vòng**.

## V0 · Học nghề và dựng xưởng
<!-- cong: min=1500 chay=2 nguon=4 muc="Tôi xem được ảnh không" muc="Học được gì" muc="Dễ hỏng" muc="Tự phá" doclap -->

Ai cũng làm trước một việc: tự sinh một ảnh PNG có ba hình màu ngẫu nhiên, mở bằng công cụ xem ảnh, tả lại, rồi so với dữ liệu gốc. Ghi kết quả vào mục "Tôi xem được ảnh không". Ai cần Blender ở vòng này thì tự tải bản LTS về thư mục tạm của mình, kiểm mã băm, chạy qua `chay_nang`: đừng chờ S1.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Kiểm `source _trao-doi/moi-truong.sh` rồi `chay_nang true`. Riêng S1 ở vòng này được sửa file `moi-truong.sh` nếu hỏng. Cài công cụ dựng hình theo đề vào `_trao-doi/cong-cu/` cho cả nhóm dùng từ V0c, dựng một khối cầu, kết xuất, xuất `.glb`, mở lại. Ghi thời gian một ảnh 512 px ở vài mức mẫu | `V0/S1.md` |
| S2 | Trần tài nguyên trên điện thoại: tam giác, xương, ảnh màu, dung lượng. Tìm số thật từ game di động và bộ vẽ được đề nhắc tới | `V0/S2.md` |
| S3 | Tìm và đọc **skill, quy trình, script** cho agent dựng nhân vật: 8 nguồn, giấy phép, chạy thử hai cái. Cái nào nhìn–sửa thật, cái nào chỉ là lời khuyên | `V0/S3.md` |
| S4 | Cách dựng nhân vật tròn mềm bằng mã: khối tan vào nhau, chia nhỏ mặt, trường khoảng cách, nặn theo đường cong. Thử hai cách trên một cái đầu có tai, so lưới ra | `V0/S4.md` |
| S5 | Gu: 20 nhân vật nhỏ được yêu thích, mỗi con nói đúng **một** điều làm nó đáng yêu, đo được bằng tỉ lệ hay nhịp. Vì sao con khác nhìn rẻ tiền | `V0/S5.md` |
| S6 | Hoạt ảnh bằng mã: cách đặt khung chính, làm mềm, chống trượt chân, nối vòng lặp. Viết máy đo vòng lặp kín và quãng trượt chân, thử trên một khối nảy | `V0/S6.md` |

## V0c · Khóa bảng nhân vật và xưởng chung
<!-- cong: min=1500 vai="S1" muc="Bảng nhân vật" muc="Trần" muc="Script chung" muc="Thước chấm" chay=2 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Khóa: tỉ lệ bằng số, bảng màu, ba điều không được mất, danh sách động tác, trần tài nguyên. Ghi ai xem được ảnh, ai không: người không xem được thì chỉ đo, để trống điểm cảm nhận. Commit: script kết xuất bảng ảnh cố định (một lần mở Blender ra đủ tám ảnh nền trong suốt, ghép nền và bóng đen làm sau, ngoài `chay_nang`), script xuất và kiểm `.glb`, script đo hoạt ảnh, khung `kiem.py`, lệnh dựng chung, và **script xáo bài**: lấy bảng ảnh đã nộp của một vòng, bỏ bài của người đang xem, đổi tên ngẫu nhiên, cất bảng đối chiếu riêng cho người chốt. Đo ba bảng gần trần lưới: một bảng phải dưới 60 giây, chậm hơn thì hạ mẫu hoặc cỡ ảnh. Sáu người mỗi người chín bảng là 54 bảng xếp hàng, ghi thời gian dự trù V1 | `V0c/S1.md` |

## V1 · Sáu con, sáu cách dựng
<!-- cong: min=2000 chay=5 muc="Hành trình" muc="Bản tốt nhất" muc="Tự phá" doclap commit=1 -->

Mỗi người một **con khác hẳn**, chỉ khối và màu, chưa xương. Cùng bảng nhân vật, khác cách dựng và khác tính cách. Tối thiểu 8 vòng nhìn–sửa. Mã để ở thư mục con mang tên vai mình trong `write_set`. Mục "Hành trình": mỗi vòng một dòng, đổi gì, khá lên hay tụt. Để bảng ảnh đánh số và bảng tốt nhất ở chỗ để mã thử của mình: vòng sau chấm trên đúng những ảnh đó.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Tròn mềm như bột nếp, ít chi tiết nhất có thể | `V1/S1.md` |
| S2 | Gọn khối, cạnh vát rõ, bóng mạnh nhất ở 40 px | `V1/S2.md` |
| S3 | Dáng thật có xương sống, cổ và lưng cong, chất rồng nhất | `V1/S3.md` |
| S4 | Đầu rất to, thân bé, mọi biểu cảm dồn vào mắt và tai | `V1/S4.md` |
| S5 | Mềm như mây: bờm và đuôi bông, viền không sắc | `V1/S5.md` |
| S6 | Vụng về đáng yêu: tay chân ngắn, bụng tròn, hơi lệch | `V1/S6.md` |

## V2 · Chấm mù
<!-- cong: min=1200 muc="Ba câu trả lời" muc="Chấm" muc="Chỗ tệ nhất từng con" muc="Tự phá" -->

**Vòng này đảo thứ tự khởi động:** chưa đọc sổ tay, bài chốt, bài V1, nhánh, lời nhắn hay sổ tranh cãi. Chạy script xáo bài, mở ảnh, trả lời ba câu cho từng con và **ghi vào file nộp trước**. Xong mới đọc phần còn lại, mở mã để soi lưới, và chấm theo thước ở V0c. Không kết xuất lại: dùng bảng tốt nhất đã nộp. **Không chấm con của mình.** Mỗi con: một điều phải giữ, một điều phải bỏ, câu sửa cụ thể.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Chấm năm con kia, để ý bóng đen từ 8 hướng | `V2/S1.md` |
| S2 | Chấm năm con kia, để ý bản 40 px trên bốn nền | `V2/S2.md` |
| S3 | Chấm năm con kia, để ý lưới: gắn xương có nổi không, chỗ nào sẽ rách | `V2/S3.md` |
| S4 | Chấm năm con kia, để ý dựng lại và sửa có dễ không | `V2/S4.md` |
| S5 | Chấm năm con kia như người dùng Việt lần đầu thấy: muốn nuôi con nào, vì sao | `V2/S5.md` |
| S6 | Chấm năm con kia, để ý bốn cạnh màn hình: bám mép, lộn ngược, nhìn nghiêng | `V2/S6.md` |

## V2c · Giữ hai con
<!-- cong: min=800 vai="S6" muc="Bảng điểm chung" muc="Hai con đi tiếp" muc="Mượn gì từ bốn con kia" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Giải mã từng phiếu, bỏ điểm tự chấm, ghi số phiếu mỗi con. Cộng trung vị từng dòng. Giữ con tổng cao nhất, và trong các con còn lại từ trung bình trở lên lấy con **bị chấm lệch nhau nhất**, vì con gây tranh cãi thường là con có cá tính. Không có con nào thì lấy con đứng nhì. **Đưa mã của đúng hai con đó** từ nhánh V1 vào hai thư mục riêng trên nhánh chung, dựng thử cả hai từ cây sạch, ghép ảnh sáu con cho chủ xem, commit. Ghi đường dẫn, lệnh dựng, và mỗi con mượn gì từ bốn con kia. Chia: S1, S2, S3 theo con thứ nhất, S4, S5, S6 theo con thứ hai, mỗi người một vùng: đầu và mặt, thân và chân, đuôi, tai, sừng và khăn | `V2c/S6.md` |

## V3 · Đấu vòng hai
<!-- cong: min=1500 chay=4 muc="Hành trình" muc="Trước và sau" muc="Tự phá" doclap commit=1 -->

Mỗi người chỉ sửa vùng của mình, tối thiểu 8 vòng nhìn–sửa. Luôn kết xuất cả con để chắc vùng mình không làm hỏng tổng thể.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Con thứ nhất: đầu, mặt, mắt với bốn trạng thái mở, nhắm, mở to, híp cười | `V3/S1.md` |
| S2 | Con thứ nhất: thân, chân, bàn chân có chỗ bám mép | `V3/S2.md` |
| S3 | Con thứ nhất: đuôi lá, tai, sừng, khăn đổi màu và chuông | `V3/S3.md` |
| S4 | Con thứ hai: đầu, mặt, mắt với bốn trạng thái mở, nhắm, mở to, híp cười | `V3/S4.md` |
| S5 | Con thứ hai: thân, chân, bàn chân có chỗ bám mép | `V3/S5.md` |
| S6 | Con thứ hai: đuôi lá, tai, sừng, khăn đổi màu và chuông | `V3/S6.md` |

## V3c · Ghép và chọn một con
<!-- cong: min=1000 vai="S1" muc="Đã ghép" muc="Chọn" muc="Đã chạy" chay=2 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Ghép hai con, kết xuất cùng bảng. Chọn theo điểm V2 và bảng mới, không theo ai làm. Con không chọn vẫn giữ mã trong bài nộp để chủ xem. Dọn nhánh của đề còn một con. Khóa lưới: từ đây không đổi số đỉnh. Khóa **bảng xương chung** cho V4: tên, trục, đơn vị, tư thế nghỉ, số đốt đuôi, tai, khăn, và một bộ dữ liệu thử mà cả hai hướng cùng xuất theo | `V3c/S1.md` |

## V4 · Xương, và thử bẻ
<!-- cong: min=1500 chay=4 muc="Đã làm" muc="Đã bẻ thử" muc="Tự phá" commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Bộ xương **hướng A**: ít xương nhất mà đủ diễn, trọng số tự tính rồi chỉnh tay chỗ xẹp | `V4/S1.md` |
| S2 | Bộ xương **hướng B**: có xương điều khiển riêng cho bám chân và nhìn theo điểm, nướng ra xương thường khi xuất | `V4/S2.md` |
| S3 | Bộ thử 12 tư thế cực hạn, đo rách, xẹp thể tích, xuyên nhau. Viết để chạy được trên cả hai hướng | `V4/S3.md` |
| S4 | Chuỗi xương phụ đuôi, tai, khăn: máy tính lò xo theo thời gian thật bằng mã thuần, thử bị giật, bị bắt giữa đường, khung tới chậm | `V4/S4.md` |
| S5 | Đổi biểu cảm mắt, miệng, má và đổi màu khăn lúc chạy, không cần xuất lại | `V4/S5.md` |
| S6 | Mỗi động tác trong danh sách: vẽ 4–6 khung chính bằng lời và số đo góc, kèm bóng đen từng khung, trên lưới chưa gắn xương | `V4/S6.md` |

## V4c · Khóa bộ xương
<!-- cong: min=600 vai="S6" muc="Quyết định" muc="Chia động tác" muc="Đã chạy" chay=2 commit=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Chạy bộ thử của S3 trên cả hai hướng, chọn theo số. Ghép S4, S5. Khóa tên và số xương. Chia động tác cho sáu người, đều nhau, mỗi người có ít nhất một động tác lặp và một động tác một lần | `V4c/S6.md` |

## V5 · Diễn
<!-- cong: min=1500 chay=5 muc="Hành trình" muc="Số đo" muc="Tự phá" doclap commit=1 -->

Theo bảng chia ở `V4c/S6.md`. Mỗi động tác: khung chính dạng bậc thang → đúng dáng → làm mềm → trễ theo → xem ở cỡ thật. Tối thiểu 5 vòng nhìn–sửa mỗi động tác. Mỗi động tác phải lộ ra một nét tính cách: tò mò, hơi vụng, nghiêm túc khi giữ lời.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Nhóm động tác 1 | `V5/S1.md` |
| S2 | Nhóm động tác 2 | `V5/S2.md` |
| S3 | Nhóm động tác 3 | `V5/S3.md` |
| S4 | Nhóm động tác 4 | `V5/S4.md` |
| S5 | Nhóm động tác 5 | `V5/S5.md` |
| S6 | Nhóm động tác 6 | `V5/S6.md` |

## V6 · Đoán mù động tác
<!-- cong: min=1500 chay=2 muc="Ba câu trả lời" muc="Chấm" muc="Tranh cãi" muc="Tự phá" -->

**Vòng này đảo thứ tự khởi động:** chưa đọc sổ tay, bảng chia động tác, bài V5, lời nhắn hay sổ tranh cãi. Chạy script xáo bài trên dải khung cỡ thật đã nộp, đoán thú đang làm gì, **ghi vào file nộp trước**. Xong mới mở bảng tên để so, rồi đo. Đoán sai là một lỗi `CHẶN` của động tác đó. Chấm bảng 7 dòng ở `.agents/skills/ve-thu/SKILL.md` mục 5. Đây là kiểm nội bộ để sửa, chưa phải nghiệm thu: người xem khác họ sẽ chấm trên PC.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Xem động tác của S2, đo vòng lặp kín và trượt chân | `V6/S1.md` |
| S2 | Xem động tác của S3, đo vòng lặp kín và trượt chân | `V6/S2.md` |
| S3 | Xem động tác của S4, đo vòng lặp kín và trượt chân | `V6/S3.md` |
| S4 | Xem động tác của S5, đo vòng lặp kín và trượt chân | `V6/S4.md` |
| S5 | Xem động tác của S6, đo vòng lặp kín và trượt chân | `V6/S5.md` |
| S6 | Xem động tác của S1, và thử **nối**: từ giữa mỗi động tác chuyển sang bị bắt, chỗ nào giật | `V6/S6.md` |

## V7 · Sửa
<!-- cong: min=1000 chay=3 muc="Đã làm" muc="Trước và sau" muc="Tự phá" commit=1 -->

Người dựng sửa động tác của chính mình theo bản xem. Mỗi mã `CHẶN` phải được trả lời: sửa, hoặc cãi bằng bảng ảnh. Đang ở lượt lặp thì đọc bài V6 **cùng lượt** (thư mục có đuôi `-2`, `-3`). Động tác đã đạt mà không có lỗi mới thì để yên.

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa nhóm động tác 1 theo `V6/S6.md` | `V7/S1.md` |
| S2 | Sửa nhóm động tác 2 theo `V6/S1.md` | `V7/S2.md` |
| S3 | Sửa nhóm động tác 3 theo `V6/S2.md` | `V7/S3.md` |
| S4 | Sửa nhóm động tác 4 theo `V6/S3.md`. Giao thêm bản `spring.js` nhỏ kèm bộ đầu vào, đầu ra khớp với bản Kotlin nếu đề có phần lò xo | `V7/S4.md` |
| S5 | Sửa nhóm động tác 5 theo `V6/S4.md` | `V7/S5.md` |
| S6 | Sửa nhóm động tác 6 theo `V6/S5.md` | `V7/S6.md` |

## V7c · Ghép kho động tác
<!-- cong: min=600 vai="S6" muc="Đã ghép" muc="Bảng chấm" muc="Đã chạy" chay=2 commit=1 lap="V6" -->

| Ai | Việc | Nộp |
|---|---|---|
| S6 | Ghép mọi động tác vào một `.glb`, mở lại file đã xuất, so từng khung với bản gốc. Kết xuất dải khung 40 dp. Hoàn thiện `kiem.py` và trang xem. Đóng **gói chấm mù** cho PC: dải khung cỡ thật trên ba nền, tên ngẫu nhiên, đáp án để file riêng. Cập nhật trạng thái **từng** mã ở mục "Tranh cãi": động tác dưới 12/14, còn bị đoán sai, hoặc **đã đổi sau lần xem cuối** thì để `MỞ · CHẶN` tới khi có người đoán lại đúng bản đó. Hết lượt lặp mà còn mở thì liệt kê ra | `V7c/S6.md` |

## V8c · Viết báo cáo
<!-- cong: min=500 vai="S1" muc="Đã viết" muc="Rút ra cho skill" commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Viết mọi tài liệu trong `write_set`, gồm báo cáo theo `tasks/ket-qua/_MAU_BAO_CAO.md`. Mục "Rút ra cho skill": bước nào ở `.agents/skills/dung-thu-3d/SKILL.md` sai hoặc thiếu, câu thay thế viết sẵn | `V8c/S1.md` |

## V9 · Soát trên bản đã commit
<!-- cong: min=700 vai="S2,S3,S4,S5,S6" muc="Đã đối chiếu" muc="Phải sửa" muc="Tự phá" -->

| Ai | Việc | Nộp |
|---|---|---|
| S2 | Clone sạch, một lệnh dựng lại từ mã, chạy `check` của đề, so `.glb` và bảng ảnh với bản đã commit | `V9/S2.md` |
| S3 | `gltf-validator`, trần tài nguyên, file lạ, file quá lớn, giấy phép | `V9/S3.md` |
| S4 | Đọc mã dựng hình như người phải sửa nó tháng sau: đổi màu, đổi cỡ tai, thêm một động tác mất bao lâu. Làm thử một cái | `V9/S4.md` |
| S5 | Xem cả kho một lượt ở cỡ thật như người dùng: chỗ nào chán, chỗ nào phiền, chỗ nào muốn khoe | `V9/S5.md` |
| S6 | Đối chiếu từng dòng của đề và bảng "Hợp đồng phản ứng" trong đặc tả | `V9/S6.md` |

## V9c · Sửa và chốt
<!-- cong: min=300 vai="S1" muc="Đã sửa" muc="Không sửa và vì sao" muc="Đã chạy" chay=1 commit=1 write_set=1 -->

| Ai | Việc | Nộp |
|---|---|---|
| S1 | Sửa theo V9, chạy `check` lần cuối **sau** lần sửa cuối, commit | `V9c/S1.md` |
