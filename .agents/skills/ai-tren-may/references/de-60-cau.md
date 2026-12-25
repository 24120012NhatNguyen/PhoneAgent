# Prompt cho Gemini chat Neon viết bộ câu đo

Chủ dán nguyên văn vào một **chat mới**. Kết quả lưu thẳng vào `~/.phoneagent-kin/60-cau.jsonl`, không dán vào phiên Claude hay Codex nào.

> Viết 60 câu tiếng Việt mà người thật sẽ nhắn hoặc nói với một trợ lý kiêm thú ảo trên điện thoại. Giả sử bây giờ là 17 giờ, thứ Sáu, 25/12/2026, giờ Việt Nam.
>
> Trợ lý làm được: tạo, xem, sửa, hủy lời nhắc; hẹn giờ, xem, hủy hẹn giờ; đổi khăn cho thú; bảo thú diễn trò; tìm ảnh trong máy.
>
> Chia đúng: 20 câu lệnh rõ ràng; 10 câu thiếu thông tin nên phải hỏi lại; 10 câu sửa hoặc hủy việc vừa nói; 10 câu trò chuyện không phải lệnh, trong đó ít nhất 5 câu dễ bị nhầm thành lệnh; 10 câu ngoài khả năng.
>
> Đa dạng thật: Bắc, Trung, Nam; người trẻ, người lớn tuổi; có dấu, không dấu, viết tắt, chen tiếng Anh, sai chính tả nhẹ; giờ nói kiểu "bảy rưỡi", "kém mười", "chiều mai", "thứ Hai tuần sau"; số nói kiểu "chục phút", "tiếng rưỡi". Không dùng câu mẫu sách giáo khoa. Không câu nào trùng ý câu khác.
>
> Trả về đúng 60 dòng JSON, không thêm chữ nào khác. Mỗi dòng: `{"id": 1, "nhom": "ro|thieu|sua|chat|ngoai", "cau": "...", "truoc_do": "việc đang có trước câu này, hoặc rỗng", "mong_doi": {"kind": "call|clarify|chat|unsupported", "skill": "...", "args": {...}, "hoi_gi": "..."}}`. Thời điểm ghi dạng ISO 8601 có múi giờ. Tên skill chỉ dùng: reminder.create, reminder.list, reminder.update, reminder.cancel, timer.start, timer.status, timer.cancel, pet.equip, pet.perform, photo.find.

Chủ lưu trên PC, hoặc từ laptop qua SSH:

```bash
mkdir -p ~/.phoneagent-kin && chmod 700 ~/.phoneagent-kin && nano ~/.phoneagent-kin/60-cau.jsonl
```

Kiểm mà không ai phải mở nội dung:

```bash
wc -l ~/.phoneagent-kin/60-cau.jsonl && jq -r .nhom ~/.phoneagent-kin/60-cau.jsonl | sort | uniq -c && chmod 600 ~/.phoneagent-kin/60-cau.jsonl
```

Đúng thì ra 60 dòng, chia 20, 10, 10, 10, 10.
