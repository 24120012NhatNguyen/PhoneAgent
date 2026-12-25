# Nhân sự và sức chứa

Cột "Đã kiểm" chỉ ghi điều đã chạy thử, kèm ngày. Ai đo được điều mới thì sửa ngay bảng này.

## Ai làm gì

| Ai | Gọi bằng | Hợp với | Không giao |
|---|---|---|---|
| **Phiên chính** (Master) | Ứng dụng Claude trên PC | Chia việc, ra đề, nghiệm thu, gom, merge, báo chủ | Viết mã, đọc codebase lớn |
| **Sonnet** `claude-sonnet-5-6`, effort `high` hoặc `xhigh` | Kernel `provider: claude`, hoặc phiên riêng trong ứng dụng khi việc dài cần theo dõi | Nối các phần, Android, sửa lỗi, kiểm bài của Codex và Dot | Kiểm bài của Claude |
| **Codex** `gpt-6.3-astra`, 5 tài khoản `gpt-01`…`gpt-05` | Kernel `provider: codex`, `profile: gpt-0N` | Lõi, thuật toán, lỗi khó, port Rust, kiểm bài của Claude và Gemini | Kiểm bài của Codex hoặc Dot |
| **Neon** `gemini-4-neon-xhigh` | Kernel `provider: antigravity` | Giao diện, dò lỗi, kiểm chéo, brainstorm khó | Viết dữ liệu huấn luyện |
| **Helium** `gemini-helium-xhigh` | Như trên | Viết mã, việc ổn định | Viết dữ liệu huấn luyện |
| **Dot 1, 2, 3, 4** | Chủ dán prompt, nhận gói file | Gói lớn tự chứa, chạy CPU, tìm nguồn có sẵn | Việc cần GPU, cần máy ảo, vài phút là xong |
| **Dot PC** | Chủ dán prompt | Như Dot cloud, thêm quyền vào PC. Mỗi lần chỉ ở một nơi | Khi chủ dùng laptop thì coi như Dot cloud |
| **Gemini chat Neon** | Chủ dán tay | Tra cứu sâu, viết 60 câu đo, người xem "mù" | Dữ liệu huấn luyện |
| **Gemini chat Helium** | Chủ dán tay | Tra cứu phụ, yếu hơn Neon nhiều | Dữ liệu huấn luyện |
| **DeepSeek** | API | Thử tính năng cloud của app ở mốc C | Viết mã |

## Effort của Codex

Kernel ép mọi worker Astra về `medium`, dù mình ghi `high`. Muốn `high` thì đặt `role: "leader"`. Vai `leader` vẫn có `write_set` và viết mã bình thường. Đã thử ngày 26/12 bằng `dry_run`.

| Việc | Đặt |
|---|---|
| Rõ đề, ít file, có mẫu để theo | `role: worker`, `effort: medium` |
| Thuật toán, đồng thời, lỗi khó tái hiện, port ngôn ngữ, thiết kế giao diện lập trình chung | `role: leader`, `effort: high` |

## Ai kiểm ai

| Người viết | Người kiểm, theo thứ tự nên chọn |
|---|---|
| Codex, Dot | Sonnet, rồi Neon |
| Claude | Codex `leader`/`high`, rồi Neon |
| Neon, Helium | Codex, rồi Sonnet |
| GPT và Claude cùng sửa | Neon |
| Cả ba họ cùng sửa | Tách lại task. Lỡ rồi thì mỗi họ kiểm phần không phải của mình |

Antigravity chỉ có một tài khoản, nên **đừng để Neon làm người kiểm mặc định**. Dành cho giao diện và bài trộn GPT với Claude.

## Sức chứa

| Chỗ | Số chỗ cùng lúc | Ghi chú |
|---|---|---|
| Codex qua kernel | 5 tài khoản × 2 = 10 | Xem hạn mức tuần bằng `quota_status` khi chọn tài khoản |
| Claude qua kernel | 2 | Thêm phiên riêng trong ứng dụng nếu cần |
| Antigravity | 2 | Hạn mức 5 giờ hay cạn trước |
| Dot | 4 máy × 6 subagent | Mỗi máy 9 CPU, 9,7 GB RAM, không swap, không GPU |
| Máy ảo Android trên PC | 1, tối đa 2 | Mỗi máy ăn 4–8 GB RAM |
| Build Gradle trên PC | 3 | PC có 16 luồng CPU, 30 GB RAM. Số này là điểm khởi đầu, đo rồi chỉnh |

**Nghẽn thật là RAM của PC và khâu kiểm, không phải số người viết.** Việc nặng CPU mà tự chứa thì đẩy sang Dot.

## Đã kiểm ngày 26/12/2026

| Điều | Kết quả |
|---|---|
| Neon, Helium, Sonnet 5.6 qua kernel | Đều trả lời |
| Năm tài khoản Codex | Đã đăng nhập, model mặc định `gpt-6.3-astra` |
| 10 token Kaggle | Cả 10 đăng nhập được. Chưa chạy job thật |
| JDK, `adb`, `scrcpy`, `ffmpeg`, Rust, Go | Có sẵn. JDK là bản 17 |
| Android SDK | Platform 35, build-tools 35.0.0, một máy ảo `Pixel6_API35` x86_64. KVM dùng được |
| Chưa có | NDK, `cargo-ndk`, CMake, Rive CLI, ảnh máy ảo đời khác |
| Rive CLI | Tài liệu của Rive ghi có bản Linux x86_64, tạo và build cục bộ không cần đăng nhập. Chưa cài thử |
| Người kiểm trong kernel | Chỉ là báo cáo. Kernel chỉ khóa merge khi phiên chính hoặc chủ bấm `rejected` |

## Chưa kiểm

- Dot tải và build được Android SDK không, bao lâu. Câu hỏi soạn sẵn: `.agents/skills/goi-dot/references/HOI_MAY.md`.
- Dot 1 và Dot 3 tự tải bài lên Drive được không. Dot 2 và Dot 4 đã làm được.
- Dot PC: quyền ghi, cách dùng GPU, tự đẩy nhánh.
