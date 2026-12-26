---
name: goi-dot
description: Dùng khi muốn giao việc cho Dot 1, 2, 3, 4 hoặc Dot PC, khi soạn gói và prompt cho chủ dán, khi chủ gửi về file bundle, hoặc khi nghe "Dot xong rồi", "Dot rảnh", "giao Dot".
---
# Làm việc với Dot

Mỗi Dot là một máy có sáu subagent rất khỏe, hạn mức thoải mái. **Dot rảnh là lãng phí.** Nhưng chỉ chủ dán được prompt, nên mỗi lần nhờ chủ phải đáng: một lần dán, nhiều việc.

## Máy của Dot

9 CPU, 9,7 GB RAM, không swap, không GPU, không KVM, Debian 13. **Build được app Android và thư viện Rust cho Android** (đo ở Dot 2 ngày 26/12, số liệu trong `docs/doi/NHAN_SU.md`), nhưng không chạy được máy ảo. Tải được qua HTTPS, không SSH, không đẩy GitHub. Cài được mọi thư viện miễn vừa máy. Sáu subagent **chung** 9,7 GB, nên build nặng chỉ chạy từng cái một.

## Sáu con phải thật sự làm việc với nhau

Bên trong Dot là một phiên chính yếu hơn và sáu subagent rất khỏe, **hạn mức rất rộng** nên cứ cho nhiều vòng và đào sâu. **Subagent không có harness**: không tự nạp `AGENTS.md`, không tự mở skill, không biết năm con kia đang làm gì. Bảo nó "đọc file kia" là trông vào may rủi. Vì vậy mọi luật được **ghép thẳng vào tin nhắn** gửi cho từng con, và một script gác cổng từng vòng.

| Lớp | File trong `references/` | Trả lời câu hỏi |
|---|---|---|
| Phiên chính | `HARNESS_CHINH.md` | Gửi thư cho ai, khi có chuyện thì làm gì. Chủ dán cho Dot |
| Luật chung của subagent | `HARNESS_SUB.md`, bản ngắn `HARNESS_NHAC.md` | Chạy thế nào, khi nào được dừng, nộp gì |
| Góc nhìn riêng | `GOC_NHIN.md` | Người này **lo** cái gì, giữ suốt mọi vòng |
| Cách làm của loại việc | `CACH_TIM.md`, `CACH_VIET.md`, `CACH_SOI.md`, `CACH_HINH.md` | Tìm, viết, soi, dựng hình cho giỏi là thế nào. Quy ước module lõi nằm ở `CACH_VIET.md` |
| Các vòng | `LUONG_TIM.md`, `LUONG_VIET.md`, `LUONG_SOI.md`, `LUONG_HINH.md` | Vòng này ai **làm** gì, cổng đòi gì |
| Bộ nạp và gác cổng | `ops/dot_harness.py` | Phiên chính chỉ lặp một lệnh `tiep <mã>` |

**Chọn luồng** ở trường `luong_dot` của đề:

| Luồng | Khi kết quả cần là | Cách sáu con cộng sức |
|---|---|---|
| `tim` | Một lựa chọn | Quét sáu mảng → soi chéo → quét lần hai bằng đường khác → chấm độc lập → bênh, chê, rồi đối chất trong điều kiện xấu |
| `viet` | Mã chạy được | Sáu thiết kế bị ép khác hướng → phần khó viết **hai bản rồi thi** → phá theo sáu trục → sửa, lặp tới khi hết lỗi nặng → một vòng riêng để làm cho hơn hẳn |
| `soi` | Danh sách lỗi hoặc chỗ thiếu | Săn bằng sáu cách nhìn → người khác phải tái hiện được → săn lần hai ở vùng nóng |
| `hinh` | Thứ phải **đẹp**: nhân vật, hoạt ảnh | Sáu con khác hẳn nhau → chấm mù, giữ hai → đấu tiếp, còn một → xương → chia động tác → người khác đoán mù, đoán sai là lỗi nặng |

Sáu nguyên tắc giữ cho luồng không rơi về kiểu "một con làm, năm con gật":

1. **Trong một vòng không ai cần bài của người cùng vòng.** Việc gộp, ghép, chốt tách ra vòng `c` cho một người.
2. **Độc lập trước, trao đổi sau.** Sáu con cùng model rất dễ hùa theo nhau.
3. **Bất đồng được giải bằng phép thử,** không bằng số đông.
4. **Có cổng đo được.** Thiếu mục, thiếu lệnh chạy, thiếu nguồn, chưa commit thì chưa sang vòng sau. Từng con tự chấm bằng `soat` trước khi nộp.
5. **Có mã ở cuối tin.** Phiên chính lỡ cắt hay tóm tắt tin thì cổng phát hiện, vì mã trong bài nộp không khớp.
6. **Mỗi con một sổ tay, và cất bản sao sau mỗi vòng.** Con cũ chết thì con mới đọc sổ mà nối tiếp. Máy cloud từng tự dọn thư mục giữa chừng ngày 26/12.

Sửa cách phối hợp thì sửa file `.md`, không sửa script. Mỗi lần nhận bài, xem `TIEN_DO.md` trong gói bằng chứng: vòng nào ít lệnh, ít lời nhắn, bài na ná nhau thì đó là vòng đang yếu, viết lại thẻ việc của vòng đó.

## Việc hợp và không hợp

| Hợp | Không hợp |
|---|---|
| `core/` thuần JVM: đọc giờ, danh mục kỹ năng, luật quyền, đường chạy, chọn màu | Cần máy ảo, điện thoại, GPU |
| Port thuật toán sang Rust, build `.so` cho Android | Đề còn mơ hồ |
| Module Android biên dịch và lint được, còn chạy thử để PC lo | Phải nhìn app chạy mới biết đúng |
| `tim-co-san`: sáu người tìm sáu nguồn | Xong trong vài phút |
| Sinh ca kiểm khó, dò sót hàng loạt | Đụng file người khác đang sửa |
| Đọc mã nguồn lớn và viết mô tả hành vi | Nhìn đẹp hay xấu trên màn hình thật |

Hai bài Dot từng bị trả về ở dự án trước vì đề không nói rõ **cái gì Dot không tự kiểm được**. Mục đó là bắt buộc trong đề cho Dot.

## Giao

1. Viết đề theo `giao-viec`. Đặt `provider: dot`, `luong_dot`, `kiem_boi: gemini`. Nêu rõ phần nào khó nhất, vì luồng `viet` cho phần đó viết hai bản. Đề phải tự đủ: chép thẳng số liệu và ví dụ vào đề, vì subagent chỉ chắc chắn đọc cái nằm trong tin.
2. Rà `.dotbo`: thứ Dot không được thấy đã nằm trong đó chưa. Script chỉ nhận ra thứ giống khóa, **không** biết dữ liệu nào là kín.
3. Đóng gói một hàng 2–3 việc. Chúng **không được phụ thuộc nhau**, vì mỗi việc là một nhánh riêng từ cùng một gốc. Việc sau cần mã của việc trước thì chờ nhận bài trước rồi gói lượt mới:

```bash
bash ops/goi_dot.sh dot-1 T-012 T-018 T-026
```

   Gói là ảnh chụp **một commit**, không kèm lịch sử, vì gói cả lịch sử thì file đã xóa vẫn đọc lại được.
4. Báo chủ bốn điều, ngắn: việc gì, người dùng được gì, Dot nào, chủ phải làm gì (đính kèm file nào, dán đoạn nào). Đưa **nguyên văn** prompt script in ra.
5. Ghi `STATE.md`: Dot nào đang giữ mã nào.

Việc chỉ cần tra cứu, không cần repo: dùng skill `nghien-cuu-sau`, có sẵn khuôn prompt tự chứa.

## Nhận

1. Thấy `XONG.txt` trong `tra/<mã>-…/` trên Drive, hoặc chủ gửi file.
2. ```bash
   bash ops/nhan_dot.sh T-012 dot-1 đường/dẫn/T-012.bundle <sha256>
   ```
   Bài vào một worktree riêng, script so danh sách file với `write_set`.
3. Mở `<mã>-bang-chung.zip`, đọc `TIEN_DO.md` và `THIEU.md`: sáu con có làm thật không, vòng nào bị bỏ qua.
4. Đưa lên nền mới nhất rồi chạy `check`. Bài của Dot làm trên bản cũ, xanh ở máy Dot chưa chắc xanh ở đây.
5. Giao kiểm: Neon trước, Sonnet khi Neon kín. Codex **không** được vì cùng họ GPT.
6. Bị trả về: viết đề sửa ngắn, kèm lệnh tái hiện, giao **đúng Dot cũ** nếu chat còn mở, không thì giao Codex.

## Dot 4

Làm chung với ba Dot kia. Khi cần người xem "mù", tức người chưa biết gì về dự án, thì dùng chat Gemini Neon mới. Dot đã làm dự án thì không còn mù.

## Dot PC

Từ 26/12 chủ **không** dùng nó ở PC nữa, cho chạy cloud như bốn Dot kia. Tên trong lệnh là `dot-pc`. Máy của nó chưa đo.

## Trí nhớ một ngày

Đoạn chat của mọi Dot chỉ giữ trí nhớ **một ngày**. Chủ tăng được khi mình xin, vì chủ dùng Dot cho nhiều việc khác. Hệ quả:

- Hàng việc mỗi Dot 2–3 mã, trả từng mã ngay khi xong.
- Mỗi vòng Dot cất một bản lên Drive. Chat hết trí nhớ thì chủ **dán lại đúng prompt cũ** vào chat mới, nó tự thấy mã nào xong, mã nào dở, rồi nối tiếp.
- Bài bị trả về sau một ngày thì Dot cũ không còn nhớ: viết đề sửa tự đủ, hoặc giao người khác.
- Chỉ xin thêm ngày cho việc thật cần. Hiện cần nhất là T-037.

## Drive

Chủ tải gói lên một thư mục Drive riêng của dự án, Dot trả bài về đó. Link **không** ghi trong repo, chỉ nối vào cuối file prompt trong `_trao-doi/di/`.

| Chỗ trong thư mục | Có gì |
|---|---|
| Ngay trong thư mục | Zip của từng Dot |
| `dang-lam/` | Bản cất sau mỗi vòng. Xem ngày giờ mới nhất là biết Dot còn chạy không |
| `tra/<mã>-<8 ký tự SHA>/` | Bài đã xong, có `XONG.txt` thì mới nhận |

**Dot không ghi được Drive là vì chưa cài plugin Google Drive**, không phải do thư mục. Dot 1 kiểm ngày 26/12: plugin có trong danh mục nhưng `not_installed`, chưa nối tài khoản nào. Mỗi Dot có danh sách plugin riêng nên cài con này không có ở con kia. Cách sửa: chủ bảo Dot cài plugin, tự đăng nhập, rồi cho Dot thử `create_folder` và `upload_file`. Plugin có đủ hai hàm này. Dot 2 và Dot 4 từng ghi được.

**Lấy bài về PC** bằng kết nối Drive của Claude, chỉ đọc, chỉ trong thư mục của dự án:
1. `search_files` với `parentId = '<ID>'` để thấy thư mục `tra/`, rồi file bên trong. Nhớ `excludeContentSnippets: true`. ID nằm trong `.claude/handoff.md` và cuối các file prompt ở `_trao-doi/di/`.
2. Có `XONG.txt` thì `download_file_content` cho `.bundle`, `.zip`, `.tra.txt`. File nhị phân được lưu thẳng ra đĩa, kết quả in sẵn đường dẫn, không vào ngữ cảnh. Đã thử với zip 2 MB, mã băm khớp. File lớn hơn chưa thử.
3. So SHA-256 với dòng năm của `.tra.txt`, rồi `ops/nhan_dot.sh`.

`rclone` trên PC không dùng được cho việc này: quyền của nó chỉ thấy file do chính nó tải lên.
