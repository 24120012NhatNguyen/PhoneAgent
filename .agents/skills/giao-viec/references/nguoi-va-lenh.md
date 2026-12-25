# Chọn người và lệnh giao

Bảng ai hợp việc gì, ai kiểm ai và sức chứa nằm ở `docs/doi/NHAN_SU.md`. File này chỉ có cách gọi.

## Chọn nhanh theo loại việc

| Việc | Người viết | Đặt | Người kiểm |
|---|---|---|---|
| Thuật toán, luật quyền, đọc giờ | Codex | `role: leader`, `effort: high` | Sonnet |
| Mã theo mẫu có sẵn, thêm test | Codex | `role: worker`, `effort: medium` | Sonnet |
| Android: cửa sổ nổi, dịch vụ, báo thức | Sonnet | subagent, `effort: high` | Codex `leader` |
| Màn hình Compose | Helium | `preset: verify-ui` nếu cần xem web | Codex |
| Thiết kế hình, bảng gu, chấm giao diện | Neon | — | Người xem mù |
| Dò lỗi khó, brainstorm | Neon | — | — |
| Port Kotlin/Java sang Rust | Codex | `role: leader`, `effort: high` | Sonnet |
| Gói tự chứa lớn | Dot | `goi-dot` | Sonnet |

## Một task

`dispatch_worker` với:

```json
{
  "title": "T-023 Đường chạy bốn cạnh",
  "prompt": "Đọc AGENTS.md, .agents/skills/lam-task/SKILL.md, rồi tasks/T-023.md. Làm đúng task đó. Trả báo cáo theo tasks/ket-qua/_MAU_BAO_CAO.md vào tasks/ket-qua/T-023.md.",
  "provider": "codex", "model": "gpt-6.3-astra", "profile": "gpt-04",
  "role": "leader", "effort": "high", "preset": "minimal",
  "write_set": ["core/src/main/kotlin/path/", "core/src/test/kotlin/path/", "tasks/ket-qua/T-023.md"],
  "check": "make test LOC='*Path*'",
  "acceptance": "check thoát 0, 1.000 cấu hình ngẫu nhiên không có điểm nào ngoài vùng an toàn",
  "required_paths": ["tasks/T-023.md", "AGENTS.md"],
  "expected_head": "<SHA của nhánh gốc>",
  "max_minutes": 90, "wait_seconds": 5
}
```

- `expected_head` chặn việc worker xuất phát từ bản cũ. Lấy bằng `git rev-parse HEAD`.
- `check` chỉ nhận lệnh kernel tin: `make check BAI=…` cho `ops/`, `make test LOC=…` cho `core/`, `cargo test`, `go test`. `./gradlew` và `python3 -m unittest` gọi thẳng sẽ bị từ chối. Việc cần build app thì ghi lệnh vào `acceptance`, người kiểm tự chạy.
- `write_set` phải gồm file báo cáo, nếu không worker không ghi được.
- `python`, `rg` không có trong máy của worker. Trong đề dùng `python3`, `grep`, `git grep`.
- `max_minutes` mặc định 30, thường quá ngắn cho việc Android.
- Task cần máy ảo hoặc GPU: `"resources": {"exclusive": ["may-ao-1"]}` hoặc `["gpu-pc"]`, để hai worker không giành nhau.

## Claude viết hoặc kiểm

Claude qua kernel không chạy được lệnh, nên dùng subagent của phiên chính, chạy nền:

```text
Agent(subagent_type: "general-purpose", model: "sonnet", effort: "high", run_in_background: true,
  description: "Kiểm T-023",
  prompt: "Bạn là người kiểm, họ claude, trong dự án /home/ad/projects/PhoneAgent. Đọc AGENTS.md, .agents/skills/kiem-bai/SKILL.md, tasks/T-023.md. Mã cần kiểm là commit <SHA>, so với <SHA nền>. Ghi kết luận vào /home/ad/projects/PhoneAgent/tasks/ket-qua/T-023.kiem.md. Không sửa file nào khác. Trả lời cuối: verdict, số điểm CHẶN, mỗi điểm một dòng.")
```

Người viết thì thêm: "Làm trong worktree <đường dẫn>, không động vào thư mục gốc".

Các subagent **dùng chung một thư mục tạm**. Luôn thêm câu: "Chỗ tạm thì tự tạo bằng `mktemp -d`, không dùng tên đoán được, không xóa thư mục mình không tạo".

## Gemini hoặc Codex kiểm

`dispatch_worker` với `write_set` chỉ gồm `tasks/ket-qua/T-023.kiem.md` và prompt như trên, đổi tên họ.

**Lấy SHA để giao kiểm.** Worker xong nhưng chưa commit. Chạy `merge_check` với `task_id`: kernel chốt bài thành commit và báo có đụng độ không. Rồi `git rev-parse betterapp/worker-<task_id>`.

**Bài bị trả về.** Task đã xong thì không nhắn tiếp được. Giao task mới với `allow_overlap: true`, prompt gồm: SHA bài cũ, đường dẫn bản kiểm, và câu "bạn là người viết, được phản bác theo `lam-task` mục 7". Giữ nguyên họ model cũ để người viết còn là người viết.

## Cả một đợt

`tasks/` chứa sẵn front matter cho kernel. Chỉ đưa vào kế hoạch các task `provider: codex` và `antigravity`. Task `provider: claude` cần chạy lệnh thì giao bằng subagent như trên, task `provider: dot` thì dùng `goi-dot`. Kiểm rồi chạy:

1. `validate_plan` với `tasks_path: "tasks"`, `task_ids: ["T-016", "T-021"]`, `mode: "dag"`, `compact: true`.
2. Hết `problems` thì `start_plan` cùng tham số.

`mode: "swarm"` với `cross_check: true` chỉ dùng khi muốn nhiều model khác nhau cùng trả lời **một** câu hỏi, ví dụ chọn renderer.

## Hỏi nhanh, không sửa file

`consult_model` với `targets` ghi rõ model. Dùng khi phân vân thiết kế. Đừng dùng thay cho kiểm bài, vì nó không chạy được test.
