# Bản đồ tiến độ · 26/12/2026

File này để **chủ dự án nhìn nhanh rồi tự refactor, xóa, làm lại**. Mỗi phần ghi: nằm ở đâu, chạy tới đâu, xóa thì kéo theo gì. Cột "Gợi ý" chỉ là ý kiến, chủ quyết.

![App thật trên máy ảo: màn Tổ và thú ngoài màn chính](tien-do/app-that.jpg)

## Tóm tắt

- **Chạy được trên máy ảo:** màn Tổ và thú nổi ngoài màn chính.
- **Viết xong nhưng chưa nối vào app:** các lõi trợ lý, đường chạy bốn cạnh, rồng 3D.
- **Chưa có:** nhắc việc thật, nghe giọng nói, hiểu câu lệnh, model đã fine-tune, hoạt ảnh 3D, con giáp thứ hai, thử trên điện thoại thật.

## 1. App · `app/` · 3.436 dòng, 38 bài test

| Phần | File trong `app/src/main/java/vn/rongmay/app/` | Tình trạng | Gợi ý |
|---|---|---|---|
| Màn Tổ: trời theo giờ, cành cây, gãi thì đáp lại | `NestView.kt`, `MainActivity.kt` | Chạy được | Giữ cảnh. `NestView.kt` 513 dòng, nên tách |
| Cửa sổ thú nổi: kéo, hất, bám mép, ẩn khi khóa máy | `PetWindow.kt`, `PetService.kt`, `PetSession.kt`, `Layout.kt` | Chạy được, đang đè lên thanh tìm kiếm | Giữ phần thao tác, làm lại chỗ đứng |
| Chuyển động và đường đi | `PetMotion.kt`, `PetPath.kt` | Đường đi tạm, trùng việc với `core/path` | Chọn một trong hai |
| Nhịp thở, chớp mắt, phản ứng khi chạm | `PetMind.kt`, `Rig.kt` | Chạy được | Giữ ý, làm lại khi có hoạt ảnh thật |
| Vẽ rồng từ mảnh tranh 2D, ánh sáng, viền | `DragonRenderer.kt`, `Lighting.kt`, `Sprite.kt`, `SpriteStore.kt`, `Skin.kt` | Chạy được, thú chìm trên nền tối | Làm lại khi chuyển sang 2.5D hoặc 3D |
| Lá nói, tiếng kêu, câu thoại | `LeafBubble.kt`, `Chirp.kt`, `Voice.kt` | Chạy được | Giữ |

Kịch bản trên máy ảo `ops/tests/test_thu_noi.sh`: bản này đạt 15/15, nhưng lượt chạy ngay trước đó còn hỏng 1 ca. App **chưa được kiểm chéo**.

## 2. Lõi · `core/` · 3.213 dòng, 233 bài test

Không dính tới Android, kiểm bằng `make test`. App mới khai báo `core/contract` trong `app/build.gradle.kts` chứ **chưa gọi lõi nào**, nên sửa hay xóa lõi thì app vẫn chạy.

| Phần | Làm gì | Dựa vào | Kiểm chéo | Gợi ý |
|---|---|---|---|---|
| `core/path` | Đường chạy bốn cạnh, né vùng cấm | Không | Đạt | Giữ, thay `PetPath.kt` |
| `core/contract` | Quy ước dữ liệu giữa các phần | Không | Đạt | Giữ nếu còn làm trợ lý |
| `core/skill` | Danh mục việc thú làm được, cổng xin phép | `contract` | Đạt | Giữ |
| `core/store` | Lưu trên máy, không mất khi app chết | `contract`, `skill` | Bản đầu đạt. Bản nối với cổng quyền đã sửa hai lỗi, **chưa kiểm lại** | Giữ, cân nhắc làm gọn |
| `core/turn` | Một lượt trò chuyện từ câu nói tới kết quả | `contract`, `skill` | Như trên | Giữ, cân nhắc làm gọn |

Muốn bỏ hẳn phần trợ lý cũ thì xóa cả bốn module `contract`, `skill`, `store`, `turn` cùng lúc, rồi bỏ dòng `core:contract` trong `app/build.gradle.kts`.

## 3. Hình · `art/`

| Phần | Có gì | Tình trạng | Gợi ý |
|---|---|---|---|
| `art/phac-thao/` | Bộ tranh rồng đen và trắng, `DUYET.md` ghi lời chủ | **Chủ đã duyệt** | Giữ, đây là gốc của mọi hình |
| `art/roi/` | Mã cắt tranh thành mảnh cho app | Dùng được | Bỏ được khi thôi dùng mảnh 2D |
| `art/khoi-tho/` | Khối 3D thô dựng từ tranh | Bước trung gian | Bỏ được khi đã chốt bản 3D |
| `art/rong-da/` | Rồng 3D có da lấy từ tranh, 3 file | Rất giống tranh, chủ chưa duyệt | Giữ làm chuẩn so sánh |
| `art/rong-con/` | Rồng 3D 41 xương, 24.086 tam giác, 6 dáng, 9 nét mặt | Cử động được, chưa có hoạt ảnh. Cánh mất độ ấm, mí mắt lồi khi ngủ, vài dáng lệch tranh | Làm lại cánh, mí mắt và dáng |
| `art/so-sanh/` | Công cụ đặt 3D cạnh tranh | Dùng được | Giữ |

So 3D với tranh: [sáu dáng](../art/rong-con/xem/canh-tranh.jpg), [chín nét mặt](../art/rong-con/xem/bieu-cam.jpg).

## 4. Mẫu giao diện mới, chưa phải app

![Mẫu màn chính và màn Tổ, chạy trên trình duyệt](tien-do/mau-man-hinh.jpg)

Hai mẫu này đang làm dở ở nơi khác, mã chưa về kho. Đề bài: `tasks/T-053.md` (Tổ), `tasks/T-054.md` (màn chính, hình nền, tiện ích).

## 5. Quy trình và công cụ

| Phần | Cỡ | Gợi ý |
|---|---|---|
| `.agents/skills/` | 21 skill, 3.260 dòng | Giữ 11 skill nghề, gộp hoặc cất phần điều phối |
| `ops/guard.py`, `ops/hooks/`, `ops/ci*`, `ops/may_ao.sh` | Chặn lộ khóa, kiểm trên PC, máy ảo | Giữ |
| `ops/dot_harness.py`, `ops/goi_dot.sh`, `ops/nhan_dot.sh` | Bộ điều khiển máy cloud, 1.800 dòng | Cất hoặc viết lại thật gọn |
| `tasks/`, `tasks/ket-qua/` | Đề bài và phiếu kiểm đợt cũ | Bỏ được sau khi chốt cách làm mới |
| `tham-khao/` | Skill và tài liệu lấy từ ngoài | Giữ phần còn dùng |

## Cố ý không đưa vào đây

- Ba con 3D đầu tiên chủ đã loại vì "nhìn như móc khóa": nhánh `task/T-038-thu-3d` trên PC.
- Bản app dở sau bản này, thêm dáng treo mới, chưa qua kịch bản: commit `8fefd55` trên PC.
- Bộ đọc giờ tiếng Việt (T-012) và nghiên cứu nhận giọng nói (T-013): đã nộp, chưa nhận về.

## Chạy thử

```bash
make test
./gradlew :app:testDebugUnitTest :app:assembleDebug
```
