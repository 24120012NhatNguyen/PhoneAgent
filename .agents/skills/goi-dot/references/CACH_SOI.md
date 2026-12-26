<!-- Cách làm riêng của luồng SOI. Đưa vào {{CACH_LAM}} của tin đầy đủ. Sửa cách soi thì sửa ở đây. -->
Việc này trả ra **danh sách lỗi hoặc chỗ thiếu mà người khác tái hiện được**. Một lỗi thật có lệnh chạy ra đáng hơn hai mươi nhận xét.

**Thế nào là một lỗi.** Có người dùng hoặc người ghép gặp được, có kết quả sai so với một lời hứa cụ thể (dòng nào của đề hay đặc tả), và có lệnh cho thấy điều đó. Thiếu một trong ba thì để ở "Chưa chắc", đừng đưa vào "Tranh cãi".

**Mỗi lỗi một thẻ.**
```markdown
[S3-04] MỞ · CHẶN · sửa lịch hai lần liên tiếp làm chuông cũ vẫn kêu · <lệnh tái hiện>
Lời hứa bị vỡ: proposal.md dòng 212. Đáng lẽ: … Thực tế: …
Ví dụ nhỏ nhất: … Vì sao xảy ra: file:dòng, và điều mã tin nhầm
Chỗ khác cùng kiểu: …  Cách sửa nhỏ nhất: …
```

**Cách săn.**
- Đi theo **điều mã tin là đúng mà không ai viết ra**: danh sách không rỗng, đồng hồ chỉ tiến, gọi đúng một lần, người dùng chờ xong mới bấm tiếp, chuỗi có dấu chuẩn, đĩa còn chỗ.
- Ở mỗi chỗ nối, thử năm thứ: rỗng, lặp, sai thứ tự, hủy giữa chừng, dữ liệu của phiên bản cũ.
- Viết máy sinh đầu vào ngẫu nhiên có hạt giống, chạy lâu, thu nhỏ ca hỏng tới mức nhỏ nhất.
- So hai cách tính cùng một thứ: chậm mà chắc với nhanh mà tinh vi. Lệch là có lỗi ở một bên.
- Tìm được một lỗi thì hỏi ngay: cùng kiểu sai này còn nằm ở đâu? Tìm bằng `rg` cả kho.
- Vùng ai cũng bảo "chắc ổn" là vùng nên xem trước.

**Xếp mức công bằng.** `CHẶN` là mất dữ liệu, làm sai việc người dùng giao, lộ riêng tư, sập, báo thành công giả. Chuyện hiếm tới mức phải dựng cảnh mới gặp thì là `NÊN`. Không thích cách viết là `GỢI Ý` hoặc bỏ. Nói quá một lỗi làm người ta bỏ qua cả mười lỗi thật.

**Không tìm ra gì** cũng là kết quả, miễn là ghi rõ đã thử những gì, bao nhiêu lượt, và vùng nào chưa ai chạm tới.
