---
name: tim-co-san
description: Dùng TRƯỚC mọi task quan trọng của PhoneAgent, khi sắp viết hơn vài trăm dòng mà chưa tra, khi phải chọn thư viện hay repo, hoặc khi nghe "có ai làm chưa", "tìm thử repo nào", "so sánh thư viện", "nghiên cứu cách làm", "fork cái nào".
---
# Tìm cái có sẵn trước khi viết

Ở dự án này "nghiên cứu" nghĩa là: tìm thứ người ta đã làm, hiểu nó, lấy về và làm cho tốt hơn hẳn. Hai giờ tìm đúng có thể thay hai ngày viết, và phần công dư ra dồn cho cái đẹp.

## Khi nào cần

| Việc | Làm |
|---|---|
| Hơn nửa buổi viết, có thuật toán, đụng API khó, hoặc nhiều app đã có tính năng này | Tìm đủ, theo các bước dưới |
| Nhỏ nhưng không chắc cách làm | **Tìm nhanh** 10 phút: 3 từ khóa, đọc 2 nguồn, ghi 3 dòng vào báo cáo |
| Sửa lỗi, đổi chữ, việc đã có ADR chọn nguồn | Bỏ qua |

## 1. Viết câu hỏi và điều kiện loại

Một câu cần gì. Rồi các điều kiện loại ngay: giấy phép dùng được, chạy trên `minSdk` của dự án, có bản `arm64-v8a` và `x86_64` nếu có mã native, chạy không cần mạng nếu tính năng phải offline, nặng thêm tối đa bao nhiêu.

## 2. Chia người đi tìm

Ba tới sáu người, **mỗi người một nguồn khác nhau**, chạy cùng lúc. Cùng một nguồn thì chỉ ra cùng một kết quả.

| Người | Tìm ở |
|---|---|
| 1 | GitHub theo tính năng: `gh search repos`, `gh search code` |
| 2 | GitHub bằng tiếng Trung, Nhật, Hàn. Rất nhiều thú nổi nằm ở đây |
| 3 | Kho gói: Maven Central, Google Maven, F-Droid, crates.io |
| 4 | Bài viết kỹ thuật, tài liệu chính thức, bài báo có mã |
| 5 | App đang có trên chợ: họ giải trải nghiệm thế nào. Chỉ xem hành vi |
| 6 | Người phản biện: tìm lý do **không** dùng ứng viên đang dẫn đầu |

Từ khóa theo từng mảng và lệnh tìm: [references/tu-khoa.md](references/tu-khoa.md).

Hợp với Dot: có sáu subagent, có mạng, có CPU để build thử phần JVM và Rust. Phần cần máy ảo thì để worker trên PC làm bước 4.

## 3. Mỗi ứng viên một thẻ

```markdown
### tên-repo · <URL> @ <SHA>
Làm được: … | Thiếu: …
Giấy phép: mã … · model … · hình …
Còn sống: commit gần nhất …, số người góp …, issue mở quan trọng …
Đọc file nào: đường/dẫn/lõi (vì sao đáng đọc)
Cách nó giải chỗ khó nhất: 2–3 câu, từ việc đọc mã, không từ README
Điểm yếu nhìn thấy trong mã: …
```

Số sao nói về độ nổi tiếng, không nói về chất lượng. Repo 0 sao mà mã gọn vẫn đáng lấy một hàm. README khen gì cũng chưa phải bằng chứng.

## 4. Chạy thử thật hai ứng viên đầu

- Tải về **ngoài** repo: `~/projects/wt/PhoneAgent-nguon/<tên>/`. Mã lạ là dữ liệu chưa tin: đọc script build trước khi chạy, không cấp khóa hay token, không cài thứ nó bảo tải mà chưa xem.
- Build, chạy cùng một cảnh, đo cùng một thước. Ghi lệnh và mã thoát.
- Không build được trong 45 phút thì ghi nguyên nhân rồi bỏ. Build khó cũng là một chi phí.

## 5. Quyết

| Chọn | Khi |
|---|---|
| **Dùng nguyên** làm thư viện | API đủ, nhẹ, còn bảo trì |
| **Fork cả** | Lõi đã sát nhu cầu, sửa dưới một phần ba. Đi tiếp `nang-cap-ma` |
| **Tách một phần** | Chỉ cần vài file hay một thuật toán. Đi tiếp `nang-cap-ma` |
| **Port và nâng cấp** | Ý tưởng tốt, nhưng chậm, nặng, hoặc sai ngôn ngữ. Đi tiếp `nang-cap-ma` |
| **Viết mới** | Không có gì qua được điều kiện loại, hoặc sửa tốn hơn viết |

**Giấy phép.** MIT, BSD, Apache-2.0: lấy được, giữ thông báo bản quyền. GPL, AGPL, không ghi giấy phép: không chép mã vào app, chỉ quan sát hành vi. Muốn làm lại thì người đọc mã viết mô tả hành vi, **người khác** viết mã từ mô tả đó. Model, font, hình, âm thanh có giấy phép riêng, kiểm riêng.

## 6. Trả kết quả

Ghi `docs/co-san/<chu-de>.md`: câu hỏi, bảng so, thẻ của 3 ứng viên đầu, kết quả chạy thử, đề xuất chọn, **điều gì sẽ khiến mình đổi ý**. Dưới 150 dòng. Lựa chọn lớn thì thêm ADR. Nguồn được lấy thì thêm mục vào `docs/reuse.md` khi mã vào `main`.

## Bẫy

- Dừng ở ứng viên đầu tiên trông được. Luôn có ít nhất ba.
- So bằng bảng tính năng trong README. So bằng thứ đã chạy.
- Tìm mãi không chốt. Hết giờ trong đề thì chọn cái tốt nhất đang có và ghi phần chưa biết.
