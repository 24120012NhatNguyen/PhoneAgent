---
name: may-android
description: Dùng khi build, cài, chạy, chụp, quay app PhoneAgent trên máy ảo hoặc điện thoại, khi cần giả lập khóa máy, mất quyền, hết RAM, khởi động lại, đổi giờ, mất mạng, xoay máy, và khi gặp lỗi Gradle, SDK, ABI, NDK, adb.
---
# Build và máy Android

Hiện chỉ có máy ảo. Mọi thứ ở đây chạy không cần màn hình, để dùng được qua SSH.

## Môi trường trên PC

- JDK 17. SDK ở `~/Android/Sdk`, chưa đặt `ANDROID_HOME`: script trong `ops/` tự đặt, chạy tay thì `export ANDROID_HOME=~/Android/Sdk`.
- Có platform 35, build-tools 35.0.0, máy ảo `Pixel6_API35` x86_64.
- **Mã native phải có bản `x86_64`** thì mới chạy trên máy ảo, và `arm64-v8a` cho điện thoại thật.
- Máy cũ chủ sẽ mua có thể là Android đời thấp, RAM ít. `minSdk` đề xuất 29, chốt bằng ADR ở mốc A. Đừng để tính năng lõi phụ thuộc API 34.

## Vòng làm việc

```bash
bash ops/may_ao.sh bat            # bật không màn hình, chờ khởi động xong
./gradlew :app:installDebug
bash ops/may_ao.sh chup nen-sang  # ảnh vào _bang-chung/
bash ops/may_ao.sh quay hat 15    # clip 15 giây
bash ops/may_ao.sh nhat-ky        # logcat của app, chỉ lỗi và cảnh báo
bash ops/may_ao.sh tat
```

Có nhiều thiết bị thì đặt `ANDROID_SERIAL`. Task của kernel dùng máy ảo phải khai `resources: {exclusive: ["may-ao-1"]}`, nếu không hai worker sẽ cài đè nhau.

## Lệnh tình huống

`P` là applicationId. Các lệnh dưới là lệnh chuẩn của Android. Cột cuối ghi đã chạy thật trên máy ảo của dự án hay chưa.

| Muốn | Lệnh | Đã chạy |
|---|---|---|
| Cấp quyền nổi | `adb shell appops set $P SYSTEM_ALERT_WINDOW allow` | chưa |
| Thu quyền nổi | `adb shell appops set $P SYSTEM_ALERT_WINDOW deny` | chưa |
| Cấp hoặc thu quyền thường | `adb shell pm grant $P android.permission.RECORD_AUDIO`, `pm revoke` | chưa |
| Chặn báo thức chính xác | `adb shell appops set $P SCHEDULE_EXACT_ALARM deny` | chưa |
| Xem lịch đã đăng ký thật | `adb shell dumpsys alarm \| grep -A3 $P` | chưa |
| Khóa, mở khóa | `adb shell input keyevent 26`, `adb shell wm dismiss-keyguard` | chưa |
| Giết tiến trình | `adb shell am kill $P`. Mạnh tay: `am force-stop $P` | chưa |
| Khởi động lại | `adb reboot && adb wait-for-device` | chưa |
| Ép ngủ sâu | `adb shell dumpsys deviceidle force-idle`, trả lại: `unforce` | chưa |
| Báo thiếu bộ nhớ | `adb shell am send-trim-memory $P RUNNING_CRITICAL` | chưa |
| Máy bay | `adb shell cmd connectivity airplane-mode enable` | chưa |
| Cỡ chữ | `adb shell settings put system font_scale 1.5` | chưa |
| Nền tối | `adb shell cmd uimode night yes` | chưa |
| Tắt hoạt ảnh | `adb shell settings put global animator_duration_scale 0` | chưa |
| Điều hướng cử chỉ, ba nút | `adb shell cmd overlay enable com.android.internal.systemui.navbar.gestural`, `…threebutton` | chưa |
| Xoay | `adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 1` | chưa |
| Múi giờ | `adb shell cmd alarm set-timezone Asia/Tokyo` | chưa |
| Hất | `adb shell input swipe x1 y1 x2 y2 80` | chưa |
| RAM | `adb shell dumpsys meminfo $P \| head -40` | chưa |
| Khung hình | `adb shell dumpsys gfxinfo $P framestats` | chưa |
| Dịch vụ còn chạy | `adb shell dumpsys activity services $P` | chưa |
| Ai đang giữ mic | `adb shell dumpsys audio \| grep -i -A5 record` | chưa |
| Bấm loạn | `adb shell monkey -p $P --throttle 80 -s 42 5000` | chưa |

Chạy được dòng nào thì đổi "chưa" thành ngày. Lệnh sai thì sửa ngay tại đây.

## Tài liệu chính thức đã lấy về

`tham-khao/skill-ngoai/` có skill của Google cho Android. Mở khi cần: `android-cli` (dụng cụ `android` mới của Google: máy ảo, chụp, xem cây giao diện, chạy kịch bản), `jetpack-compose-performance`, `anr-audit-and-fix`, `bitmap-memory-analyzer`, `r8-analyzer`, `camerax`.

## Bẫy

- `input swipe` luôn đều tay, vận tốc không giống ngón người. Dùng để thử hồi quy, không dùng để kết luận cảm giác tay.
- `gfxinfo` đo cửa sổ của app. Cửa sổ nổi có thể phải xem riêng, hoặc dùng Perfetto.
- Gọi `setExactAndAllowWhileIdle` không ném lỗi chưa có nghĩa lịch còn đó. Xác nhận bằng `dumpsys alarm`.
- Nền khóa động riêng chỉ kiểm được từ API 34. Máy thấp hơn thường đổi chung cả hai.
- Máy ảo ảnh có Play Store không cho `adb root`. Cần root để đổi giờ hệ thống thì tạo máy ảo loại `google_apis`.
- Cài đè bản ký khác khóa sẽ lỗi `INSTALL_FAILED_UPDATE_INCOMPATIBLE`. Gỡ bản cũ sẽ mất dữ liệu thử, chụp lại trước nếu cần.
- Nhiều worktree cùng build: đặt chung `GRADLE_USER_HOME`, khác `--project-cache-dir`, và giới hạn `-Xmx2g`.
