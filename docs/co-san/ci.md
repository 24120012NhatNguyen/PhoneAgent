# Chạy CI ngay trên PC · T-005 · 26/12/2026

Công cụ nào chạy được lệnh của repo ngay trên Linux, dùng SDK và KVM sẵn có, không cần quyền quản trị, Docker hay phút Actions? Ưu tiên không có tiến trình thường trú, có cách xếp hàng và build lại được từ SHA.

| Công cụ | Chạy trực tiếp | Xếp hàng giữa các lượt | Chi phí lúc rảnh | Kết quả |
|---|---|---|---|---|
| Lefthook | Lệnh tùy đặt, nhóm song song | Thêm khóa | Không tiến trình | Chọn, đã build và chạy |
| act | Chế độ `-self-hosted` | Thêm khóa | Không tiến trình | Đã build và chạy, cần chỉnh thư mục |
| Laminar | Script trên máy chủ | Có sẵn | Cần `laminard` | Đọc mã |
| Woodpecker | CLI với backend local | Thêm khóa cho CLI | Không tiến trình khi dùng CLI | Đọc mã |

## Kết quả thử hai công cụ đầu

Linux amd64, Go 1.27.4, Git 2.53.0. Lấy mã trong kho Git tạm bằng `git fetch --depth=1 URL SHA` rồi `git archive SHA`. Đọc điểm vào trước khi build. Cả hai cùng dùng bộ đệm Go. Lệnh từ thư mục mã của từng bản, đặt `tool` thành `lefthook` hoặc `act`.

```bash
GOMAXPROCS=4 nice -n 10 ionice -c3 go build -buildvcs=false -mod=readonly -trimpath -ldflags="-s -w" -o "../$tool" .
```

Cùng chạy một việc `make check` trong bản sao sạch SHA `45e8db0cee64a0fceb8d49e6e75a97e491b112a5`. Makefile lúc này chưa có bài test. Đo thời gian gọi lệnh bằng đồng hồ đơn điệu, sáu lần bỏ lần đầu. Kết quả chỉ đo chi phí khởi chạy, gồm cả kiểm tra cập nhật mặc định của act.

| Công cụ | Build, mã thoát | Dung lượng tệp | Chạy, mã thoát | Trung vị và khoảng của 5 lần |
|---|---|---|---|---|
| Lefthook | 10,086 s, 0 | 15.130.887 byte | 0 | 13,19 ms (12,82–14,11) |
| act | 13,360 s, 0 | 22.327.559 byte | 1 ban đầu, 0 sau khi sửa cấu hình | 722,92 ms (698,37–896,93) |

```bash
LEFTHOOK_CONFIG=../bench.json ../lefthook/lefthook run bench --no-auto-install --no-tty
../act/act -W ../bench.yml -P ubuntu-latest=-self-hosted --no-cache-server \
  --env-file /dev/null --secret-file /dev/null --var-file /dev/null --input-file /dev/null
```

`bench.json` chứa `{"bench":{"jobs":[{"name":"check","run":"make check"}]}}`. Trong `bench.yml` đặt `runs-on: ubuntu-latest` với một bước `run: make check`. Bước này báo thiếu đích `check` cả khi thêm `-b`. Đặt `working-directory` của bước thành đường dẫn tuyệt đối của bản sao thì đạt. Không đưa các tệp thử vào Git.

## Mã đã xem

Số người góp dưới đây tính theo trang cuối API contributors của GitHub, mỗi trang một mục, gồm tác giả ẩn danh. Ngày cập nhật là ngày commit mới nhất khi tra, có thể khác ngày của SHA dùng thử.

### Lefthook · MIT

[v2.3.3](https://github.com/evilmartians/lefthook/tree/087c9b2fba261e3fb9ec5611ec436119a14daeea) · `087c9b2fba261e3fb9ec5611ec436119a14daeea` · cập nhật 22/12, 183 người góp.
[run.go](https://github.com/evilmartians/lefthook/blob/v2.3.3/internal/command/run.go) nạp cấu hình và có thể trả thành công nếu không thấy cấu hình. Vì vậy CI đòi kết quả của từng tầng.
[controller.go](https://github.com/evilmartians/lefthook/blob/v2.3.3/internal/run/controller/controller.go) chọn chạy song song hoặc tuần tự. [job.go](https://github.com/evilmartians/lefthook/blob/v2.3.3/internal/run/controller/job.go) áp dụng lại quy tắc cho từng nhóm con, đủ để tuần tự hóa Gradle.
[Issue 1683](https://github.com/evilmartians/lefthook/issues/1683) liên quan đến cấu hình từ xa giữa nhiều worktree. CI sinh một cấu hình cục bộ mỗi lượt.

### act · MIT

[v0.2.99](https://github.com/nektos/act/tree/9ae6f10002ba61c3af7112d2a2df1458e22d872a) · `9ae6f10002ba61c3af7112d2a2df1458e22d872a` · cập nhật 27/11, 217 người góp.
[run_context.go](https://github.com/nektos/act/blob/v0.2.99/pkg/runner/run_context.go#L189) khởi tạo môi trường host và kế thừa biến môi trường. [root.go](https://github.com/nektos/act/blob/v0.2.99/cmd/root.go) có thêm máy chủ đệm và nhiều đầu vào mặc định cần tắt khi thử. [Issue 6291](https://github.com/nektos/act/issues/6291) nêu giới hạn đồng thời với ma trận công việc. Repo chưa cần khả năng mô phỏng Actions.

### Laminar · GPL-3.0

[ohwgiles/laminar](https://github.com/ohwgiles/laminar/tree/c48952c733d76866e622cfae90bdeae8731d52b8) · `c48952c733d76866e622cfae90bdeae8731d52b8` · cập nhật 23/12, 34 người góp.
[laminar.cpp](https://github.com/ohwgiles/laminar/blob/c48952c733d76866e622cfae90bdeae8731d52b8/src/laminar.cpp#L608-L750) lưu lượt vào SQLite và phân theo số chỗ trống. Đặt một chỗ vẫn cần tự thay SHA đang chờ. [CMakeLists.txt](https://github.com/ohwgiles/laminar/blob/c48952c733d76866e622cfae90bdeae8731d52b8/CMakeLists.txt) cần Cap’n Proto, SQLite, Boost và RapidJSON. [Issue 243](https://github.com/ohwgiles/laminar/issues/243) báo nhật ký web có thể cũ khi chuyển trang.

### Woodpecker · Apache-2.0

[v3.21.0](https://github.com/woodpecker-ci/woodpecker/tree/ba33b167d0dcb1ec569a6fe652db99b4d6428f84) · `ba33b167d0dcb1ec569a6fe652db99b4d6428f84` · cập nhật 25/12, 724 người góp.
[CLI](https://github.com/woodpecker-ci/woodpecker/blob/v3.21.0/cli/exec/exec.go#L35-L64) nạp cả backend Docker và Kubernetes. [Backend local](https://github.com/woodpecker-ci/woodpecker/blob/v3.21.0/pipeline/backend/local/command.go#L44-L60) dùng trường image để chọn shell. [Issue 7794](https://github.com/woodpecker-ci/woodpecker/issues/7794) về mất dòng log cuối áp dụng cho agent chạy một workflow.

## Kết luận

Dùng nguyên Lefthook từ mã nguồn, tắt tự cập nhật, thêm khóa và lưu kết quả bằng Python chuẩn. Bản cài thực tế còn 14.090.503 byte. Xem xét lại act khi phải dùng chung workflow Actions đã được chủ duyệt, hoặc Laminar khi cần giao việc cho nhiều máy. Xem [ADR-002](../quyet-dinh/ADR-002.md).
