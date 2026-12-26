<!-- Cách làm riêng của luồng VIẾT. Đưa vào {{CACH_LAM}} của tin đầy đủ. Sửa quy ước viết mã cho Dot thì sửa ở đây. -->
Việc này trả ra **mã chạy được, có test bắt được lỗi thật**, để đội trên PC ghép vào app.

**Quy ước module lõi** (`core/<tên>/`), giống nhau ở mọi đề để ghép không phải sửa:

| Thứ | Quy ước |
|---|---|
| Ngôn ngữ | Kotlin/JVM thuần, bytecode Java 17, **không** import `android.*`. Lúc chạy không thêm thư viện ngoài |
| Gói mã | `vn.rongmay.core.<tên>`. Tên trong mã tiếng Anh, KDoc và thông báo lỗi tiếng Việt |
| Build | Gradle 8.9, Kotlin 2.0.21. Số phiên bản chỉ nằm ở `settings.gradle.kts` (khối `pluginManagement`), còn `build.gradle.kts` ghi `plugins { kotlin("jvm") }` không kèm số, để sau này thành module con được ngay |
| Test | `kotlin.test` trên JUnit 5. Chạy bằng `./gradlew --no-daemon test` ngay trong thư mục module |
| Git | Có `.gitignore` riêng cho `build/` và `.gradle/`. Có `gradlew` và `gradle/wrapper/` |
| Giao diện ngoài | Bật `explicitApi()`. Chỉ `public` thứ người ghép cần, còn lại `internal` |
| Thời gian | `java.time`. Đồng hồ, múi giờ, ngẫu nhiên, ID đều **đưa từ ngoài vào**. Cấm `Instant.now()`, `Random()`, `UUID.randomUUID()` trong lõi |
| Kết quả | Kiểu `sealed`. Thất bại dự kiến được là một giá trị trả về, không phải ngoại lệ. Không trả `null` thay cho "không biết" |

**Thứ tự làm.** Test từ câu "Xong khi" → thấy nó **đỏ đúng lý do** → mã ít nhất cho xanh → dọn → commit. Làm đường mỏng nhất chạy từ đầu tới cuối trước, rồi dày lên. Không dựng khung to rồi để rỗng.

**Mã tốt ở đây nghĩa là.**
- Đọc tên hàm và kiểu là biết nó làm gì. Hàm dài quá một màn hình thì tách theo ý, không tách theo số dòng.
- Trạng thái ít nhất có thể, và chỉ một nơi được sửa mỗi trạng thái. Dữ liệu bất biến.
- Không bao giờ báo thành công trước khi việc thật sự xong. Không bắt lỗi rồi im lặng. Không đoán thay người dùng: thiếu thì trả "cần hỏi" kèm đúng điều còn thiếu.
- Chuỗi tiếng Việt: chuẩn hóa NFC ở cửa vào, `lowercase(Locale.ROOT)`, chịu được không dấu, gõ kiểu cũ lẫn mới (`hòa`, `hoà`), khoảng trắng lạ, emoji.
- Biểu thức chính quy không được nổ thời gian với chuỗi dài. Đầu vào có giới hạn độ dài rõ ràng.
- Không cấp phát trong hàm được gọi mỗi khung hình.
- Chú thích chỉ nói **vì sao**, không kể lại mã.

**Test mạnh nghĩa là sửa sai mã thì test phải đỏ.**
- Ca thường, ca biên, ca từ chối, ca gọi hai lần, ca sai thứ tự. Ca mẫu nhiều thì để ở file `.tsv` trong `src/test/resources/`, một dòng một ca, có cột nói vì sao.
- Test ngẫu nhiên có **hạt giống cố định**, in hạt giống khi hỏng, ít nhất 10.000 lượt mà cả bộ vẫn dưới 60 giây.
- "Duyệt mọi chuỗi sự kiện" nghĩa là: chốt bảng **loại** sự kiện và giá trị đại diện hữu hạn trước. `test` thường duyệt thẳng tới độ dài 4. Lượt đầy đủ `./gradlew --no-daemon test -PdayDu=true` tới độ dài đề đòi, được gộp các đoạn đầu dẫn tới **cùng** trạng thái thật, cùng trạng thái tham chiếu và cùng dữ kiện mà bất biến cần. Chứng minh gộp đúng bằng cách so với duyệt thẳng ở độ dài 4, và so tổng số chuỗi đại diện với số tính theo công thức. Khai cờ này là đầu vào của task test để Gradle không dùng kết quả cũ.
- Kiểm tính chất, không chỉ ví dụ: đi rồi về ra chỗ cũ, đổi thứ tự không đổi kết quả, chạy hai lần như chạy một lần.
- Thử đột biến bằng tay: đổi `<` thành `<=`, bỏ một nhánh, trả hằng số. Test vẫn xanh thì chỗ đó chưa được kiểm.
- Không sửa test cho hợp với mã sai. Test sai thì sửa test ở commit riêng, nói lý do.

**Kèm một `README.md` ngắn trong module:** nó làm gì, 10 dòng mã gọi mẫu chạy được, điều nó không làm, chỗ người ghép dễ dùng sai, số đo.
