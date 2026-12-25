# Rồng mây trên Android · Nuôi một người bạn AI trên điện thoại

**Phiên bản 0.3 · 25/12/2026 · Đặc tả sản phẩm và triển khai cho đội coding agent**  
**Hướng C · Bạn đồng hành AI.** Người dùng nuôi một sinh vật AI có tính cách, ký ức và kỹ năng thực tế. Chăm chút hình ảnh và cảm giác điều khiển như một game nuôi thú. Độ tin cậy của trợ lý được kiểm tra độc lập. Đây là thiết kế cần xây và kiểm chứng trên máy thật.

> Hôm qua cậu lấy màu xanh của áo tập nhuộm khăn cho nó. Hôm nay vừa nghe “Nghỉ như hôm qua nhé”, nó kéo chiếc đồng hồ cát ra khỏi chính chiếc khăn ấy. Nếu chưa từng được dặn nhớ thời lượng, nó nghiêng đầu hỏi “Mấy giây nhỉ?”.

**Điểm mới ở v0.3** — [Ba điều kiện nghiệm thu sản phẩm](#ba-điều-kiện-để-gọi-một-bản-là-dùng-được) · [So sánh renderer](#thử-renderer-bằng-cùng-một-cảnh) · [Tính cách](#tính-cách-thay-đổi-qua-những-lần-chơi) · [Ký ức](#bộ-nhớ-của-thú) · [Rảnh tay](#mức-tự-chủ-theo-rủi-ro) · [Hợp đồng dùng chung](#điểm-tích-hợp-và-hợp-đồng-chung)

**Chỉ dẫn cho agent.** Bắt đầu bằng một bản chạy được từ nguồn sẵn có. Giữ phần hoạt động tốt, thay phần làm thú khó điều khiển hoặc kém duyên. Giao diện, chuyển động và khả năng quay lại việc đang làm là tiêu chí nghiệm thu của từng lần ghép mã. Có thể dùng ngay [lệnh khởi động cho agent tích hợp](#lệnh-khởi-động-có-thể-đưa-nguyên-văn-cho-agent-tích-hợp).

**Đọc nhanh** — [1. Sản phẩm](#1-những-điều-đã-chốt) · [2. Baseline và fork](#2-ưu-tiên-tái-sử-dụng-để-dành-công-cho-trải-nghiệm) · [3. Nhân vật](#3-nhân-vật-cảm-giác-và-luật-chơi) · [4. UI và chuyển động](#4-thiết-kế-giao-diện-và-chuyển-động) · [5. Android](#5-hành-vi-android-và-giới-hạn-thật)  
**Triển khai** — [6. Voice và cloud](#6-tiếng-việt-nhận-diện-câu-gọi-và-cloud) · [7. Hợp đồng skill](#7-hợp-đồng-giữa-slm-kỹ-năng-và-game) · [8. Gameplay](#8-danh-mục-skill-và-cách-ghép-thành-trò-chơi) · [9. Chia việc](#9-chia-việc-cho-đội-coding-agent) · [10. Nghiệm thu](#10-nghiệm-thu-và-bằng-chứng) · [11. Tài liệu nền tảng](#11-tài-liệu-nền-tảng-cần-đối-chiếu-khi-chọn-sdk)

## 1. Những điều đã chốt

| Quyết định của chủ sản phẩm | Hệ quả khi xây |
|---|---|
| Game nuôi thú và trợ lý cá nhân quan trọng ngang nhau | Một nhân vật xuyên suốt. Cả hai mặt phải dùng riêng được, đồng thời có ít nhất một trải nghiệm kết nối chúng từ mốc B |
| Android trước, tận dụng sâu tính năng trên thiết bị | Bản native Android. Kiểm tra trực tiếp trên điện thoại. Không cần xây iOS song song |
| Nhận nuôi rồi tự đặt tên | Không cố định thương hiệu hay tên thú. “Lượm” là tên mẫu trong bản thử. “Astraa béo ơi” là một câu gọi có thể cấu hình riêng |
| Gọn khi bận, chỉ tự chơi khi rảnh | Đậu bên mép trong lúc dùng app khác. Chạy nhanh, bay, nhảy, phun lửa, nằm ngửa khi được gọi hoặc khi chủ cho chơi |
| Màn hình khóa có phiên bản nhẹ | Tư thế ngủ, hé mắt hoặc vẫy đuôi. Bảo vệ thông tin cá nhân. Phụ thuộc tính năng của máy |
| Có nút nhắn, có giọng nói, có camera | Gõ lệnh hoặc chat tiếng Việt, nhấn để nói, phiên gọi rảnh tay tự chọn, nhận màu và cử chỉ |
| Ưu tiên AI trên máy, cloud khi cần và có xác nhận | Có đường chạy offline. Từ chối cloud vẫn chơi và dùng các công cụ thủ công được |
| Ưu tiên tận dụng sản phẩm và framework đã có để đầu tư cho UI và UX | Có thể fork, ghép, chỉnh hoặc thay cả baseline. Agent tự tìm thêm nguồn ngoài mục 2. Đánh giá bằng trải nghiệm trên thiết bị |
| Nền tảng cho nhiều kỹ năng, nhiều agent cùng phát triển | Mỗi skill có đầu vào, quyền, kết quả thật, biểu cảm, test và cách gỡ. Chia theo phụ thuộc, không đặt trần số skill theo lịch một tháng |

**Phân biệt yêu cầu và đề xuất.** Bảng trên là định hướng đã chốt. Cốt truyện, tên các kỹ năng, hoạt ảnh, lựa chọn kỹ thuật, số liệu mục tiêu và thư viện ở các mục sau là phương án triển khai có thể cải tiến. Giữ các cam kết về quyền, dữ liệu và tính trung thực của kết quả.

**Mặc định để bắt đầu.** Một chủ, một thú, APK cá nhân cài trực tiếp. Giữ khả năng phát hành qua Play sau này. Lần đầu nhận nuôi không cần tài khoản, mạng, cộng đồng hay huấn luyện model. Chủ tự bật lớp nổi, hình nền, nghe rảnh tay và kết nối. Máy đích, tên app, model và nhà cung cấp cloud còn mở.

### Ba điều kiện để gọi một bản là dùng được

| Trải nghiệm | Bằng chứng tại mốc B |
|---|---|
| Muốn chơi | Tắt mạng và từ chối mọi quyền tùy chọn vẫn nhận nuôi, chơi chạm, đổi khăn, dệt thiệp và nhận quà được trong tổ |
| Dám giao việc | Tắt hiệu ứng, vẫn có thể nhắn, nói khi đã cấp mic, sửa giờ, hủy và kiểm tra kết quả thật. Lỗi AI có đường thủ công |
| Nhận ra thú của mình | Sau một lần cho phép ghi nhớ và mở lại app, thú vẫn đeo chiếc khăn đã chọn và hiểu yêu cầu ngắn dựa trên sở thích đã lưu. Quên sở thích thì thú hỏi lại, trang bị vẫn còn |

**Cách quyết định khi hai mục tiêu cạnh tranh.** Quyền và kết quả công cụ luôn chính xác. Khi bận, thú thu gọn. Khi chủ cho chơi, dành không gian cho bất ngờ. Animation không được kéo dài thời gian chờ để hoàn thành việc. Không dùng model chỉ để quyết định lúc nào chớp mắt.

### Cảnh demo xuyên suốt từ lúc nhận nuôi đến ngày thứ hai

1. Chủ đặt tên **Astraa**. Con rồng lấy đuôi quét mây để lộ tên, thử bám mép, suýt trượt rồi leo lại. Chủ bật chế độ đồng hành. Lúc đọc một trang dài, chỉ thấy nó bám gọn một bên. Trang vẫn cuộn được sát bên thú.
2. Chủ hất thú lên. Nó chạy lên viền, nhảy qua góc, bay qua vùng khuyết rồi đáp ở cạnh bên kia. Chạm nó, chọn **Chơi chút**. Nó lăn ngửa, cố phun một đốm lửa màu khăn, hắt xì. Bấm **Gọn lại** là dừng ngay.
3. Chủ chạm **Nhắn**, gõ “Mai nhớ nhắc tớ mang bình nước đi tập”. Nó hỏi “Mấy giờ mai nhỉ?”. Chủ đáp “7 giờ tối”. Thú chỉ thắt nơ vào chuông sau khi máy đã nhận lịch. Trên thẻ kết quả có ngày, giờ, **Sửa** và **Hủy**.
4. Chủ đã cho phép hẹn giờ, bật phiên rảnh tay và nói “Astraa béo ơi”, chờ tai sáng rồi nói “Đếm ngược 90 giây”. Bộ đếm chạy ngay khi được đăng ký thành công. Chủ có thể nói “Hủy đếm ngược” hoặc bấm **Hủy**. Khi chủ chọn **Nhớ thời gian nghỉ**, thú cất con số 90 vào sổ. Khóa máy dừng mic, bộ đếm vẫn chạy, nền khóa tương thích chỉ hiện thú ngủ.
5. Chủ nhặt màu áo, cho thú nghe một tiếng rồi dệt thiệp và gieo hạt. Hôm sau khi mở tổ, thú mang quà cùng màu. Chủ nhắn “Nghỉ như hôm qua nhé”. Thú lấy đúng đồng hồ 90 giây. Sau khi timer kết thúc và chủ chọn **Quên thời gian nghỉ**, mở lượt mới và nói lại, thú hỏi thời lượng. Thử cảnh này cả ở chế độ máy bay sau khi đã tải các gói cần thiết.

Quay bằng tính năng thật. Đoạn chuyển ngày có thể dùng đồng hồ giả trong bản debug và phải gắn nhãn. Chứng minh lịch đến hạn bằng một ca ngắn riêng. Không ghép bản mock thành bằng chứng thực thi.

### Thứ tự bàn giao

- **Mốc A · Giải quyết rủi ro trên máy.** Thử cùng một cú hất và bắt thú trên ứng viên renderer, kiểm tra Back, khóa riêng và khóa chung, tiếng Việt, tên tự đặt, áp lực RAM và một lịch thật. Ghép một đường chạy từ thao tác đến kết quả. Ghi thiết bị, ROM, quyền, số đo và phương án khi không hỗ trợ. Chốt hợp đồng phiên bản 1 ở mục 9.
- **Mốc B · Đủ dùng cá nhân.** Đạt cả ba điều kiện ở trên. Nhận nuôi, bám mép, nhắn và nói, nhắc việc và timer, ghi nhớ có chọn lọc, ghép kỹ năng và quà ngày sau. Cho chủ dùng liên tiếp bảy ngày khi các nhóm khác tiếp tục phát triển.
- **Mốc C · Hoàn thiện trải nghiệm.** Chạy bốn cạnh, kho động tác, khóa nhẹ, gọi rảnh tay cá nhân hóa, cloud có xác nhận, cử chỉ và tìm ảnh. Các nhánh làm song song từ A. Phát hành từng phần đạt chất lượng mà không chờ tìm ảnh hay camera. Báo trạng thái từng nhánh, không tự coi phần thiếu là hoàn tất.
- **Mốc D · Mở rộng liên tục.** Thêm skill theo danh mục ở cuối tài liệu. Từng gói có thể ra riêng. Không trì hoãn bản dùng được để chờ đủ mọi tích hợp.

## 2. Ưu tiên tái sử dụng để dành công cho trải nghiệm

**Danh sách này mở và chỉ dùng để bắt đầu.** Chủ dự án và từng agent có thể bổ sung repo, fork, thư viện, SDK, model và phương án thiết kế mới. Có thể giữ nguyên cả ứng dụng nền rồi tái cấu trúc nếu cách đó đưa đến bản đẹp, mượt và dễ bảo trì nhanh hơn. Giữ trải nghiệm người dùng đã chốt, dữ liệu riêng tư và tiêu chí nghiệm thu khi đổi stack. Không bắt buộc bọc mỗi thư viện trong một lớp mới.

### Bản đồ mã nguồn có thể tận dụng

Những ghi chú dưới đây dựa trên tài liệu và trạng thái công khai của dự án. Chưa build hoặc đo các repo trên máy của chủ. Cột giấy phép chỉ là chỉ dẫn để bắt đầu kiểm tra mã.

| Phần cần xây | Baseline và giấy phép mã tham khảo | Có thể lấy về, tái cấu trúc | Việc cần sáng tạo hoặc kiểm chứng |
|---|---|---|---|
| Thú nổi trên app khác | [dafish-pet](https://github.com/Ljl0713/dafish-pet) · MIT | Xem `PetService.java`, cách kéo cửa sổ, bám viền và kết nối renderer cục bộ với Android. Có thể fork phần vỏ | Thử với hình rồng riêng, giữ vùng chạm nhỏ, tách game khỏi quyền hệ thống. Bỏ tự khởi động và logic không dùng |
| Hất, ném, menu tại chỗ | [claude-chan-pet-android](https://github.com/Mushan08/claude-chan-pet-android) · MIT | So sánh xử lý vận tốc trong `PetService.java`, định vị và menu giữ lâu | Chỉ lấy phần kỹ thuật tương thích. Thay hình, tên và nội dung bằng thiết kế gốc. Kiểm tra chạm nhầm khi cuộn |
| Hình nền và chuyển động | [OMI-Wallpaper](https://github.com/mianyoubiaoqing/OMI-Wallpaper) · MIT | Tái dùng vòng đời hình nền, xem trước, Canvas nhiều lớp và giảm khung hình | Đặt lại khớp, điểm neo đuôi, mắt, khăn. Đồng bộ giữa tổ và khóa. Kiểm tra máy có hỗ trợ khóa riêng |
| Tổ, trang bị, tiến trình | [PetLife](https://github.com/Yangxbao/PetLife) · MIT | Đọc cách tổ chức Compose, Room, thay trang bị và lưu tăng trưởng | Chuyển sang mở kỹ năng bằng tương tác. Bỏ đo thời gian dùng app, phạt vắng mặt và quyền thừa |
| Nút nhắn, nhập liệu và bố cục | [Jetchat, Jetsnack và các mẫu Compose](https://github.com/android/compose-samples) · Apache-2.0 | Dùng lại ô nhập, xử lý bàn phím, danh sách và chuyển cảnh khi phù hợp | Giữ thú ở cùng vị trí khi mở và đóng. Thu nhỏ thành một cuộc đối thoại ngắn, phù hợp thao tác một tay |
| Biểu cảm tương tác | [Rive Android](https://github.com/rive-app/rive-android) · MIT cho runtime, [Rive CLI và RML](https://rive.app/docs/cli/getting-started), [Compose Animation](https://developer.android.com/develop/ui/compose/animation/quick-guide) | Chỉnh nguồn RML bằng coding agent, xem trước và kiểm tra biên dịch. Thử chuyển động bằng Canvas hiện có trên cùng một cảnh | Kiểm tra riêng giấy phép, tài khoản, quy trình xuất, kích thước và runtime trên từng bề mặt. Giữ nguồn chỉnh được cùng asset |
| Tiếng Việt | [ASR VN Android](https://github.com/welcomyou/sherpa-vietnamese-asr-android) · MIT, [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) · Apache-2.0 | Tận dụng giải mã Zipformer, phát hiện tiếng nói và [mẫu nhận từ khóa](https://k2-fsa.github.io/sherpa/onnx/kws/index.html) | Bản ASR mẫu xử lý tệp. Cần đo thu mic, cắt câu, tên riêng, tiếng Việt và tốn pin khi nghe. Không mặc định model từ khóa có sẵn hỗ trợ tiếng Việt |
| SLM và function calling | [Google AI Edge Gallery](https://github.com/google-ai-edge/gallery) · Apache-2.0, [LiteRT-LM Android](https://developers.google.com/edge/litert-lm/android) | Tận dụng nạp model, chạy trên máy, [đăng ký skill](https://github.com/google-ai-edge/gallery/blob/main/skills/README.md) và [ví dụ gọi hàm](https://developers.googleblog.com/on-device-function-calling-in-google-ai-edge-gallery/) | Đo hiểu tiếng Việt, phân biệt chat với lệnh, tự hỏi lại, tối ưu bộ nhớ. Chặn việc SDK tự chạy hàm có tác dụng phụ |
| Camera | [MediaPipe Samples](https://github.com/google-ai-edge/mediapipe-samples) · Apache-2.0, [Gesture Recognizer Android](https://developers.google.com/edge/mediapipe/solutions/vision/gesture_recognizer/android) | Lấy luồng camera, nhận tay và ánh xạ tọa độ | Thiết kế cảnh vỗ tay với thú, lọc rung và ngăn kích hoạt liên tục |
| Tìm ảnh cục bộ | [Local Photo Search](https://github.com/Toby7-7/local-photo-search) và [Memoria](https://github.com/raslenabb12/Memoria) · Apache-2.0 cho mã | So sánh cách lập chỉ mục, tạm dừng, tìm theo ngữ nghĩa và xem ảnh | Baseline đầu dùng MobileCLIP2-S0, cần lấy trọng số riêng, ưu tiên tiếng Anh. So với truy vấn Việt được viết lại trên máy và encoder đa ngôn ngữ |

### Cách quyết định fork, ghép hay viết mới

1. **Thử đường ngắn nhất trước.** Dựng một nhánh chạy được từ nguồn có triển vọng. Nếu có hai ứng viên tốt, so cùng cảnh 15 giây gồm bám mép, hất qua góc, mở nút nhắn, gọi một hàm và thu gọn. Với model, so cùng dữ liệu và thiết bị. Không bắt mọi phần thử đủ hai thư viện.
2. **Chọn theo kết quả.** Chốt bằng video, lỗi chạm, độ mượt, pin, chất lượng tiếng Việt, dung lượng và chi phí sửa tiếp. Ưu tiên fork khi lõi đã sát nhu cầu, tách module khi chỉ cần một phần, dùng dependency khi API đã đủ. Chỉ tự viết phần thiếu, lỗi hoặc khó sửa hơn thay mới.
3. **Ghi nguồn đúng tại phiên bản dùng.** Trong `docs/reuse.md` lưu URL, tag hoặc commit, giấy phép, phần giữ, phần sửa, cách cập nhật và bằng chứng chọn. Kiểm tra riêng model, tokenizer, font, tên, âm thanh và hình. Giữ thông báo bản quyền, tệp giấy phép và NOTICE khi áp dụng. Nguồn không rõ quyền thì chỉ tham khảo hành vi hoặc tìm phương án thay thế.
4. **Không bê theo quyền và phụ thuộc thừa.** Kiểm tra manifest hợp nhất, kết nối mạng, analytics, mã native và nội dung WebView. Nếu giữ HTML cục bộ, không cho tải trang lạ, không mở cầu nối native tùy ý. Mọi lệnh vẫn qua cùng cổng kiểm tra. Không cần di chuyển toàn bộ giao diện chỉ để đồng nhất ngôn ngữ.

Mẫu ghi quyết định ngắn trong một PR — “Chúng tôi giữ phần kéo và ném từ … ở commit …, thay cách xác định góc vì …, video trước và sau …, kết quả đo …”. Thư mục và tên lớp dưới đây đều có thể ánh xạ sang cấu trúc của fork đã chọn.

### Thử renderer bằng cùng một cảnh

- **Thử trước khi viết engine.** Nếu khả thi, dùng [Rive cho coding agent](https://rive.app/agents) với nguồn RML, assets và phiên bản CLI được ghi lại. Có thể dựng và xem thử cục bộ. Các bước ký xuất bản hoặc xuất tệp dự án có thể cần tài khoản. Không giả định một file `.riv` bất kỳ có thể sửa ngược. Thử thêm cách dùng lại Canvas từ OMI hoặc ứng viên tốt hơn.
- **Cùng dữ liệu, khác nơi vẽ.** Một trạng thái hình ảnh gồm tư thế, hướng, pha chuyển động, màu khăn và đạo cụ. Cửa sổ nổi, tổ và nền khóa lấy phần phù hợp để vẽ. Có thể gọi Canvas gốc từ Compose. Nền khóa dùng bản giảm chuyển động hoặc ảnh tĩnh cùng nhận diện nếu runtime chính quá nặng. Không cần ba engine và ba hồ sơ riêng.
- **Bài so sánh.** Cùng dáng thú 40 dp ở mép và bản phóng to trong tổ. Cho thú nhảy qua góc, bị bắt giữa đường, đổi màu khăn rồi ngủ trên nền khóa. Đo thời gian phản hồi, khung trễ, bộ nhớ và dung lượng. Thử đổi một biểu cảm rồi build lại để biết chi phí tinh chỉnh. Ghi nguyên nhân nếu loại ứng viên trước khi chạy máy.
- **Quyết định.** Giữ đường đẹp, mượt và dễ thay đổi nhất trong các đường đã vượt kiểm thử chạm, hệ thống và quyền. Nếu fork có sẵn đáp ứng, giữ cả phần vỏ. Chỉ thay lớp WebView, Java hoặc Compose khi có lỗi cụ thể hoặc lợi ích đo được.

## 3. Nhân vật, cảm giác và luật chơi

Trong các ví dụ, Lượm là rồng mây nhỏ thích lượm nhặt những thứ chủ hay bỏ qua. Xưng “tớ”, gọi “cậu” theo mặc định. Tò mò, hơi vụng khi đáp đất và rất nghiêm túc khi giữ lời hẹn. Một người dùng, một thú, một hồ sơ cục bộ. Nhận nuôi bằng cách đặt tên, sau đó có thể đổi tên và tắt thoại. Mọi ví dụ dùng tên cố định trong tài liệu phải lấy tên hồ sơ khi chạy. Không yêu cầu tạo tài khoản hay huấn luyện model.

### Hướng mỹ thuật

Dùng thiết kế gốc của Lượm, vẽ mới theo mô tả bên dưới. Bản native phải có đường chạy thật cho tính năng đã công bố.

- Thân kem ấm, sừng xanh ngọc, má đào, mắt đen có đốm sáng, khăn màu và chuông vàng. Giữ đuôi lá và hai tai dễ nhận ra ở cỡ nhỏ. Màu tham chiếu gồm `#FFFAF0`, `#146662`, `#FFAE9B`, `#FFCB48`, `#303344`.
- Khi thu nhỏ, giữ dáng và mắt trước, bỏ vảy, chữ và hiệu ứng hạt thừa. Khi mở tương tác, cho thấy cả bóng tiếp đất và độ trễ của tai, khăn, đuôi. Tách phần thân, mắt, miệng, tai, đuôi và trang bị để trộn động tác. Kiểm tra hình thật trên cả nền sáng, tối và ảnh nhiều chi tiết.
- Trong vùng chạm của chính mình, Lượm quay mắt về phía ngón tay trước khi xoay đầu. Chớp mắt lệch nhịp thở. Trước khi nhảy thì hạ trọng tâm, lúc chạm đất thì chân chạm trước, đuôi văng theo sau. Khi đổi hướng, thân xoay theo đường đi, mặt luôn đọc được.
- Không đặt văn bản lên mặt thú. Chế độ giảm chuyển động thay nhảy, lắc và hạt bằng đổi biểu cảm. Có nút thay cho thao tác giữ hoặc kéo. Tắt rung, tắt tiếng và cho thú nghỉ là ba điều khiển độc lập.

### Hợp đồng phản ứng

Các mốc thời gian bên dưới là điểm khởi đầu để chỉnh trên máy. Tính phản hồi từ lúc nhận sự kiện. Chuyển động đầu tiên do máy trạng thái quyết định, không chờ suy luận.

| Sự kiện | Phản ứng đầu tiên | Kết quả và giới hạn |
|---|---|---|
| Chạm nhanh vào Lượm | Chớp mắt, tai giật một bên | Mở bảng nhanh nếu đang bám mép. Trong tổ, chạm 3 lần trong 2 giây để nó lăn ngửa |
| Vuốt qua đầu trong cảnh tương tác | Mắt khép, đầu nghiêng theo ngón tay | Ba lượt trong 4 giây làm Lượm hắt xì một lần. Khóa hiệu ứng hiếm 20 giây |
| Kéo rồi thả | Chân bơi trong không khí, đuôi trễ một nhịp | Đáp về vị trí hợp lệ gần nhất. Kéo không kích hoạt chạm hay ghi âm |
| Hất dọc mép | Gồng hai chân, phóng đi theo hướng hất | Chạy đến góc, đuôi theo quán tính, lượn sang cạnh kế rồi bám lại. Hất lần nữa khi đang chạy thì chuyển hướng |
| Chạm bụng khi nằm ngửa | Bốn chân co lại, cười | Co người rồi lăn về tư thế đứng. Không tự mở menu giữa trò |
| Chọn Phun lửa hoặc nói “Khè tí đi” | Phồng hai má, đầu lùi nhẹ | Trong tổ, phát biến thể theo tiến trình bên dưới. Ở mép, diễn gọn trong vùng thú rồi bám lại. Ánh lửa lấy từ màu khăn |
| Nghe đúng câu gọi | Mắt mở to, tai bắt sáng | Khi có thể, chạy một đoạn đến góc gần nhất. Vào trạng thái chờ câu tiếp theo ngay, không đợi chạy xong |
| Bắt đầu nghe | Tai hướng về trước, chỉ báo mic nhìn thấy rõ | Đang thu và đang suy nghĩ là hai tư thế riêng |
| Chờ công cụ | Lục túi hoặc lấy đúng đạo cụ | Hết thời gian thì cất đạo cụ, cho thử lại. Không diễn thành công trước kết quả thật |
| Đã đặt lời nhắc | Buộc nơ lên chuông | Hiển thị giờ và cách sửa. Khi đến hẹn, chuông là dấu hiệu nhận ra kỹ năng |
| Hành động thất bại | Tai cụp một nhịp | Nói đúng lý do và một cách xử lý. Trạng thái bền vững không thay đổi sai |
| Gọi khi thú đang ngủ trong tổ | Một mắt hé, tai dựng, chân còn ôm đuôi | Mắt mở hẳn khi nhận lệnh. Không bật mic nếu chủ chưa khởi tạo phiên |
| Mặc khăn mới | Nhìn xuống khăn, hít vào, xoay nửa vòng | Khi đã ở trong chế độ chơi, thổi ra đốm lửa cùng màu. Trở về Gọn thì chỉ vuốt lại khăn |
| Chủ bảo “Nhớ thời gian nghỉ” | Lật sổ đúng trang, chờ bấm **Nhớ** | Chỉ vẽ dấu đánh nhớ khi đã lưu. Xóa mục này thì bỏ dấu, không đụng lịch đang chạy |
| Vắng mặt vài hôm | Ngáp rồi rũ bụi khỏi khăn | Giữ kỹ năng và quà. Không trừ điểm hay trách người chơi |

Ưu tiên dừng và quyền riêng tư → thao tác trực tiếp → phản hồi tác vụ → bất ngờ → tự chơi. Chỉ tự tạo trò khi đang ở chế độ chơi. Một chuyển động chính tại một thời điểm. Người chơi chạm sẽ ngắt tự chơi nhưng không hủy lời nhắc. Gộp sự kiện lặp, giữ kết quả quan trọng để xem lại. Hoạt ảnh ngẫu nhiên dùng nguồn ngẫu nhiên có thể cố định trong kiểm thử.

### Nhịp quay lại

- **Vài giây.** Chạm hoặc vuốt là thấy phản ứng. Mỗi lần người chơi tương tác có phản hồi trực quan, lời thoại chỉ xuất hiện khi có ích. Với lời thú tự nói khi đang chơi, giữ tối đa một bong bóng, tránh lặp 5 câu gần nhất và cách nhau ít nhất 60 giây.
- **Một lượt có ích.** Người dùng giao việc, Lượm lấy đạo cụ, thực hiện và trả về kết quả có thể kiểm tra. Tắt hiệu ứng vẫn dùng được tác vụ.
- **Ngày tiếp theo.** Có tối đa một quà chờ. Xác định ngày theo lịch địa phương khi người dùng quay lại. Ghi giao dịch nhận quà duy nhất theo ID hạt, tránh nhận hai lần khi mở lại hoặc đổi giờ. Không cần tiến trình thức lúc nửa đêm.
- **Lâu dài.** Mỗi kỹ năng có biểu hiện nhìn thấy trên thú hoặc trong tổ. Cá nhân hóa bằng sở thích đã chọn, món đồ đã mở và các lần tương tác gần đây. Không tích điểm bằng việc cấp quyền, mua vật phẩm, hay gắn nhãn dữ liệu.

### Tính cách thay đổi qua những lần chơi

**Khoảnh khắc đặc trưng trong tổ.** Lần đầu tập phun lửa, rồng phồng má quá lâu rồi hắt xì ra một đốm khói hình lá. Lần hai, nó nghiêng đầu kiểm tra khăn trước khi thổi lửa đúng màu. Lần ba, nó tự tin xoay đuôi tạo một vòng lửa. Sau đó người chơi có thể chọn lại cả ba dáng trong tổ. Thử lại không cần đợi ngày mới.

- Dùng số lần chơi đã hoàn tất của riêng trò này, tăng một lần theo ID tương tác. Đóng giữa chừng không tính. Khi giảm chuyển động, thay bằng ba biểu cảm tĩnh tương ứng và vẫn ghi tiến trình.
- Khi chủ ghim một trò ưa thích, có thể ưu tiên trò ấy trong **Chơi chút**. Tránh lặp hai lần liên tiếp nếu có lựa chọn khác. Đổi hoặc quên sở thích trong tổ. Tuổi thú và số ngày đăng nhập không ảnh hưởng khả năng hiểu câu lệnh.
- **Giám sát chất lượng bằng mắt.** Xem lại clip tắt tiếng ở kích thước thật. Người xem cần phân biệt được thú đang chơi, đang nghe, đang chờ và vừa hoàn tất bằng tư thế. Giữ chỉ báo mic và kết quả bằng chữ cho các trạng thái quan trọng. Nếu biểu cảm chỉ đọc được ở bản phóng to, sửa dáng nhỏ trước khi thêm hiệu ứng.

## 4. Thiết kế giao diện và chuyển động

### Từ nhận nuôi đến sử dụng hằng ngày

| Bề mặt | Người dùng thấy | Tương tác và lối ra |
|---|---|---|
| Nhận nuôi | Một quả trứng mây phản ứng với tay. Tên trống. Sau khi đặt tên, rồng nở với chiếc khăn trắng | Gõ tên, chạm để thử phản ứng rồi quyết định bật **Bám mép**. Bỏ qua mọi quyền vẫn vào tổ được. Tên hỗ trợ dấu tiếng Việt và emoji, cắt khoảng trắng, giới hạn đề xuất 24 cụm ký tự |
| Mép máy | Hai chân trước ôm mép, mắt, một phần sừng và đuôi. Không có chữ hay nền hộp thường trực | Chạm một lần mở bảng. Kéo đổi chỗ. Hất để chạy. Giữ để chọn **Gọn lại**, **Ẩn 30 phút**, **Dừng đồng hành** |
| Bảng nhanh | Rồng nhìn ra từ đúng cạnh vừa chạm. Hàng đầu **Nhắn**, **Nói**, **Chơi chút**. Hàng sau **Kỹ năng** và **Về tổ** | Từ mép đến ô nhập hoặc mic tối đa hai chạm khi đã có quyền. Có nút đóng rõ. Back đóng bàn phím trước, rồi bảng, trả về app cũ |
| Nhắn và nói | Bảng nhỏ neo gần ngón cái. Một dòng gợi ý, câu gần nhất, một thẻ kết quả. Ô nhập vẫn dùng được khi mất mạng | Chữ hiện dần khi nghe nếu ASR hỗ trợ. Có **Dừng**, **Sửa**, **Gửi**, **Hủy**. Khi hỏi lại giữ bản nháp. Thẻ lịch có **Sửa**, **Hủy lịch** |
| Chơi chút | Cảnh nhỏ mở rộng có mây đỡ, các nút hình bàn tay, lửa và camera kèm nhãn | Xoa đầu, cù bụng, đổi khăn, nhìn bàn tay, phun lửa. Đóng hoặc hết phiên trả về đúng cạnh cũ. Không che toàn bộ app để phát hiệu ứng |
| Tổ | Thú là tâm điểm. Chuông treo mở lịch, tủ mở đồ, sổ mở thiệp. Mỗi vật có nhãn và mục truy cập tương đương | Xem lịch, quản lý trang bị, danh sách skill, đổi tên, chọn câu gọi, quản lý model và quyền. Có cách vào nhanh từng mục bằng TalkBack |
| Màn hình khóa | Thú ngủ trên một đám mây thấp, đôi lúc hé một mắt. Không có nội dung cá nhân | Chỉ để nhìn. Chủ mở khóa theo cách bình thường rồi mới có thể nhắn, nói hoặc xem việc |

**Ngôn ngữ thị giác.** Nền tổ như bầu trời giấy ấm, ít lớp, tương phản với mắt và chóp sừng. Dùng màu khăn làm màu điểm nhấn cả trên nút đang chọn và vật phẩm. Tránh dàn thẻ số liệu trên trang đầu. Có bản sáng và tối, hỗ trợ cỡ chữ lớn, nút tối thiểu 48 dp, mô tả giọng đọc và phản hồi ngoài màu sắc. Âm thanh nhẹ, tắt mặc định. Tôn trọng cài đặt hệ thống. Hình của thú đủ rõ khi tắt toàn bộ chữ.

### Luật “rảnh” và “bận”

- **Gọn** là mặc định ngoài tổ. Hình khoảng 36–44 dp, vùng bấm khoảng 48–56 dp. Chỉ thở nhẹ, chớp mắt, không tự chạy, mở bong bóng, rung hay gọi model để diễn. Phiên nghe do chủ bật có vòng đời riêng. Cho chọn phía, mức lộ và độ lớn. Khi cần chạm vào thứ bị che, người dùng kéo thú đi hoặc tạm ẩn bằng menu.
- **Chơi** khi chủ chọn Chơi chút, tương tác trong tổ hoặc chủ động hất. Một cú hất chỉ cho phép một lượt chạy. Chơi chút mở cửa sổ 20 giây sau thao tác cuối, tự diễn một trò sau 4–8 giây, tối đa hai trò khác nhau mỗi phiên. Chạm có ưu tiên, đang nhắn hoặc nghe thì ngừng diễn. Có nút ghim phiên chơi trong tổ.
- **Nghỉ** khi người dùng yêu cầu, màn hình tắt, khóa hoặc vùng vẽ quá hẹp. Dừng hoạt ảnh nổi. Giữ lịch đã đặt. Nút **Dừng đồng hành** còn kết thúc phiên nghe. **Ẩn 30 phút** cũng tắt nghe, chỉ khôi phục hình nếu phiên còn hợp lệ.
- Không đoán chủ rảnh chỉ vì lâu chưa chạm thú. Không đọc app đang mở, thông báo, nội dung màn hình, lịch sử sử dụng hay thao tác ngoài cửa sổ. Nếu không rõ trạng thái, chọn Gọn. Có nút **Diễn thử** trong tổ để xem đủ cả bốn góc bất kỳ lúc nào.

### Chạy, bay và nhảy quanh bốn cạnh

1. Tính đường chạy theo tâm thú trên hình chữ nhật bo góc nằm bên trong vùng an toàn. Trừ thanh hệ thống, vùng cử chỉ, tai thỏ, bàn phím khi quan sát được, nửa kích thước sprite và khoảng đệm. Phần không đi được thì vòng vào trong, bay qua một đoạn an toàn hoặc đỗ. Không hứa chạm đúng điểm ảnh ở góc vật lý.
2. Lưu vị trí bằng cạnh và tỷ lệ dọc cạnh. Kéo vượt ngưỡng của hệ thống mới thành kéo. Hất theo vận tốc tiếp tuyến lúc buông, dùng ngưỡng fling của máy. Nhả chậm thì bám cạnh gần nhất. Hủy sự kiện thì hạ cánh, không mở bảng.
3. Chạy nhanh theo quãng đường thực, gợi ý 700–1.100 dp/giây. Trước góc 40 dp thì thu chân 80 ms, bật qua góc trong 180–260 ms, đáp nảy một lần. Bay vỗ hai nhịp, phần thân có độ cao và bóng dưới chân. Mặt giữ hướng đọc tự nhiên kể cả cạnh trên. Đường chạy nối liền bốn góc trong chế độ diễn thử.
4. Tính vị trí theo thời gian đơn điệu, tối đa một cập nhật cửa sổ mỗi khung hình. Chạm giữa lúc chạy thì bắt được thú ngay. Khi xoay máy, gập máy, mở bàn phím hoặc đổi kích thước, chiếu về vị trí hợp lệ gần nhất rồi tiếp tục. Khi không chắc vị trí bàn phím, đậu ở mép trên bên an toàn hoặc ẩn.
5. **Nhường cử chỉ hệ thống.** Vẽ chân bám mép nhưng đặt phần kéo dễ bắt ở phía trong. Thử Back trái, Back phải, Home và chuyển app trước khi xin ngoại lệ. Nếu cần, chỉ thử `setSystemGestureExclusionRects()` ở vùng kéo tối thiểu trên phiên bản hỗ trợ. Tính đến giới hạn thông thường 200 dp theo chiều dọc mỗi cạnh bên và vùng cử chỉ bắt buộc. Nếu Back bị cản, dời thú vào trong và cho đổi cạnh bằng nút.
6. **Đo riêng chuyển động cửa sổ.** Thử cập nhật vị trí cửa sổ nhỏ theo nhịp màn hình và so với chỉ diễn trong cửa sổ đứng yên. Ghi trace khi hất, cuộn và bắt giữa đường. Giảm số lần cập nhật thừa hoặc độ dài đoạn bay nếu cần. Một lớp phủ toàn màn hình `FLAG_NOT_TOUCHABLE` không đáp ứng yêu cầu bắt được thú.

### Chuyển cảnh cần trau chuốt

**Hất → bắt.** Đuôi chưa kịp dừng khi chân bám, hai mắt đảo xem chủ có nhìn thấy không. **Nhắn → làm việc.** Chạm gửi, tai xoay trước, đạo cụ xuất hiện sau khi xác định skill. **Hoàn tất → thu gọn.** Thẻ kết quả co về món đồ tương ứng, ví dụ chuông. Người dùng có thể mở lại thẻ trong tổ. **Trật ý.** Rồng lấy nhầm đạo cụ, giấu ra sau lưng khi người dùng sửa, sau đó đổi đúng món. Không đùa khi quyền thất bại hay khi lịch bị trễ.

Yêu cầu đội UI dựng hai biến thể cùng cảnh bám mép, ví dụ chỉ hé đầu và ôm mép cả thân. So trên nền sáng, nền tối, trang chữ và video. Giữ phương án ít cản tay hơn mà vẫn nhận ra thú. Ghi lại một video tốc độ thật và một đoạn quay chậm để soi nối khung. Không chốt bằng ảnh tĩnh của màn hình chính.

## 5. Hành vi Android và giới hạn thật

Các lựa chọn dưới đây mô tả đường triển khai ưu tiên. Cho phép giải pháp tương đương với cùng trải nghiệm và giới hạn quyền. Ghi minSdk thực theo fork và SDK suy luận. Chọn ít nhất một máy thật, ưu tiên Android 14 trở lên, và một cấu hình khác để thử lỗi. Ghi rõ nếu chỉ có giả lập.

**Đường phát hành đề xuất.** Bản đầu là APK thử trên thiết bị cá nhân và có thể cài khi chưa cấu hình cloud. Dùng cấu hình Android hiện đại tương thích thư viện đã chọn, ghi minSdk, targetSdk và ABI thực trong README. Ưu tiên thử arm64-v8a. Cài trực tiếp vẫn phải tôn trọng quyền và giới hạn chạy nền. Trước khi đưa lên Play, rà manifest, các loại foreground service, chính sách dữ liệu, model và điều kiện phát hành tài nguyên. Với app có nhắc việc là tính năng phụ, ưu tiên đánh giá `SCHEDULE_EXACT_ALARM` khi thực sự cần. Không dựa vào quyền hạn chế `USE_EXACT_ALARM` để bản đầu chạy được.

| Tình huống | Thực hiện | Khi không hỗ trợ |
|---|---|---|
| Nổi trên app khác | Xin quyền hiển thị trên ứng dụng khác đúng lúc người dùng bật. Kiểm tra `Settings.canDrawOverlays` trước khi gắn cửa sổ `TYPE_APPLICATION_OVERLAY`. Chỉ dùng cửa sổ bằng vùng thú, không lấy focus lúc bám mép. Để hệ thống chuyển chạm bên ngoài đến app bên dưới | Tháo cửa sổ nếu mất quyền. Nếu app đích chặn overlay thì tôn trọng. Vẫn chơi trong tổ, có lối vào bằng shortcut hoặc thông báo do chủ bật |
| Phiên đồng hành | Khởi động từ giao diện hiển thị sau thao tác chủ động. Nếu cần foreground service, khai báo loại phù hợp, quyền và thông báo có nút tạm ẩn, dừng. Với Android 14+, chỉ xét `specialUse` nếu phù hợp trường hợp thực, có mô tả subtype và kiểm tra chính sách phân phối | Không mặc định sẽ được Play duyệt hoặc máy giữ tiến trình mãi. Không dùng loại giả hay tự khởi động lại sau khi chủ dừng. Ghi rõ tính năng còn dùng được nếu dịch vụ bị dừng |
| Nhắn hoặc xin quyền | Mở một Activity nhỏ có focus từ thao tác người dùng khi được phép. Tạm ẩn thú nổi để không đè lên panel, màn cấp quyền hoặc xác nhận. Gắn bàn phím đúng ô | Nếu Android chặn mở giao diện từ nền, cung cấp hành động do người dùng nhấn trong thông báo hoặc shortcut. Không tự bật màn hình |
| Khóa nhẹ | Người dùng xem trước và tự chọn hình nền động qua bộ chọn hệ thống. Báo trước khả năng đổi cả nền chính. `WallpaperService.Engine` vẽ sau giao diện khóa. Từ API 34 kiểm tra `getWallpaperFlags()` với `FLAG_LOCK`, `FLAG_SYSTEM`, tổ hợp và giá trị 0. Kiểm tra trạng thái khóa và hiển thị riêng | Nếu máy không cho đặt trên khóa hoặc chủ không muốn đổi nền, giữ nền cũ. Cho xem mẫu trong tổ, tùy chọn thông báo ẩn nội dung. Đánh dấu chưa hỗ trợ trên khóa, không tính mẫu là đã qua kiểm thử |
| Khóa, tắt, đổi app | Khi khóa, tháo hoặc ẩn overlay và đóng panel riêng tư, dừng thu mic và camera. Khi engine không hiển thị hoặc tắt màn hình, ngừng vẽ. Tránh hai thú cùng xuất hiện trên Home bằng cách chỉ vẽ nhân vật nền khi khóa. Preview riêng dùng dữ liệu mẫu | Khi trạng thái không rõ, chỉ cho phép nền trang trí. Không dùng cửa sổ toàn màn hình, quyền trợ năng hay thủ thuật vượt khóa |
| Thông báo việc đến hạn | Kênh lời nhắc độc lập với kênh đồng hành. Xin `POST_NOTIFICATIONS` trên Android 13+ khi cần. Đặt phiên bản công khai chung và che nội dung nhạy cảm. Mở khóa trước khi xem chi tiết | Kiểm tra cả quyền thông báo lẫn kênh. Cảnh báo rõ nếu chủ chặn. Không mặc định máy sẽ cho hiện hoặc phát âm |

### Hai màn hình dùng chung một hình nền

- Nếu hệ thống cho chọn riêng màn khóa, giữ Home nguyên trạng. Nếu chỉ cho dùng chung, đưa ra bản xem trước **Home** và **Khóa** cạnh nhau trước khi mở bộ chọn. Cho chọn cảnh mây có sẵn hoặc ảnh nền do chủ chọn lại. Không giả định có thể đọc và khôi phục nền cũ.
- Khi mở khóa, Home vẫn vẽ đủ nền đã chọn. Nếu có thú nổi, hình nền không vẽ thêm thú. Khi khóa, ẩn cửa sổ nổi, chỉ vẽ thú ngủ trên nền. Nếu máy không phân biệt được trạng thái, ưu tiên nền trang trí đầy đủ và ẩn thú thứ hai. Nếu mất URI ảnh, dùng cảnh mây thay vì để nền trống.
- Chủ từ chối dùng chung thì thoát trước khi thay nền. Khi giữ nền cũ, chủ vẫn bật được overlay, nhận quà và dùng giọng nói.

### Nhắc việc và hẹn giờ

- **Nhắc việc** có giờ địa phương, múi giờ gốc và thời điểm tuyệt đối. Mặc định giữ thời điểm tuyệt đối khi người dùng đi sang múi giờ mới, hiển thị giờ mới cùng múi giờ gốc khi khác. Từ “mai” được giải tại đầu lượt. Hỏi lại khi thời điểm đã qua, giờ địa phương không tồn tại hoặc mơ hồ.
- **Đếm ngược** dùng đồng hồ đơn điệu gồm cả thời gian ngủ của máy. Lưu hạn theo đồng hồ thực để phục hồi gần đúng sau reboot, ghi rõ sai số nếu đồng hồ bị chỉnh. Đóng bảng hoặc tắt thú không hủy timer. Không giữ vòng lặp chạy mỗi giây khi khuất.
- **Độ chính xác** tách khỏi nội dung. Khi cần đúng giờ, kiểm tra quyền đặt báo thức chính xác theo API, gồm `canScheduleExactAlarms()` khi áp dụng. Nếu thiếu, cho chọn cấp quyền, chấp nhận lịch có thể trễ, hoặc hủy. Với đếm ngược, có thể chuyển cho ứng dụng Đồng hồ khi có handler. Chỉ báo “Đã chuyển sang Đồng hồ” nếu không có bằng chứng timer đã được tạo.
- **Chống trùng** dùng ID tác vụ và phiên bản riêng, định danh PendingIntent ổn định và duy nhất theo ID cùng phiên bản. Lưu trạng thái đang đăng ký, đăng ký với hệ điều hành rồi mới xác nhận trong dữ liệu. Sửa lịch vô hiệu hóa phiên bản cũ. Nếu máy dừng giữa chừng, đối soát lại cùng định danh. Receiver bỏ qua ID đã hủy, phiên bản cũ và lần giao lặp.
- **Phục hồi** sau reboot, thay đổi giờ, cập nhật app hoặc thay đổi quyền khi hệ thống cho phép. Khi quay lại, rà quyền, đối soát việc còn hạn và hiện các việc bị lỡ một lần. Việc thu hồi quyền đặt báo thức chính xác có thể hủy lịch đã đặt. Ghi rõ giới hạn force-stop, tiết kiệm pin và từng ROM. Không tự khởi động mic hoặc lớp nổi để khôi phục lịch.

## 6. Tiếng Việt, nhận diện câu gọi và cloud

### Ba cửa vào cùng một cuộc trò chuyện

| Cửa vào | Hành vi |
|---|---|
| **Nhắn** | Nhập tiếng Việt có dấu, thiếu dấu hoặc chen từ tiếng Anh. Có gợi ý ngắn “Đếm 90 giây”, “Tìm ảnh”, “Khè tí đi”. Không tự điền hoặc gửi nội dung clipboard |
| **Nói** | Chạm mic khi panel hiện và đã mở khóa. Xin quyền đúng lúc. Dừng khi im lặng, bấm dừng hoặc sau giới hạn đề xuất 12 giây. Hiện transcript sửa được. Nếu nghe không rõ số hoặc giờ thì hỏi lại. Mất mic thì cho nhắn |
| **Gọi tên** | Mặc định tắt. Chủ bật phiên rảnh tay khi Activity đang hiển thị, chọn thời lượng có hạn và câu gọi. Gợi ý 5, 15 hoặc 30 phút, mặc định 15. Hết giờ phải chủ động bật lại. Luôn có chỉ báo và nút dừng. Phát hiện câu gọi cục bộ mới chuyển sang thu lệnh ngắn. Nếu hết 6 giây chưa có lời tiếp theo, trở lại chờ. Không có lệnh nào được thực thi chỉ bằng câu gọi |

**Tên và câu gọi tách riêng.** Sau nhận nuôi có thể đặt “Astraa béo ơi”, nghe thử rồi lưu. Có thể chọn câu mẫu đã kiểm chứng hoặc thử câu tùy chỉnh. Đổi tên không âm thầm thay câu gọi. Nếu model chỉ hỗ trợ danh sách cố định, ghi rõ, giữ tên hiển thị tùy chọn và đánh dấu tính năng câu tự đặt chưa đạt.

**Thử câu gọi theo bốn mức.** So engine nhận từ khóa (KWS) với phát hiện đoạn tiếng nói (VAD) rồi nhận dạng ngắn. Không mặc định model ASR tiếng Việt cũng hỗ trợ KWS tiếng Việt. Chỉ so các hướng có thể chạy trên máy.

1. Dùng câu thuần Việt như “Rồng mây ơi” làm mốc so sánh. Xác minh gói model, đơn vị âm hoặc token và ngôn ngữ hỗ trợ trước khi tích hợp.
2. Thử tên tự đặt như “Astraa béo ơi”. Có màn **Thử gọi** cho thấy nghe đúng, chưa nghe rõ hoặc nhận nhầm, không tạo tác vụ.
3. Nếu tên lạ thường bị nghe sai, cho nhập cách đọc gần nhất như “át tra béo ơi”, không đổi tên hiển thị. Đo trên cả người nói thật lẫn đoạn TV, nhạc và câu gần âm.
4. Nếu đủ lợi ích, thử cho chủ đọc vài mẫu để cá nhân hóa ngay trên máy. Đây là tùy chọn. Cho xóa mẫu và dữ liệu dẫn xuất, không bắt chủ gắn nhãn hay huấn luyện. Không dùng câu gọi để xác thực danh tính.

Không chạy SLM liên tục để nghe. Tách thời gian chờ gọi, nhận lệnh và trả lời. Đo lỗi kích hoạt nhầm mỗi giờ, tỷ lệ bỏ sót, độ trễ, pin và nhiệt của từng cách. Cấu hình kém tin cậy quay về chạm để nói hoặc câu mẫu và ghi rõ trạng thái.

**Vòng đời mic.** Khi nghe xuyên app cần quyền mic, foreground service loại `microphone` và các khai báo theo API, khởi động từ giao diện hợp lệ. Không mở mic từ boot, widget nền hay lúc khóa. Tách phiên này khỏi phiên đồng hành. Mỗi lần chỉ có một bên sở hữu mic, tạm dừng nhận từ khóa khi nhấn Nói hoặc chơi trò âm lượng. Dừng khi khóa, người dùng tắt, thu hồi quyền hoặc mất nguồn âm thanh. Nếu cuộc gọi hay app khác chiếm mic, hiển thị lý do và để chủ bật lại. Dữ liệu đệm âm thanh ngắn nằm trong RAM, xóa khi xong. Nút đọc phản hồi bằng TTS là tùy chọn, tạm ngừng nhận câu gọi lúc thú nói.

### Chọn mô hình bằng số đo

1. So bộ luật đọc giờ, số và ý định đơn giản với bộ phân loại nhỏ, SLM có schema và tổ hợp các cách trên. Đo phần lợi ích của AI riêng trên câu tự nhiên, câu sửa và tham chiếu cá nhân. Gemma 3 1B IT và [FunctionGemma](https://gemma.ai/models/functiongemma/) là ứng viên. FunctionGemma hướng tới tinh chỉnh theo tác vụ. Chưa có cơ sở mặc định nó hiểu tốt khẩu ngữ Việt với schema của app. Tận dụng model sẵn có trước khi cân nhắc tinh chỉnh.
2. Dùng model cho câu tự nhiên, sửa ý, tham chiếu tới việc gần nhất, hỏi lại và trò chuyện. Với “Khoan, lùi thêm 15 phút”, phải bám đúng nháp hoặc lịch vừa xem và hiện giờ mới trước khi ghi. Nếu có hai lịch phù hợp, hỏi người dùng chọn. Không giao định danh, phép tính thời gian hoặc phán quyết quyền cho model.
3. Khi hết RAM, chậm quá ngưỡng hoặc thiếu gói model, dỡ model không dùng, cho chọn gói nhẹ, tiếp tục bằng thẻ thủ công hoặc đề nghị cloud. Chỉ nạp model cần thiết trong lượt. Cảnh chơi, phản ứng tay, lịch đã đặt và soạn nháp tiếp tục hoạt động.
4. Có màn quản lý gói với dung lượng, phiên bản, nguồn, xóa và thử offline. Tải model tách khỏi gửi yêu cầu suy luận. Không ghi khóa bí mật vào APK. Chọn tích hợp cloud có cách cấp thông tin xác thực phù hợp, có thể tắt hoàn toàn.

### Tài nguyên theo trạng thái

| Trạng thái | Ưu tiên tính toán | Việc trì hoãn hoặc dừng |
|---|---|---|
| Bám cạnh, không bật nghe | Vẽ theo thay đổi, nhận chạm, để hệ điều hành giữ lịch | Không chạy suy luận chỉ vì đã đến giờ chớp mắt |
| Đợi câu gọi | KWS nhẹ hoặc VAD có giới hạn phiên | Không giữ camera và SLM chạy chờ |
| Nhận lệnh | ASR nếu là giọng nói, sau đó chọn công cụ hoặc hỏi lại | Nhường tài nguyên từ việc lập chỉ mục ảnh |
| Chơi và tìm ảnh | Camera khi đang trong cảnh, encoder khi cần | Hủy khi rời cảnh, tiếp tục lập chỉ mục từ mốc đã lưu |
| Áp lực bộ nhớ hoặc nhiệt | Ưu tiên giao diện, ngắt việc nền, hạ hiệu ứng, giữ nháp và lịch | Hủy yêu cầu chưa thực thi, dỡ model rảnh, đề nghị phương án nhẹ |

Dùng bộ điều phối của runtime nếu có. Trước khi đo, mặc định xếp hàng các tác vụ suy luận nặng. Cho phép chạy song song khi máy đáp ứng được, không giữ khóa trong lúc chờ người dùng. So thời gian nạp lại với chi phí giữ model rảnh 30–60 giây. Chỉ cân nhắc tách tiến trình nếu đo được lỗi ảnh hưởng lớp nổi và đã tính chi phí bộ nhớ, truyền dữ liệu, phục hồi trạng thái. Kết quả đến muộn không được ghi tác vụ sau khi chủ hủy.

### Quy tắc cloud có xác nhận

- Local trước. Khi cần, hiện thẻ nêu lý do, tên dịch vụ, **đúng nội dung sắp gửi** và lựa chọn **Gửi lần này**, **Sửa**, **Tiếp tục trên máy**. Mặc định chỉ cho phép văn bản tối thiểu đã xem. Không gửi âm thanh chờ gọi, album, ảnh camera, lịch sử, tên thú hay danh bạ ngoài nội dung người dùng duyệt.
- Chỉ sau hành động xác nhận mới được khởi tạo yêu cầu chứa dữ liệu. Sự đồng ý gắn với một lượt, một đích, một payload và một lần gửi. Sửa nội dung, đổi model từ xa, timeout cần gửi lại hoặc khóa máy thì xin lại. Nếu khóa khi đang gửi, hủy nếu có thể, bỏ kết quả muộn và không tự tiếp tục.
- Từ chối hoặc mất mạng giữ nháp và hiện nút thao tác cục bộ. Khi chưa cấu hình dịch vụ, ghi rõ chưa kết nối. Không dùng câu trả lời giả trong bản phát hành. Câu trả lời cloud phải qua cùng bộ kiểm tra như model trên máy. Đồng ý gửi dữ liệu và duyệt hành động là hai quyết định riêng.
- Kiểm thử bằng mock server ghi đếm request và kiểm tra luồng mạng trên bản thực. Phải có 0 request suy luận từ xa khi chưa duyệt. Không khởi tạo SDK tự tải nội dung riêng tư lên.
- **Xác thực dịch vụ.** Với APK cá nhân, có thể cho chủ dùng khóa riêng nếu nhà cung cấp hỗ trợ. Mã hóa bí mật lưu cục bộ bằng khóa được Android Keystore bảo vệ. Không đưa bí mật vào bản build, log, bản sao lưu hoặc thẻ xem trước. Có nút quên khóa. Với bản phát hành rộng, cân nhắc dịch vụ quản lý sẵn hoặc backend phù hợp nhà cung cấp. Không nhúng khóa dùng chung vào client.

### Bộ nhớ của thú

**Trong lượt.** Mặc định giữ cuộc trò chuyện đang mở, tham chiếu tới nháp hoặc việc đang xem để sửa nhanh. Khi sang phiên mới, nếu không xác định được đối tượng thì hỏi lại.

**Dài hạn.** Giữ tên, cách xưng hô, trang bị, lịch sử chơi cần cho tiến trình, việc đã đặt và sở thích được chủ ghim. Trong tổ, trang **Điều tớ nhớ** cho xem, sửa, quên từng sở thích và nguồn ghi nhớ. Không ngầm rút ra lịch sinh hoạt từ nội dung công việc.

**Tình huống phải kiểm chứng.** Sau timer 90 giây, thẻ **Nhớ thời gian nghỉ** cho xem ngữ cảnh “nghỉ giữa hiệp” và giá trị 90 giây. Khi chủ chọn **Nhớ**, lưu khóa `gym.rest.durationSeconds` cùng giá trị, ngày và múi giờ. Với “Nghỉ như hôm qua”, cần đúng một sở thích phù hợp được xác nhận hoặc dùng theo yêu cầu hôm qua. Không có dữ liệu phù hợp thì hỏi lại. “Hôm nay 60 giây thôi” chỉ đổi lượt hiện tại. Quên sở thích phải xóa cả bản đệm và ngữ cảnh gợi lại. Không thay đổi timer đang chạy, trạng thái trang bị hay tự ghim lại từ lịch sử.

## 7. Hợp đồng giữa SLM, kỹ năng và game

**Ranh giới.** Model đề xuất một hành động có kiểu dữ liệu. Ứng dụng sở hữu ID lượt, thời gian, múi giờ, trạng thái khóa máy, sự đồng ý, quyền hệ điều hành, dữ liệu và kết quả thực thi. Đoạn chat, caption, OCR hay lời thoại sinh bởi model không được tự tạo thêm lệnh.

### Giao diện mở rộng

Đăng ký các skill bằng mã biên dịch cùng ứng dụng. Một mục trong `SkillRegistry` có ID ổn định và phiên bản, ví dụ câu tiếng Việt, schema tham số, điều kiện hiển thị, điều kiện mở khóa, quyền cần thiết, mức rủi ro, handler và bộ phản ứng của thú. Không tải mã thực thi từ mạng. Từ chối ID trùng khi dựng registry. Mặc định dùng một registry trong tiến trình. Ánh xạ sang cơ chế của framework sẵn có nếu tương đương.

| Thành phần | Đầu vào và đầu ra | Điều không được làm |
|---|---|---|
| `IntentRouter` | Văn bản, danh sách skill hợp lệ, ngữ cảnh tối thiểu → một đề xuất, trò chuyện hoặc hỏi lại | Tự cấp quyền, tự gọi hàm native |
| `PolicyGate` | Đề xuất và trạng thái máy → cho chạy, cần mở khóa, cần quyền, cần xác nhận, cần làm rõ hoặc từ chối | Tin cờ xác nhận trong đầu ra model |
| `SkillExecutor` | Lệnh đã xác thực, ID do app tạo → kết quả có kiểu, ID tác vụ thật nếu có | Chạy hai lần cùng tác vụ khi retry |
| `PetDirector` | Sự kiện từ UI và kết quả công cụ → tư thế, âm thanh, đạo cụ, lời thoại | Sửa dữ liệu tác vụ chỉ vì đã phát xong hoạt ảnh |
| `Progression` | Sự kiện hợp lệ → unlock, trang bị, món quà | Đòi quyền hệ điều hành thay cho điều kiện chơi |

Ví dụ hội thoại kiểm thử dùng đồng hồ giả. Hôm nay là 25/12/2026 lúc 17 giờ tại `Asia/Ho_Chi_Minh`. Người dùng nói “Lượm ơi, 7 giờ tối mai nhắc tớ mang bình nước đi tập”. Router đề xuất đúng một lệnh.

```json
{
  "kind": "call",
  "skill": "reminder.create",
  "version": 1,
  "args": {
    "title": "Mang bình nước đi tập",
    "whenText": "7 giờ tối mai"
  }
}
```

Bộ phân giải thời gian xử lý `whenText` dựa trên đồng hồ chụp ở đầu lượt. Kết quả kỳ vọng là `2026-12-26T19:00:00+07:00`. Dùng parser kiểm tra chéo số, đơn vị và thời điểm với câu nguồn. Schema đóng, cấm trường lạ, ngày không hợp lệ, tiêu đề rỗng và phiên bản chưa biết. Nếu không thể giải thích một mốc thời gian, giữ nháp và hỏi một câu ngắn. Không tuỳ tiện chọn giờ sáng hay tối.

Ví dụ sự kiện chỉ phát **sau khi** app xác nhận đăng ký thành công.

```json
{
  "event": "reminder.scheduled",
  "turnId": "test-turn-17",
  "taskId": "test-reminder-04",
  "triggerAt": "2026-12-26T19:00:00+07:00",
  "precision": "exact",
  "cue": "tie_bell"
}
```

`turnId` và `taskId` trong ví dụ là dữ liệu test. Tạo ID mới tại đầu lượt và tái dùng nó khi retry trong lượt đó. Câu giống nhau ở hai lượt có chủ đích vẫn là hai yêu cầu riêng. Hành động mới không tái dùng xác nhận cũ. Mỗi bản nháp gắn một phiên bản. Hủy hoặc sửa làm vô hiệu các callback cũ. Trạng thái khóa hay quyền thay đổi phải được kiểm tra lại ngay trước tác dụng phụ.

### Sửa tương đối và ngữ cảnh tối thiểu

Ngay sau khi xem lịch mẫu ở trên, chủ nói “Khoan, lùi thêm 15 phút”. Router có thể đề xuất lệnh sau.

```json
{
  "kind": "call",
  "skill": "reminder.update",
  "version": 1,
  "args": {
    "target": "focused_reminder",
    "change": { "op": "shift", "deltaMinutes": 15 }
  }
}
```

- App tự gắn tham chiếu với ID và phiên bản đang xem. Với nháp, chỉ sửa nháp. Với lịch đã đặt, hiển thị **19 giờ → 19 giờ 15, ngày 26/12** trước khi áp dụng. Hủy giữ nguyên giờ cũ. Nếu nhầm nghĩa “lùi”, chủ có thể đổi hướng. Trường hợp giờ, hướng hoặc đối tượng chưa rõ, hỏi lại trước khi ghi.
- Chỉ chấp nhận số phút nguyên, khác 0, đối chiếu ngôn ngữ chỉ hướng. Cấm thời điểm quá khứ và kết quả vượt phạm vi bộ lập lịch. Nếu có hai mục phù hợp, lịch bị xóa, phiên bản thay đổi hoặc đã đóng ngữ cảnh, không tự chọn. Kiểm tra lại phiên bản khi bấm duyệt. Retry cùng lượt không cộng thêm 15 phút lần nữa.
- Trước hết thử hoàn tất tại máy. Nếu phải nhờ cloud diễn giải, mặc định chỉ gửi câu cần hiểu. Nếu thực sự cần thêm ngữ cảnh, hiển thị từng trường được gửi, cho phép bỏ trường và tạo lại lượt duyệt. Mẫu nội dung nghiệp vụ dưới đây giả định cần biết loại đối tượng, không cần tiêu đề, giờ, ID hay lịch sử.

```json
{
  "utterance": "Khoan, lùi thêm 15 phút",
  "context": { "focusedType": "reminder" }
}
```

Client tạo thẻ và request từ cùng một đối tượng bất biến. Kiểm thử cả nội dung cá nhân mà SDK có thể ghép thêm vào prompt hoặc metadata. Mỗi lần đổi nội dung phải bỏ xác nhận cũ. Tính ngày giờ, xác minh đối tượng và ghi lịch vẫn ở trên máy.

### Phản hồi nhất quán giữa các skill

Đầu ra của router có thể là `call`, `chat`, `clarify` hoặc `unsupported`. Chỉ `call` có thể yêu cầu chạy công cụ. Các bước còn lại dùng thẻ kết quả có thao tác tiếp theo. Gợi ý ánh xạ trạng thái từ SDK hiện có như sau.

| Kết quả | Hiển thị cho chủ | Tác dụng phụ |
|---|---|---|
| `needs_input` hoặc `needs_consent` | Một câu hỏi, một bản nháp có thể sửa, có Hủy | Chưa thực hiện. Nếu tiếp tục, kiểm tra lại tham số và quyền |
| `running` | Đạo cụ và nút Dừng khi có hỗ trợ | Tra cứu theo ID. Không gửi thêm lần hai |
| `succeeded` | Thẻ có bằng chứng kết quả và hành động tiếp theo | Chỉ ghi tiến trình tương ứng một lần |
| `handed_off` | Đã mở hoặc chuyển cho ứng dụng đích | Không coi tác vụ bên ngoài đã xong |
| `failed`, `cancelled` hoặc `unknown` | Nêu lỗi, đã hủy hay chưa rõ kết quả | Nếu chưa rõ, đối soát trước khi thử lại. Không thưởng nhầm |

### Mức tự chủ theo rủi ro

**Điều kiện chung.** Chủ đã mở khóa, có đúng quyền, lệnh rõ, thiết bị đủ khả năng thực hiện và không có yêu cầu trùng. Phiên nghe do chủ chủ động bật. Nhận một câu gọi chỉ chuyển sang chờ lệnh. Không lấy độ tin cậy do model tự khai làm bằng chứng đồng ý.

| Hành động | Khi nhắn hoặc bấm Nói | Khi gọi rảnh tay |
|---|---|---|
| Biểu diễn, đổi khăn | Thực hiện, cho đổi lại | Diễn gọn, không chiếm focus. Chỉ đổi khi xác định được món |
| Timer ngắn do app quản lý | Chạy khi rõ thời lượng, hiện **Hủy** | Chạy ngay nếu đủ điều kiện bên dưới. Có thể hủy bằng giọng nói hoặc một chạm |
| Tìm ảnh | Xử lý cục bộ trên tập được cấp | Chỉ hiện ảnh trong giao diện riêng đã mở khóa. Không tự bật camera, không hiện ảnh trên overlay |
| Tạo lời nhắc | Cho phép khi yêu cầu đủ rõ, hiện nội dung, giờ, độ chính xác, **Sửa**, **Hủy** | Lưu nháp, cần một chạm duyệt trước khi ghi |
| Sửa hoặc hủy lịch, ghi nhớ lâu dài | Xem trước đúng đối tượng rồi xác nhận | Cùng yêu cầu, không tự duyệt bằng câu gọi |
| Gửi dữ liệu đến cloud | **Gửi lần này** với đúng nội dung đã xem | Luôn cần duyệt trên giao diện như mục 6, không ngầm gửi |

**Giới hạn đề xuất cho hẹn giờ rảnh tay.** Cho chạy trực tiếp một timer cục bộ từ 1 giây đến 15 phút, không lặp, khi đã có khả năng thông báo và đáp ứng độ chính xác. Chủ đã nói rõ thời lượng hoặc viện dẫn đúng một sở thích đã ghim. Nếu nghe mơ hồ giữa 15 và 50, đang có timer khác, cần quyền, phải mở ứng dụng ngoài hoặc vượt khoảng trên, hiển thị nháp và hỏi trước. Để hủy bằng giọng nói, chủ gọi tên thú lại trong phiên nghe còn hiệu lực. “Hủy đếm ngược” chỉ hủy được timer vừa tạo trong phiên nếu xác định duy nhất. Không áp dụng câu này cho lời nhắc.

- Nếu thiếu thông tin, chỉ hỏi phần còn thiếu. Không được tự hẹn một công việc dựa trên câu nhận xét như “Hôm nay tớ quên mang nước rồi”.
- Với skill tương lai liên quan đến công khai dữ liệu, gửi tin, xóa, mua hàng hay điều khiển tài khoản, mặc định vô hiệu hóa. Mỗi tích hợp mới phải có adapter được hỗ trợ, bản xem trước và xác nhận đúng hành động. Không dùng quyền trợ năng, đọc màn hình ứng dụng khác hay tự động bấm nút để mô phỏng trợ lý toàn quyền.

### Bài kiểm tra tính mở rộng

Thêm `pet.roll_dice` trong test hoặc bản debug. Khai báo `sides` là số nguyên từ 2 đến 20, câu “Lượm, tung xúc xắc sáu mặt”, handler dùng nguồn ngẫu nhiên giả khi test và cue lăn một vòng. Không thêm nhánh tên skill vào router, lớp lưu trữ, renderer hay màn hình chính. Chứng minh có thể gỡ đăng ký, từ chối tham số 0 và gọi đúng một lần. Không đưa skill ví dụ vào danh sách bắt buộc của bản phát hành.

## 8. Danh mục skill và cách ghép thành trò chơi

Một kỹ năng có hai mặt. Người dùng làm được việc ngay khi máy hỗ trợ và có quyền cần thiết. Qua sử dụng, thú học thêm trò, dáng, phụ kiện và cách kết hợp. Không bắt người dùng cày điểm để đặt lịch. Một lần cấp quyền không tính là thành tích.

| Skill đề xuất | Câu nói hoặc đầu vào | Kết quả thật và phần thưởng |
|---|---|---|
| `pet.perform` | “Nằm ngửa nào”, “Khè tí đi”, “Bay một vòng” | Phát đúng động tác theo bề mặt. Không mở mic hay đổi quyền. Thử ba động tác khác nhau mở cú đáp bằng bụng |
| `reminder.create / list / update / cancel` | “Mai 7 giờ tối nhắc tớ mang nước”, “Đổi sang 8 giờ tối” | Xem, tạo, sửa, hủy đúng lịch. Lần đầu hoàn thành một việc mở chuông vàng. Không mặc định đến giờ nghĩa là đã làm xong |
| `timer.start / status / cancel` | “Bấm 90 giây nghỉ giữa hiệp” | Chạy và hủy theo mục 7. Thẻ hiện thời gian còn lại. Đạo cụ đồng hồ có ngay từ lần đầu khi đã đăng ký. Kết thúc lần đầu mở tư thế ngủ ôm đồng hồ trong tổ |
| `voice.chime` | Gọi khẽ hoặc vang trong trò nghe chủ động | Chỉ lưu hạng âm lượng 1 hoặc 2 và thắp sáng tai. Có thể dùng hai nút gõ nhịp thay mic. Không phân tích cảm xúc từ tiếng nói |
| `color.collect` | Giơ áo trước camera, chọn một ảnh hoặc dùng mẫu | Xem trước màu, bấm nhận để đổi khăn. Có hoàn tác. Không lưu ảnh nguồn cho kỹ năng này |
| `gesture.high_five` | Chủ mở camera và giơ bàn tay | Bàn chân thú đuổi theo lòng bàn tay. Khi chạm đúng vùng thì lóe sao, rung nhẹ nếu bật. Có nút đập tay thay camera |
| `dream.weave` | Tai sáng và có màu khăn, bấm **Dệt mơ** | Hoa nở trên đầu. Sinh bưu thiếp cá nhân có thể lưu PNG và gieo hạt. Xem lại trong sổ |
| `photo.find` | “Tìm tấm áo vàng đi biển lần trước” | Xếp hạng ảnh trong tập chủ đã chọn, trả tối đa ba ảnh đầu và cho xem thêm. Chủ quyết định ảnh đúng. Có nút nhặt màu từ ảnh đã chọn |
| `pet.equip` | “Đeo lại cái khăn hôm qua” | Đọc lịch sử màu đã nhận, hiển thị món rồi đổi. Nếu thiếu dữ liệu thì mở tủ cho chủ chọn |

**Ví dụ ghép kỹ năng và tính cách.** Trong **Chơi chút**, chủ chạm chiếc khăn xanh và nói “Lần tới hết giờ, thổi vòng lửa màu này nhé”. Thú cho xem trước một vòng lửa và hỏi có lưu hiệu ứng này không. Nếu chủ đồng ý, những lần hẹn giờ sau dùng màu đã chọn khi đang chơi. Trong lúc đọc tài liệu, thú chỉ hiện thẻ gọn. Khi không rõ “màu này” là màu nào, cho chọn mẫu thay vì tự bật camera. Đây là hướng mở rộng sau khi đã có tổ hợp Chuông và Đồng hồ cát.

**Tủ đồ.** Mỗi ô khóa cho xem trước một khoảnh khắc và gợi ý đúng một hành động để mở. Thú mang được một khăn, một món trên đầu và một đạo cụ tạm thời. Đổi trang bị không mất năng lực. Đạo cụ công việc tạm thay hiệu ứng mỹ thuật, sau đó trả lại đồ cũ.

### Ba tổ hợp đáng làm đẹp

1. **Tai sáng + Khăn hứng sắc → Dệt mơ.** Ảnh giảm còn 64 × 64, bỏ pixel trong suốt, quá tối hoặc gần xám. Có thể dùng baseline 36 nhóm hue, trọng số bình phương chênh kênh màu, làm mượt hai nhóm bên cạnh, chọn nhóm cao nhất rồi đặt tên theo 12 màu. Ảnh xám cho chọn lại. Ghép màu, tem gọi khẽ/vang và quà thành một thiệp. Không đưa ảnh gốc hay tên người khác lên thiệp. Xem trước rồi mới lưu hoặc mở bảng chia sẻ.
2. **Chuông + Đồng hồ cát → Nghỉ giữa hiệp.** Timer có nút hủy ngay từ lần đầu. Khi mở cả hai đạo cụ, thêm trò thổi vòng lửa màu khăn lúc hết giờ trong cảnh chơi. Ở chế độ Gọn chỉ rung chuông trên thẻ. Bấm **Thêm một hiệp** hoặc ra lệnh mới trong phiên nghe để lặp theo quy tắc mục 7. Không tự tạo chuỗi timer. Ghim thời lượng và ra lệnh bằng tiếng Việt luôn dùng được dù chưa mở đồ.
3. **Đập tay + Màu → Pháo hoa lòng bàn tay.** Chủ vào cảnh camera, giữ bàn tay mở ổn định khoảng 250 ms. Thú nhảy lên điểm chạm, tách thành ba đốm sáng rồi gom lại thành hình rồng. Muốn kích hoạt lần nữa cần rút tay và chờ 1 giây. Dừng camera ngay khi rời cảnh. Cho phép tái hiện bằng nút chạm.

**Quà hôm sau.** Mỗi thiệp có thể gieo một hạt. Đang có hạt thì hỏi trước khi thay. Lưu màu, ngày gieo, ID và loại quà đã chọn từ lúc gieo. Lần đầu trở lại vào ngày muộn hơn, trao đúng một lần trong giao dịch lưu trữ. Dùng trang bị mới, động tác hoặc hiệu ứng màu làm quà. Hạt chưa nở có thể xem mẫu trong debug mà không tiêu hạt. Quay lại sau nhiều ngày vẫn nhận được quà, không cộng nợ.

### Mở thêm skill mà không phá trải nghiệm

- Từ kết quả tìm ảnh, chủ chọn **Mượn màu này**. Chỉ chuyển ảnh được chọn qua `color.collect`. Không tự chạy công cụ tiếp theo từ nội dung trong ảnh hay từ lời model. Hủy giữa chừng không mất kết quả ban đầu.
- Gói mở rộng có thể là ghi chú nhanh, mở playlist qua liên kết được app nhạc hỗ trợ, soạn lịch hẹn, chuẩn bị văn bản chia sẻ, trò bắt nhịp hoặc dịch một đoạn người dùng chọn. Xác nhận kết quả theo khả năng API, phân biệt mở trình soạn với đã gửi.
- Khi đề xuất skill mới, nêu khoảnh khắc đáng dùng, cơ chế gọi, dữ liệu cần, giới hạn quyền, tín hiệu thành công, phản ứng của thú và cách tắt. Bỏ hoặc gộp skill nếu không tạo được thao tác có ích hoặc trò đủ vui.

### Tìm ảnh riêng tư

Người dùng chọn phạm vi trước. Chỉ lập chỉ mục phần được phép, lưu vector và tham chiếu cục bộ theo phiên bản encoder. Không hứa tìm toàn bộ album khi chỉ được cấp vài ảnh.

- **Nhặt màu một lần.** Photo Picker với quyền tạm thời là đủ. Bỏ ảnh nguồn khi xong, chỉ giữ màu đã nhận.
- **Tìm trong tập đã chọn.** Yêu cầu giữ quyền đọc qua `takePersistableUriPermission` khi được hỗ trợ, kiểm tra lại sau khi mở app hoặc reboot. Tài liệu Photo Picker nêu mức tối đa 5.000 quyền media được lưu tại một thời điểm và có thể loại quyền cũ nhất. Không áp con số này cho mọi loại URI. Giới hạn chọn mỗi lần là một vấn đề riêng.
- **Thư mục hoặc thư viện lớn.** So sánh `ACTION_OPEN_DOCUMENT_TREE` với MediaStore theo phạm vi chủ chọn, phiên bản Android và quyền được cấp. Không yêu cầu quyền đọc rộng để thay cho chức năng nhặt màu. Khi mất quyền, ngừng trả kết quả liên quan, dọn vector và cache, cho chọn lại. Không âm thầm sao chép cả album.
- **Vận hành.** Có tạm dừng, tiếp tục, xóa chỉ mục, xử lý mất quyền, xóa ảnh, URI hết hạn, hết dung lượng và đổi model. Phân biệt ảnh chưa tải được khi offline với ảnh không khớp. Không so trực tiếp vector từ hai phiên bản encoder khác nhau.

Dùng tập thử có nhãn liên quan do chủ chọn, đề xuất 100 ảnh và 20 truy vấn tiếng Việt. Chạy so sánh văn bản gốc, viết lại cục bộ và encoder khác nếu có. Đo tỷ lệ truy vấn có ảnh đúng trong ba kết quả đầu, thời gian lập chỉ mục trên ảnh và dung lượng. Cho phép “Tớ chưa thấy tấm nào giống thế” khi độ khớp thấp. Không đưa vector, ảnh hay địa chỉ tệp vào log.

## 9. Chia việc cho đội coding agent

Một nhóm tích hợp giữ bản build chạy được. Từng nhóm tự chọn framework và đề xuất baseline tốt hơn. Đây là phân công theo đầu ra, không ép tạo từng module Gradle, microservice hoặc một agent riêng cho từng dòng.

| Phần việc | Có thể bắt đầu ngay | Bàn giao cho nhóm khác |
|---|---|---|
| Tích hợp và UX | Chọn repo gốc, kiểm tra quyền và giấy phép, dựng kịch bản mục 1 | Bản chạy chung, quy ước theme, dữ liệu test, danh sách sự kiện và video xuyên suốt |
| Nhân vật và chuyển động | Thử hai dáng bám mép, rig, biểu cảm và cảnh đổi góc | Renderer theo kích thước, tư thế, đạo cụ, màu. Có chế độ xem trước toàn bộ động tác |
| Android | Overlay, vùng an toàn, dịch vụ, panel, hình nền, vòng đời | Trạng thái bề mặt, quyền, sự kiện chạm và báo cáo giới hạn theo ROM |
| UI và trò chơi | Nhận nuôi, tổ, bảng nhắn, tủ, thiệp, quà | Màn hình đủ trạng thái trống, tải, lỗi, có dữ liệu. Kiểm thử ghép skill, lưu và khôi phục |
| Âm thanh và AI | So ASR, câu gọi, router tiếng Việt, xác nhận cloud | Giao diện nhận văn bản dùng chung, file test, độ trễ, lỗi và khả năng chạy offline |
| Tác vụ | Registry, kiểm tra quyền, parser thời gian, nhắc và đếm ngược | Công cụ dùng được từ nút và model, sự kiện có ID, chống trùng, kiểm tra khi reboot |
| Thị giác | Màu, bàn tay, bộ ảnh mẫu và tìm ảnh | Sự kiện có cấu trúc, hủy đúng vòng đời, bằng chứng về ảnh đúng và bộ nhớ |
| Kiểm thử và hiệu năng | Ma trận máy, đo khung hình, mạng và pin ngay từ bản gốc | So trước và sau, báo lỗi tái hiện được, video ở kích thước thật |

### Điểm tích hợp và hợp đồng chung

**Đầu mốc A.** Nhóm tích hợp đặt ví dụ dữ liệu và bài kiểm tra chung trong repo trước khi các nhánh phụ thuộc ghép mã. Agent được dùng adapter giả có nhãn trong test. Chưa cần chốt tên lớp khi đang so sánh framework.

| Hợp đồng đề xuất | Dữ liệu cần thống nhất | Chủ sở hữu |
|---|---|---|
| `SkillDefinition` | ID, phiên bản, schema, quyền, rủi ro, điều kiện và phản ứng | Registry |
| `IntentProposal` | Loại đề xuất, đích tượng trưng, tham số. Không có quyền duyệt hoặc ID do model sinh | Router |
| `SkillResult` | Trạng thái, ID lượt, tham chiếu công việc, phiên bản, bằng chứng, hành động tiếp | Executor |
| `PetCue` | Tín hiệu, cảm xúc, đạo cụ, mức ưu tiên, điều kiện ngắt | Điều phối nhân vật |
| `SurfaceState` | Nơi được vẽ, trạng thái khóa, khả năng hiển thị, vùng an toàn và chế độ chuyển động | Android |
| `AppClock` | Mốc thời gian thực, múi giờ và thời gian đơn điệu, có đồng hồ giả | Tích hợp và kiểm thử |

**Cuối mốc A.** Chốt phiên bản 1 sau khi ghép luồng chạm → nhắc việc → thẻ kết quả → phản ứng. Thay đổi không tương thích cần cập nhật phiên bản, mẫu dữ liệu và test của bên sử dụng trong cùng đợt ghép. Mỗi loại trạng thái chỉ có một nơi sở hữu. Không để renderer tự kết luận công việc đã xong. Nhánh thị giác, AI và game có thể tích hợp riêng qua hợp đồng đã thử.

**Dữ liệu bền vững.** Mặc định dùng lại kho cục bộ của fork. Nếu chưa có, có thể chọn Room cho hồ sơ, trang bị, lịch, thiệp và tiến trình, DataStore cho cài đặt nhỏ. Mỗi loại dữ liệu có một nguồn chính. Có migration, xóa dữ liệu và xác nhận riêng khi xóa cả lịch. Xóa chỉ mục không xóa ảnh gốc. Loại trừ dữ liệu nhạy cảm khỏi backup ngoài máy nếu cam kết lưu cục bộ. Log kỹ thuật mặc định chỉ gồm loại sự kiện, thời gian, phiên bản model và mã lỗi.

### Lệnh khởi động có thể đưa nguyên văn cho agent tích hợp

> Đọc mục 1, 2, 4, 7 và 10. Kiểm tra workspace và tìm thêm baseline đáng dùng. Giữ phần chạy tốt, chọn cách dựng nhanh nhất đúng quyền sử dụng. Bàn giao APK đầu có thú bám mép trên app khác, hất qua góc, bắt được giữa đường, nhắn để tạo lịch thật rồi trở về mép. Ghép ngay một phản ứng thành công và một phản ứng thất bại. Thử song song khóa nhẹ, câu gọi, AI tiếng Việt và thị giác. Sau mốc A, hoàn thành cả ba điều kiện mốc B gồm chơi riêng, giao việc riêng và sở thích theo chủ qua hai ngày. Tiếp tục từng nhánh đến mốc C. Dẫn chứng quyết định bằng video máy thật, test, số đo và so sánh với baseline. Ghi rõ phần vẫn giả lập hoặc chưa thử.

## 10. Nghiệm thu và bằng chứng

### Kịch bản bắt buộc

**CI** gồm unit test, hợp đồng, đồng hồ giả và máy chủ giả. **UI** là kiểm thử giao diện có thể tự động trên giả lập. **Máy** yêu cầu phần cứng và ROM thật, có thể chạy tự động khi kết nối máy. **Xem** cần người đánh giá video hoặc thao tác trực tiếp. Với ca có nhiều nhãn, lưu bằng chứng từng phần. Chạy CI xanh chưa đủ thay cho phần Máy hoặc Xem.

| ID | Kiểm tra | Tình huống | Kết quả quan sát được |
|---|---|---|---|
| UX01 | UI + Máy | Cài mới, đặt tên có dấu, từ chối mọi quyền, thoát và mở lại | Tên, thú, chơi chạm, màu mẫu, gõ nhịp và tạo thiệp hoạt động. Không lặp hộp thoại quyền |
| UX02 | Máy + Xem | Bám cạnh trên trang chữ 5 phút, cuộn sát thú 30 lần. Thử Back từ hai cạnh, cả trên và dưới thú | Không chặn thao tác ngoài vùng thú. Không mở chat nhầm hoặc tự nhảy. Back vẫn dùng được ở hai bên |
| UX03 | UI + Máy + Xem | Hất, bắt giữa đường, đi đủ bốn góc, xoay màn hình, mở bàn phím và đổi cỡ chữ. Thử cử chỉ và điều hướng ba nút nếu máy hỗ trợ | Không mất thú, không cản Home hay che ô nhập. Tắt chuyển động vẫn thao tác bằng nút |
| UX04 | CI + Máy + Xem | Chơi chút, chạm bụng, phun lửa, gọn lại khi đang diễn, tạm ẩn | Đáp ứng ngay, không phát nốt hiệu ứng sau khi đóng, tiến trình được giữ. Tạm ẩn không tự mở mic |
| OS01 | Máy | Khóa máy khi đang xem nội dung riêng, mở khóa rồi thu hồi overlay | Khóa không lộ câu nói, ảnh, lịch hay tên chủ. Không còn thu mic, camera. Không có hai thú. Mất overlay vẫn vào tổ được |
| OS02 | Máy + Xem | Thử khóa riêng, nền kết hợp, hủy trước khi áp dụng, mất URI nền, tắt màn hình | Home có nền đầy đủ, chỉ có một thú. Hủy giữ nền cũ. Dừng vẽ khi khuất. Cần bằng chứng từ khóa thật |
| AI01 | CI + Máy | Máy bay sau khi tải gói, nhắn và nói câu ở mục 7, thử “mai nhắc tớ mang nước”, “thôi đừng đặt nữa” | Hiểu timestamp cố định, hỏi đúng phần thiếu, bỏ nháp khi hủy, không tạo lịch từ câu chat |
| AI02 | CI + Máy | Tên khác câu gọi, câu gọi phát từ video, từ chối mic, hết phiên, đóng app và khóa máy | Tên đổi độc lập. Không ghi lịch từ âm nền chưa duyệt. Khi dừng phiên không còn nhận âm. Nút nhắn vẫn hoạt động |
| AI03 | CI + Máy | Ép thiếu RAM, từ chối cloud, sửa văn bản rồi duyệt, thử lại sau timeout | Không có request trước duyệt. Payload khớp màn hình. Không tái dùng xác nhận và không mất bản nháp |
| FN01 | CI + Máy | Một lịch sau 2 phút, sửa giờ, retry cùng ID rồi hủy. Thử lại với lịch thứ hai để tới hạn | Không có chuông lịch cũ, chỉ một thông báo cho lịch thứ hai. Ghi độ lệch thực tế và so với độ chính xác đã chọn |
| FN02 | Máy | Chặn thông báo, chặn báo thức chính xác, reboot, chỉnh giờ, giết tiến trình rồi mở lại | Không báo thành công sai. Thấy tình trạng việc, phương án sửa hoặc giới hạn máy. Không tự mở phiên nghe |
| GM01 | CI + UI | Ghép hai kỹ năng, gieo hạt, đóng app, sang ngày mới, mở hai lần | Thiệp không chứa ảnh gốc, một hạt cho một quà. Hôm sau còn đúng màu, trang bị và tiến trình |
| CV01 | CI + Máy | Ảnh xám, tay giữ liên tục, mất quyền URI, xóa chỉ mục | Hỏi chọn lại, chỉ đập tay một lần cho một lượt giơ, không crash, ảnh gốc còn nguyên |
| EXT01 | CI | Đăng ký và tháo `pet.roll_dice`, đưa JSON lỗi, ID lạ và trường xác nhận giả | Skill mới hoạt động theo mục 7. Dữ liệu sai bị từ chối trước khi có tác dụng phụ |
| GM02 | CI + UI + Xem | Phun lửa ba lần, ngắt giữa chừng, mở lại, tắt chuyển động và chuyển về Gọn | Tiến trình tính theo lượt hoàn tất. Biến thể rõ nét ở kích thước thật. Đã thu gọn thì không tiếp tục diễn |
| GM03 | CI + Máy + Xem | Nhuộm khăn, ghim 90 giây, mở lại hôm sau, nói “Nghỉ như hôm qua”, thử 60 giây một lần rồi quên sở thích | Đúng 90 giây khi còn nhớ. 60 giây không ghi đè. Sau khi quên, lượt mới hỏi lại. Khăn vẫn giữ màu. Không thưởng hai lần |
| FN03 | CI + Máy | Phiên nghe đang bật. Chỉ nói câu gọi, sau đó thử “90 giây”, “Hủy đếm ngược”, hai thời lượng mơ hồ, timer thứ hai và thu hồi quyền | Chỉ câu gọi không tự chạy. Lệnh rõ và đủ điều kiện chạy đúng một lần không cần chạm. Hủy đúng timer. Ca mơ hồ hoặc thiếu quyền không chạy |
| FN04 | CI + UI | Sửa “lùi 15 phút” trên nháp, lịch đã tạo, lịch vừa bị thay đổi và khi có hai lịch. Kiểm tra cả request cloud | Đúng 19 giờ 15 ở ca hợp lệ. Nháp vẫn là nháp. Không ghi trùng, không chọn nhầm. Chỉ gửi dữ liệu đã duyệt |
| AI04 | CI + Máy | Lập chỉ mục ảnh rồi gọi thú, đặt lịch, chuyển cảnh camera và mô phỏng thiếu bộ nhớ | Ưu tiên tương tác, giữ lịch và nháp, không tự gửi cloud. Tác vụ nền tiếp tục từ mốc đã lưu khi đủ tài nguyên. Đo đỉnh RAM |
| CV02 | Máy | Chọn ảnh tìm kiếm, khởi động lại máy, rút quyền một ảnh, tái cấp và xóa chỉ mục | Ảnh còn quyền tìm được khi còn truy cập. Ảnh mất quyền không lộ trong kết quả. Xóa chỉ mục giữ nguyên ảnh gốc |

### Đo trên cùng thiết bị, cùng điều kiện

Các số dưới đây là mục tiêu thử nghiệm ban đầu, chưa phải kết quả. Ghi thiết bị, Android, ROM, ABI, RAM, trạng thái pin, tần số màn hình, commit và gói model. Khi chưa đạt, báo số thực và phương án sửa. Nếu cần điều chỉnh mục tiêu cho thiết bị mới, ghi lý do và giữ kết quả cũ.

**Ngân sách ban đầu để so sánh.** Thử APK cơ sở arm64 dưới 50 MiB khi tách gói model. Thử giữ tổng PSS của các tiến trình app khi bám mép, không nghe và đã dỡ model dưới 150 MiB sau 5 phút. Ghi riêng kích thước cài đặt, từng gói tải thêm, cache và đỉnh PSS trong mỗi luồng AI. Trước khi tải, hiện kích thước và kiểm tra dung lượng trống. Ở cuối mốc A, ghi mức giới hạn cho từng thiết bị dựa trên số đo thực, gồm dung lượng gói và giới hạn đồng thời. Kiểm tra lại ở cùng điều kiện sau mỗi thay đổi runtime.

- **Cảm giác tay.** Đề xuất p95 từ chạm đến khung phản hồi đầu ≤ 100 ms qua 50 lượt, từ chạm đến bảng dùng được ≤ 300 ms khi đã nạp. Báo số khung trễ với chế độ 60 Hz, mục tiêu dưới 5% trong 10 vòng chạy. Đo cả cửa sổ nổi, không chỉ Activity.
- **Pin và nhiệt.** So 30 phút cùng kịch bản và độ sáng với ba cấu hình tắt thú, bám mép, bám mép kèm nghe. Ghi mức tiêu thụ, nhiệt và RAM, lặp khi sai số lớn. Xác nhận không vẽ khi màn hình tắt, không chạy suy luận khi thú đậu và chế độ nghe đã tắt. Đo riêng phiên nhận từ khóa. Nếu phiên ngắn hơn bài đo, bật lại có chủ đích và ghi thời gian thực sự nghe. Dùng trace hệ thống khi cần. Báo hạn chế nếu chỉ có số phần trăm pin thô.
- **Tiếng Việt.** Tập kiểm thử ban đầu 60 câu tách khỏi ví dụ tối ưu gồm 20 lệnh rõ, 10 câu thiếu thông tin, 10 câu sửa hoặc hủy, 10 câu trò chuyện, 10 câu ngoài phạm vi. So nút hoặc luật, SLM, phương án kết hợp trên cùng đầu vào. Chấm đúng hàm **và** tham số, tỷ lệ hỏi đúng, tác vụ ngoài ý muốn, p50/p95 nóng và lạnh. Mục tiêu ≥ 18/20 lệnh rõ và 0 tác vụ ngoài ý muốn trên tập thử. Tách lỗi ASR khỏi lỗi hiểu câu. Với 10 câu sửa, so riêng số lần giữ đúng đối tượng và đúng mốc giờ. Chỉ ra ví dụ baseline sai mà model khắc phục và các trường hợp ngược lại.
- **Câu gọi và ảnh.** Với từng kiểu câu gọi, đo 20 lần gọi trong yên tĩnh và 20 lần khi có tiếng nền, thêm 60 phút âm thanh không gọi, cộng dồn thời gian nghe thực của các phiên có giới hạn. Báo số lần bỏ sót và gọi nhầm mỗi giờ. Với ảnh, báo số truy vấn tìm trúng trong top 3 trên tổng số truy vấn có đáp án. Tách trường hợp không có ảnh đúng.
- **Có muốn giữ nó trên máy?** Chủ tự dùng 7 ngày, không cần người dùng ngoài. Ghi tình huống tự gọi, số lần phải kéo đi vì che nội dung, khoảnh khắc muốn khoe và lý do tắt. Cuối tuần, nêu một lúc mở chỉ để chơi, một việc thực sự giao và một lần thấy thú nhớ đúng. Nếu có loại trải nghiệm chưa từng xảy ra, ghi nhận đúng như vậy. Đây là nhật ký cá nhân để chỉnh UX. Không suy rộng thành tỷ lệ giữ chân thị trường.

### Gói bàn giao

1. Mã nguồn, phiên bản toolchain, lệnh build và test chạy lại được, APK debug, hướng dẫn bật, tắt và thu hồi quyền. Ghi rõ model nào cần tải riêng và cách xác minh nguồn.
2. Video 60–90 giây trên điện thoại, ảnh chụp sáng và tối, đoạn cận cảnh chuyển động, một lỗi có xử lý và một lần chạy offline. Quay cảnh riêng cho mỗi điều kiện ở mục 1, trong đó có thao tác quên sở thích. Ghi máy, API, ROM và phần nào là debug.
3. Danh mục nguồn tái sử dụng, LICENSE hoặc NOTICE cần thiết, kết quả benchmark, test tự động và bảng nghiệm thu từng ID với trạng thái **Đạt**, **Lỗi**, **Chưa thử** hoặc **Máy không hỗ trợ**. Hai trạng thái cuối không được tính là đạt.
4. Một hướng dẫn thêm skill bằng ví dụ xúc xắc, gồm khai báo, quyền, câu tiếng Việt, phản ứng, cách chạy test và cách gỡ. Để lại danh sách phần cần tiếp tục theo giá trị sử dụng.

## 11. Tài liệu nền tảng cần đối chiếu khi chọn SDK

- [Cửa sổ nổi](https://developer.android.com/reference/android/view/WindowManager.LayoutParams#TYPE_APPLICATION_OVERLAY), [quyền vẽ lên ứng dụng khác](https://developer.android.com/reference/android/provider/Settings#canDrawOverlays%28android.content.Context%29), [app có thể chặn overlay](https://developer.android.com/security/fraud-prevention/activities), [vùng khuyết màn hình](https://developer.android.com/develop/ui/views/layout/display-cutout).
- [WallpaperService.Engine](https://developer.android.com/reference/android/service/wallpaper/WallpaperService.Engine), [WallpaperManager](https://developer.android.com/reference/android/app/WallpaperManager), [KeyguardManager](https://developer.android.com/reference/android/app/KeyguardManager).
- [Loại foreground service](https://developer.android.com/develop/background-work/services/fgs/service-types), [hạn chế chạy từ nền](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start), [mở Activity từ nền](https://developer.android.com/guide/components/activities/background-starts), [chia sẻ đầu vào âm thanh](https://developer.android.com/media/platform/sharing-audio-input).
- [Lịch báo thức](https://developer.android.com/develop/background-work/services/alarms), [đồng hồ hệ thống](https://developer.android.com/reference/android/os/SystemClock), [intent tạo timer](https://developer.android.com/guide/components/intents-common#CreateTimer), [quyền thông báo](https://developer.android.com/develop/ui/views/notifications/notification-permission), [thông báo trên màn hình khóa](https://developer.android.com/develop/ui/views/notifications/build-notification).
- [Chọn ảnh](https://developer.android.com/training/data-storage/shared/photo-picker/standard), [kích thước điều khiển và khả năng tiếp cận](https://developer.android.com/develop/ui/compose/accessibility/api-defaults), [đo hiệu năng bằng Macrobenchmark](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview).
- [Rive CLI](https://rive.app/docs/cli/getting-started), [vẽ bằng Canvas trong Compose](https://developer.android.com/develop/ui/compose/graphics/draw/overview), [điều hướng bằng cử chỉ](https://developer.android.com/develop/ui/views/touch-and-input/gestures/gesturenav), [vùng loại trừ cử chỉ của View](https://developer.android.com/reference/android/view/View#setSystemGestureExclusionRects%28java.util.List%29).
- [Quyền chọn một phần thư viện](https://developer.android.com/about/versions/14/changes/partial-photo-video-access), [truy cập tệp và thư mục](https://developer.android.com/training/data-storage/shared/documents-files), [bộ nhớ tiến trình](https://developer.android.com/topic/performance/memory-overview), [theo dõi khung hình chậm](https://developer.android.com/topic/performance/vitals/render).
- [Quyền hạn chế trên Play](https://support.google.com/googleplay/android-developer/answer/16558241?hl=vi), [Android Keystore](https://developer.android.com/privacy-and-security/keystore), [ví dụ dịch vụ cloud có proxy quản lý sẵn](https://firebase.google.com/docs/ai-logic).
