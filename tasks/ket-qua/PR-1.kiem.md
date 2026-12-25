---
task: PR-1
verdict: pass
reviewed: 2f1d6684a2596262f3338a12027b0a10311efa02
author_family: "claude, gpt"
reviewer_family: gemini
acceptance_exit: 0
---

**Tôi nghĩ nó có thể sai ở đâu** (kiểm PR gom, không đọc lại mã từng task):
1. File lạ lọt vào nhánh gom ngoài tổng `write_set` của T-001..T-008, T-017, T-018 và phần phiên chính viết.
2. Liên kết markdown hỏng sau khi đổi/xóa reference trong `.agents/skills/` hoặc gom tài liệu vào `docs/`.
3. Lời commit/nhánh sót tên model hay công cụ, hoặc cài sạch `ops/ci/cai.sh` và `ops/ci.sh day-du` lỗi trên bản clone mới.

**Đã thử bác** (clone sạch ở `mktemp -d`, checkout `2f1d6684a2596262f3338a12027b0a10311efa02`, `git config core.hooksPath ops/hooks` → **0**):
- `python3 ops/guard.py` → **0**; `python3 ops/guard.py --skills` → **0**; `make check` → **0** (133/133 bài).
- `PA_CI_HOME=<tạm> bash ops/ci/cai.sh` → **0** (build Lefthook `087c9b2f`); `PA_CI_HOME=<tạm> bash ops/ci.sh day-du` → **0** (`guard`, `skills`, `check` đạt trong 40,7s; 5 tầng `test`/`lint`/`assembleDebug`/`assembleRelease`/`ui` bỏ qua do chưa có `gradlew`).
- **So danh sách file (`main..2f1d6684`):** 136 file = 74 file trong `write_set`/`.kiem.md` (T-001..T-008, T-017, T-018) + 57 file luật/đội/kế hoạch/skill/đề của phiên chính + **5 file ngoài nhóm**: `Makefile`, `docs/co-san/tho/may-cloud-26-12.md`, `docs/co-san/tho/neon-26-12.txt`, `tasks/ket-qua/T-009.kiem.md`, `tasks/ket-qua/quy-trinh-dot.kiem.md`.
- **Commit và nhánh:** nhánh `gom/nen-01`, 1 commit mang tên chủ (`Dựng nền móng: luật chung, bộ skill, kế hoạch, công cụ và CI trên PC`), không tên model hay công cụ (`python3 ops/guard.py --message` → **0**).
- **Liên kết markdown (50 file `.md`):** 0 liên kết hỏng trong `AGENTS.md`, `CLAUDE.md`, `STATE.md`, `.agents/skills/` và các tài liệu chính trong `docs/` (52 liên kết nội bộ/anchor hợp lệ); phát hiện **53 liên kết hỏng** trong file nguồn thô `docs/co-san/tho/may-cloud-26-12.md`.

| Số | Mức | File:dòng | Vấn đề | Lệnh tái hiện | Gợi ý | Kết cục |
|---|---|---|---|---|---|---|
| 1 | NÊN | `docs/co-san/tho/may-cloud-26-12.md:5,11-50` | 53 liên kết tương đối trỏ tới 13 file không tồn tại trong repo (`KE_HOACH.md`, `mang-1..6.md`, `soi-1..6.md`) | Quét link markdown trên `2f1d6684:docs/co-san/tho/may-cloud-26-12.md` | Bỏ cú pháp link thành chữ thường hoặc ghi chú đầu file là bản thô lưu trữ | mở |
| 2 | NÊN | `tasks/ket-qua/T-009.kiem.md`, `quy-trinh-dot.kiem.md` | Hai bản kiểm `verdict: block` nằm ngoài danh sách task gom (T-009 đang viết lại, chưa gom) | `git diff --name-only main..2f1d6684 -- tasks/ket-qua/` | Giữ lại nhánh làm việc hoặc ghi chú rõ trong mô tả PR để khỏi nhầm T-009 đã vào đợt này | mở |
| 3 | Ý KIẾN | `Makefile`, `docs/co-san/tho/*`, `STATE.md:8` | `Makefile` (16 dòng, đã qua `make check`/CI) và hai file nguồn thô đầu vào T-017 nằm ngoài `write_set`; `STATE.md:8` ghi nhánh `gom/nen` trong khi PR ở `gom/nen-01` | `git diff --name-only main..2f1d6684` | Nêu rõ `Makefile` và `docs/co-san/tho/` trong mô tả PR; cập nhật `STATE.md` khi merge | mở |

**Không kiểm được:** mã chi tiết từng task (đã kiểm riêng trước khi gom), `ops/tests/test_may_ao.sh` (bỏ qua theo mặc định của `Makefile`, đã đạt riêng ở T-003), các tầng Gradle/`ui` (chưa có `gradlew`/ứng dụng Android).
