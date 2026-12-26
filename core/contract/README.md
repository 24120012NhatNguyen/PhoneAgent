# Sáu hợp đồng v1

Từ gốc repo chạy `make test LOI=contract` với JDK 17. Xem [mẫu JSON đúng và sai](src/test/resources/examples) và [cách khai báo ba kỹ năng](src/test/kotlin/vn/rongmay/core/contract/SchemaTest.kt).

| Hợp đồng | Bên viết | Bên đọc |
|---|---|---|
| `SkillDefinition` | Danh mục kỹ năng trong app | Bộ hiểu lệnh, cổng quyền, giao diện, điều phối thú |
| `IntentProposal` | Bộ hiểu lệnh | Cổng quyền và thẻ hỏi lại |
| `SkillResult` | Bộ thực thi | Thẻ kết quả, điều phối thú, tiến trình |
| `PetCue` | Điều phối thú | Bộ vẽ và âm thanh |
| `SurfaceState` | Phần Android | Điều phối thú và bộ vẽ |
| `AppClock` | Phần tích hợp hoặc `FakeClock` | Bộ đọc giờ, lịch, điều phối thú |

```kotlin
val turn = clock.snapshot()
val proposal = ContractJson.intentProposal(json, enabledSkills)
val timeJson = ContractJson.encode(turn)
check(ContractJson.appClock(timeJson) == turn)
```

## Bốn dạng đề xuất

```json
{"kind":"call","skill":"pet.roll_dice","version":1,"args":{"sides":6}}
{"kind":"chat","text":"Chào"}
{"kind":"clarify","missing":"whenText","choices":[]}
{"kind":"unsupported","reason":"Chưa hỗ trợ"}
```

Mỗi dòng là một đề xuất riêng. Chỉ `call` có `version` và phải khớp với khai báo kỹ năng. `choices` bắt buộc, gồm 0 đến 3 chuỗi. Cả bốn dạng đều từ chối trường thừa.

- Chỉ truyền kỹ năng được phép vào `enabledSkills`. `Risk.DISABLED` luôn bị chặn khi dựng `Call`.
- Tham số mặc định bắt buộc. `"optional":true` cho phép bỏ khóa. Nếu có mặt, giá trị vẫn phải đúng kiểu và khác `null`. `choice` giới hạn giá trị trong danh sách chuỗi `values` khác rỗng, không trùng.
- `variant` dùng trường `tag` để chọn một nhóm trong `cases`. Chẳng hạn với `tag` là `op`, `shift` cần `deltaMinutes` nguyên khác 0, còn `set` cần `whenText`. Bên đọc giờ đối chiếu lời người dùng theo mốc đầu lượt.

## Khi tích hợp

- App giữ ID và quyền duyệt. `revision` là phiên bản nháp hoặc việc, tăng khi sửa hoặc hủy. Bên thực thi đối chiếu lại trước khi ghi. Chỉ dùng kết quả từ bên thực thi tin cậy. Mã phản ứng trong `reactions` trỏ tới tín hiệu của `PetCue`.
- Chụp `AppClock` một lần đầu lượt. `instant` là giờ thực, `zone` là múi giờ, `monotonicMillis` chỉ tiến. Vùng an toàn tính theo pixel, không gồm cạnh phải và dưới. Dùng `incoming.priority.outranks(current.priority)` để kiểm ưu tiên cao hơn.
- Văn bản cần ít nhất một ký tự hiển thị và không chứa ký tự điều khiển, kể cả xuống dòng. Giữ nguyên dấu tổ hợp và ký tự nối trong emoji.
- `ContractJson` báo `IllegalArgumentException` khi dữ liệu sai. Giới hạn 16.384 đơn vị UTF-16 và 16 tầng đối tượng hoặc mảng kể cả gốc. V1 dùng số nguyên, bỏ trường tùy chọn khi vắng, không nhận `null`.
- Năm hợp đồng còn lại và `call` dùng `VersionedContract`, hiện chỉ nhận `version` bằng 1. Khi đổi nghĩa hoặc cấu trúc, tăng phiên bản ở các dạng có trường này và cập nhật bộ đọc, mẫu, test của các bên trong cùng đợt ghép.
