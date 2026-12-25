# Chọn người và lệnh giao

Bảng ai hợp việc gì, ai kiểm ai và sức chứa nằm ở `docs/doi/NHAN_SU.md`. File này chỉ có cách gọi.

## Chọn nhanh theo loại việc

| Việc | Người viết | Đặt | Người kiểm |
|---|---|---|---|
| Thuật toán, luật quyền, đọc giờ | Codex | `role: leader`, `effort: high` | Sonnet |
| Mã theo mẫu có sẵn, thêm test | Codex | `role: worker`, `effort: medium` | Sonnet |
| Android: cửa sổ nổi, dịch vụ, báo thức | Sonnet | `effort: high` | Codex `leader` |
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
  "check": "./gradlew :core:test --tests '*Path*'",
  "acceptance": "check thoát 0, 1.000 cấu hình ngẫu nhiên không có điểm nào ngoài vùng an toàn",
  "required_paths": ["tasks/T-023.md", "AGENTS.md"],
  "expected_head": "<SHA của nhánh gốc>",
  "max_minutes": 90, "wait_seconds": 5
}
```

- `expected_head` chặn việc worker xuất phát từ bản cũ. Lấy bằng `git rev-parse HEAD`.
- `write_set` phải gồm file báo cáo, nếu không worker không ghi được.
- `max_minutes` mặc định 30, thường quá ngắn cho việc Android.
- Task cần máy ảo hoặc GPU: `"resources": {"exclusive": ["may-ao-1"]}` hoặc `["gpu-pc"]`, để hai worker không giành nhau.

## Người kiểm

```json
{
  "title": "Kiểm T-023",
  "prompt": "Bạn là người kiểm, họ claude. Đọc AGENTS.md, .agents/skills/kiem-bai/SKILL.md, tasks/T-023.md. Mã cần kiểm là commit <SHA>, so với <SHA gốc>. Ghi kết luận vào tasks/ket-qua/T-023.kiem.md. Không sửa mã.",
  "provider": "claude", "model": "claude-sonnet-5-6", "effort": "high",
  "write_set": ["tasks/ket-qua/T-023.kiem.md"],
  "allow_overlap": true
}
```

## Cả một đợt

`tasks/` chứa sẵn front matter cho kernel. Kiểm rồi chạy:

1. `validate_plan` với `tasks_path: "tasks"`, `task_ids: ["T-010", "T-011"]`, `mode: "dag"`, `compact: true`.
2. Hết `problems` thì `start_plan` cùng tham số.

`mode: "swarm"` với `cross_check: true` chỉ dùng khi muốn nhiều model khác nhau cùng trả lời **một** câu hỏi, ví dụ chọn renderer.

## Hỏi nhanh, không sửa file

`consult_model` với `targets` ghi rõ model. Dùng khi phân vân thiết kế. Đừng dùng thay cho kiểm bài, vì nó không chạy được test.
