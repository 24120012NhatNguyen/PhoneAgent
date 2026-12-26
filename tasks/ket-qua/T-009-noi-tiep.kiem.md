---
task: T-009-noi-tiep
verdict: block
reviewed: fdadcfdecc9fae4f704f3e5870ebfb259208b803
author_family: claude
reviewer_family: gpt
acceptance_exit: 2
---

**Tôi nghĩ nó có thể sai ở đâu**

- Tin gửi lại còn trỏ sang máy cũ hoặc gọi lại người đã nộp.
- Chọn nhầm bản cũ khi lệch giờ, tải trùng tên hoặc bản mới hỏng.
- Phục hồi lần hai đè phần đã làm hoặc mã thứ hai mất gốc nhánh.
- Dòng tải lên Drive trỏ nhầm bản, thiếu bài vừa nộp hoặc mất sổ tay.

**Đã thử bác**

**Hai điểm CHẶN.** Đổi múi giờ có thể khiến Dot liên tục tải bản cũ. Nối giữa vòng có thể ghi đè bài đã đạt khi làm đúng danh sách gửi lại. Chưa có bằng chứng năm máy thật đã mất bài.

**Chủ có thể dán ngay cho từng Dot, dùng nguyên gói đang chạy**

> Trước khi gửi thư mỗi lần GỬI, kể cả V0, và trước khi đóng lúc XONG, chạy `PA_LUU="$(mktemp -d)" python3 ops/dot_harness.py luu <mã>` với mã đang làm. Chỉ tải đúng file lệnh này in ra, kiểm `gzip -t`, ghi SHA-256 kèm tên file lên Drive ở dang-lam/. Giữ các bản cũ. Trước đổi máy hãy cho các vai lưu bài dở, sổ tay và phần mã đã commit rồi cất thêm một lần khi đã ngừng ghi.
>
> Khi nối, chọn bản hợp lệ đi xa nhất theo `tar -xOf "$f" bang/TIEN_DO.md`, cùng vòng thì xét cả bài nộp và lần tải lên. Đừng chọn theo giờ trong tên. So SHA-256 nếu có, thử `gzip -t`, hỏng thì tải lại hoặc lùi một bản. Chép riêng một bản đúng tên gốc vào thư mục trống, đặt PA_LUU trỏ vào đó khi chạy phuc-hoi. Sau đó chạy tiep để tạo tin mới. Với vòng dở, kiểm từng vai có bài bằng `python3 ops/dot_harness.py soat <mã> <vòng> <vai>` (thêm `--lan N` đúng lượt nếu lặp). Giữ nguyên bài đạt, chỉ gửi tin đầy đủ cho vai thiếu hoặc trượt, dặn đọc bài dở trước khi bổ sung. Khi đủ bài thì chạy tiep tiếp.

| Số | Mức | File:dòng | Vấn đề | Lệnh tái hiện | Gợi ý | Kết cục |
|---|---|---|---|---|---|---|
| 1 | CHẶN | ops/dot_harness.py:1036–1038,1146,1158,1166 | Máy A dùng giờ Việt Nam, B dùng UTC. B báo qua V0c nhưng in đường dẫn bản A chỉ có V0. Máy C theo đường dẫn đó làm lại V0c. Cả chọn, dọn và phục hồi đều xếp theo tên giờ địa phương. | Khối dưới, máy a → b → c, mã 0, in `True` và `GỬI · vòng V0c`. | Truyền thẳng đường dẫn vừa cất thành công cho `send`. Chọn và giữ bản theo thứ tự tiến độ đã lưu xuyên máy. | mở |
| 2 | CHẶN | ops/dot_harness.py:1190–1193,1054–1056,705–712 và HARNESS_CHINH.md:34,50 | Bỏ tin cũ là đúng, nhưng khi tạo lại thì phát luôn cả sáu vai dù S1 đã đạt. Bản phục hồi còn nguyên đến khi làm theo GỬI và nộp lại cùng đường dẫn. | Khối dưới, b → d, mã 0. S1 đạt, GỬI 6, CHỜ 5, dấu cũ mất sau lượt nộp giả. | Tạo lại tin cho cả vòng nhưng chỉ phát cho vai thiếu hoặc trượt. Nếu đủ bài thì chấm. | mở |
| 3 | NÊN | HARNESS_CHINH.md:20,52–53 và SKILL.md:100 | GỬI đầu chưa có bản nào. CHỜ có thể đã có bài. XONG sau vòng cuối có cất cục bộ nhưng không in dòng tải lên. Nếu máy bị dọn trước khi trả, Drive thiếu vòng cuối. | Khối dưới in `False` ở V0. Xem `sed -n '1047,1062p;1083,1089p' ops/dot_harness.py` → 0. | Dặn cất trước khi đóng, mô tả đúng CHỜ và lần mở đầu. | mở |
| 4 | NÊN | ops/dot_harness.py:1166–1173 và HARNESS_CHINH.md:34 | Không kiểm SHA-256 của bản cất, không thử bản kế khi file cụt. Sai đuôi tên có thể khiến bản mới bị bỏ qua âm thầm. | Các ca bên dưới. | Kiểm file trước khi phục hồi, báo rõ bản đã chọn, giữ bản trước. | mở |

**Bằng chứng trên gói thật, bài nộp giả**

- `git show fdadcfd -- ops/ .agents/skills/goi-dot/` và `git diff --exit-code fdadcfd HEAD -- ops/ .agents/skills/goi-dot/references/HARNESS_CHINH.md` → 0 ở `22136570f92d250f0e0f2ac1dab8773dfe461f76`. Đã đối chiếu cả SKILL.md hiện hành.
- `make check BAI=dot_harness` → **2**, Makefile:10–14 chỉ nhận đường dẫn trong ops/tests/, chưa chạy ca nào. `make check BAI=ops/tests/test_dot_harness.py` → **0**, 57 ca trong 105,988 giây, OK, không bỏ qua. `grep -ic 'def test_' ops/tests/test_dot_harness.py` → 0, in 57.
- Khối dưới thoát 0. Khi thay vì dùng đường dẫn cũ, cất vào thư mục riêng rồi phục hồi đã vào đúng V1. Hai bản cùng giờ chuẩn thì lấy đúng bản mới. Giữa V1, kiểm đủ 12 tin mới theo đường dẫn mới, SHA nhánh S1, bài, sổ tay và mẫu thử khớp. `python3 ops/dot_harness.py phuc-hoi T-037` lần hai → 1, từ chối đè. `soat T-037 V1 S1` → 0.
- Đã chạy tiếp bằng `Base.play` và `python3 ops/dot_harness.py tiep <mã>` đến XONG T-037 (16 vòng), `dong`, `mo T-035`, cất sau V1 rồi chỉ đưa bản T-035 sang máy khác, `phuc-hoi` → V2 → XONG (13 vòng). Các lệnh harness và `bash ops/nhan_dot.sh "$m" dot-4 "$p.bundle" "$(awk 'NR==5{print $3}' "$p.tra.txt")"` với p là đường dẫn đến tên mã trong thư mục trả đều thoát 0 khi nhận vào clone riêng. Không có THIEU.md. Thử thêm hàng T-037 → T-034, đổi máy giữa V1 của T-037 và trước V2 của T-034, cũng nhận cả hai với mã 0. Một lần thử nhận trùng T-037 bị từ chối đúng (1), một lần cắt đầu ra bằng head gây lỗi ống ghi (1), chạy lại nguyên lệnh trên clone mới → 0.
- Lệnh kiểm **sản phẩm** trong phiếu trả giả T-037, T-035, T-034 lần lượt thoát **2, 1, 127** vì bài giả thiếu kiem.py, bằng chứng nguồn và gradlew. Đây chỉ là phép thử vận chuyển và nhận nhánh.
- Trên từng bản giải nén mới, với f là bản cất giữa V1, g là bản sao trong PA_LUU riêng, chạy `gzip -t "$g"` rồi `python3 ops/dot_harness.py phuc-hoi T-037`. Giữ nửa đầu bằng `data[:len(data)//2]` → 1/1, EOFError, dù cùng thư mục có bản tốt cũ. Chỉ đưa bản tốt vào thư mục khác → phục hồi 0. Bỏ 8 byte cuối `data[:-8]` hoặc đảo một bit ở byte -8 → 1/0. Đảo một bit ở byte 4 của tiêu đề gzip làm SHA-256 khác → 0/0. Chưa thấy mất nội dung trong ba ca được nhận.
- `… (1).tar.gz` → phục hồi 0. `….tar (1).gz` và `….tar.gz (1)` → 1 khi đứng riêng, chép lại đúng tên → 0. Để `….tar (1).gz` cạnh bản V0 tên chuẩn → 0 nhưng lấy V0.

**Lệnh tái hiện hai điểm CHẶN** (chạy từ gốc repo)

```bash
set -e
export T=$(mktemp -d)
git clone -q --shared . "$T/pc"
cd "$T/pc"
bash ops/goi_dot.sh dot-4 T-037 T-035 > "$T/prompt"
for x in a b c d; do
  unzip -q _trao-doi/di/dot-4_T-037_T-035.zip -d "$T/$x"
  (cd "$T/$x" && sha256sum -c SHA256SUMS --quiet)
done
python3 -B - <<'PY'
from ops.tests.test_dot_harness import Base, flow
from pathlib import Path
import os, shutil
t, m = Path(os.environ["T"]), "T-037"
def machine(x, archive=None):
    b = Base()
    b.repo = t/x/"repo"
    d = t/x/"cat"
    d.mkdir()
    b.env = dict(os.environ, PA_LUU=str(d), TZ="Asia/Ho_Chi_Minh" if x=="a" else "UTC")
    if archive:
        shutil.copy2(archive,d)
        b.h("phuc-hoi",m)
    return b
def drive(out):
    return Path(out.split("dang-lam: ")[1].splitlines()[0])
v0,v0c,v1 = flow("hinh")[:3]
a = machine("a")
a.h("mo",m)
print("V0 có đường dẫn?", "dang-lam:" in a.h("tiep",m))
a.play(m,v0)
old = drive(a.h("tiep",m))
b = machine("b",old)
b.h("tiep",m)
b.play(m,v0c)
out = b.h("tiep",m)
print(*out.splitlines()[:3],sep="\n")
print("Vẫn trỏ bản cũ?",drive(out).name == old.name)
print("Máy thứ ba:",machine("c",drive(out)).h("tiep",m).splitlines()[0])
wt,_,nop = b.places(b.message(m,"V1","S1"))
b.work(wt,m,"V1-S1")
b.write(nop,b.report(v1,"S1",m,{"nhan":"→ S2: DẤU CŨ"}))
b.env["PA_LUU"] = str(t/"rieng")
d = machine("d",Path(b.h("luu",m).strip()))
print(d.h("tiep",m).splitlines()[0], d.h("soat",m,"V1","S1").splitlines()[0])
print(d.h("tiep",m).splitlines()[0])
d.play(m,v1)
print("Còn dấu sau khi cả sáu nộp lại?", "DẤU CŨ" in (d.board(m)/"V1/S1.md").read_text())
PY
for f in "$T"/b/cat/*.tar.gz; do echo "$f"; tar -xOf "$f" bang/TIEN_DO.md; done
```

**Không kiểm được** việc đồng bộ Drive và hành vi của sáu người thật. Mỗi máy giả dùng thư mục giải nén và PA_LUU riêng. Không gửi hay tải dữ liệu lên Drive.
