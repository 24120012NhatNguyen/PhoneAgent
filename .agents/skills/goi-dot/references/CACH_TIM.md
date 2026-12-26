<!-- Cách làm riêng của luồng TÌM. Đưa vào {{CACH_LAM}} của tin đầy đủ. Sửa cách tìm thì sửa ở đây. -->
Việc này trả ra **một lựa chọn có chứng cứ**. "Nghiên cứu" ở dự án này nghĩa là: tìm thứ người ta đã làm, đọc mã của nó, chạy thử, rồi nói nên lấy gì, bỏ gì, và làm tốt hơn ở đâu.

**Tìm rộng.**
- Mỗi câu hỏi viết lại thành ít nhất **tám cách tìm**: tên tính năng, tên thuật toán, tên lớp hay hàm API, câu than phiền của người dùng, tên app đã có tính năng đó, từ khóa tiếng Trung, Nhật, Hàn.
- Tìm ở nhiều kho: GitHub (theo mã, không chỉ theo tên), Gitee, Hugging Face, Maven Central, Google Maven, crates.io, F-Droid, bài báo có mã, issue của dự án lớn cùng loại, danh sách "awesome", nhánh fork của một repo đã chết.
- Từ một nguồn tốt, đi tiếp ba hướng: ai fork nó, nó dùng gì, ai nhắc tới nó trong issue.
- Chỉ dừng khi **ba cách tìm mới liên tiếp không ra gì mới**. Ghi các cách tìm đã dùng, kể cả cách không ra gì.

**Đọc một repo trong 20 phút.** `git clone --depth 50` vào thư mục tạm → `LICENSE` và `NOTICE` → file khai báo phụ thuộc → `git log` xem nhịp và lý do các lần sửa gần đây → tìm file lõi bằng `rg` theo tên API → đọc trọn file lõi → test của nó kiểm gì và **không** kiểm gì → 10 issue đang mở nhiều bình luận nhất. Sau đó mới viết thẻ.

**Mỗi ứng viên một thẻ.**
```markdown
### chu-kho/ten-kho · <URL> @ <SHA 40 ký tự> · commit cuối <ngày>
Làm được: … | Thiếu: …
Giấy phép: mã … · model … · dữ liệu … (file nào ghi)
Lõi ở: đường/dẫn/file:dòng. Cách nó giải chỗ khó nhất: 2–3 câu, từ việc đọc mã
Kéo theo: thư viện, dung lượng, quyền, ABI nào
Điểm yếu nhìn thấy trong mã hoặc issue: …
Muốn dùng cho mình thì phải: …
```

**Chạy thử.**
- Cùng đầu vào, cùng máy, cùng thước cho mọi ứng viên. Lưu đầu vào và lệnh để người khác chạy lại.
- Lặp ít nhất 5 lần, bỏ lần đầu, ghi trung vị và khoảng dao động. RAM đỉnh lấy bằng `/usr/bin/time -v`. Dung lượng lấy bằng `ls -l` trên đúng file sẽ vào APK.
- Có ca **phải trả về "không"**: im lặng, ảnh xám, câu trò chuyện. Thứ gì cũng nhận là hỏng.
- Hai cấu hình hay hai model dùng chung một kho là **hai ứng viên**. Đặt mã riêng `chu-kho/ten-kho-bien-the` viết thường, dùng nguyên mã đó từ thẻ tới bảng điểm. Thứ tự viết thì là `local/<tên>`.
- Tách tập để chỉnh khỏi tập để báo số. Ngưỡng chọn trên tập thứ nhất, số báo lấy từ tập thứ hai.
- Chỉ chạy model khi giấy phép cho phép mục đích thử này.
- Không dựng được trong 45 phút: ghi nguyên nhân. Khó dựng cũng là một chi phí, nhưng đừng loại chỉ vì bạn quên proxy.
- Số đo trên máy này là x86_64, không GPU. Dùng để **so các ứng viên với nhau**, không nói thay điện thoại.

**Dấu hiệu bị lừa.** Bảng so do chính tác giả làm. Số đo không có lệnh. "Hỗ trợ tiếng Việt" mà bảng ký tự thiếu dấu. Giấy phép mã là MIT nhưng model chỉ cho nghiên cứu. Repo nhiều sao mà commit cuối chỉ sửa README. Bản Android chỉ có `arm64-v8a`: dự án cần thêm `x86_64` để chạy máy ảo.

**Điều kiện của dự án, áp cho mọi ứng viên.** Điện thoại đích tầm Redmi Note 12 Pro 6 GB RAM. Tính năng cốt lõi chạy không cần mạng. APK gốc dưới 50 MiB khi tách model. Không gửi dữ liệu người dùng ra ngoài. Mã MIT, BSD, Apache-2.0.
