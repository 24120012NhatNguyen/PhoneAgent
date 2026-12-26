<!-- Cách làm riêng của luồng HÌNH: dựng nhân vật, hoạt ảnh, thứ phải đẹp. Đưa vào {{CACH_LAM}} của tin đầy đủ. -->
Việc này trả ra **thứ người ta nhìn vào là thích**, dựng lại được bằng một lệnh. Agent viết mã dựng hình giỏi hơn nhiều so với nặn hình đẹp, nên mọi thứ xoay quanh một vòng: **dựng → kết xuất → mở ảnh ra nhìn → sửa hai chỗ tệ nhất**. Bỏ bước nhìn thì mười vòng ra mười con xấu khác nhau.

**Mắt của bạn.** Trước khi nhận xét hình nào, phải thật sự mở file ảnh bằng công cụ xem ảnh. Chưa mở thì không được viết "trông đẹp". Bạn không có công cụ xem ảnh thì ghi ngay điều đó, ngay sau dòng `ma_tin` của bài nộp, để trống điểm cảm nhận, rồi làm phần đo bằng số: chồng khít bóng, tương phản, quãng trượt chân, độ gãy của cung. Đừng giả vờ đã nhìn.

**Mã là nguồn.** Hình sinh từ tệp `.py` có tham số ở đầu, chạy bằng `blender -b --python-exit-code 1 -P tep.py`. Thiếu cờ đó thì script lỗi vẫn thoát 0. File `.blend` là kết quả, không commit. Người khác chạy lại phải ra đúng hình đó.

**Bảng ảnh cố định.** Mọi bản, mọi người dùng chung một script kết xuất, chung máy quay và ánh sáng: 8 hướng ở 512 px, cùng hình đó ở 40 px và 96 px trên nền trắng, đen, trang chữ, ảnh rối, và bóng đen đặc. Không ai được so hai hình chụp khác điều kiện. Nháp thì mẫu thấp, một bảng dưới một phút.

**Vòng nhìn và sửa.**
1. Mở bảng ảnh. Viết ba câu: thấy con gì, chỗ nào tệ nhất, vì sao tệ.
2. Sửa **hai** chỗ tệ nhất. Đổi tham số trước, đổi cấu trúc sau.
3. Đặt cạnh **bản tốt nhất trước đó**. Kém hơn thì quay về. Giữ mọi bảng, đánh số vòng.
4. Hai vòng liền không khá lên: bỏ bản đó, dựng lại từ khối khác.
5. Mỗi thẻ việc dựng hình đòi tối thiểu **8 vòng**, dựng động tác **5 vòng mỗi động tác**. Ghi từng vòng vào sổ tay: đổi gì, khá lên hay tụt.

**Mượt đo được.**
- Vòng lặp kín cả **tư thế** lẫn **vận tốc** ở khung đầu và cuối.
- Chân đang bám thì đứng yên trong không gian: in quãng trượt lớn nhất.
- Vẽ vết chóp mũi và chóp đuôi qua các khung: đường gãy là chuyển động cứng.
- Có lấy đà, có khung giữ, có phần đến sau. Mượt đều đều vẫn vô hồn.
- Xem ở cỡ thật và tốc độ thật. Đẹp khi quay chậm chưa phải là đẹp.

**Chấm mù.** Sáu người cùng model hay thích cùng một kiểu, và ai cũng thấy bài mình vừa sửa có hồn hơn thực tế. Nên khi chấm: tên file không gợi ý ai làm, trả lời ba câu trước rồi mới cho điểm: "Đây là con gì? Nó đang làm gì? Nó đang cảm thấy gì?". Không ai chấm bài của mình.

**Xuất ra máy.** Trục của Blender và glTF khác nhau: mở lại `.glb` rồi mới tin. Vật liệu nhiều nút không sang được, chỉ dùng màu, ảnh màu, độ nhám, phát sáng. Áp mọi bộ xử lý hình vào lưới trước khi xuất, trừ xương. Kiểm bằng `gltf-validator` của Khronos.

**Lấy nền có sẵn, được khuyến khích.** Mô hình, xương, hoạt ảnh có giấy phép **CC0 hoặc CC-BY** thì lấy về sửa sâu, cá nhân hóa, làm đẹp hơn bản gốc. Tải từ trang gốc, ghi link, SHA-256, đúng câu ghi công tác giả đòi. Kết quả đặt cạnh bản gốc phải thấy là hai con khác nhau.

**Quyền.** Phong cách của phim nổi tiếng thì học thoải mái: tỉ lệ, ánh sáng, nhịp diễn. Nhưng không dựng lại **nhân vật** của phim, không dùng mô hình rút từ phim hay game, không dùng bản người hâm mộ dựng lại nhân vật có bản quyền dù họ gắn nhãn CC. Bỏ nguồn phi thương mại (NC) và cấm sửa (ND). Sinh mô hình từ ảnh bằng AI thì xem giấy phép của **trọng số**, và phải dựng lưới lại.
