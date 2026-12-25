---
name: ai-tren-may
description: Dùng cho phần nghe và hiểu tiếng Việt của PhoneAgent như router câu lệnh, đọc giờ, ASR, gọi tên thú, model trên máy, cloud có xác nhận, hoặc khi nghe "nó hiểu sai", "chọn model nào", "đo độ chính xác", "gọi tên không nghe".
---
# AI trên máy

Người dùng tha thứ khi thú hỏi lại. Họ không tha thứ khi nó tự đặt một cái lịch không ai nhờ. Nên thước quan trọng nhất là **số việc ngoài ý muốn bằng 0**, rồi mới tới hiểu được bao nhiêu.

## Thứ tự xây

1. **Luật:** đọc số, giờ, thời lượng, ý định rõ ràng. Nằm trong `core/`, nhanh, giải thích được, chạy khi hết RAM.
2. **Bộ câu phát triển** do GPT, Claude hoặc mã viết. Dùng để chỉnh thoải mái.
3. **Đo luật**, xem câu nào sai và sai kiểu gì.
4. **Model** chỉ cho phần luật không làm được: câu tự nhiên, câu sửa, tham chiếu "như hôm qua". Bắt đầu bằng model có sẵn, sau đó mới nghĩ tới tinh chỉnh (`day-gpu`).
5. **Kết hợp:** luật bắt trước, model đề xuất phần còn lại, luật kiểm chéo số và giờ với câu gốc. Hai bên lệch nhau thì hỏi lại.

Router trả đúng một trong bốn: `call`, `chat`, `clarify`, `unsupported`. Schema đóng. Không giao cho model phép tính giờ, ID hay quyết định quyền.

## Hai bộ câu, không lẫn vào nhau

| | Bộ phát triển | Bộ đo để dành |
|---|---|---|
| Ai viết | GPT, Claude, mã | Gemini Neon qua chat, chủ dán. Prompt: [references/de-60-cau.md](references/de-60-cau.md) |
| Ở đâu | Trong repo | **Ngoài repo**: `~/.phoneagent-kin/60-cau.jsonl`, quyền `600` |
| Ai được xem | Mọi người | Chỉ lệnh chấm. Người chỉnh AI, Master và người kiểm không mở |
| Dùng mấy lần | Bao nhiêu cũng được | Mỗi cấu hình ứng viên cuối một lần |

Lệnh chấm chỉ in tổng số theo nhóm, không in câu sai. Lỡ có người xem thì ghi lại, bộ đó hết giá trị và xin bộ mới. Câu bị loại khỏi bộ đo không được chuyển sang bộ phát triển.

Không đưa bộ này vào prompt, Kaggle, Dot hay nhật ký.

## Chấm

- 60 câu: 20 lệnh rõ, 10 thiếu thông tin, 10 sửa hoặc hủy, 10 trò chuyện, 10 ngoài phạm vi.
- Đúng nghĩa là đúng hàm **và** đúng tham số.
- Báo riêng: đúng hoàn toàn, hỏi lại đúng chỗ, hỏi lại thừa, **việc ngoài ý muốn**, p50 và p95 khi nóng và khi vừa nạp.
- Mục tiêu: từ 18/20 lệnh rõ, và 0 việc ngoài ý muốn.
- Mười câu sửa thì chấm riêng hai thứ: đúng **đối tượng** và đúng **mốc giờ**.
- So ba bên trên cùng đầu vào: luật, model, kết hợp. Nêu ví dụ từ **bộ phát triển** mà model cứu được luật, và ngược lại.

Câu và nhãn do máy viết, chưa phải người thật nói. Báo số luôn kèm câu này.

## Nghe

- Tách ba lỗi: không nghe thấy, nghe sai chữ, hiểu sai ý. Chấm router bằng chữ gõ tay **và** bằng chữ do ASR ra, chênh lệch chính là lỗi nghe.
- Số và giờ dễ nhầm nhất: "mười lăm" với "năm mươi", "bảy" với "bẩy", "rưỡi", "kém mười". Không chắc thì hỏi.
- ASR tiếng Việt chạy được **không** có nghĩa nhận câu gọi tiếng Việt cũng được. Thử riêng.
- Câu gọi: 20 lần yên tĩnh, 20 lần có tiếng nền, 60 phút không ai gọi. Cần giọng thật của chủ, trước đó ghi "chưa thử". Giọng tổng hợp chỉ để bắt lỗi thô.
- **Phiên gọi tên mặc định tắt.** Chủ bật từ giao diện đang hiện, có thời hạn (5, 15, 30 phút), luôn thấy chỉ báo và nút dừng. Dùng dịch vụ nền loại `microphone`. Không tự bật từ lúc khởi động máy hay sau khi mở khóa.
- **Tên hiển thị và câu gọi là hai thứ.** Đổi tên không âm thầm đổi câu gọi.
- **Chỉ câu gọi thì chưa làm gì.** Nghe câu gọi rồi 6 giây không ai nói thì quay lại chờ. Thú đang đọc lời của nó thì ngừng nghe gọi.
- Báo riêng theo từng kiểu câu gọi: số lần bỏ sót, và số lần gọi nhầm **mỗi giờ**.
- Âm thanh chờ gọi chỉ nằm trong RAM. Chỉ một phần của app giữ mic mỗi lúc. Khóa máy là dừng.

## Vừa với máy yếu

Máy chủ sẽ mua có thể ít RAM. Mỗi model ghi: dung lượng tải, RAM đỉnh, thời gian nạp, thời gian trả lời. Có đường lùi khi không nạp nổi: luật và nút bấm vẫn làm đủ mọi việc. Nạp khi cần, dỡ khi rảnh. Tốc độ trên máy ảo x86_64 không đại diện cho điện thoại.

Tài liệu tích hợp chính thức: `tham-khao/skill-ngoai/litert-lm/` và `litert-runtime/`. Đọc trước khi viết phần nạp và chạy model.

## Cloud

DeepSeek chỉ thử ở mốc C, số dư ít nên ước tính tiền trước khi chạy. Luôn hiện **đúng nội dung sắp gửi**, chờ người dùng bấm, rồi mới tạo request. Sửa nội dung, đổi dịch vụ hay model, gửi lại, hoặc khóa máy thì xin lại, kết quả về muộn thì bỏ. Duyệt gửi dữ liệu và duyệt hành động là hai lần riêng. So nội dung thật sự gửi đi với thẻ đã hiện, vì SDK có thể ghép thêm dữ liệu. Test bằng máy chủ giả đếm request: trước khi duyệt phải là 0. Khóa API do người dùng nhập, mã hóa bằng khóa nằm trong Android Keystore, có nút quên khóa, không vào APK, nhật ký hay bản sao lưu.

## Nhớ và quên

Chỉ nhớ khi chủ bấm **Nhớ**. "Hôm nay 60 giây thôi" không ghi đè sở thích 90 giây. Quên thì xóa cả bản đệm và ngữ cảnh gợi lại, lượt sau phải hỏi lại, nhưng không đụng hẹn giờ đang chạy hay chiếc khăn. Kịch bản thử: GM03.
