---
id: T-000
title: Một câu nêu kết quả cần có
moc: A
lan: L6
status: draft
depends_on: []
write_set: ["core/src/main/kotlin/…", "core/src/test/kotlin/…"]
provider: codex
model: gpt-6.3-astra
role: worker
effort: medium
preset: minimal
max_minutes: 60
check: "./gradlew :core:test --tests '*TenTest*'"
acceptance: "Lệnh ở check thoát 0 và …"
nhanh: task/T-000-ten-ngan
kiem_boi: claude
adr:
---

Đọc `AGENTS.md`, rồi `.agents/skills/lam-task/SKILL.md`. Làm đúng task này.

## Vì sao cần
Người dùng hoặc phần việc nào đang bị chặn nếu thiếu.

## Xong khi
Một câu kiểm được bằng lệnh hoặc bằng mắt trên ảnh cụ thể.

## Cần làm
Hành vi mong đợi, từng trường hợp. Giao diện lập trình đã khóa. Mục đặc tả liên quan (ghi số dòng).

## Đọc trước
Tối đa 5 đường dẫn, kèm lý do.

## Đã có sẵn
Kết quả của `tim-co-san`: nguồn nào lấy về, phần nào phải viết. Không cần tìm thì ghi lý do.

## Không làm
Phạm vi loại trừ.

## Bạn không tự kiểm được
Phần nào máy bạn không thử được (GPU, máy ảo, máy thật). Ghi rõ để không báo nhầm là đã xong.

## Dừng và báo khi
Điều kiện khiến giả định của đề sai.
