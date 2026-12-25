---
task: quy-trinh-dot
verdict: block
reviewed: 6a153aa0eaae992d4cf38fcb69db9fcc0b8ffa5b
author_family: claude
reviewer_family: gemini
acceptance_exit: 0
---

**Tôi nghĩ nó có thể sai ở đâu** (lần kiểm hai, sau bản sửa `b258a1d`):
1. Tách vòng `c` nhưng `HARNESS_SUB` vẫn khóa subagent vào nhánh `--sN`, gây đụng nhánh đề ở Git worktree.
2. Worktree `s1..s6` dựng ở `mo` không được đồng bộ sau mỗi vòng `c` có commit.
3. Sót phụ thuộc nội vòng ở chỗ đổi tên `X/Y` hoặc khi lặp `--lan 2` / `THEM`.
4. `PROMPT_VONG_LAP` thiếu script gác cổng nên phiên chính yếu dễ làm tắt, bỏ tên file nộp hoặc tóm tắt luật.

**Đã thử bác** (ở `6a153aa`, dùng `mktemp -d`):
- Giả lập `mo` + vòng `c` bằng Git worktree (`git worktree add -b t--s1` rồi `git -C w1 checkout t`, và `w6` sau `w1`) → **mã thoát 128** (`fatal: 't' is already used by worktree`).
- `sed -n '80,88p' .agents/skills/goi-dot/references/LUONG_VIET.md` → V4 S5 đặt bí danh `X/Y` song song với S6 đo `X/Y`.
- `grep -n -- '--lan' .agents/skills/goi-dot/references/HARNESS_CHINH.md` → mã 1; `T-009.md:51` `cong` thiếu `--lan 2`; `HARNESS_CHINH.md:32,51` gọi `goi THEM` sau khi `dong` đã gỡ worktree.
- `sed -n '38p' .agents/skills/nghien-cuu-sau/references/PROMPT_VONG_LAP.md | grep -E '\.md|\.tsv'` → mã 1 (VÒNG 8 không có tên file nộp nào); dòng 28 VÒNG 3 dùng lại `mang-N.md`.
- **Điểm cũ 1–7:** #1 **mở** (còn 1 vòng V4 ở `VIET`, hết 8/9 vòng cũ); #2 **đã sửa** (có `V7c/V8c`, `V5c/V6c`, `dong` — chỉ lưu ý nhỏ `V2` S1); #3 **mở** (đã có worktree nhưng vỡ ở vòng `c` và thiếu đồng bộ sau `c`); #4 **đã sửa** (`--ep`, `diem` chia nhóm); #5 **đã sửa** (`acceptance`, `chay/commit/write_set`, `flock chay_nang`); #6 **mở** (xong stdout/zip/độc lập, còn vỡ `THEM` và `--lan 2`); #7 **đã sửa** (đọc chọn lọc, trích lời nhắn sẵn, đủ đường dẫn skill/mẫu, `--nhac` đủ khuôn).

| Số | Mức | File:dòng | Vấn đề | Lệnh tái hiện | Gợi ý | Kết cục |
|---|---|---|---|---|---|---|
| 1 | CHẶN | `HARNESS_SUB.md:6`; `T-009.md:45,53`; `LUONG_*.md` (vòng `c`) | **Kẹt nhánh vòng `c` và worktree cũ:** `HARNESS_SUB:6` luôn ép nhánh `{{NHANH}}--{{s}}`, trái `T-009:53` (đòi vòng `c` commit vào nhánh đề). Subagent `checkout <nhánh>` trong `wt/sN` bị Git chặn mã 128; commit vào `--sN` thì trượt cổng. Sau `V1c/V2c/V4c/V6c`, `wt/s1..s6` không đồng bộ nên vòng sau làm trên mã cũ. | `D=$(mktemp -d) && git init -q "$D/r" && git -C "$D/r" commit --allow-empty -qm i && git -C "$D/r" checkout -qb t && git -C "$D/r" worktree add -q -b t--s1 "$D/w1" t && git -C "$D/w1" checkout t` → mã 128 | Đổi #1 | mở |
| 2 | CHẶN | `LUONG_VIET.md:80-81,88` | **Còn 1 vòng phụ thuộc nội vòng (`VIET` V4):** S5 chạy song song gọi A/B là `X` và `Y`, còn S6 được giao "Đo X và Y" nên phải chờ `V4/S5.md` hoặc gán ngược nhãn. S6 lại tự ghép `--s1/--s2` để đo và chốt V4c nên bí danh không ẩn được ai. (`LUONG_TIM`, `LUONG_SOI`: 0 vòng.) | `sed -n '80,88p' .agents/skills/goi-dot/references/LUONG_VIET.md` | Đổi #2 | mở |
| 3 | CHẶN | `HARNESS_CHINH.md:32,51`; `T-009.md:47,51` | **Vỡ `--lan 2` và `THEM`:** `T-009:47` cho `goi --lan 2` nộp vào `V5-2/S1.md…`, nhưng `cong` (`T-009:51`) không nhận `--lan` nên kiểm nhầm `V5/`; `HARNESS_CHINH` không nhắc lặp `--lan 2`. Bước 3 `HARNESS_CHINH:51` gọi `goi <mã> THEM` sau khi `dong` (dòng 32) đã gỡ hết worktree. | `grep -n -- '--lan' .agents/skills/goi-dot/references/HARNESS_CHINH.md` → mã 1; so `T-009.md:47,51` và `HARNESS_CHINH.md:32,51` | Đổi #3 | mở |
| 4 | CHẶN | `PROMPT_VONG_LAP.md:18,22,28,38,40` | **`PROMPT_VONG_LAP` gãy cổng file và đè lượt 1:** VÒNG 8 không đặt tên file nộp cho S2–S6 lẫn bước sửa S1 (trái dòng 18 "trao đổi qua file"). VÒNG 3 ghi lại vào `mang-N.md` của V1 nên cổng "đủ file" luôn xanh giả. Dòng 40 lặp V3–V8 không có thư mục riêng sẽ ghi đè bằng chứng lượt 1. | `sed -n '38p' .agents/skills/nghien-cuu-sau/references/PROMPT_VONG_LAP.md \| grep -E '\.md\|\.tsv'` → mã 1 | Đổi #4 | mở |
| 5 | NÊN | `LUONG_TIM.md:14,75`; `LUONG_VIET.md:10,43,116-121`; `LUONG_SOI.md:10` | V0 S1 bảo "Dựng `moi-truong.sh`" dễ ghi đè file `mo` đã tạo; `VIET` V2 S1 viết `docs/co-san/…` trên `--s1` không `commit=1` dễ rơi nếu V4c chọn B; `VIET` V6 thiếu nhắc commit cho S1–S4/S6; `TIM` V4 chưa khóa chuẩn tên `nhóm`/`chu-kho/ten-kho` cho TSV. | Đọc các dòng nêu trên | Đổi #5 | mở |

**Đóng vai phiên chính yếu nhận `PROMPT_VONG_LAP` — chỗ sẽ làm tắt:**
1. *VÒNG 8 không có tên file nộp* → nhận trả lời chat của S2–S6, tự tóm tắt trong đầu rồi tự sửa `KET_QUA.md` thay S1 (hoặc bỏ luôn bước S1 sửa).
2. *VÒNG 0 và VÒNG 8 nhét "Rồi S1 gộp/sửa" vào cuối dòng* → gọi S1 cùng đợt với 5–6 con kia (đọc file chưa có), hoặc tự viết `KE_HOACH.md` cho nhanh.
3. *VÒNG 3 ghi đè `mang-N.md` + "tự kiểm CỔNG" không có lệnh* → chỉ `ls` thấy đủ 6 file cũ từ V1 là cho qua, bỏ sót con không chạy thử.
4. *Bắt dán toàn văn `LUAT.md` + `DE.md` 50+ lượt không có script ghép* → từ V2 sẽ rút thành 2 câu tóm tắt, làm rơi nhãn `[ĐÃ CHẠY]` và khóa `flock`.
5. *VÒNG 4 `diem-N.tsv` thiếu chuẩn cột/tên repo + dòng 40 lặp V3–V8 không nói nơi lưu* → script trung vị lỗi nên tự chọn đại U1–U6 bằng mắt, và bỏ qua luôn lượt 2.

**Năm thay đổi đáng giá nhất (kèm câu thay thế):**
1. **Nhánh vòng `c` và đồng bộ worktree** (`HARNESS_SUB.md:6`, `T-009.md:45,53`):
   - Thay `HARNESS_SUB.md:6`: `- Worktree của bạn: {{WT}}, nhánh {{NHANH_LAM}}. Mọi thao tác git và sửa mã đều ở đây.`
   - Thêm vào `T-009.md:47,57`: `Ở vòng c, goi trỏ {{WT}} vào thư mục repo chính và {{NHANH_LAM}} là <nhánh>; vòng thường trỏ ../wt-<mã>/sN và <nhánh>--sN. Khi cong cho qua vòng c có commit=1, tự cập nhật các nhánh --sN sạch lên đầu <nhánh> (còn file chưa commit thì báo lỗi).`
2. **Xóa phụ thuộc nội vòng `X/Y` ở `LUONG_VIET` V4** (`LUONG_VIET.md:80-81,88`):
   - Thay dòng 80–81: `| S5 | Chạy mọi test trên hướng A (--s1) và hướng B (--s2), lập bảng so từng ca | V4/S5.md |` và `| S6 | Đo hướng A và hướng B cùng điều kiện: thời gian, bộ nhớ, số dòng | V4/S6.md |` (dòng 88 đổi `X hay Y` thành `hướng A hay hướng B`; muốn chấm mù thì để `goi V4` tự gán bí danh `X/Y` chung cho cả S5–S6 và giao người không đo chốt `V4c`).
3. **Khớp `--lan 2` và dựng lại worktree trước `THEM`** (`T-009.md:51`, `HARNESS_CHINH.md:30,51`):
   - Thay `T-009.md:51`: `- cong <mã> <vòng> [--lan 2]: kiểm thư mục <vòng>-2/ khi có --lan 2; ...`
   - Thêm sau `HARNESS_CHINH.md:30`: `Sau V6c của luồng viet, nếu TRANH_CAI.md còn mã CHẶN MỞ thì chạy lại V5 tới V6c với --lan 2 cho cả goi và cong (tối đa hai lần).` · Thay dòng 51: `... chạy python3 ops/dot_harness.py mo <mã> để dựng lại worktree, rồi goi <mã> THEM, cong <mã> THEM và dong <mã> lại...`
4. **Chặn làm tắt trong `PROMPT_VONG_LAP.md`** (`PROMPT_VONG_LAP.md:17,19,22,28,30,38,40`):
   - Tách thành `VÒNG 0b · CHỐT (chỉ S1 → KE_HOACH.md)` và `VÒNG 8 · SOÁT (S2–S6 ghi soat-2..6.md)` rồi `VÒNG 8b · SỬA CUỐI (chỉ S1 sửa KET_QUA.md và ghi sua-cuoi.md)`. Đổi VÒNG 3 ghi file riêng `v3-N.md`. Chốt VÒNG 4 `diem-N.tsv` gồm 3 cột tab `nhóm`, `chu-kho/ten-kho` (chữ thường), `điểm 0-100`. Yêu cầu Bước 0 tạo script ngắn ghép `LUAT.md`+`DE.md`+việc vào file tin nhắn (cấm tóm tắt) và lệnh 1 dòng kiểm đủ file + `[ĐÃ CHẠY]`; lặp lại ở dòng 40 ghi vào thư mục `$W/luot-2/` rồi gộp vào `KET_QUA.md`.
5. **Dọn 4 chỗ lệch nhỏ trong `LUONG_*.md`** (`LUONG_TIM.md:14,75`; `LUONG_VIET.md:10,43,55,116-121`; `LUONG_SOI.md:10`):
   - Đổi `Dựng moi-truong.sh` ở V0 S1 ba luồng thành `Kiểm tra source _trao-doi/moi-truong.sh và chạy thử chay_nang`. Chuyển việc commit `docs/co-san/…` vào `LUONG_VIET.md` V2c (S1 V2 thử gọi hợp đồng hoặc ghi nháp rồi commit ở V2c). Thêm `commit vào nhánh riêng` cho S1–S4, S6 ở `LUONG_VIET` V6 và chuẩn `chu-kho/ten-kho` chữ thường ở `LUONG_TIM.md:75`.

**Không kiểm được:** chạy thật trên máy Dot cloud và mã `ops/dot_harness.py` (T-009 chưa chạy lại trên bản hai).
