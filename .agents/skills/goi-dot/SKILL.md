---
name: goi-dot
description: Dùng khi muốn giao việc cho Dot 1, 2, 3, 4 hoặc Dot PC, khi soạn gói và prompt cho chủ dán, khi chủ gửi về file bundle, hoặc khi nghe "Dot xong rồi", "Dot rảnh", "giao Dot".
---
# Làm việc với Dot

Mỗi Dot là một máy có sáu subagent rất khỏe, hạn mức thoải mái. **Dot rảnh là lãng phí.** Nhưng chỉ chủ dán được prompt, nên mỗi lần nhờ chủ phải đáng: một lần dán, nhiều việc.

## Máy của Dot

9 CPU, 9,7 GB RAM, không swap, không GPU, không KVM, Debian 13. **Build được app Android và thư viện Rust cho Android** (đo ở Dot 2 ngày 26/12, số liệu trong `docs/doi/NHAN_SU.md`), nhưng không chạy được máy ảo. Tải được qua HTTPS, không SSH, không đẩy GitHub. Cài được mọi thư viện miễn vừa máy. Sáu subagent **chung** 9,7 GB, nên build nặng chỉ chạy từng cái một.

## Sáu con phải thật sự làm việc với nhau

Bên trong Dot là một phiên chính yếu hơn và sáu subagent rất khỏe. **Subagent không có harness**: không tự nạp `AGENTS.md`, không tự mở skill, không biết năm con kia đang làm gì. Bảo nó "đọc file kia" là trông vào may rủi. Vì vậy mọi luật được **ghép thẳng vào tin nhắn** gửi cho từng con, và một script gác cổng từng vòng.

| Lớp | File | Ai nhận |
|---|---|---|
| Harness phiên chính | `references/HARNESS_CHINH.md` | Chủ dán cho Dot |
| Harness subagent | `references/HARNESS_SUB.md`, bản nhắc `HARNESS_NHAC.md` | Từng con, mỗi vòng |
| Luồng | `references/LUONG_TIM.md`, `LUONG_VIET.md`, `LUONG_SOI.md` | Cắt ra thành thẻ việc cho từng con |
| Bộ nạp và gác cổng | `ops/dot_harness.py` | Phiên chính của Dot chạy |

**Chọn luồng** ở trường `luong_dot` của đề:

| Luồng | Khi kết quả cần là | Cách sáu con cộng sức |
|---|---|---|
| `tim` | Một lựa chọn | Quét sáu mảng → soi chéo vòng tròn → chấm độc lập → bênh và chê → cãi bằng phép thử |
| `viet` | Mã chạy được | Sáu bản thiết kế bị ép khác hướng → phần khó viết **hai bản rồi thi** → phá theo sáu trục → sửa và nâng |
| `soi` | Danh sách lỗi hoặc chỗ thiếu | Săn bằng sáu cách nhìn → người khác phải tái hiện được → săn lần hai ở vùng nóng |

Bốn nguyên tắc giữ cho luồng không rơi về kiểu "một con làm, năm con gật":

1. **Trong một vòng không ai cần bài của người cùng vòng.** Vòng thường luôn đủ sáu việc khác nhau. Việc gộp, ghép, chốt tách ra vòng `c` ngắn cho một người, vì nhét chung thì năm con kia phải đoán bài chưa viết.
2. **Độc lập trước, trao đổi sau.** Nộp ý mình rồi mới đọc ý người khác. Sáu con cùng model rất dễ hùa theo nhau.
3. **Bất đồng được giải bằng phép thử,** không bằng số đông.
4. **Có cổng đo được.** Thiếu file, thiếu mục, chưa commit, không có lệnh chạy được thì chưa sang vòng sau.
5. **Cất bản sao sau mỗi vòng.** Máy cloud từng tự dọn thư mục giữa chừng ngày 26/12, sáu con phải dựng lại từ nhật ký.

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

1. Viết đề theo `giao-viec`. Đặt `provider: dot`, `luong_dot`, `kiem_boi: claude`. Nêu rõ phần nào khó nhất, vì luồng `viet` cho phần đó viết hai bản.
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

1. Chủ gửi file, hoặc thấy `XONG.txt` trong thư mục Drive.
2. ```bash
   bash ops/nhan_dot.sh T-012 dot-1 đường/dẫn/T-012.bundle <sha256>
   ```
   Bài vào một worktree riêng, script so danh sách file với `write_set`.
3. Mở `<mã>-bang-chung.zip`, đọc `TIEN_DO.md` và `THIEU.md`: sáu con có làm thật không, vòng nào bị bỏ qua.
4. Đưa lên nền mới nhất rồi chạy `check`. Bài của Dot làm trên bản cũ, xanh ở máy Dot chưa chắc xanh ở đây.
5. Giao kiểm: Sonnet, hoặc Neon. Codex **không** được vì cùng họ GPT.
6. Bị trả về: viết đề sửa ngắn, kèm lệnh tái hiện, giao **đúng Dot cũ** nếu chat còn mở, không thì giao Codex.

## Dot 4

Làm chung với ba Dot kia. Khi cần người xem "mù", tức người chưa biết gì về dự án, thì dùng chat Gemini Neon mới. Dot đã làm dự án thì không còn mù.

## Dot PC

Vào được PC nhưng mỗi lần chỉ ở một nơi. Chủ ngồi ở PC thì giao việc cần máy ảo hoặc dữ liệu trên PC. Chủ dùng laptop thì coi như một Dot cloud nữa. Quyền ghi và cách dùng GPU **chưa kiểm**: lần đầu cho làm bài thử chỉ đọc trong [references/HOI_MAY.md](references/HOI_MAY.md).

## Drive

Dot 2 và Dot 4 từng tự tải bài lên được. Dot 1 và Dot 3 chưa. Thư mục Drive mới phải được **chủ chia sẻ quyền sửa** trước. Kết nối Drive của Claude từ chối file trên khoảng 5 MB, file chữ thì cần `disableConversionToGoogleType`. Không có Drive thì chủ gửi file tay.
