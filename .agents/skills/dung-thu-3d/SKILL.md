---
name: dung-thu-3d
description: Dùng khi dựng, sửa, gắn xương, làm hoạt ảnh hay xuất rồng mây 3D bằng Blender chạy lệnh, khi cần dải khung kết xuất từ 3D, hoặc khi nghe "dựng 3D", "nhân vật 3D", "Blender", "glb", "rig", "hoạt ảnh mượt", "nhìn như sticker".
---
# Dựng thú 3D bằng agent

Agent viết mã Blender giỏi hơn nhiều so với nặn hình đẹp. Vì vậy cả quy trình xoay quanh một vòng: **dựng → kết xuất → mở ảnh ra nhìn → sửa hai chỗ tệ nhất**. Bỏ bước nhìn thì mười vòng cũng chỉ ra mười con xấu khác nhau.

Đây là cách làm ra hình. Con thú là ai, động tác thế nào, chấm ra sao thì vẫn theo `ve-thu`, nhất là mục "Chất rồng". Đã chạy thật một lần ở T-038 bản A: khoảng 35 phút từ con số không tới con rồng có 25 xương, ba động tác, `.glb` 568 KB.

## Một nguồn, hai đầu ra

| Đầu ra | Dùng ở | Vì sao |
|---|---|---|
| **Dải khung kết xuất sẵn** (PNG trong suốt) | Thú 40 dp ở mép, chế độ Gọn | Ở cỡ này mắt không phân biệt được 3D thật với ảnh kết xuất sẵn, mà máy đỡ phải giữ bộ vẽ 3D chạy cả ngày |
| **Mô hình có xương** (`.glb`) | Trong tổ, lúc chơi, lúc hất | Xoay người qua góc, nhìn theo ngón tay, tai và đuôi theo quán tính thật |

Cùng một file Blender sinh ra cả hai nên hai nơi luôn là một con. Có nên chạy 3D thật ở mép hay không thì T-011 đo rồi mới quyết.

## Công cụ

- Blender LTS chạy không cửa sổ: `blender -b --python-exit-code 1 -P tep.py`. Thiếu cờ đó thì script lỗi vẫn thoát 0. Trên PC: `~/projects/wt/PhoneAgent-nguon/blender/`.
- Bộ skill và công cụ kiểm của `EL4CTEO/blender-skills` (MIT): dựng xương, thử biến dạng khớp, kiểm nối vòng lặp, xuất rồi mở lại để so. Trên PC: `~/projects/wt/PhoneAgent-nguon/blender-skills/`. Đọc đúng skill cần, đừng nạp cả 28.
- **Mã là nguồn.** Mọi thứ dựng lại được từ các tệp `.py` có tham số ở đầu. File `.blend` chỉ là kết quả, không đưa vào git.
- Kiểm file: `gltf-validator` của Khronos. Ghép dải khung: `ffmpeg`, Pillow.

## Lấy bản có sẵn về làm nền

Chủ muốn thế, và đỡ rất nhiều công: có nền tốt thì dồn sức vào cái riêng và cái đẹp.

| Được | Không |
|---|---|
| Học **phong cách** của phim nổi tiếng: tỉ lệ, cách đánh sáng, nhịp diễn, chất liệu | Dựng lại **nhân vật** của phim đó, hay chỉnh vài nét rồi dùng |
| Lấy **mô hình, xương, hoạt ảnh** có giấy phép CC0 hoặc CC-BY rồi sửa sâu | Mô hình rút từ phim hay game, bản do người hâm mộ dựng lại nhân vật có bản quyền, kể cả khi họ gắn nhãn CC |
| Ghi nguồn đúng câu tác giả đòi, để hiện trong màn Giới thiệu của app | Nguồn không ghi giấy phép, chỉ cho phi thương mại (NC), hoặc cấm sửa (ND) |

Chỗ tìm trước, giấy phép tra ngày 26 tháng 12, **mở lại từng trang trước khi tải**:
- Phim **Sintel** của Blender: có rồng Scales, cả rồng con. Phim và dữ liệu sản xuất gồm nhân vật, hoạt ảnh, chất liệu theo CC-BY 3.0, trừ logo. Trang: `durian.blender.org`, `studio.blender.org/films/sintel`. Vài trang tải đòi thuê bao: không trả tiền, tìm bản đăng công khai.
- Kho nhân vật của Blender Studio (`studio.blender.org/characters`): nhiều bộ xương CC-BY, hợp để học cách đặt xương mặt và mắt.
- Rồng CC0 của drummyfish theo hình Cethiel trên OpenGameArt.

Quy trình: chép nguyên bản gốc vào thư mục tạm, ghi SHA-256 và giấy phép → chọn **một** thứ nó giỏi (lưới đầu, bộ xương cánh, nhịp đi) → ghép vào con của mình → đổi tỉ lệ, bóng, mặt, màu cho tới khi đặt cạnh bản gốc **thấy là hai con khác nhau** → ghi `docs/reuse.md`. Hơn bản gốc ở đâu thì nói bằng ảnh đặt cạnh nhau.

## Bảy chặng, mỗi chặng có cổng

Qua cổng mới đi tiếp. Sửa hình sau khi đã gắn xương tốn gấp nhiều lần.

| # | Chặng | Cổng |
|---|---|---|
| 1 | **Bảng nhân vật.** Bốn hướng: trước, chéo, bên, sau. Tỉ lệ đầu và thân bằng số, bảng màu, ba điều không được mất: sừng, hai tai, đuôi lá | Che màu còn bóng đen vẫn ra rồng |
| 2 | **Khối thô.** Vài khối tròn mượt, chưa chi tiết, chưa màu. Làm **ba bản khác hẳn nhau** | Bóng ở 40 px nhận ra được, từ cả 8 hướng |
| 3 | **Hình thật.** Lưới liền, viền mềm, mắt là hình riêng để đổi biểu cảm, khăn là vật riêng để đổi màu | Dưới trần số tam giác, không mặt lật, không lỗ |
| 4 | **Chất và ánh sáng.** Hai ba sắc độ, ánh viền ấm, không bóng nhựa | Rõ trên nền trắng, đen, chữ, ảnh rối |
| 5 | **Xương.** Thân, cổ, đầu, hàm, mỗi tai 2, đuôi 4–5, bốn chân có điểm bám, khăn 2–3 | Thử 12 tư thế cực hạn: không rách, không xẹp khớp, không xuyên nhau |
| 6 | **Động tác.** Khung chính trước, xem ở dạng bậc thang, đúng dáng rồi mới cho chạy mượt | Bảng chấm ở `ve-thu` mục 5 từ 12/14 |
| 7 | **Xuất.** `.glb` và dải khung | Mở lại file đã xuất, so từng khung với bản gốc |

Trần khởi đầu, chỉnh lại sau khi đo trên máy: 25.000 tam giác, 70 xương, ảnh màu, pháp tuyến và độ nhám cỡ 2048, `.glb` 6 MB (nới ngày 26/12 vì bản 12.000 tam giác không có ảnh pháp tuyến nhìn như móc khóa; bản nhỏ ở mép dùng dải khung nên không ảnh hưởng), động tác ngắn 0,4–3 giây, riêng thở khi đậu lặp 3–4 giây.

## Vòng nhìn và sửa

1. **Kết xuất một bảng cố định**, lần nào cũng cùng máy quay và ánh sáng: 8 hướng ở 512 px, cùng hình đó ở 40 px và 96 px trên bốn nền, và bóng đen. Nháp thì mẫu thấp, một bảng dưới một phút.
2. **Mở ảnh ra xem thật.** Viết ba câu: thấy con gì, chỗ nào tệ nhất, vì sao tệ. Chưa mở ảnh thì không được viết nhận xét.
3. **Đo cái đo được:** chồng khít bóng với bảng nhân vật, phần trăm đầu so với chiều cao, tương phản viền với nền, số tam giác.
4. Sửa **hai** chỗ tệ nhất. Đổi tham số trước, đổi cấu trúc sau.
5. Đặt bản mới cạnh **bản tốt nhất trước đó**. Kém hơn thì quay về. Giữ mọi bảng, đặt tên theo số vòng, để thấy mình đi tới hay đi vòng.
6. Cứ ba vòng, đưa bảng ảnh cho **người chưa thấy gì**, hỏi "con gì, đang làm gì, cảm thấy gì".

Tối thiểu 8 vòng cho khối và hình, 5 vòng cho mỗi động tác. Hai vòng liền không khá lên: bỏ bản đó, quay lại chặng 2 với khối khác.

## Mượt nghĩa là gì, đo thế nào

- **Vòng lặp kín:** khung đầu và khung cuối trùng tư thế **và** trùng vận tốc. Trùng mỗi tư thế thì vẫn khựng.
- **Không trượt chân:** đánh dấu từng khoảng bám, đo cả điểm neo lẫn vành đế của bốn chân trong cùng hệ tọa độ, báo số lớn nhất trước khi xuất và sau khi mở lại.
- **Thở phải thấy được:** đo độ nâng tâm hai mắt trên ô 40 dp, giữ trong 1–2 dp. Bản đầu chỉ nhích 1 dp nên nhìn như đứng yên.
- **Trễ theo:** đuôi, tai, khăn đến sau thân, mỗi phần một nhịp. Trong app thì tính bằng lò xo, đừng nướng cứng vào động tác, để bị bắt giữa đường vẫn tự nối.
- **Cung:** vẽ vết đầu mũi và chóp đuôi qua các khung. Đường gãy là chuyển động cứng.
- **Lấy đà và nghỉ:** động tác nào cũng có khung chuẩn bị và khung giữ. Mượt mà đều đều thì vẫn vô hồn.
- Xem ở tốc độ thật và ở cỡ thật. Đẹp khi quay chậm chưa phải là đẹp.

## Bẫy

- **Ra móc khóa.** Ghép khối cầu, ống rồi làm mượt thì lần nào cũng ra đồ chơi, dù thêm bao nhiêu chi tiết. Phải có khối cơ, hốc mắt, khe miệng, da có vân. Bảng đối chiếu ở mục "Chất rồng" của `ve-thu`. Kết xuất đất sét xám trước khi tô màu: xám mà đã giống con vật thì mới tô.
- **Làm động tác quá sớm.** Ba con đầu tốn phần lớn hạn mức vào xương và động tác rồi mới biết chủ không thích dáng. Chủ gật dáng tĩnh và mặt trước, rồi mới gắn đủ xương.

- Hai trục trước sau của Blender và glTF khác nhau. Mở lại `.glb` rồi mới tin.
- Vật liệu nhiều nút của Blender không sang được glTF. Chỉ dùng màu, ảnh màu, độ nhám, phát sáng.
- Bộ xử lý hình (khử góc, gộp, chia nhỏ) phải áp vào lưới trước khi xuất, trừ phần xương.
- Chia nhỏ lưới cho mượt rồi quên trần tam giác.
- Sinh mô hình từ ảnh bằng AI cho dáng nhanh nhưng lưới bẩn, khó gắn xương, giấy phép model phải xem riêng. Dùng để **tham khảo dáng**, hoặc phải dựng lưới lại.
- Dải khung bị cắt mất chóp sừng hay chóp lá: chiếu lưới của mọi khung vào ô trước khi kết xuất, chừa lề cho cả viền.
- Viền gãy góc như đồ chơi rẻ tiền: dồn mặt lưới vào mép cong nhìn thấy, bớt ở chỗ áp thân. Đếm tam giác trong `.glb` sau khi xuất.
- Nhìn bản lớn thấy đẹp rồi quên bản 40 px. Con thú sống ở 40 px.
