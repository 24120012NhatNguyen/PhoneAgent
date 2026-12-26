# Nhân sự và sức chứa

Cột "Đã kiểm" chỉ ghi điều đã chạy thử, kèm ngày. Ai đo được điều mới thì sửa ngay bảng này.

## Ai làm gì

| Ai | Gọi bằng | Hợp với | Không giao |
|---|---|---|---|
| **Phiên chính** (Master) | Ứng dụng Claude trên PC | Chia việc, ra đề, nghiệm thu, gom, merge, báo chủ | Viết mã, đọc codebase lớn |
| **Sonnet** `claude-sonnet-5-6`, effort `high` hoặc `xhigh` | Phiên riêng trong ứng dụng, hoặc subagent model `sonnet` do phiên chính mở. **Không** qua kernel khi phải chạy lệnh, xem dưới | Nối các phần, Android, sửa lỗi, kiểm bài của Codex và Dot | Kiểm bài của Claude |
| **Codex** `gpt-6.3-astra`, 5 tài khoản `gpt-01`…`gpt-05` | Kernel `provider: codex`, `profile: gpt-0N` | Lõi, thuật toán, lỗi khó, port Rust, kiểm bài của Claude và Gemini | Kiểm bài của Codex hoặc Dot |
| **Neon** `gemini-4-neon-xhigh` | Kernel `provider: antigravity` | Giao diện, dò lỗi, kiểm chéo, brainstorm khó | Viết dữ liệu huấn luyện |
| **Helium** `gemini-helium-xhigh` | Như trên | Viết mã, việc ổn định | Viết dữ liệu huấn luyện |
| **Dot 1, 2, 3, 4** | Chủ dán prompt, nhận gói file | Gói lớn tự chứa, build Android, Rust, Kotlin/JVM, tìm nguồn có sẵn | Việc cần GPU, cần máy ảo hay điện thoại, vài phút là xong |
| **Dot PC** | Chủ dán prompt | Như Dot cloud, từ 26/12 chỉ chạy cloud | Như Dot cloud. Chưa đo máy |
| **Gemini chat Neon** | Chủ dán tay | Tra cứu sâu, viết 60 câu đo, người xem "mù" | Dữ liệu huấn luyện |
| **Gemini chat Helium** | Chủ dán tay | Tra cứu phụ, yếu hơn Neon nhiều | Dữ liệu huấn luyện |
| **DeepSeek** | API | Thử tính năng cloud của app ở mốc C | Viết mã |

## Effort của Codex

Kernel ép mọi worker Astra về `medium`, dù mình ghi `high`. Muốn `high` thì đặt `role: "leader"`. Vai `leader` vẫn có `write_set` và viết mã bình thường. Đã thử ngày 26/12 bằng `dry_run`.

| Việc | Đặt |
|---|---|
| Rõ đề, ít file, có mẫu để theo | `role: worker`, `effort: medium` |
| Thuật toán, đồng thời, lỗi khó tái hiện, port ngôn ngữ, thiết kế giao diện lập trình chung | `role: leader`, `effort: high` |

## Claude qua kernel chỉ sửa được file

Kernel chạy Claude ở chế độ `accept_edits`: mọi lệnh Bash đều bị chặn, kể cả `make check` và `adb`. Thấy ngày 26/12 ở T-003. Kernel cố ý khóa mức này và không cho nới bằng cấu hình.

| Việc cho Claude | Gọi bằng |
|---|---|
| Viết mã, kiểm bài cần chạy lệnh, **khi không có ai khác hợp** (chủ dặn hạn chế để tiết kiệm hạn mức) | Subagent của phiên chính: `Agent` với `model: sonnet`, `effort: high`, chạy nền, làm trong worktree từ `ops/wt.py new`. Việc dài hoặc chủ muốn xem thì mở phiên riêng |
| Viết tài liệu, sửa chữ | Kernel cũng được |

Codex và Antigravity qua kernel chạy lệnh bình thường.

Antigravity có nhóm hạn mức riêng cho model Claude, nhưng kernel luôn gửi kèm effort nên gọi `claude-sonnet-5-6` qua đó hỏng ngay ("--effort is not supported"). Thử 26/12. Dùng subagent của phiên chính.

**Câu "workspace is out of credits" của Codex** thật ra là hết hạn mức 5 giờ: `quota_status` báo `usedPct 100` kèm giờ đặt lại. Một worker `leader`/`high` làm 80–100 phút là cạn một tài khoản. Trước khi giao, xem còn trên 40% hãy giao việc dài. `gpt-03` thì chủ đã dặn không dùng.

## Codex qua kernel: hộp cát chặn gì

Thấy ngày 26/12 ở T-003:

- Không có `/dev/kvm` nên **không chạy được máy ảo**. Việc cần máy ảo thì Codex viết, người khác chạy. **Antigravity chạy được máy ảo thật**, bật bằng card trong 18 giây (thử 26/12): giao Helium viết hoặc Neon kiểm những việc phải thấy app chạy.
- Không ghi được vào `.agents/`. Sửa skill thì Codex viết nội dung vào báo cáo, phiên chính chép.
- Không chạy được `git checkout`, `git add`. Lấy file từ commit khác bằng `git show <sha>:<đường dẫn> > <đường dẫn>`.

## Ai kiểm ai

| Người viết | Người kiểm, theo thứ tự nên chọn |
|---|---|
| Codex, Dot | Neon trước. Neon kín hoặc bài rất khó thì Sonnet |
| Claude | Codex `leader`/`high`, rồi Neon |
| Neon, Helium | Codex, rồi Sonnet |
| GPT và Claude cùng sửa | Neon |
| Cả ba họ cùng sửa | Tách lại task và SHA theo từng người viết, rồi kiểm riêng |

Một task nên chỉ có **một** họ viết. Hai họ cùng viết thì họ thứ ba kiểm, và không còn ai độc lập để phân xử khi cãi nhau.

Antigravity chỉ có một tài khoản và hai chỗ, nên gom bài nhỏ thành một lượt kiểm. Hết chỗ thì xếp hàng, đừng đốt hạn mức Claude cho bài không gấp.

## Sức chứa

| Chỗ | Số chỗ cùng lúc | Ghi chú |
|---|---|---|
| Codex qua kernel | 5 tài khoản × 2 = 10 | Xem hạn mức tuần bằng `quota_status` khi chọn tài khoản |
| Claude | Subagent hoặc phiên riêng, khởi điểm 4 | Qua kernel tối đa 2 và không chạy được lệnh |
| Antigravity | 2 | Hạn mức 5 giờ hay cạn trước |
| Dot | 4 máy × 6 subagent | Mỗi máy 9 CPU, 9,7 GB RAM, không swap, không GPU |
| Máy ảo Android trên PC | **1**, `Pixel6_API35` | Mỗi máy ăn 4–8 GB RAM |
| Người viết trong **một kế hoạch** `start_plan` | 2, đã nâng lên 8 | Đổi ngày 26/12 trong `~/projects/betterapp/data/kernel-policy.json`. Chỉ có hiệu lực **sau khi kernel khởi động lại**. Trước đó cần nhiều hơn 2 thì giao lẻ bằng `dispatch_worker`, cách này không bị giới hạn đó |
| Build Gradle trên PC | 3 | PC có 16 luồng CPU, 30 GB RAM. Số này là điểm khởi đầu, đo rồi chỉnh |

**Nghẽn thật là RAM của PC và khâu kiểm, không phải số người viết.** Việc nặng CPU mà tự chứa thì đẩy sang Dot.

## Đã kiểm ngày 26/12/2026

| Điều | Kết quả |
|---|---|
| Neon, Helium, Sonnet 5.6 qua kernel | Đều trả lời |
| Năm tài khoản Codex | Đã đăng nhập, model mặc định `gpt-6.3-astra` |
| 10 token Kaggle | Cả 10 đăng nhập được. Chưa chạy job thật |
| JDK, `adb`, `scrcpy`, `ffmpeg`, Rust, Go | Có sẵn. JDK là bản 17 |
| Android SDK | Platform 35, build-tools 35.0.0, **một** máy ảo `Pixel6_API35` x86_64, bật chỉ đọc. KVM dùng được |
| Chưa có | NDK, `cargo-ndk`, CMake, Rive CLI |
| Rive CLI | Tài liệu của Rive ghi có bản Linux x86_64, tạo và build cục bộ không cần đăng nhập. Chưa cài thử |
| Người kiểm trong kernel | Chỉ là báo cáo. Kernel chỉ khóa merge khi phiên chính hoặc chủ bấm `rejected` |

## Máy Dot 2, đo ngày 26/12/2026

| Điều | Kết quả |
|---|---|
| CPU, RAM | 9 CPU, 9,7 GB RAM, không swap, không KVM nên **không chạy được máy ảo** |
| Đĩa | Thư mục nhà chỉ 4,9 GB và nằm trong RAM. Kho làm việc riêng trống khoảng 57 GB: để SDK, cache Gradle và Cargo ở đó |
| `gradle test` Kotlin/JVM | Được. Lần đầu 106 giây, lần sau 2 giây |
| `assembleDebug` app Android trống | **Được**. 94 giây, RAM đỉnh 1,2 GB. AGP 8.7.3, Gradle 8.9, Kotlin 2.0.21, SDK 35 |
| Thư viện Rust cho `aarch64-linux-android` | **Được**. Rust 1.101, NDK r27c |
| Mạng | GitHub, Hugging Face, Maven Central, crates.io, `dl.google.com` đều tải được |
| Subagent | 6 con `gpt-6.2-astra`, effort `ultra`, chạy cùng lúc thật |
| Google Drive | Ghi được |

## Chưa kiểm

- Dot 1, 3, 4 có giống Dot 2 không. Mới đo Dot 2.
- Dot chụp được giao diện Compose không cần máy ảo (Roborazzi, Paparazzi chạy trên JVM). Được thì Dot làm được cả việc giao diện. Thử ở task đầu tiên có Compose.
- Dot PC ở cloud: máy có giống Dot 2 không.
