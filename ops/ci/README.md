# CI trên PC

Từ thư mục gốc của repo, chạy `bash ops/ci.sh nhanh` sau mỗi lần ghép bài và `bash ops/ci.sh day-du` trước khi kết thúc đợt. Kiểm tra cả mã thoát và danh sách tầng bỏ qua.

## Cài

Máy Linux từ 5.3 (có [pidfd](https://docs.python.org/3/library/os.html#os.pidfd_open)) cần Bash, Python 3.10 trở lên, Make, Git có [`clone --revision`](https://git-scm.com/docs/git-clone), tar, realpath, nice, ionice, flock và Go theo [go.mod](https://github.com/evilmartians/lefthook/blob/v2.3.3/go.mod). Đã thử Git 2.53.0, Python 3.14.4 và Go 1.27.4.

```bash
# Chỉ đặt dòng này khi thử riêng trong worktree
export PA_CI_HOME="$PWD/_trao-doi/ci"
bash ops/ci/cai.sh
make check BAI=ops/tests/test_ci.py
```

Mặc định mọi worktree dùng chung `~/.local/share/phoneagent-ci`. Giữ cùng một đường dẫn trên PC để dùng chung hàng đợi. Chọn thư mục riêng của người dùng, trên ổ cục bộ hỗ trợ khóa tệp.

Lần đầu `nhanh` hoặc `day-du` cũng tự gọi bộ cài. Bộ cài tải mã [Lefthook 2.3.3, MIT](https://github.com/evilmartians/lefthook/tree/087c9b2fba261e3fb9ec5611ec436119a14daeea) theo SHA, build, giữ giấy phép trong `bin/` và kiểm phiên bản kèm SHA. Cần mạng lần đầu cho mã nguồn và mô-đun Go. Các lần sau dùng lại tệp thực thi. Không cài dịch vụ hay Git hook, không mở máy chủ. Bộ kiểm trong `test_ci.py` dùng bộ chạy giả tuần tự khi chưa cài, nên chạy lại sau khi cài để kiểm Lefthook thật.

## Chạy

```bash
bash ops/ci.sh nhanh
bash ops/ci.sh day-du "$(git rev-parse HEAD)"
bash ops/ci.sh xem
bash ops/ci.sh xem "$(git rev-parse --short HEAD)"
bash ops/ci.sh don
```

Chỉ chạy SHA đã tin cậy vì lệnh của repo được thực thi trực tiếp với quyền người dùng. Có thể truyền SHA rút gọn duy nhất. Mặc định dùng HEAD tại lúc gọi. CI lấy cả `ops/ci/stage.py` và `ops/ci/cai.sh` từ bản sao đúng SHA rồi xóa bản sao sau khi thu kết quả. Nếu SHA thiếu định nghĩa tầng hoặc danh sách tầng rỗng, lượt kiểm trả mã 1. Thay đổi chưa commit của ứng dụng và danh sách tầng ở cây gọi không ảnh hưởng đến SHA đang kiểm.

| Chế độ | Tầng và thứ tự |
|---|---|
| `nhanh` | `python3 ops/guard.py`, thêm lượt với `--skills`, `make check`, `make test` |
| `day-du` | Như trên, thêm `./gradlew lint`, `assembleDebug`, `assembleRelease`, rồi kiểm giao diện |

`make check` dùng danh sách mặc định của Makefile, bỏ bài cần máy ảo. Dưới 6 GiB `MemAvailable` thì chạy tuần tự. Khi đủ RAM, Lefthook chạy song song các tầng độc lập. Các lệnh Gradle dùng chung thư mục build nên cùng một nhóm tuần tự. CI dùng `nice -n 10`, `ionice -c 3` và giữ [GRADLE_USER_HOME](https://docs.gradle.org/current/userguide/directory_layout.html) giữa các lượt, mặc định `~/.gradle`.

Để kiểm Android, chuẩn bị JDK, SDK (`ANDROID_HOME`, mặc định `~/Android/Sdk`) và máy ảo `Pixel6_API35`. Có thể để các thiết bị khác kết nối. Tầng giao diện hỏi `bash ops/may_ao.sh trang-thai` ở thư mục trạng thái chung. Mã 0 nghĩa là máy đang bận, CI chờ rồi hỏi lại. Mặc định chờ 120 giây, đổi bằng `PA_CI_UI_WAIT` (tối đa 300 giây). Hết hạn hoặc lỗi đọc trạng thái thì tầng này báo lỗi.

Chỉ khi nhận mã 3 (máy tắt) và lấy được khóa chung, CI mới gọi `bash ops/may_ao.sh bat` với hồ sơ mặc định `redmi`. Từ lúc bật đến lúc tắt, CI dùng `PA_STATE` riêng ở `runs/<mã-lượt>/vm/`. Nếu `bat` báo máy đã chạy sẵn, CI dừng. Sau khi bật, `trang-thai` phải trả mã 0 và đúng tên máy, hồ sơ, số thiết bị, ví dụ `Pixel6_API35 redmi (emulator-5580, PID 1234)`. Trong ngoặc, CI chỉ kiểm tra số thiết bị.

CI đặt [`ANDROID_SERIAL=emulator-5580`](https://developer.android.com/tools/adb#directingcommands) khi gọi `./gradlew connectedDebugAndroidTest`. CI luôn gọi `tat` sau khi bật thành công, kể cả khi xác nhận máy hoặc kiểm giao diện thất bại.

Mỗi lúc chỉ một lượt giữ khóa chạy. SHA khác thay tất cả lượt cũ còn chờ, giữ nguyên lượt đang chạy. Cùng SHA có thể chạy nối tiếp cả hai chế độ. Mã 0 nghĩa là mọi tầng có đủ file đều đạt, 1 là lỗi, 2 là sai đối số, 3 là bị thay khi chờ, 130 là bị ngắt. Chỉ dùng kết quả khớp cả SHA và chế độ.

Trước khi sao chép mã, CI ghi mã lượt vào `active.json` và đặt `PA_CI_RUN` cho các lệnh con. Sau `kill -9`, lần gọi `nhanh`, `day-du` hoặc `don` tiếp theo lấy [khóa chạy](https://man7.org/linux/man-pages/man2/flock.2.html) rồi dọn lượt dang dở trước khi làm việc khác. `xem` chỉ đọc. Nếu chưa chạy tiếp, có thể gọi `don` để dọn ngay.

CI đối chiếu đúng [biến môi trường của tiến trình](https://man7.org/linux/man-pages/man5/proc_pid_environ.5.html) và gửi tín hiệu qua [pidfd](https://man7.org/linux/man-pages/man2/pidfd_send_signal.2.html) để tránh nhầm PID được dùng lại. CI chừa dịch vụ Gradle và máy chủ adb dùng chung. Nếu còn dấu máy ảo, CI giữ nguyên nhóm tiến trình của máy cho đến khi gọi `tat` từ bản sao của lượt đó với `PA_STATE` riêng. Mỗi lần gọi `tat` có [hạn 45 giây](https://docs.python.org/3/library/subprocess.html#subprocess.run). Nếu tắt lỗi, CI ghi lỗi vào nhật ký, dừng các tiến trình còn lại theo dấu `PA_CI_RUN` rồi bỏ dấu máy. Lượt lỗi nhận mã 1, lượt bị ngắt vẫn giữ mã 130. CI giữ sản phẩm, xóa đúng `src-<mã-lượt>` và gỡ `active.json` để lượt sau chạy tiếp.

## Xem nhật ký qua SSH

Đăng nhập PC bằng SSH như thường lệ, vào repo, đặt cùng `PA_CI_HOME` nếu đã đổi. `xem` in tối đa 10 lượt gần nhất và đường dẫn mỗi lượt. Khi đang chạy, dòng đầu chỉ đến `ci.log`.

```bash
bash ops/ci.sh xem
base=${PA_CI_HOME:-"$HOME/.local/share/phoneagent-ci"}
result="$base/ket-qua/$(git rev-parse HEAD).json"
python3 -m json.tool "$result"
log=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stages"]["check"]["log"])' "$result")
tail -n 60 "$log"
```

Mỗi `runs/<mã-lượt>/` có cấu hình Lefthook, `ci.log`, nhật ký riêng từng tầng và `result.json`. `ket-qua/<SHA>.json` trỏ tới lượt mới nhất qua trường `run`. Xem `status`, `exit_code`, `seconds`, `log` của từng tầng. `skipped` có mã `null` và lý do trong nhật ký. Thiếu kết quả của một tầng là lỗi, kể cả khi Lefthook trả 0.

Trường `artifacts` trong JSON là đường dẫn đến `ket-qua/<mã-lượt>/`, hoặc `null` nếu không có sản phẩm. Kể cả lượt lỗi, CI giữ cấu trúc đường dẫn tương đối của báo cáo lint và test trong `build/`, APK, ảnh và clip trong `_bang-chung/` và `build/outputs/connected_android_test_additional_output/`. Ví dụ báo cáo cũ ở `app/build/reports/lint-results.html` nằm dưới cùng đường dẫn đó trong thư mục sản phẩm. CI bỏ qua liên kết, ưu tiên tệp nhỏ và ghi vào `ci.log` tên tệp vượt tổng hạn mức 200 MB (200.000.000 byte) mỗi lượt.

`don` chờ lượt đang chạy xong rồi giữ 20 lượt mới nhất, kể cả nhiều lượt cùng SHA. Sản phẩm bị xóa cùng lượt tương ứng. Lệnh chỉ dọn tệp CI nhận diện được, giữ bộ đệm và tệp lạ.

## Thêm một tầng

Trong `stages()` của [stage.py](stage.py), thêm tên, danh sách file bắt buộc và lệnh dạng danh sách. Đặt trong `if full` nếu chỉ chạy ở `day-du`. Ví dụ khi repo có `ops/kiem_anh.py` dùng `jobs["images"] = (["ops/kiem_anh.py"], ["python3", "ops/kiem_anh.py"])`. Nếu cần Gradle, đưa `gradlew` vào danh sách file. [ci.py](ci.py) tự tạo [nhóm công việc](https://lefthook.dev/configuration/jobs/) từ danh sách này. Bổ sung ca đạt, lỗi và thiếu file vào [test_ci.py](../tests/test_ci.py).

## Gỡ

Đợi hết lượt, lưu nhật ký cần giữ. Xem đường dẫn bằng `bash ops/ci/cai.sh --path`. Chỉ khi chắc chắn thư mục cài dành riêng cho CI và được phép xóa dữ liệu ở đó, gỡ thư mục này cùng bộ đệm Go bên trong. Nếu bộ đệm mô-đun chỉ đọc, dùng `GOMODCACHE="$base/mod" go clean -modcache` với `base` đã kiểm tra ở trên. Giữ nguyên thư mục Gradle dùng chung. Bỏ biến bằng `unset PA_CI_HOME`. Lần gọi kiểm tiếp theo sẽ cài lại.

## Bật lại GitHub Actions khi chủ cho phép

Chờ chủ duyệt cả ngân sách lẫn phạm vi. Kiểm tra hạn mức hiện tại và quyền thực thi của repo. Người có quyền quản trị bật lại Actions, duyệt riêng workflow tối thiểu trước khi đưa lên nhánh được phép. Repo này chưa thêm workflow. Có thể tiếp tục dùng CI trên PC cho phần cần KVM.
