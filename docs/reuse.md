# Nguồn đã lấy về

Mỗi nguồn một mục, ghi **trước khi** mã của nó vào `main`. Cách làm: skill `tim-co-san` và `nang-cap-ma`.

## Mẫu

- **Tên và URL:**
- **Phiên bản:** tag hoặc SHA đầy đủ
- **Giấy phép:** mã · model · font · hình · âm thanh, ghi riêng từng loại. File NOTICE đã chép vào đâu
- **Cách dùng:** dùng nguyên · fork · tách phần · port sang ngôn ngữ khác · chỉ tham khảo hành vi
- **Giữ gì, sửa gì, bỏ gì:**
- **Số đo trước và sau:** lệnh đo và kết quả
- **Cách cập nhật khi nguồn đổi:**

## Danh sách

### Skill Android của Google và skill nở thú của OpenAI

- **URL:** https://github.com/android/skills · https://github.com/openai/skills
- **Phiên bản:** `c3391a1fd07434c7d4e4b34838cbca26e5f569d0` · `49f948faa9258a0c61caceaf225e179651397431`
- **Giấy phép:** Apache-2.0 cả hai, file giấy phép đi kèm trong `tham-khao/skill-ngoai/`
- **Cách dùng:** chép nguyên làm tài liệu tham khảo, không nằm trong app
- **Giữ gì, sửa gì, bỏ gì:** giữ nguyên 9 thư mục, bỏ phần còn lại
- **Cách cập nhật:** tải lại ở SHA mới, xem diff, sửa SHA ở đây và trong `tham-khao/skill-ngoai/README.md`

Chưa có mã nguồn nào của app lấy từ ngoài.

### T-017 · Tài liệu cho giao diện, chuyển động và kiểm ảnh

Chỉ chép nguyên văn các tệp dưới đây vào [kho tham khảo](../tham-khao/skill-ngoai/README.md). Tên tệp tính từ thư mục nguồn trong liên kết. Giấy phép và thông báo lấy ở gốc kho. Không lấy trình chạy, mã thư viện, model, font, hình hay âm thanh. Không thêm skill tự nạp.

| Nguồn và SHA | Thư mục đích và phần giữ | Giấy phép đi kèm | Byte |
|---|---|---|---:|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/baf94cc174f06237455ae511b7c0fff5ee38390f/plugin/skills/impeccable) `baf94cc174f06237455ae511b7c0fff5ee38390f` | `impeccable-android/reference/{android,audit.native,adapt.native,critique-rubric}.md` | Apache-2.0 (`LICENSE`, `NOTICE.md`) và MIT bên dưới | 51 066 |
| [asimawdah/material-expressive-skill](https://github.com/asimawdah/material-expressive-skill/tree/626f534195c1699164db05b2c23ae078ff7d779f) `626f534195c1699164db05b2c23ae078ff7d779f` | `material-expressive/references/` gồm 9 tệp về Compose, bố cục, chuyển động và rà màn hình | MIT (`LICENSE`) | 42 089 |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/disciplines/game-feel) `2edd54a2af7234030770e862b155057df79988be` | `game-feel/SKILL.md` và `references/feedback-recipes.md` | Apache-2.0 (`LICENSE`, `NOTICE`) | 29 149 |
| [takahirom/roborazzi](https://github.com/takahirom/roborazzi/tree/2ec73efb4f005dbe938925501c35c96216c8b769/skills/roborazzi) `2ec73efb4f005dbe938925501c35c96216c8b769` | `roborazzi/SKILL.md` và `references/{build_setup,how_to_use,gif_and_video,ui_tree_dump,gradle_properties_options,faq}.md` | Apache-2.0 (`LICENSE`) | 73 101 |

Impeccable ghi trong `NOTICE.md` rằng phần Android dựa trên [ehmo/platform-design-skills](https://github.com/ehmo/platform-design-skills/blob/571fd52e2d9705253a73b8f919a424ff95ad5bbe/LICENSE). Kèm bản MIT tại `571fd52e2d9705253a73b8f919a424ff95ad5bbe` trong `impeccable-android/LICENSE.platform-design-skills`. Đây là SHA của bản giấy phép đã lấy. NOTICE không nêu bản gốc dùng để biên soạn.

- Đo bằng `find tham-khao/skill-ngoai/{impeccable-android,material-expressive,game-feel,roborazzi} -type f -printf '%s\n' | awk '{s+=$1} END {print s}'`. Bốn thư mục từ 0 lên 195 405 byte, APK không đổi.
- Khi cập nhật, tải đúng SHA mới vào thư mục tạm, kiểm lại LICENSE, NOTICE và danh sách tệp, so bằng `diff -u` từng bản. Giữ các đường dẫn đã chọn, cập nhật số đo, SHA ở đây, ở bảng tra và [bảng quyết định](co-san/nguon-2027.md).
