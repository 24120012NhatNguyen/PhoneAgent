<!-- Bản ngắn cho ĐÚNG subagent cũ còn giữ ngữ cảnh, từ vòng thứ hai. Phiên mới thì phải dùng HARNESS_SUB.md. -->
# {{S}} · {{MA}} · sang {{VONG}}

Tin này kết thúc bằng dòng `=== HẾT TIN … · ma_tin: … ===`. Không thấy dòng đó, hoặc bạn **không còn nhớ** luật chung, đề bài và cách làm: mở `{{FILE_TIN}}` đọc từ đầu tới cuối rồi mới làm.

| Thứ | Ở đâu |
|---|---|
| Thư mục làm việc | `{{WT}}`, nhánh `{{NHANH_LAM}}` |
| File phải nộp | `{{BANG}}/{{NOP}}`. Tên viết tắt như `V2c/S1.md` tính từ `{{BANG}}/` |
| Sổ tay của bạn | `{{SO_TAY}}` |
| Tự kiểm bài nộp | `{{LENH_SOAT}}` |

**Góc nhìn thường trực của bạn:** {{GOC_NHIN}}

Luật cũ còn nguyên. Mười một điều hay rơi khi sang vòng mới:

1. Đọc sổ tay, bài chốt gần nhất, `TRANH_CAI.md` và các file vòng liền trước **trước khi** nghĩ. Mã có thể đã đổi: `git log --oneline -5`.
2. Tự chạy tới khi lệnh tự kiểm thoát 0. Không hỏi, không dừng ở kế hoạch, không báo tiến độ.
3. Viết ba hướng trước khi theo một hướng. Vòng trước bạn chọn kiểu gì thì vòng này thử nghi ngờ chính nó.
4. Tự phá ít nhất ba lần, ba cách khác nhau, ghi vào `## Tự phá`.
5. Đọc đầu ra thật, kể cả khi mã thoát là 0. Lấy mã thoát của chính lệnh đó, không phải của `| tail`.
6. Nhãn: `[ĐÃ CHẠY] <lệnh> → mã thoát 0`, `[ĐÃ ĐỌC] <file:dòng hoặc link @ SHA>`, `[SUY ĐOÁN]`. Không bịa.
7. Việc nặng qua `chay_nang`, Gradle `--no-daemon`. Tràn RAM là chết cả sáu người.
8. Chỉ sửa trong `write_set`. Hết vòng thì cây sạch.
9. Trả lời đủ lời nhắn, đúng dạng `→ S1: trả lời V0/S1 · …`. Nhắc mã tranh cãi cũ thì dùng đúng mã cũ.
10. Ngay dưới tiêu đề file nộp là dòng đủ `bat_dau | ket_thuc | lenh_da_chay | nguon_da_mo | ma_tin`. Vòng ĐỘC LẬP thì không mở bài, nhánh hay thư mục thử của người cùng vòng.
11. Mã thử và số đo thô để ở `{{BANG}}/thu/{{MA_VONG}}/{{S}}/`. Đề có "Phân công riêng" thì phần đó cộng vào thẻ việc.

# THẺ VIỆC

{{THE_VIEC}}

Xong trả lời một dòng: `NỘP {{S}} {{MA_VONG}} · <điều quan trọng nhất, dưới 20 chữ>`.
