---
name: ve-thu
description: Dùng cho mọi việc về hình dáng, biểu cảm, rig, động tác, đạo cụ và renderer của rồng mây, hoặc khi nghe "vẽ thú", "thú chưa có hồn", "chuyển động cứng", "thêm động tác", "Rive hay Canvas", "nhìn không ra nó đang làm gì".
---
# Vẽ và cho thú sống

Thú là lý do người ta giữ app. Mọi tính năng khác có thể ngang app khác, riêng con rồng phải khiến người ta muốn khoe. Phần này **không có "tạm được"**.

## Nó là ai

Rồng mây nhỏ, thích lượm nhặt thứ chủ hay bỏ qua. Tò mò, hơi vụng khi đáp đất, rất nghiêm túc khi giữ lời hẹn. Mỗi động tác phải lộ ra ít nhất một nét đó. Động tác đúng kỹ thuật mà con thú nào làm cũng vậy thì chưa đạt.

Thân kem `#FFFAF0`, sừng xanh ngọc `#146662`, má đào `#FFAE9B`, chuông vàng `#FFCB48`, nét tối `#303344`. Khăn đổi màu theo chủ. Đuôi hình lá và hai tai là dấu nhận diện, giữ rõ ở cỡ nhỏ.

### Chất rồng: một con thú cưng biết bay, không phải thú bông

Chủ chọn ngày 26 tháng 12: theo chất của phim Bí kíp luyện rồng. Người ta mê con rồng ở đó vì nó **cư xử như mèo và chó thật**, không phải vì nó tròn trịa.

| Lấy | Ở Rồng mây thành |
|---|---|
| Dáng mèo lai kỳ nhông | Bốn chân, mình thấp và mềm, vai rộng hơn hông, lưng uốn được. Đầu rộng hơi dẹt, mõm ngắn tù, cổ liền vai. Không ngồi thẳng như gấu bông |
| Mắt là diễn viên chính | Mắt rất to, đặt xa nhau. **Con ngươi co giãn**: khe hẹp khi rình hoặc cảnh giác, tròn to khi thương và tò mò. Mí trên biết ngờ vực |
| Tai nói thay lời | Hai tai cùng cặp sừng vểnh, cụp, lệch từng bên như tai mèo |
| Cử chỉ thú cưng | Rình rồi chồm, nghiêng đầu khó hiểu, dụi đầu vào ngón tay, hờn quay lưng, xoay ba vòng rồi mới nằm, bắt chước chủ hụt một nhịp |
| Sức bay | Đôi cánh nhỏ gập gọn sát lưng, bung ra thì to bất ngờ. Bay có trọng lượng |
| Da trơn | Mặt mờ, mượt, ít chi tiết. Gai lưng mềm |

**Giữ là của mình:** thân kem ấm, sừng nhánh xanh ngọc, đuôi **một** chiếc lá nguyên, khăn và chuông, má đào, cánh như vạt mây.

**Không dựng lại nhân vật trong phim.** Không da đen, không mắt xanh lá vàng, không chùm vấu dài sau đầu, không hai vây xòe ở chóp đuôi, không vây đỏ, không dùng tên, hình, tiếng hay mô hình của phim. Người xem mù gọi ra tên một nhân vật có sẵn là lỗi **chặn**: đổi dáng, đừng cãi.

Trước khi vẽ lần đầu, đọc `docs/san-pham/proposal.md` dòng 97–147 (nhân vật) và 149–185 (giao diện, chuyển động).

## 1. Bóng trước, chi tiết sau

1. Vẽ **bóng đen đặc** ở 40 dp. Người lạ có nhìn ra một con rồng nhỏ đang ôm mép không? Chưa thì chưa vẽ tiếp.
2. Mỗi trạng thái một bóng khác nhau: ngủ, đậu, nghe, nghĩ, làm việc, xong, lỗi, chạy, bị bắt, chơi. Đặt cạnh nhau, che màu, phải phân biệt được.
3. Rồi mới thêm màu, mắt, khăn. Ở 40 dp bỏ vảy, hạt, nét mảnh. Bản lớn mới thêm.
4. Thử trên nền trắng, đen, ảnh rối, trang chữ, video. Cần viền hay bóng mềm thì thêm ở đây.

Luôn làm **hai hoặc ba phương án khác hẳn nhau** rồi mới chọn. Một phương án duy nhất thì không biết nó đẹp so với cái gì.

### Luật riêng cho cỡ 40 dp ở mép màn hình

Con thú sống ở cỡ này gần như cả ngày, trên app của người khác.

- **Máy cũ chỉ có 60–80 điểm ảnh thật cho 40 dp.** Đừng thu nhỏ bản lớn. Vẽ riêng bản nhỏ: đầu to hơn (45–55% chiều cao), nét tối từ 1,5 dp, chừa khoảng hở rõ giữa tai, sừng và đuôi để không bết khi xoay.
- **Tách nền hai lớp.** Thân kem chìm trên trang trắng, nét tối chìm trên video đen. Viền tối khép kín bên trong, thêm một lớp bóng hoặc ánh ấm rất nhẹ bên ngoài.
- **Đủ bốn cạnh.** Dựng hai kiểu bám, hé đầu và ôm cả thân, chọn kiểu ít cản tay hơn. Mặt luôn thuận chiều đọc, kể cả cạnh trên. Đừng lật gương máy móc, vì hướng sáng và chuông sẽ nhảy bên.
- **Hình 40 dp, vùng chạm 48–56 dp**, phần đệm lệch vào trong màn hình để không nuốt cử chỉ Back.
- **Dịu khi Gọn.** Thở biên độ 1–2 dp, chu kỳ 3–4 giây. Đứng yên rồi thì ngừng vẽ, ngừng lò xo. Người đang đọc báo không được bị kéo mắt sang.
- **Liếc là kịp.** Báo xong, báo lỗi, đang nghe phải có khung giữ rõ 150–250 ms sau cú bật.
- **Màu khăn khó.** Khăn do chủ nhặt có thể trùng thân kem hoặc nét tối. Kẹp độ sáng của khăn trên thú, và luôn thử ba khăn: kem nhạt, vàng chanh, đen than.
- Không đặt chữ lên mặt thú. Chế độ giảm chuyển động thay nhảy, lắc và hạt bằng đổi biểu cảm tĩnh, có nút thay cho giữ và kéo.

## 2. Chuyển động có trọng lượng

| Nguyên tắc | Ở con rồng này |
|---|---|
| Lấy đà | Hạ trọng tâm trước khi nhảy, phồng má trước khi phun lửa |
| Trễ theo | Tai, khăn, đuôi đến sau thân 2–4 khung, mỗi thứ một nhịp |
| Nén và giãn | Đáp đất thì bẹp một chút rồi bật lại, giữ thể tích |
| Đi theo cung | Đầu và đuôi vẽ đường cong, không trượt thẳng |
| Vào ra mềm | Không gì khởi động hay dừng đột ngột, trừ khi hắt xì |
| Lệch nhịp | Chớp mắt không trùng nhịp thở. Hai tai không giật cùng lúc |
| Mắt đi trước | Nhìn rồi mới quay đầu, quay đầu rồi mới xoay thân |
| Bất ngờ nhỏ | Mỗi động tác dài có một chi tiết vụng về dễ thương |

Phần theo quán tính (đuôi, tai, khăn) nên dùng lò xo tính theo thời gian thật, không vẽ cứng từng khung. Bị bắt giữa đường thì lò xo tự nối, không bị giật.

Công thức cảm giác chạm, tiếp đất, phản hồi nhiều tầng: `tham-khao/skill-ngoai/game-feel/`. Chỉ co giãn **hình**, giữ nguyên vùng chạm.

## 3. Ngắt được ở mọi khung

Người chơi chạm lúc nào thú cũng phải phản ứng ngay. Mỗi động tác khai: ngắt được từ khung nào, trộn sang tư thế nào, bao lâu. Bảng ưu tiên: dừng và riêng tư → chạm trực tiếp → phản hồi việc → bất ngờ → tự chơi. Đã thu gọn thì không diễn nốt. Mỗi lúc chỉ một chuyển động chính. Chỉ tự chơi khi đang ở chế độ chơi. Phản ứng đầu tiên do máy trạng thái quyết ngay, không chờ AI. Kéo thú không được mở mic. Tiến trình trò chơi chỉ tăng khi diễn trọn lượt, kể cả bản tĩnh.

Renderer chỉ nhận trạng thái: tư thế, hướng, pha, màu khăn, đạo cụ. Nó **không** tự kết luận việc đã xong. Thú chỉ mừng khi có kết quả thật.

## 4. Chọn cách vẽ

So **bốn đường** bằng cùng một cảnh 15 giây, theo đề T-011. Chưa chốt thì viết phần trạng thái và lò xo độc lập với renderer để đổi được.

- **Rive:** dụng cụ dòng lệnh có bản Linux, tạo và build cục bộ không cần đăng nhập (theo tài liệu, chưa cài thử). Giữ file nguồn sửa được cạnh file đã build.
- **Canvas:** toàn quyền, nhẹ, không phụ thuộc. Đường và màu để thành dữ liệu, không rải hằng số trong mã vẽ. Không tạo đối tượng trong hàm vẽ.
- **Dải khung (sprite):** sinh hình bằng model ảnh rồi cắt thành dải khung. Có sẵn quy trình và script ở `tham-khao/skill-ngoai/hatch-pet/` (Apache-2.0): giữ nhân vật đồng nhất, tách nền, bảng xem khung, bảng chấm. Đẹp nhanh, nhưng khăn đổi màu, ngắt giữa chừng và dung lượng là chỗ phải thử kỹ. Có thể trộn: hình từng bộ phận sinh bằng model, khớp nối bằng lò xo.
- **3D:** dựng bằng Blender chạy lệnh theo `dung-thu-3d`. Một nguồn ra hai thứ: `.glb` có xương để chạy thật trong tổ, và dải khung kết xuất sẵn cho bản 40 dp. Chủ nghiêng về hướng này từ ngày 26 tháng 12, T-011 đo để quyết phần nào chạy thật, phần nào kết xuất sẵn.
- Nền khóa dùng bản tĩnh hoặc rất ít chuyển động của cùng con thú, không phải con khác.

## 5. Vòng trau chuốt

Mỗi vòng:

1. Quay clip ở **cỡ thật và tốc độ thật**, thêm một bản chậm 4 lần để soi nối khung.
2. Cắt sát con thú rồi xuất dải khung, để thấy cung chuyển động trong vài tấm ảnh. Đổi `X:Y` theo chỗ thú đứng:

```bash
ffmpeg -y -i clip.mp4 -vf "fps=12,crop=320:320:X:Y,scale=160:-1,tile=8x4" dai_%02d.png
```

3. **Người chấm khác họ model với người vẽ** chấm bảng dưới, chỉ xem clip và dải khung, không xem mã. Người vẽ luôn thấy bản mình vừa sửa có hồn hơn thực tế, nên không tự chấm.
4. Sửa **hai dòng thấp nhất**. Đặt cạnh bản tốt nhất trước đó để chắc không kéo tụt dòng khác. Tụt thì quay về bản cũ rồi sửa kiểu khác.
5. Lặp lại.

| Chấm | 0 | 1 | 2 |
|---|---|---|---|
| Nhận ra rồng mây ở 40 dp | Không rõ con gì | Ra thú, nhưng giống mèo hay cục tròn | Nhìn thoáng là biết, có sừng, tai, đuôi lá |
| Đọc được trạng thái khi tắt tiếng | Phải đoán | Đúng sau khi xem lại | Gọi đúng ngay lần đầu |
| Vẫn là một con, bám thật vào mép | Đổi tỉ lệ, như dán lên | Ổn ở một cạnh, lệch khi đổi cạnh hay cỡ | Một con duy nhất ở mọi cỡ, chân ôm thật bốn cạnh |
| Có trọng lượng | Trượt như giấy | Có đà, thiếu độ trễ của tai và đuôi | Tin là nó có da có thịt |
| Dịu khi Gọn, có duyên khi diễn | Nhấp nháy, hoặc nhạt như thú đại trà | Đủ gọn, diễn còn khuôn mẫu | Đọc báo không bị phân tâm, lúc diễn có chi tiết người chấm gọi tên được |
| Ngắt mượt | Giật | Hơi khựng | Không thấy chỗ nối |
| Hợp mọi nền | Chìm ở trắng hoặc ở đen | Rõ một loại nền | Rõ trên trắng, đen, chữ, video mà không cản mắt |

**Đạt khi:** từ 12/14, không dòng nào 0, không dòng nào thấp hơn bản tốt nhất trước đó, và qua bài người xem mù.

**Loại ngay, khỏi chấm:** cục tròn mềm với nụ cười có sẵn, phụ kiện dán lên một con thú chung chung, tư thế chỉ đổi mỗi một tay, màu bệt không có hướng sáng, nét biến mất ở cỡ nhỏ, nảy đều đều không nghỉ, khung đầu và cuối của vòng lặp bị giật, con thú đổi tỉ lệ giữa các động tác.

**Sửa phạm vi nhỏ nhất trước:** một khung hỏng thì sửa khung đó, rồi mới tới cả động tác, chỉ vẽ lại toàn bộ khi nhân vật sai từ gốc.

## 6. Người xem mù

Sáu trạng thái phải qua: **ngủ, đậu, nghe, làm việc, xong, lỗi**.

Đưa dải khung cỡ thật trên ba nền (trắng, đen, trang chữ) cho một model chưa tham gia vẽ, khác họ với người vẽ. Mỗi lượt là **một phiên mới**, tên file không gợi ý (`a1.png`), không nói tên dự án. Hỏi đúng ba câu: "Đây là con gì?", "Nó đang làm gì?", "Nó đang cảm thấy gì?". Năm lượt mỗi trạng thái, đúng từ bốn lượt.

- Gọi bằng subagent Claude với đường dẫn ảnh, hoặc Codex qua kernel với `inputs` loại ảnh. `consult_model` chỉ nhận chữ. Các cách này mở phiên trong repo nên chỉ gần mù.
- **Mù thật** là chat Gemini Neon mới do chủ dán. Chỉ nhờ chủ **một lần cuối đợt**, một gói đủ sáu trạng thái, đừng bắt chủ dán từng vòng.

Sai thì sửa **dáng**, không thêm chữ hay hiệu ứng để giải thích.

Cuối mỗi đợt gửi chủ một clip dài 20–30 giây. Máy đoán được trạng thái, nhưng có thương hay không thì chỉ người mới biết.

## Khi kẹt

Ba vòng mà điểm không nhúc nhích: đừng chỉnh tiếp cái cũ. Làm phương án mới từ bóng, hoặc đổi người vẽ sang họ model khác, hoặc quay lại `docs/gu/` tìm mẫu. **Không** báo xong.
