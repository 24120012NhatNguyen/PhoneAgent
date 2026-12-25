---
name: may-android
description: Dùng khi build, cài, chạy, chụp, quay app PhoneAgent trên máy ảo hoặc điện thoại, khi cần giả lập khóa máy, mất quyền, hết RAM, khởi động lại, đổi giờ, mất mạng, xoay máy, và khi gặp lỗi Gradle, SDK, ABI, NDK, adb.
---
# Build và máy Android

## Máy của dự án

Chỉ dùng `Pixel6_API35` x86_64, API 35, ảnh Play Store của chủ. Không tạo, xóa hay sửa máy. Mọi lần bật đều dùng `-read-only -no-snapshot`. Cài đặt và dữ liệu trong phiên thử mất khi tắt. `sach` tắt rồi bật lại với cùng hồ sơ và chế độ cửa sổ.

| Hồ sơ | Lệnh | RAM và CPU | Màn hình |
|---|---|---|---|
| redmi, mặc định | `bash ops/may_ao.sh bat` | 6144 MB | 1080×2400, 395 dpi |
| yeu | `bash ops/may_ao.sh bat yeu` | 3072 MB, 2 lõi | 720×1600, 320 dpi |

Qua SSH cứ dùng mặc định không cửa sổ. Khi có phiên đồ họa, thêm `--cua-so` ở cuối để xem, ví dụ `bash ops/may_ao.sh bat redmi --cua-so`. Muốn đổi hồ sơ hoặc chế độ cửa sổ thì chạy `tat` trước.

### Máy tự tắt ngay sau khi mở

Qua SSH, `-gpu host` có thể báo `Failed to get EGL display` hoặc `Could not start renderer` ngay cả khi có `-no-window`. Script tìm phiên GNOME qua `/run/user/<uid>/.mutter-Xwaylandauth.*` và dùng `DISPLAY=:0` với `XAUTHORITY` của phiên đó. Thiếu phiên thì dùng đồ họa phần mềm. Nếu host tự tắt hoặc chưa khởi động xong sau 60 giây, script báo rồi thử lại bằng `swiftshader_indirect`. Xem `emulator-host.log` và `emulator-swiftshader_indirect.log` trong `~/.cache/phoneagent/may-ao/`. Nếu không có màn hình thì bỏ `--cua-so`. Kiểm tra thêm bằng `emulator -accel-check` khi thiếu KVM.

## Môi trường trên PC

- JDK 17. SDK ở `~/Android/Sdk`, chưa đặt `ANDROID_HOME`: script trong `ops/` tự đặt, chạy tay thì `export ANDROID_HOME=~/Android/Sdk`.
- Có platform 35, build-tools 35.0.0, máy ảo 37.3.10, platform-tools 37.0.3, cmdline-tools 23.0 (kèm `android` 1.1).
- **Mã native phải có bản `x86_64`** thì mới chạy trên máy ảo, và `arm64-v8a` cho điện thoại thật.
- Máy chủ định mua cỡ Xiaomi Redmi Note 12 Pro, 6 GB RAM, có thể còn chạy Android 12 tới 14. `minSdk` đề xuất 29, chốt bằng ADR ở mốc A. Đừng để tính năng lõi phụ thuộc API 34.

## Vòng làm việc

Task của kernel dùng máy ảo phải khai `resources: {exclusive: ["may-ao-1"]}`. Script chọn `emulator-5580`. Khi chạy adb hoặc Gradle bằng tay, đặt biến trong cùng shell để tránh nhầm thiết bị.

```bash
export ANDROID_HOME=~/Android/Sdk ANDROID_SERIAL=emulator-5580
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
bash ops/may_ao.sh bat             # chờ sys.boot_completed
bash ops/may_ao.sh trang-thai      # thoát 3 nếu đang tắt
bash ops/may_ao.sh cai app.apk
./gradlew :app:installDebug        # khi đã có dự án app
bash ops/may_ao.sh chup nen-sang   # ảnh vào _bang-chung/
bash ops/may_ao.sh quay hat 15     # clip 15 giây
bash ops/may_ao.sh nhat-ky         # cảnh báo và lỗi, thêm tên gói để lọc
bash ops/may_ao.sh sach            # bỏ thay đổi trong phiên
bash ops/may_ao.sh tat             # chỉ tắt máy do script bật
```

Khi máy tắt, chạy `make check BAI=ops/tests/test_may_ao.sh` rồi `PA_HO_SO=yeu make check BAI=ops/tests/test_may_ao.sh`. Bài kiểm tự dọn ảnh, clip và APK mẫu.

### Dụng cụ `android` của Google

Đã thử bản 1.1 ngày 26/12, có sẵn ở `~/Android/Sdk/cmdline-tools/latest/bin/android`.

| Lệnh | Kết quả | Dùng |
|---|---|---|
| `android layout --no-idle --flat --device=emulator-5580 -o ui.json` | Cây giao diện dạng JSON kèm tọa độ tâm | **Nên dùng** để tìm chỗ bấm. Không có `--no-idle` thì thoát 1 khi màn hình còn đang động. Lần đầu nó cài một app phụ vào máy ảo |
| `android screen capture -o a.png`, thêm `-a` để đánh số phần tử | Ảnh PNG | Được. `may_ao.sh chup` vẫn dùng `screencap` cho gọn |
| `android emulator start --headless` | Không chọn được cổng, tắt tiếng, GPU, ảnh chụp | Không thay được `may_ao.sh bat` |

## Lệnh tình huống

`P` là applicationId. Ngày 26/12 là lần kiểm trên API 35 với app hệ thống hoặc APK mẫu ở commit `b5d43f9`. **Cần app** nghĩa là phải có app của dự án mới kiểm được tác dụng bên trong. Trên `Pixel6_API35`, bài test đã chạy đạt cả hai hồ sơ. Trả thiết lập về như cũ sau khi thử hoặc chạy `sach`. Ảnh Play Store không cho `adb root`. Dùng `cmd alarm` để chỉnh giờ. Lệnh bắt buộc có root khác không áp dụng.

| Muốn | Lệnh (sau `adb shell`, trừ khi ghi `adb`) | Đã chạy |
|---|---|---|
| Cấp quyền nổi | `appops set $P SYSTEM_ALERT_WINDOW allow`, đọc lại bằng `appops get` | 26/12 |
| Thu quyền nổi | `appops set $P SYSTEM_ALERT_WINDOW deny` | 26/12. Cửa sổ có biến mất không: cần app |
| Cấp hoặc thu quyền thường | `pm grant $P android.permission.RECORD_AUDIO`, `pm revoke $P android.permission.RECORD_AUDIO` | 26/12 |
| Chặn báo thức chính xác | `appops set $P SCHEDULE_EXACT_ALARM deny` | 26/12. `canScheduleExactAlarms()`: cần app. |
| Xem lịch đang đợi thật | [lệnh A](#lệnh-a-lịch-đang-đợi) | 26/12, đã sửa |
| Khóa, mở khóa | `input keyevent KEYCODE_SLEEP`; mở: `input keyevent KEYCODE_WAKEUP` rồi `wm dismiss-keyguard` | 26/12, đã sửa. Phím 26 là công tắc nên có thể đánh thức thay vì khóa |
| Giết tiến trình | `am kill $P` chỉ giết được app đã về nền, lịch còn nguyên. `am force-stop $P` thì mất cả lịch. So `pidof $P` trước và sau | 26/12. Phục hồi sau khi bị giết: cần app |
| Khởi động lại | `adb reboot && adb wait-for-device && timeout 180 adb shell 'until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 1; done'` | 26/12, đã sửa. Màn khóa hiện sau đó vài giây: đợi `dumpsys window policy` báo `showing=true` rồi mới `wm dismiss-keyguard` (gửi sớm bị bỏ qua), và chờ 5 giây trước khi khóa lại. Đặt lại lịch sau khi lên: cần app |
| Ép ngủ sâu | `dumpsys deviceidle force-idle`, xem `dumpsys deviceidle get deep`, trả lại `dumpsys deviceidle unforce` | 26/12 |
| Báo thiếu bộ nhớ | App trước mặt: `am send-trim-memory $P RUNNING_CRITICAL`. Đã về nền: `am send-trim-memory $P BACKGROUND` | 26/12, đã sửa. Thoát 255 nếu app không chạy hoặc mức mới không cao hơn mức hiện có. `onTrimMemory`: cần app |
| Máy bay | `cmd connectivity airplane-mode enable`, trả `disable`, không đối số thì in trạng thái | 26/12 |
| Cỡ chữ | `settings put system font_scale 1.5`, trả `1.0` | 26/12 |
| Nền tối | `cmd uimode night yes`, trả `no` | 26/12 |
| Tắt hoạt ảnh | `settings put global animator_duration_scale 0`, thêm `window_animation_scale` và `transition_animation_scale` nếu cần; trả `1` | 26/12 |
| Điều hướng cử chỉ, ba nút | `cmd overlay enable-exclusive --user current --category com.android.internal.systemui.navbar.gestural`, hoặc `…navbar.threebutton` | 26/12, đã sửa. `enable` thường để hai kiểu cùng bật |
| Xoay | `"settings put system accelerometer_rotation 0 && settings put system user_rotation 1"`, trả `user_rotation 0`, `accelerometer_rotation 1` | 26/12 |
| Múi giờ, giờ máy | `cmd alarm set-timezone Asia/Tokyo`. Đổi giờ: `settings put global auto_time 0` rồi `cmd alarm set-time <mili giây epoch>` | 26/12, không cần root |
| Hất | redmi dùng `input swipe 540 1800 540 600 80`, yeu dùng `input swipe 360 1200 360 400 80` | 26/12, cả hai hồ sơ |
| RAM | `dumpsys meminfo $P`, đọc dòng `TOTAL PSS` | 26/12 |
| Khung hình | `dumpsys gfxinfo $P framestats` | 26/12. Cửa sổ nổi: cần app |
| Dịch vụ còn chạy | `dumpsys activity services $P`, in `(nothing)` là không có | 26/12 |
| Ai đang giữ mic | [lệnh B](#lệnh-b-ai-đang-giữ-mic) | 26/12, đã sửa |
| Bấm loạn | `monkey -p $P --throttle 80 -s 42 --ignore-crashes --ignore-timeouts 5000`, rồi `adb logcat -d -b crash \| grep "Process: $P"` | 26/12, đã sửa. Không có hai cờ này thì một app hệ thống sập (đã gặp: Play Services) làm dừng giữa chừng |

### Lệnh A: lịch đang đợi

`dumpsys alarm | grep $P` khớp cả thống kê và lịch đã xóa: thử với lịch của một gói hệ thống, grep thô ra 7 dòng khi chỉ có 1 lịch đang đợi. Phải cắt riêng phần đang đợi. API 35 và API 30 đặt tên phần này khác nhau, lệnh dưới bắt cả hai:

```bash
adb shell dumpsys alarm | awk '/[0-9]+ pending alarms:|Pending alarm batches:/{f=1} /Pending user blocked|LazyAlarmStore stats/{f=0} f' | grep -A3 "$P}"
```

Không in gì (mã 1) là không còn lịch nào. Giờ hẹn nằm ở `origWhen=` (API 35) hoặc `when=` (API 30). Thử trên bản Android khác thì đặt một lịch thật trước, để chắc lệnh còn thấy được nó.

### Lệnh B: ai đang giữ mic

`dumpsys audio` có cả lịch sử ghi âm, nên dừng thu rồi `grep record` vẫn khớp. Chỉ bản ghi `active? true` mới là đang thu:

```bash
adb shell dumpsys audio | grep -A1 'active? true'
adb shell appops get $P RECORD_AUDIO   # có chữ (running) khi đang thu
```

## Tài liệu chính thức đã lấy về

`tham-khao/skill-ngoai/` có skill của Google cho Android. Mở khi cần: `android-cli` (dụng cụ `android` mới của Google: máy ảo, chụp, xem cây giao diện, chạy kịch bản), `jetpack-compose-performance`, `anr-audit-and-fix`, `bitmap-memory-analyzer`, `r8-analyzer`, `camerax`.

## Bẫy

- `input swipe` luôn đều tay, vận tốc không giống ngón người. Dùng để thử hồi quy, không dùng để kết luận cảm giác tay.
- `gfxinfo` đo cửa sổ của app. Cửa sổ nổi có thể phải xem riêng, hoặc dùng Perfetto.
- Gọi `setExactAndAllowWhileIdle` không ném lỗi chưa có nghĩa lịch còn đó. Xác nhận bằng `dumpsys alarm`.
- Nền khóa động riêng chỉ kiểm được từ API 34. Máy thấp hơn thường đổi chung cả hai.
- Script bật khóa vuốt nếu khóa màn hình đang tắt trong phiên thử. Không đổi mã khóa của chủ.
- `quay` chỉ ghi khung hình khi màn hình đổi, nên độ dài clip lệch số giây xin (xin 5, đã thấy 3,9 và 7,5 giây). Đừng dùng độ dài clip để đo thời gian.
- `am start -W` với intent hẹn giờ có `SKIP_UI` có thể treo vì không có màn hình nào hiện ra. Bỏ `-W`.
- Cài đè bản ký khác khóa sẽ lỗi `INSTALL_FAILED_UPDATE_INCOMPATIBLE`. Gỡ bản cũ sẽ mất dữ liệu thử, chụp lại trước nếu cần.
- Nhiều worktree cùng build: đặt chung `GRADLE_USER_HOME`, khác `--project-cache-dir`, và giới hạn `-Xmx2g`.
