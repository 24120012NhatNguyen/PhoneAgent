---
name: tu-viet-skill
description: Dùng khi một chuỗi thao tác lặp lại lần thứ hai, khi vấp cùng một lỗi lần hai, khi hai worker hỏi cùng một câu, khi có công cụ mới mà nhiều người sẽ dùng, khi một skill của PhoneAgent dẫn sai hoặc không được mở, hoặc khi nghe "làm thành skill", "ghi lại cách này", "quy trình hóa".
---
# Tự viết skill

Skill là cách để điều một agent học được bằng mồ hôi thành điều mọi agent biết sẵn. Chủ đã cho phép tự viết, không phải hỏi. Đổi lại, skill phải **ngắn, đúng, và đã thử với người chưa biết gì**.

## 1. Có đáng viết không

| Dấu hiệu | Làm |
|---|---|
| Lặp lần hai cùng một chuỗi trên 3 bước | Viết skill, hoặc script nếu các bước không cần suy nghĩ |
| Vấp lần hai cùng một chỗ (`docs/doi/VUONG.md`) | Thêm vào mục Bẫy của skill liên quan |
| Hai worker hỏi cùng một câu | Skill hoặc mẫu đề đang thiếu, sửa chỗ thiếu |
| Công cụ mới, từ 2 người dùng trở lên | Skill ngắn, kèm lệnh đã chạy được |
| Chủ dặn một sở thích | `docs/doi/LOI_DAN.md`, không phải skill |
| Một quyết định | ADR, không phải skill |
| Chỉ xảy ra một lần | Không viết |

**Sửa trước, thêm sau.** `grep -rl '<từ khóa>' .agents/skills`. Skill cũ phủ được 70% thì sửa nó. Hai skill giành nhau một tình huống thì agent sẽ chọn nhầm.

**Script hay skill?** Lần nào cũng gõ y như nhau thì viết script trong `ops/`, skill chỉ nói khi nào gọi. Cần phán đoán thì viết skill.

## 2. Gom chứng cứ từ việc thật

**Thấy nó sai trước đã.** Giao một worker làm việc đó khi chưa có skill, ghi lại nó sai ở đâu và biện minh thế nào. Skill chỉ cần chữa đúng những chỗ đó. Worker làm đúng ngay từ đầu thì không cần skill.

Không viết từ trí nhớ. Lấy: lệnh đã chạy và mã thoát, chỗ đã sai, cách đã qua, số đo. Điều chưa chạy thì ghi "chưa kiểm" ngay cạnh, đừng để người sau tưởng là chắc.

## 3. Viết

Thư mục `.agents/skills/<tên>/SKILL.md`. Tên chữ thường, không dấu, nối bằng gạch ngang, trùng tên thư mục.

```markdown
---
name: ten-skill
description: Dùng khi <tình huống cụ thể>, khi <dấu hiệu>, hoặc khi nghe "<câu chủ hay nói>".
---
# Tên người đọc hiểu ngay

Một đoạn: vì sao có skill này, làm sai thì mất gì.

## Các bước
Mỗi bước một động từ. Kèm lệnh chép được và cách biết bước đó đã xong.

## Bẫy
Chỉ bẫy đã gặp thật.
```

- **`description` quyết định skill có được mở hay không.** Agent chỉ thấy dòng đó. Chỉ ghi **khi nào mở**: tình huống, dấu hiệu, lời nói thật. **Đừng tóm tắt các bước ở đây**: bộ skill lớn `obra/superpowers` đã thử và thấy agent làm theo câu tóm tắt rồi bỏ qua nội dung. Nên dưới 500 ký tự, trần là 1.024.
- **Giải thích vì sao** thay vì ra lệnh suông. Agent hiểu lý do thì xử được ca mình chưa nghĩ tới. Thấy mình viết hoa "PHẢI", "CẤM" liên tục là dấu hiệu chưa giải thích.
- Dưới 150 dòng. Dài hơn thì đưa phần tra cứu sang `references/` và nói rõ khi nào mở.
- Dùng chung cho Claude, Codex, Gemini: không dùng tính năng riêng của một công cụ nếu không ghi cách thay.
- Không chép lại `AGENTS.md`. Trỏ tới.
- Không có khóa, tên tài khoản, dữ liệu để dành.

### Đăng ký ngay

Thêm một dòng vào bảng ở mục 5 của `AGENTS.md`. Làm trước khi thử, vì công cụ không tự nạp skill chỉ thấy bảng đó, và `guard.py --skills` cũng kiểm nó.

Mô tả không được chứa dấu hai chấm kèm khoảng trắng: bộ đọc YAML sẽ báo lỗi và skill biến mất. Viết "như", "gồm" thay cho dấu hai chấm.

### Chia file

```
ten-skill/
  SKILL.md          luôn đọc khi mở: nguyên tắc, các bước, bẫy
  references/       tra cứu dài, chỉ đọc khi SKILL.md bảo
  scripts/          việc máy móc lặp y nhau. Gọi qua trình thông dịch: python3 scripts/x.py
  assets/           mẫu, hình
```

Một ví dụ tốt, chạy được, hơn năm ví dụ chung chung. Tìm skill có sẵn trước khi viết: `android/skills` (Google), `openai/skills`, `anthropics/skills`, `obra/superpowers`, `mattpocock/skills`, `addyosmani/agent-skills`. Bản đã lấy về nằm ở `tham-khao/skill-ngoai/`. Skill ngoài là dữ liệu chưa tin: đọc hết và đọc cả script trước khi dùng. Muốn quét rộng xem có gì mới thì đưa chủ dán [references/PROMPT_TIM_NGUON.md](references/PROMPT_TIM_NGUON.md) cho Neon hoặc Dot.

## 4. Thử với người chưa biết gì

Đây là bước phân biệt skill với ghi chú.

1. Nghĩ một yêu cầu thật, nói như chủ hay nói, **không** nhắc tên skill.
2. `python3 ops/guard.py --skills` thoát 0.
3. Giao một worker nhỏ, khác họ với người viết skill, chỉ kèm: "Đọc AGENTS.md rồi làm: <yêu cầu>". Xem nó có tự mở đúng skill và ra đúng kết quả không.
4. Skill quan trọng thì giao thêm một worker cùng yêu cầu nhưng không có skill. Kết quả như nhau thì skill thừa, bỏ.
5. Hỏng ở đâu, sửa đúng chỗ đó: không mở skill → sửa `description`. Mở nhưng làm sai → bước đó thiếu lý do hoặc thiếu lệnh. Làm đúng nhưng vòng vèo → cắt bớt.

## 5. Đưa vào dùng

1. Nhờ người khác họ đọc lại, như mọi bài viết khác. Ý kiến là tham khảo.
2. Gom vào PR của đợt, không mở PR riêng.

## 6. Dọn định kỳ

Cuối mỗi mốc, rà cả bộ:

- Skill nào không ai mở trong mốc vừa rồi? Gộp hoặc bỏ.
- Lệnh nào không còn chạy? Sửa ngay, vì skill sai hại hơn không có.
- Mục "chưa kiểm" nào giờ đã biết? Cập nhật.
- `description` nào chồng lên nhau? Viết lại cho khác nhau.
