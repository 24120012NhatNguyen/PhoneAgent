# Skill và tài liệu lấy từ ngoài

Chép nguyên, không sửa. Đây là **tài liệu tham khảo**, không tự nạp như skill của dự án, để khỏi giành chỗ với `.agents/skills/`. Skill của mình sẽ bảo khi nào mở file nào. Nội dung bằng tiếng Anh. Trái với `AGENTS.md` thì theo `AGENTS.md`.

| Thư mục | Nguồn @ SHA | Giấy phép | Mở khi |
|---|---|---|---|
| `android-cli` | `android/skills` @ `c3391a1` | Apache-2.0 | Điều khiển máy ảo, chụp, xem cây giao diện bằng dụng cụ mới của Google |
| `litert-lm`, `litert-runtime` | như trên | Apache-2.0 | Nạp và chạy model trên máy |
| `jetpack-compose-performance` | như trên | Apache-2.0 | Màn hình Compose bị giật |
| `anr-audit-and-fix`, `bitmap-memory-analyzer`, `r8-analyzer` | như trên | Apache-2.0 | App treo, tốn RAM vì ảnh, thu gọn APK |
| `camerax` | như trên | Apache-2.0 | Cảnh đập tay, nhặt màu |
| `hatch-pet` | `openai/skills` @ `49f948f` | Apache-2.0 | Sinh dải khung cho thú, bảng chấm hình |
| [impeccable-android](impeccable-android/reference/android.md) | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/baf94cc174f06237455ae511b7c0fff5ee38390f/plugin/skills/impeccable/reference) @ `baf94cc` | Apache-2.0, nguồn Android MIT | Rà ảnh màn hình, vùng chạm, cử chỉ Back, bàn phím và chữ lớn |
| [material-expressive](material-expressive/references/review-checklist.md) | [asimawdah/material-expressive-skill](https://github.com/asimawdah/material-expressive-skill/tree/626f534195c1699164db05b2c23ae078ff7d779f/references) @ `626f534` | MIT | Chọn thành phần Compose cho tổ và thẻ kết quả, kiểm trạng thái, tương phản và dấu tiếng Việt |
| [game-feel](game-feel/references/feedback-recipes.md) | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/disciplines/game-feel) @ `2edd54a` | Apache-2.0 | Chỉnh độ nảy lúc tiếp đất, giữ vùng chạm ổn định và thử giảm chuyển động |
| [roborazzi](roborazzi/references/ui_tree_dump.md) | [takahirom/roborazzi](https://github.com/takahirom/roborazzi/tree/2ec73efb4f005dbe938925501c35c96216c8b769/skills/roborazzi) @ `2ec73ef` | Apache-2.0 | So ảnh trên JVM, đối chiếu tọa độ chữ với cây giao diện hoặc [quay chuyển cảnh](roborazzi/references/gif_and_video.md) |

Bốn bộ cuối chỉ giữ phần chữ cần cho Android và giấy phép. Mục lục gốc có thể trỏ sang phần đã lược như iOS, CI hay dịch vụ ngoài. Tra các liên kết đó ở cột nguồn. Không chạy lệnh trong tài liệu. Xem [lý do chọn và kết quả thử](../../docs/co-san/nguon-2027.md).

Script trong `hatch-pet/scripts/` **chưa ai rà**. Đọc trước khi chạy.

Đã xem và học cách viết, không chép: `obra/superpowers`, `mattpocock/skills`, `addyosmani/agent-skills`, `anthropics/skills`. Đáng thử sau: `Leonxlnx/taste-skill` (MIT, linh vật và gu hình), `mvanhorn/last30days-skill` (MIT, tìm xu hướng mạng xã hội).
