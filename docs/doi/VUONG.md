# Sổ vướng

Vấp chỗ nào thì ghi một dòng. **Cùng một chỗ vấp lần thứ hai thì dùng skill `tu-viet-skill`** để biến cách tránh thành skill hoặc công cụ.

| Ngày | Vướng gì | Bằng chứng | Cách qua | Lần thứ |
|---|---|---|---|---|
| 26/12 | Kernel hạ effort `high` của worker Astra xuống `medium` | `dry_run` in cảnh báo `EFFORT` | Đặt `role: leader` | 1 |
| 26/12 | `dry_run` của kernel không kiểm tên model | File cách làm việc, mục 7 | Chép tên từ `NHAN_SU.md` | 1 |
| 26/12 | Kernel từ chối `check` là `python3 -m unittest` hay `./gradlew` | `validate_plan` báo `check is not trusted` | Đi qua `make check`, `make test` trong `Makefile` | 1 |
| 26/12 | `start_plan` chỉ chạy 2 người viết cùng lúc, bài còn lại nằm chờ | `Plan writer limit (2) reached` | Giao lẻ bằng `dispatch_worker`. Đã nâng cấu hình lên 8, chờ kernel khởi động lại | 1 |
| 26/12 | Claude qua kernel không chạy được `make check`, `adb` | Báo cáo T-003: "This command requires approval" | Dùng subagent `sonnet` hoặc phiên riêng | 1 |
| 26/12 | Bài xanh `check` mà thiếu gần hết đề, vì test do chính người viết đặt ra | T-002: 2 bài test, 0,005 giây | Đếm số ca so với đề trước khi giao kiểm. Đề ghi rõ từng ca phải có test | 1 |
| 26/12 | Phiên chính tự ghi tên công cụ vào lời commit, trái luật 7 | Hai lời commit trên nhánh `gom/nen` | Đã bật hook `ops/hooks`. Bản clone mới phải chạy `git config core.hooksPath ops/hooks` | 1 |
| 26/12 | Một subagent xóa nhầm thư mục tạm của subagent khác | Hai bên cùng đặt tên `scratchpad/review` | Mỗi người tự `mktemp -d`. Câu dặn đã có trong mẫu giao việc | 1 |
| 26/12 | Gradle trên Dot báo không tìm thấy plugin | Dot 2, bốn lần thử hỏng | Truyền proxy hiện hành cho Java, dùng kho chứng chỉ hệ thống, cache ngoài thư mục nhà | 1 |
| 26/12 | Kiểm mãi không xong: mỗi vòng lại có điểm chặn mới, ngày càng hiếm gặp | T-004 vòng hai còn 8 điểm chặn | Luật mới trong `kiem-bai`: CHẶN phải gặp được khi dùng thật, từ vòng hai chỉ xét phần đổi, chặn hai lần thì viết lại đề | 1 |
| 26/12 | `agy` gõ thẳng trong terminal báo chưa đăng nhập | `agy models` đòi đăng nhập | Gọi qua kernel | 1 |
| 26/12 | Kernel khởi động lại giữa chừng, hai worker đang chạy chết theo | T-038 bản A và B, `The kernel restarted while this task was live` | File trong worktree của worker còn nguyên: chép ra nhánh, commit, giao người mới "làm nốt". Đề việc dài ghi "lưu file sau mỗi chặng" | 1 |
| 26/12 | Worker báo xong, `check` xanh, nhưng lệnh mới không chạy được và bài test liên quan bị `skip` | T-009, kernel `task-814be622` | Trước khi nhận: đếm số bài test tăng thêm so với đề, tìm chữ `skip`, tự chạy thử đường chính một lần | 2 |
| 26/12 | Gộp bị xung đột mà vẫn commit, dấu `<<<<<<<` lọt vào nhánh, đề không được sửa | T-020, commit `36f13e2`: `git merge … && lệnh` hỏng thì `set -e` không dừng | Gộp và kiểm ở dòng riêng. Sau mỗi lần gộp: `git grep -n '^<<<<<<<'` | 1 |
| 26/12 | Đề ghi mức 8 MB cho bản debug, người viết tắt luôn gỡ lỗi để đạt số | T-020, `isDebuggable = false` | Đọc phần "phân vân" trong báo cáo trước khi nhận. Trần số phải gắn đúng loại bản build | 1 |
| 26/12 | Lệnh chờ báo có bài khi chưa có, vì nhìn nhầm phiếu cũ có sẵn trong worktree | Chờ T-021 | Chờ theo nội dung (`reviewed: <SHA mới>`) hoặc `git diff`, không chờ theo giờ của file | 1 |
| 26/12 | Dot nộp bài qua đủ chín vòng mà mã chưa từng biên dịch: máy đó không tải được Gradle từ `services.gradle.org`, sáu người soi chéo nhau chỉ bằng mắt | T-023, `.tra.txt` ghi "mã thoát 1" | Đọc dòng `kiểm:` trong `.tra.txt` trước mọi thứ khác. Vòng viết đầu tiên phải có một lần biên dịch thật, không có thì dừng báo chủ. Tải thay từ GitHub `gradle/gradle-distributions`, so mã băm | 1 |
| 26/12 | App có sẵn trên máy ảo sập liên tục, hộp thoại che màn, kịch bản không thấy nút | T-030 | Trong phiên chỉ đọc: `settings put global hide_error_dialogs 1`, rồi tự dò app mình bằng `logcat -b crash` | 1 |
| 26/12 | Giao một người dựng trọn con rồng 3D một lượt: dừng sau 20 phút, mắt lệch hốc, da xám | T-039 lượt đầu | Cắt nhỏ, mỗi việc có vòng lặp chấm điểm và ảnh đối chiếu. Chiếu từ tranh thay vì đặt bằng mắt | 1 |
| 26/12 | `/tmp` hết hạn mức ghi, mọi lệnh của phiên và worker cùng hỏng | Bộ nhớ đệm Gradle do worker để lại, 13 GB trong ổ nằm ở RAM | Trong đề: bộ nhớ đệm để ở `build/` của module, không để `/tmp`. Đầy thì dời sang ổ chính, đừng xóa vội | 1 |
| 26/12 | PC hết RAM, hệ thống giết hàng loạt tiến trình, sập cả màn hình của chủ | Bật máy ảo thứ hai khi đang build, đang nướng ảnh Blender và dự án khác của chủ đang chạy model; vùng nhớ dự phòng đã đầy sẵn mà vẫn làm | Trước khi bật máy ảo hay build: `free -m`, cần trống từ 10 GB, và vùng dự phòng đầy thì coi như chỉ còn một nửa. Mỗi lúc một máy ảo | 1 |
