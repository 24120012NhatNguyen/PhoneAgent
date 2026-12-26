"""Chạy ops/dot_harness.py thật trên repo git thật trong thư mục tạm, subagent là giả."""
import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import types
import unittest
import zipfile


ROOT = pathlib.Path(__file__).resolve().parents[2]
REFS = ".agents/skills/goi-dot/references"
spec = importlib.util.spec_from_file_location("dot_harness", ROOT / "ops" / "dot_harness.py")
H = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = H
spec.loader.exec_module(H)

ROLES = H.ROLES
CODES = {"tim": "T-901", "viet": "T-902", "soi": "T-903", "hinh": "T-905"}
GROUPS = ("ASR", "Câu gọi")
RAN = "[ĐÃ CHẠY] `true` → mã thoát 0"


def flow(luong):
    return H.load_flow(types.SimpleNamespace(luong=luong))


def rnd(luong, ten):
    return next(r for r in flow(luong) if r.ten == ten)


def pick(luong, test):
    """Vòng đầu tiên thỏa điều kiện, để bài test không dính tên vòng."""
    return next(r for r in flow(luong) if test(r))


def after(luong, r, step=1):
    rounds = flow(luong)
    return rounds[[x.ten for x in rounds].index(r.ten) + step]


SCORE = pick("tim", lambda r: "diem" in r.co)  # vòng chấm điểm
PLAN = pick("tim", lambda r: "Nhóm chấm" in r.muc)  # vòng chốt kế hoạch
RESULT = pick("tim", lambda r: "write_set" in r.co)  # vòng viết kết quả
LOOP = pick("viet", lambda r: r.lap)  # vòng cuối của đoạn lặp


def filler(seed, size):
    """Chữ khác nhau theo người và vòng, để không bị coi là chép bài."""
    tag = hashlib.sha1(seed.encode()).hexdigest()[:6]
    return " ".join(f"{tag}{i}" for i in range(size // 8 + 2))


def task_file(code, luong, check="test -d docs"):
    return (f'---\nid: {code}\ntitle: Việc thử {luong}\nluong_dot: {luong}\n'
            f'write_set: ["docs/{code}/", "tasks/ket-qua/{code}.md"]\ncheck: "{check}"\n'
            f'acceptance: "xem file"\nnhanh: task/{code}-thu\n---\nĐề thử.\n\n'
            '## Bạn không tự kiểm được\nMáy thật.\n')


def swap_section(text, title, body):
    return re.sub(rf"(## {title}\n).*?(?=\n## )", lambda m: m[1] + body, text, count=1, flags=re.S)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="pa-harness-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "home").mkdir()
        drop = ("GIT_", "XDG_CONFIG")
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(drop) and not k.lower().endswith("_proxy")}
        self.env.update(HOME=str(self.tmp / "home"), GIT_CONFIG_NOSYSTEM="1", PA_LUU=str(self.tmp / "luu"),
                        GIT_AUTHOR_NAME="Thử", GIT_AUTHOR_EMAIL="thu@test.invalid",
                        GIT_COMMITTER_NAME="Thử", GIT_COMMITTER_EMAIL="thu@test.invalid")
        self.repo = self.tmp / "repo"
        self.make_repo(self.repo)

    def make_repo(self, repo):
        for name in ("dot_harness.py", "goi_dot.sh", "nhan_dot.sh"):
            (repo / "ops").mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "ops" / name, repo / "ops" / name)
        shutil.copytree(ROOT / REFS, repo / REFS)
        for luong, code in CODES.items():
            self.write(repo / "tasks" / f"{code}.md", task_file(code, luong))
        for name in ("T-012", "T-013"):
            shutil.copy(ROOT / "tasks" / f"{name}.md", repo / "tasks" / f"{name}.md")
        self.write(repo / ".gitignore", "_trao-doi/\n*.bundle\n*.zip\n__pycache__/\n")
        self.write(repo / ".dotbo", "STATE.md\n")
        self.write(repo / "STATE.md", "nội bộ\n")
        self.git("init", "-q", "-b", "main", cwd=repo)
        self.git("add", "-A", cwd=repo)
        self.git("commit", "-qm", "nền", cwd=repo)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_(self, args, cwd=None, code=0):
        done = subprocess.run([str(a) for a in args], cwd=cwd or self.repo, env=self.env,
                              capture_output=True, text=True, timeout=60)
        if code is not None:
            self.assertEqual(done.returncode, code, f"{args}\n{done.stdout}\n{done.stderr}")
        return done

    def git(self, *args, cwd=None):
        return self.run_(["git", *args], cwd).stdout.strip()

    def h(self, *args, code=0, repo=None):
        repo = repo or self.repo
        done = self.run_([sys.executable, repo / "ops" / "dot_harness.py", *args], repo, code)
        if match := re.match(r"GỬI · vòng (\S+) ·", done.stdout):
            self.dispatch = (repo, args[1], match[1], re.findall(r"^(S\d) · đầy đủ: ", done.stdout, re.M))
        elif args[0] == "goi":
            self.dispatch = None
        return done.stdout + done.stderr

    # ── subagent giả ──

    def message(self, ma, name, role, repo=None):
        return ((repo or self.repo) / "_trao-doi" / ma / "goi" / f"{name}-{role}.md").read_text()

    def board(self, ma, repo=None):
        return (repo or self.repo) / "_trao-doi" / ma

    def report(self, r, role, ma, extra=None, name=None, repo=None):
        """Bài nộp giả, sinh từ chính dòng cổng của vòng."""
        extra = extra or {}
        code = re.search(r"ma_tin: ([0-9a-f]{8}) ===", self.message(ma, name or r.ten, role, repo))[1]
        parts = [f"# {r.ten} · {role} · {ma}",
                 f"bat_dau: 10:00 | ket_thuc: 10:30 | lenh_da_chay: 3 | nguon_da_mo: 2 | ma_tin: {code}"]
        own = [muc for muc in r.muc if muc != "Tranh cãi"]
        for muc in own:
            body = filler(f"{ma}{name or r.ten}{role}{muc}", r.min // len(own) + 80)
            if muc in ("Sáu mảng", "Nhóm chấm"):
                body = "\n".join(f"- {g}: {body[:200]}" for g in GROUPS) + "\n" + body
            if muc == "Bảng điểm":
                rows = [f"{g}\tchu/kho-{g[0]}{i}\t{90 - 7 * i}" for g in GROUPS for i in range(4)]
                body += "\n```\n" + "\n".join(rows) + "\n```"
            parts += [f"## {muc}", body]
        proof = [RAN, *(f"[ĐÃ CHẠY] `thu-{i}` → mã thoát {i % 2}" for i in range(1, r.chay)),
                 *(f"[ĐÃ ĐỌC] https://nguon.invalid/{role}/{i}" for i in range(r.nguon))]
        parts += ["## Tranh cãi", extra.get("tranh", "Không."), "## Bằng chứng", *proof,
                  "## Chưa chắc", f"Điều {role} còn ngờ ở {name or r.ten}.", "## Nhắn", extra.get("nhan", "Không.")]
        return "\n".join(parts) + "\n"

    def places(self, message):
        """Chỗ làm, nhánh và file nộp đúng như tin nhắn nói."""
        wt, branch = re.search(r"\| Thư mục làm việc \| `([^`]+)`,[^`]*`([^`]+)`", message).groups()
        nop = re.search(r"\| File phải nộp \| `([^`]+)`", message).group(1)
        return pathlib.Path(wt), branch, pathlib.Path(nop)

    def work(self, wt, ma, label):
        """Commit mọi mục trong write_set của đề, ở đúng chỗ làm được giao."""
        front = (wt / "tasks" / f"{ma}.md").read_text().split("\n---")[0]
        for entry in re.findall(r'"([^"]+)"', re.search(r"write_set:(.*)", front).group(1)):
            path = wt / (entry + f"{label}.md" if entry.endswith("/") else entry)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a") as handle:
                handle.write(label + "\n")
        self.git("add", "-A", cwd=wt)
        self.git("commit", "-qm", f"Làm {label}", cwd=wt)

    def play(self, ma, r, lap=1, extra=None, repo=None):
        """Chỉ vai được GỬI mới nộp. Khi gọi tay bằng goi thì làm cả vòng."""
        name = H.folder(r.ten, lap)
        dispatch = getattr(self, "dispatch", None)
        roles = dispatch[3] if dispatch and dispatch[:3] == (repo or self.repo, ma, name) else r.vai
        for role in roles:
            message = self.message(ma, name, role, repo)
            wt, branch, nop = self.places(message)
            self.assertEqual(self.git("branch", "--show-current", cwd=wt), branch, f"{name} {role}")
            if "commit" in r.co:
                self.work(wt, ma, f"{name}-{role}")
            self.write(nop, self.report(r, role, ma, (extra or {}).get(role), name, repo))

    def step(self, ma, r, lap=1, extra=None, repo=None, ep=False):
        flags = ["--lan", str(lap)] if lap > 1 else []
        self.h("goi", ma, r.ten, *flags, *(["--ep"] if ep else []), repo=repo)
        self.play(ma, r, lap, extra, repo)
        return self.h("cong", ma, r.ten, *flags, repo=repo)

    def walk(self, ma, luong, upto=None, repo=None):
        out = []
        for r in flow(luong):
            out.append(self.step(ma, r, repo=repo))
            if r.ten == upto:
                break
        return out

    def forced(self, ma, ten, extra=None, luong="tim", lap=1):
        """Nhảy thẳng tới một vòng."""
        return self.step(ma, rnd(luong, ten), lap=lap, extra=extra, ep=True)

    def follow(self, ma, luong, extra=None, repo=None, limit=60):
        """Phiên chính giả chỉ biết một lệnh `tiep`. Trả danh sách vòng đã gửi, theo thứ tự."""
        sent = []
        for _ in range(limit):
            out = self.h("tiep", ma, repo=repo)
            if out.startswith("XONG"):
                return sent
            name = re.match(r"GỬI · vòng (\S+) ·", out)
            self.assertTrue(name, out)
            sent.append(name[1])
            ten, lap = H.split_name(name[1])
            r = {"THEM": H.THEM, "THEMc": H.THEMC}.get(ten) or rnd(luong, ten)
            self.assertEqual(len(re.findall(r"^S\d · đầy đủ: ", out, re.M)), len(r.vai))
            self.play(ma, r, lap, (extra or {}).get(name[1]), repo)
        self.fail("đi mãi không hết luồng")


class WalkTest(Base):
    """Đi trọn từng luồng chỉ bằng `mo`, `tiep`, `dong`."""

    def check_walk(self, luong):
        ma = CODES[luong]
        self.h("mo", ma)
        first = self.h("tiep", ma)
        self.assertNotIn("ngắn:", first)  # vòng đầu ai cũng là người mới
        self.play(ma, flow(luong)[0])
        self.assertEqual(self.follow(ma, luong), [r.ten for r in flow(luong)][1:])
        progress = (self.board(ma) / "TIEN_DO.md").read_text().split("\n")
        for r, line in zip(flow(luong), progress):
            self.assertRegex(line, rf"✅ {r.ten} .* · {len(r.vai)}/{len(r.vai)} · \d+ lệnh, \d+ nguồn, "
                                   r"\d+ lời nhắn · \d+ phút")
            for role in r.vai:
                full = self.message(ma, r.ten, role)
                short = self.message(ma, r.ten, f"{role}.ngan")
                code = hashlib.sha256(full.rpartition("=== HẾT TIN")[0].encode()).hexdigest()[:8]
                for text, limit in ((full, H.LIMIT), (short, H.LIMIT_SHORT)):
                    self.assertNotRegex(text, r"\{\{|<!--|(?i:như trên)|<mã>")
                    self.assertLessEqual(len(text), limit)
                    self.assertTrue(text.endswith(f"=== HẾT TIN {r.ten}-{role} · ma_tin: {code} ===\n"))
        self.assertEqual(self.h("vong", ma).count("đã qua"), len(flow(luong)))
        self.assertTrue(self.h("tiep", ma).startswith("XONG"))
        self.assertEqual(len(list((self.tmp / "luu").glob(f"{ma}-*.tar.gz"))), 3)
        out = self.h("dong", ma)
        self.assertIn("mã thoát 0", out)
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertFalse((self.tmp / f"wt-{ma}").exists())
        self.assertFalse((self.board(ma) / "THIEU.md").exists())
        return ma

    def test_luong_tim_va_noi_dung_tin_nhan(self):
        ma = self.check_walk("tim")
        rounds = flow("tim")
        first = self.message(ma, "V0", "S3")
        lone = "**Vòng này ĐỘC LẬP:**"
        self.assertIn(rounds[0].dan, first)
        self.assertIn(lone, first)
        self.assertNotIn(lone, self.message(ma, pick("tim", lambda r: "doclap" not in r.co).ten, "S1"))
        self.assertIn('write_set: ["docs/T-901/"', first)
        self.assertIn("Đề thử.", first)
        self.assertIn(H.viewpoint("S3"), first)
        self.assertEqual(len({H.viewpoint(role) for role in ROLES}), 6)
        self.assertNotIn(H.viewpoint("S4"), first)
        self.assertIn(H.template_of("CACH_TIM.md"), first)
        self.assertIn(f"{self.repo}/_trao-doi/moi-truong.sh", self.message(ma, "V0", "S1"))
        score = self.message(ma, SCORE.ten, "S1")
        self.assertIn("DẤU TAB", score)
        self.assertIn("ASR, Câu gọi", score)
        defend = self.message(ma, after("tim", SCORE).ten, "S1")
        self.assertIn("chu/kho-a0 (nhóm ASR)", defend)
        self.assertNotRegex(defend, r"\bUV\d")

    def test_luong_viet(self):
        ma = self.check_walk("viet")
        self.assertIn("--s2@", self.git("branch", "--list", "task/*"))  # hướng thua không mất

    def test_luong_soi(self):
        self.check_walk("soi")

    def test_luong_hinh(self):
        self.check_walk("hinh")

    def test_vong_c_o_repo_chinh_vong_thuong_o_worktree(self):
        ma = "T-901"
        self.h("mo", ma)
        self.assertEqual(self.git("branch", "--show-current"), "task/T-901-thu")
        self.git("checkout", "-q", "main")  # ai đó đổi nhánh: goi phải đưa về
        self.h("goi", ma, RESULT.ten, "--ep")
        for kind in ("S1", "S1.ngan"):
            wt, branch, _ = self.places(self.message(ma, RESULT.ten, kind))
            self.assertEqual((wt, branch), (self.repo, "task/T-901-thu"))
        self.assertEqual(self.git("branch", "--show-current"), branch)
        self.h("goi", ma, "V1", "--ep")
        for kind in ("S4", "S4.ngan"):
            wt, branch, _ = self.places(self.message(ma, "V1", kind))
            self.assertEqual((wt, branch), (self.tmp / "wt-T-901" / "s4", "task/T-901-thu--s4"))
        self.assertIn("Luật cũ còn nguyên", self.message(ma, "V1", "S4.ngan"))


class StepTest(Base):
    """`tiep`: mỗi lần chỉ nói đúng một việc phải làm."""

    def setUp(self):
        super().setUp()
        self.ma = "T-901"
        self.h("mo", self.ma)
        self.r = flow("tim")[0]

    def age(self, role, minutes):
        """Giả như người này đã im lặng ngần ấy phút."""
        when = time.time() - minutes * 60
        for path in (self.board(self.ma) / "so-tay" / f"{role}.md", self.board(self.ma) / "V0" / f"{role}.md"):
            if path.exists():
                os.utime(path, (when, when))

    def test_cho_khong_tinh_la_truot(self):
        self.assertTrue(self.h("tiep", self.ma).startswith("GỬI · vòng V0 "))
        for _ in range(5):
            out = self.h("tiep", self.ma)
            self.assertTrue(out.startswith("CHỜ · vòng V0 · còn 6/6"), out)
        self.play(self.ma, self.r)
        (self.board(self.ma) / "V0" / "S4.md").unlink()
        out = self.h("tiep", self.ma)
        self.assertIn("còn 1/6", out)
        self.assertIn("S4 · CHƯA NỘP, sổ tay ghi 0 phút trước", out)
        self.assertIn("S3 · đã nộp, bài sửa 0 phút trước, sổ tay ghi 0 phút trước", out)
        self.age("S4", 89.7)
        self.assertTrue(self.h("tiep", self.ma).startswith("CHỜ"))
        self.age("S4", 200)
        out = self.h("tiep", self.ma)
        self.assertTrue(out.startswith("NHẮC · vòng V0 · 1 con · lần 1"), out)
        self.assertIn("V0-S4-nhac.md", out)
        self.assertNotIn("V0-S3-nhac.md", out)

    def test_chac_chan_da_dung_thi_cham_luon(self):
        self.h("tiep", self.ma)
        self.play(self.ma, self.r)
        (self.board(self.ma) / "V0" / "S4.md").unlink()
        self.assertTrue(self.h("tiep", self.ma).startswith("CHỜ"))
        self.assertTrue(self.h("tiep", self.ma, "--xong").startswith("NHẮC"))

    def test_truot_ba_lan_thi_di_tiep_va_ghi_thieu(self):
        self.h("tiep", self.ma)
        self.play(self.ma, self.r)
        (self.board(self.ma) / "V0" / "S4.md").write_text("ngắn quá")
        for n in (1, 2):
            self.assertIn(f"lần {n}", self.h("tiep", self.ma))
        out = self.h("tiep", self.ma)
        self.assertTrue(out.startswith("GỬI · vòng V0c "), out)
        self.assertIn("⚠️ V0", out)
        self.assertIn("5/6", out)
        self.assertRegex((self.board(self.ma) / "THIEU.md").read_text(), r"V0 đi tiếp khi còn thiếu: S4: ")

    def test_vong_ghep_ma_kien_nhan_hon(self):
        self.forced(self.ma, after("tim", RESULT, -1).ten)
        self.assertTrue(self.h("tiep", self.ma).startswith(f"GỬI · vòng {RESULT.ten} "))
        self.write(self.board(self.ma) / RESULT.ten / "S1.md", "chưa có gì")
        for n in range(1, 6):
            out = self.h("tiep", self.ma)
            self.assertIn(f"lần {n}", out)
            self.assertEqual("mở con mới" in out, n >= 3)
        self.assertTrue(self.h("tiep", self.ma).startswith("GỬI"))

    def test_bi_giet_giua_chung_thi_chay_lai_van_dung(self):
        self.h("tiep", self.ma)
        code = re.search(r"ma_tin: (\w+) ===", self.message(self.ma, "V0", "S2"))[1]
        (self.board(self.ma) / "goi" / "V0-S2.md").unlink()  # chết khi mới ghi được một phần tin
        out = self.h("tiep", self.ma)
        self.assertTrue(out.startswith("GỬI · vòng V0 "), out)
        self.assertIn(code, self.message(self.ma, "V0", "S2"))
        self.play(self.ma, self.r)
        self.h("cong", self.ma, "V0")  # chết sau khi chấm, trước khi gọi vòng kế
        self.assertTrue(self.h("tiep", self.ma).startswith("GỬI · vòng V0c "))

    def restored(self):
        """Máy dọn mất bảng chung, lấy lại từ bản cất."""
        board = self.board(self.ma)
        board.rename(board.with_name("da-mat"))
        return self.h("phuc-hoi", self.ma)

    def test_bi_giet_khi_dang_cat_thi_cat_lai_truoc_khi_di(self):
        self.h("tiep", self.ma)
        self.play(self.ma, self.r)
        (self.board(self.ma) / "thu/V0/S1/do.bin").write_bytes(os.urandom(2 ** 21))
        store = self.tmp / "luu"
        process = subprocess.Popen([sys.executable, "ops/dot_harness.py", "tiep", self.ma], cwd=self.repo,
                                   env=self.env, stdout=subprocess.DEVNULL)
        while process.poll() is None and not list(store.glob("*.part")):
            time.sleep(0.001)
        process.kill()
        process.wait()
        self.assertTrue(self.h("tiep", self.ma).startswith("GỬI · vòng V0c "))
        self.assertEqual(list(store.glob("*.part")), [])
        self.restored()
        self.assertEqual(len(list((self.board(self.ma) / "V0").glob("S?.md"))), 6)

    def test_khong_cat_duoc_thi_noi_ra_va_lan_sau_cat_lai(self):
        self.env["PA_LUU"] = str(self.repo / "README-khong-phai-thu-muc")
        self.write(pathlib.Path(self.env["PA_LUU"]), "x")
        self.git("add", "-A")
        self.git("commit", "-qm", "chặn chỗ cất")
        self.h("tiep", self.ma)
        self.play(self.ma, self.r)
        self.assertIn("CẢNH BÁO: chưa cất được bản sao", self.h("tiep", self.ma))

    def test_lien_ket_trong_cho_thu_khong_lam_hong_ban_cat(self):
        self.h("tiep", self.ma)
        self.play(self.ma, self.r)
        home = self.board(self.ma) / "thu/V0/S1"
        (home / "vao.tsv").write_text("42")
        (home / "trong.tsv").symlink_to(home / "vao.tsv")
        (home / "ngoai.tsv").symlink_to("/etc/hostname")
        (home / "gay.tsv").symlink_to(home / "khong-co")
        self.h("tiep", self.ma)
        out = self.restored()
        self.assertIn("thu/V0/S1/ngoai.tsv", out)
        self.assertEqual((home / "trong.tsv").read_text(), "42")
        self.assertFalse((home / "ngoai.tsv").is_symlink())

    def test_ma_chua_mo_hoac_ma_khac_dang_mo(self):
        self.assertIn("chưa mở", self.h("tiep", "T-902", code=1))
        self.h("dong", self.ma)
        self.assertIn("không phải mã đang mở", self.h("tiep", self.ma, code=1))


class LoopTest(Base):
    def walk_with(self, extra):
        self.h("mo", "T-902")
        rounds = [r.ten for r in flow("viet")]
        self.start, self.end = rounds.index(LOOP.lap), rounds.index(LOOP.ten)
        return rounds, self.follow("T-902", "viet", extra)

    def test_con_chan_thi_lap_het_thi_ra_va_di_toi_cuoi(self):
        blocker = {"S2": {"tranh": "[S2-01] MỞ · CHẶN · hỏng khi rỗng · `true`"}}
        confirmed = {"S6": {"tranh": "[S2-01] XÁC NHẬN · vẫn hỏng"}}
        fixed = {"S6": {"tranh": "[S2-01] ĐÃ SỬA · xanh"}}
        rounds, sent = self.walk_with({LOOP.lap: blocker, LOOP.ten: confirmed, f"{LOOP.ten}-2": fixed})
        part = rounds[self.start:self.end + 1]
        self.assertEqual(sent, rounds[:self.end + 1] + [f"{x}-2" for x in part] + rounds[self.end + 1:])
        board = self.board("T-902")
        self.assertFalse((board / "THIEU.md").exists())
        self.assertNotEqual((board / LOOP.lap / "S1.md").read_text(), (board / f"{LOOP.lap}-2" / "S1.md").read_text())
        self.assertIn(f"lượt lặp {LOOP.lap}-2", self.message("T-902", f"{LOOP.lap}-2", "S1"))
        self.assertIn(f"soat T-902 {LOOP.lap} S1 --lan 2", self.message("T-902", f"{LOOP.lap}-2", "S1"))
        progress = (board / "TIEN_DO.md").read_text()
        self.assertRegex(progress, rf"{LOOP.ten} .*CHẶN còn mở: 1")
        self.assertRegex(progress, rf"{LOOP.ten}-2 .*CHẶN còn mở: 0")

    def test_chan_mai_khong_dong_thi_dung_o_luot_ba(self):
        rounds, sent = self.walk_with({LOOP.lap: {"S2": {"tranh": "[S2-01] MỞ · CHẶN · khó · `true`"}}})
        self.assertIn(f"{LOOP.ten}-3", sent)
        self.assertNotIn(f"{LOOP.lap}-4", sent)
        self.assertEqual(sent[-1], rounds[-1])
        self.assertIn("CHẶN còn mở: 1", self.h("dong", "T-902"))

    def test_goi_tay_theo_dung_thu_tu_luot(self):
        ma, rounds = "T-902", flow("viet")
        i = [r.ten for r in rounds].index(LOOP.lap)
        self.h("mo", ma)
        self.forced(ma, rounds[i].ten, luong="viet")
        self.assertIn(f"vòng {LOOP.ten} chưa qua", self.h("goi", ma, rounds[i].ten, "--lan", "2", code=1))
        self.assertIn("không có lượt 2", self.h("goi", ma, "V0", "--lan", "2", code=1))
        self.assertIn(f"vòng {rounds[i + 1].ten}-2 chưa qua",
                      self.h("goi", ma, rounds[i + 2].ten, "--lan", "2", code=1))


class MoreTest(Base):
    def test_nhieu_dieu_con_ngo_van_khong_qua_tran(self):
        ma, make = "T-903", self.report
        self.report = lambda r, role, *a, **k: swap_section(
            make(r, role, *a, **k), "Chưa chắc", "\n".join("- " + filler(f"{r.ten}{role}{i}", 180) for i in range(4)))
        self.h("mo", ma)
        self.follow(ma, "soi")
        self.assertTrue(self.h("them", ma).startswith("GỬI · vòng THEM "))
        text = self.message(ma, "THEM", "S2")
        self.assertRegex(text, r"- S1: \d+ điểm khác, xem `goi/THEM-S1.md`")

    def test_them_noi_tiep_sau_khi_dong_va_mo_luot_moi(self):
        ma = "T-903"
        self.h("mo", ma)
        self.assertIn("chưa đi hết luồng", self.h("them", ma, code=1))
        self.follow(ma, "soi")
        self.h("dong", ma)
        out = self.h("them", ma)
        self.assertTrue(out.startswith("GỬI · vòng THEM "), out)
        self.assertIn("còn ngờ ở V0", "".join(self.message(ma, "THEM", role) for role in ROLES))
        self.play(ma, H.THEM)
        self.assertEqual(self.follow(ma, "soi"), ["THEMc"])
        old = (self.board(ma) / "THEM" / "S1.md").read_text()
        self.assertTrue(self.h("them", ma).startswith("GỬI · vòng THEM-2 "))
        second = "".join(self.message(ma, "THEM-2", role) for role in ROLES)
        self.assertIn("còn ngờ ở THEM", second)
        self.assertNotIn("còn ngờ ở V0", second)
        self.play(ma, H.THEM, 2)
        self.assertEqual(self.follow(ma, "soi"), ["THEMc-2"])
        self.assertEqual((self.board(ma) / "THEM" / "S1.md").read_text(), old)
        self.assertIn("mã thoát 0", self.h("dong", ma))


class FlowTest(Base):
    def test_prompt(self):
        out = self.h("prompt", "dot-1", "T-013", "T-012")
        self.assertIn("ĐIỀU PHỐI CỦA dot-1", out)
        self.assertIn("T-013", out)
        self.assertNotIn("{{", out)
        self.assertNotIn("<!--", out)
        self.assertIn("tên Dot", self.h("prompt", "dot-9", "T-013", code=1))
        self.write(self.repo / "tasks" / "T-904.md", task_file("T-904", "khac"))
        self.assertIn("luong_dot", self.h("prompt", "dot-1", "T-904", code=1))

    def test_luong_hong_thi_bao_ro(self):
        path = self.repo / REFS / "LUONG_TIM.md"
        good = path.read_text()
        cases = {
            "thiếu dòng cổng": good.replace("<!-- cong:", "<!-- x:", 1),
            "thiếu min=": good.replace("cong: min=", "cong: it=", 1),
            "không trỏ tới vòng nào": good.replace("cong: min=", 'cong: lap="V9" min=', 1),
            "chay= phải là số": good.replace("cong: min=", "cong: chay=nhiều min=", 1),
            "đòi đúng": re.sub(r"(?m)^\| S6 \|.*\n", "", good, count=1),
            "file nộp trùng": good.replace("`V0/S2.md` |", "`V0/S1.md` |", 1),
            "thiếu bảng": good.replace("| Ai | Việc | Nộp |", "| Người | Việc | Nộp |", 1),
            "tiêu đề vòng sai dạng": good.replace("## V1 ·", "## V1 -", 1),
        }
        for message, text in cases.items():
            with self.subTest(message):
                path.write_text(text)
                self.git("commit", "-qam", message)
                self.assertIn(message, self.h("mo", "T-901", code=1))

    def test_tin_qua_dai_thi_dung(self):
        self.write(self.repo / "tasks" / "T-901.md", task_file("T-901", "tim") + "dài " * 14000)
        self.git("commit", "-qam", "đề dài")
        self.h("mo", "T-901")
        self.assertIn(f"quá {H.LIMIT}", self.h("tiep", "T-901", code=1))
        self.assertFalse((self.board("T-901") / "goi").exists())

    def test_thieu_goc_nhin_thi_bao(self):
        path = self.repo / REFS / "GOC_NHIN.md"
        path.write_text(path.read_text().replace("## S5 ·", "## S9 ·"))
        self.git("commit", "-qam", "thiếu")
        self.h("mo", "T-901")
        self.assertIn("thiếu mục ## S5", self.h("tiep", "T-901", code=1))


class GateTest(Base):
    def setUp(self):
        super().setUp()
        self.h("mo", "T-901")
        self.h("goi", "T-901", "V0")
        self.r = rnd("tim", "V0")
        self.play("T-901", self.r)
        self.file = self.board("T-901") / "V0" / "S3.md"
        self.good = self.file.read_text()

    def reject(self, message):
        out = self.h("cong", "T-901", "V0", code=1)
        self.assertIn(message, out)
        self.assertIn(message, self.h("soat", "T-901", "V0", "S3", code=1))  # tự chấm ra đúng điều cổng nói
        note = self.board("T-901") / "goi" / "V0-S3-nhac.md"
        self.assertIn(str(note), out)
        self.assertIn(message, note.read_text())
        self.assertFalse((self.board("T-901") / "goi" / "V0-S1-nhac.md").exists())
        self.assertNotIn("đã qua", self.h("vong", "T-901"))

    def test_tung_dieu_kien_cua_bai_nop(self):
        cases = {
            "thiếu tiêu đề": self.good.replace("# V0", "V0", 1),
            "thiếu: ket_thuc": self.good.replace("ket_thuc: 10:30", "ket_thuc: <giờ>"),
            "thiếu: lenh_da_chay, nguon_da_mo": self.good.replace("lenh_da_chay: 3 | nguon_da_mo: 2", ""),
            "thiếu: ma_tin": re.sub(r" \| ma_tin: \w+", "", self.good),
            "dòng ngay dưới tiêu đề thiếu: bat_dau": self.good.replace("\nbat_dau:", "\nTóm tắt trước đã.\nbat_dau:"),
            "ma_tin không khớp": re.sub(r"ma_tin: \w+", "ma_tin: 00000000", self.good),
            f"cần ít nhất {self.r.min}": "\n".join(self.good.split("\n")[:2])
            + "".join(f"\n## {m}\nx" for m in self.r.muc) + "\n" + RAN,
            "rỗng mục ## Hiểu đề": re.sub(r"(## Hiểu đề\n).*", r"\1", self.good),
            "thiếu nhãn bằng chứng": self.good.replace("[ĐÃ CHẠY]", "").replace("[ĐÃ ĐỌC]", ""),
            f"mới 1 nguồn khác nhau, cần ít nhất {self.r.nguon}":
                re.sub(r"https://nguon\.invalid/\S+", "https://nguon.invalid/mot", self.good),
        }
        for message, text in cases.items():
            with self.subTest(message):
                self.file.write_text(text)
                self.reject(message)
        with self.subTest("thiếu file"):
            self.file.unlink()
            self.reject("thiếu file")

    def test_chep_bai(self):
        other = (self.board("T-901") / "V0" / "S2.md").read_text()
        own = re.search(r"ma_tin: \w+", self.good)[0]
        self.file.write_text(re.sub(r"ma_tin: \w+", own, other.replace("· S2 ·", "· S3 ·")))
        out = self.h("cong", "T-901", "V0", code=1)
        self.assertRegex(out, r"S3 · .*\n +thiếu: bài giống S2 trên 80%")
        self.assertRegex(out, r"S2 · .*\n +thiếu: bài giống S3 trên 80%")
        self.assertEqual(out.count("-nhac.md"), 2)

    def test_soat_dat_thi_noi_cau_phai_gui_va_khong_doi_gi(self):
        board = self.board("T-901")
        before = {p: p.read_bytes() for p in board.rglob("*") if p.is_file()}
        child = self.tmp / "wt-T-901" / "s3"  # người làm đứng ở worktree của mình
        command = re.search(r"`(python3 \S+ soat [^`]+)`", self.message("T-901", "V0", "S3"))[1]
        self.assertIn("NỘP S3 V0", self.run_(["bash", "-c", command], child).stdout)
        self.assertEqual({p: p.read_bytes() for p in board.rglob("*") if p.is_file()}, before)
        self.assertIn("không có việc", self.h("soat", "T-901", "V1", "S3", code=1))

    def test_nhan_ma_cua_lan_goi_truoc_trong_cung_vong(self):
        path = self.repo / "tasks" / "T-901.md"
        path.write_text(path.read_text() + "Thêm một câu.\n")
        self.h("goi", "T-901", "V0")
        old = re.search(r"ma_tin: (\w+)", self.good)[1]
        new = re.search(r"ma_tin: (\w+) ===", self.message("T-901", "V0", "S3"))[1]
        self.assertNotEqual(old, new)
        self.h("soat", "T-901", "V0", "S3")
        self.file.write_text(self.good.replace(old, new))
        self.h("soat", "T-901", "V0", "S3")

    def test_so_lenh_khac_nhau_va_ma_thoat_0(self):
        r = pick("tim", lambda x: x.chay > 1)
        self.h("goi", "T-901", r.ten, "--ep")
        self.play("T-901", r)
        path = self.board("T-901") / r.ten / "S4.md"
        good = path.read_text()
        path.write_text(re.sub(r"`thu-\d+`", "`true`", good))  # một lệnh chép nhiều lần
        self.assertIn(f"mới 1 lệnh khác nhau", self.h("cong", "T-901", r.ten, code=1))
        path.write_text(re.sub(r"mã thoát 0", "mã thoát 1", good))
        self.assertIn("chưa có lệnh nào ghi `→ mã thoát 0`", self.h("cong", "T-901", r.ten, code=1))
        path.write_text(good)
        self.h("cong", "T-901", r.ten)

    def test_commit_va_write_set(self):
        r = RESULT
        self.h("goi", "T-901", RESULT.ten, "--ep")
        self.write(self.board("T-901") / RESULT.ten / "S1.md", self.report(r, "S1", "T-901"))
        out = self.h("cong", "T-901", RESULT.ten, code=1)
        self.assertIn("chưa có commit mới", out)
        self.assertIn("thiếu: docs/T-901/, tasks/ket-qua/T-901.md", out)
        self.write(self.repo / "la.txt", "x\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "ngoài phạm vi")
        self.assertIn("file ngoài write_set: la.txt", self.h("cong", "T-901", RESULT.ten, code=1))
        self.git("revert", "--no-edit", "HEAD")
        self.work(self.repo, "T-901", "ok")
        self.write(self.repo / "tasks" / "ket-qua" / "T-901.md", "chưa commit\n")
        self.assertIn("repo chính còn file chưa commit", self.h("cong", "T-901", RESULT.ten, code=1))
        self.git("commit", "-qam", "nốt")
        # Gọi lại vòng không được dời mốc, kẻo commit vừa làm bị coi là cũ.
        self.h("goi", "T-901", RESULT.ten, "--ep")
        self.h("cong", "T-901", RESULT.ten)

    def test_chua_goi_thi_khong_cham(self):
        self.assertIn("chưa được gọi", self.h("cong", "T-901", "V1", code=1))


class OrderTest(Base):
    def test_tu_choi_va_ep(self):
        self.h("mo", "T-901")
        self.assertIn("chưa mở", self.h("goi", "T-902", "V0", code=1))
        self.assertIn("vòng V0 chưa qua cổng", self.h("goi", "T-901", "V0c", code=1))
        self.assertFalse((self.board("T-901") / "goi").exists())
        self.h("goi", "T-901", "V0c", "--ep")
        self.assertIn("V0", (self.board("T-901") / "THIEU.md").read_text())

    def test_trang_thai_vong(self):
        self.h("mo", "T-901")
        self.h("goi", "T-901", "V0")
        self.write(self.board("T-901") / "V0" / "S1.md", "x")
        out = self.h("vong", "T-901")
        self.assertIn("V0 · Hiểu đề từ sáu phía · đang làm 1/6", out)
        self.assertRegex(out, r"V1 · .* · chưa")


class NoteTest(Base):
    def setUp(self):
        super().setUp()
        self.h("mo", "T-901")

    def test_loi_nhan_dung_nguoi_va_chi_mat_khi_duoc_tra_loi(self):
        self.forced("T-901", "V0", {
            "S1": {"nhan": "→ S3: kiểm giấy phép giúp\n→ S4, S5: đo RAM"},
            "S3": {"nhan": "Tôi đã đọc bài của S1 ở V0/S1.md."},
        })
        self.forced("T-901", "V0c", {"S1": {"nhan": "→ S3: xem lại mảng ASR"}})
        self.h("goi", "T-901", "V1", "--ep")
        s3 = self.message("T-901", "V1", "S3")
        self.assertIn("[V0/S1] kiểm giấy phép giúp", s3)
        self.assertIn("[V0c/S1] xem lại mảng ASR", s3)
        self.assertNotIn("đo RAM", s3)
        self.assertIn("[V0/S1] đo RAM", self.message("T-901", "V1", "S4"))
        self.assertIn("[V0/S1] đo RAM", self.message("T-901", "V1", "S5"))
        self.assertNotIn("đo RAM", self.message("T-901", "V1", "S6"))
        r = rnd("tim", "V1")
        self.play("T-901", r, extra={"S3": {"nhan": "→ S1: trả lời V0/S1 · giấy phép ổn"}})
        self.h("cong", "T-901", "V1")
        self.h("goi", "T-901", "V2")
        s3 = self.message("T-901", "V2", "S3")
        self.assertNotIn("kiểm giấy phép giúp", s3)
        self.assertIn("xem lại mảng ASR", s3)
        self.assertIn("giấy phép ổn", self.message("T-901", "V2", "S1"))

    def test_tranh_cai_cap_nhat_trang_thai(self):
        board = self.board("T-901")
        self.forced("T-901", "V0", {"S1": {"tranh": "[S1-01] MỞ · CHẶN · sai giờ · `true`"},
                                    "S2": {"tranh": "- [S2-01] MỞ · NÊN · chậm"}})
        self.forced("T-901", "V2", {"S3": {"tranh": "[S1-01] XÁC NHẬN · tái hiện được"},
                                    "S4": {"tranh": "[S2-01] ĐÃ BÁC · đo lại nhanh"}})
        text = (board / "TRANH_CAI.md").read_text()
        self.assertIn("[S1-01] XÁC NHẬN · CHẶN · sai giờ", text)
        self.assertIn("[S2-01] ĐÃ BÁC · NÊN · chậm", text)
        self.forced("T-901", "V3", {"S1": {"tranh": "[S1-01] ĐÃ SỬA · xanh"}})
        text = (board / "TRANH_CAI.md").read_text()
        self.assertIn("[S1-01] ĐÃ SỬA · CHẶN · sai giờ", text)
        self.assertEqual(text.count("[S1-01]"), 1)
        self.assertEqual(text.count("mới nhất"), 2)

    def test_vong_them_gom_diem_mo(self):
        self.forced("T-901", "V0", {"S1": {"tranh": "[S1-01] MỞ · CHẶN · sai giờ"}})
        self.h("goi", "T-901", "THEM")
        messages = "".join(self.message("T-901", "THEM", role) for role in ROLES)
        for text in ("Điều S1 còn ngờ ở V0", "Điều S6 còn ngờ ở V0", "[S1-01] MỞ · CHẶN"):
            self.assertIn(text, messages)
        self.play("T-901", H.THEM)
        self.assertIn("✅ THEM", self.h("cong", "T-901", "THEM"))


class ScoreTest(Base):
    def setUp(self):
        super().setUp()
        self.h("mo", "T-901")

    def plan(self, groups):
        """Vòng chốt kế hoạch khai nhóm chấm, khác với mảng tìm."""
        self.h("goi", "T-901", PLAN.ten, "--ep")
        text = swap_section(self.report(PLAN, "S1", "T-901"), "Nhóm chấm", groups + "\n" + filler("g", 900))
        self.write(self.board("T-901") / PLAN.ten / "S1.md", text)
        self.h("cong", "T-901", PLAN.ten)
        self.h("goi", "T-901", SCORE.ten, "--ep")

    def scored(self, table):
        for i, role in enumerate(ROLES):
            rows = "nhóm\tứng viên\tđiểm\n" + "\n".join(f"{g}\t{name}\t{marks[i]}" for g, name, marks in table)
            self.write(self.board("T-901") / SCORE.ten / f"{role}.md",
                       re.sub(r"```\n.*?\n```", lambda m: rows, self.report(SCORE, role, "T-901"), flags=re.S))

    def chosen(self, table, code=0):
        self.scored(table)
        self.h("cong", "T-901", SCORE.ten)
        self.text = (self.board("T-901") / "XEP_HANG.md").read_text()
        return re.findall(r"^UV\d\t(.+?)\t(.+)$", self.text, re.M)

    def test_trung_vi_sau_nguoi_va_hai_cai_lech_nhat(self):
        self.plan("- ASR: Zipformer và Whisper\n- Câu gọi (wake word): openWakeWord")
        picked = [name for name, _ in self.chosen([
            ("ASR", "K2-FSA/Sherpa-ONNX", (50, 95, 94, 92, 96, 93)),
            ("asr", "openai/whisper", (85, 40, 45, 90, 50, 92)),
            ("ASR", "a/ba", (80,) * 6), ("ASR", "a/thap", (10,) * 6),
            ("Câu gọi", "b/mot", (88,) * 6), ("Câu gọi", "b/hai", (70,) * 6),
            ("Câu gọi", "b/cai", (0, 100, 0, 100, 0, 100)), ("Câu gọi", "b/bet", (20,) * 6),
        ])]
        self.assertIn("k2-fsa/sherpa-onnx\t93.5", self.text)
        self.assertIn("openai/whisper\t67.5", self.text)
        self.assertEqual(picked, ["k2-fsa/sherpa-onnx", "b/mot", "a/ba", "b/hai", "openai/whisper", "b/cai"])

    def test_bon_nhom_thi_nhom_nao_cung_co_suat(self):
        self.plan("- ASR: a\n- Câu gọi: b\n- VAD: c\n- Nhiễu: d")
        table = [("ASR", (95, 93, 91, 89)), ("Câu gọi", (90, 88, 86, 84)), ("VAD", (85, 83, 81, 79)),
                 ("Nhiễu", (60, 58, 56, 54))]
        rows = [(g, f"x/{H.unicodedata.normalize('NFD', g)[0]}{i}", [m] * 6) for g, ms in table for i, m in enumerate(ms)]
        rows[8][2][0], rows[9][2][0] = 80, 70
        picked = self.chosen(rows)
        self.assertEqual({g for _, g in picked}, {"ASR", "Câu gọi", "VAD", "Nhiễu"})
        self.assertEqual(len(set(picked)), 6)

    def test_ba_nhom_moi_nhom_hai_suat_va_bien_the_la_ung_vien_rieng(self):
        self.plan("- ASR: a\n- Câu gọi: b\n- VAD: c")
        picked = self.chosen([
            ("ASR", "k/m-int8", (99,) * 6), ("ASR", "k/m-fp32", (98,) * 6), ("ASR", "k/m-to", (97,) * 6),
            ("Câu gọi", "local/so-am", (30,) * 6), ("Câu gọi", "b/x", (20,) * 6),
            ("VAD", "c/x", (50,) * 6), ("VAD", "c/y", (40,) * 6)])
        self.assertEqual(sorted(g for _, g in picked), ["ASR"] * 2 + ["Câu gọi"] * 2 + ["VAD"] * 2)
        self.assertEqual([n for n, g in picked if g == "ASR"], ["k/m-int8", "k/m-fp32"])
        self.assertIn(("local/so-am", "Câu gọi"), picked)

    def test_nhom_cham_thieu_cau_hoi_thi_chua_khoa_ke_hoach(self):
        self.h("goi", "T-901", PLAN.ten, "--ep")
        path = self.board("T-901") / PLAN.ten / "S1.md"
        for groups, missing in (("- ASR\n- Câu gọi", "ASR, Câu gọi"), ("- ASR: chọn gì?\n- VAD:", "VAD")):
            self.write(path, swap_section(self.report(PLAN, "S1", "T-901"), "Nhóm chấm", groups))
            self.assertIn(f"thiếu vế sau ở: {missing}", self.h("soat", "T-901", PLAN.ten, "S1", code=1))

    def test_mot_nguoi_cham_do_thi_di_tiep_khong_ai_cham_thi_nhac_mai(self):
        self.plan("- ASR: a\n- Câu gọi: b")
        self.play("T-901", SCORE)
        folder = self.board("T-901") / SCORE.ten
        (folder / "S4.md").write_text("dở")
        self.assertIn("lần 1", self.h("tiep", "T-901"))
        self.assertIn("lần 2", self.h("tiep", "T-901"))
        for role in ROLES:
            (folder / f"{role}.md").rename(folder / f"{role}.giu")
            (folder / f"{role}.md").write_text("dở")
        self.assertIn("lần 3", self.h("tiep", "T-901"))
        for role in ROLES:
            if role != "S4":
                (folder / f"{role}.giu").replace(folder / f"{role}.md")
        self.assertTrue(self.h("tiep", "T-901").startswith("GỬI"))

    def test_nhom_la_va_sai_dang(self):
        self.plan("- ASR: a\n- Câu gọi: b")
        self.scored([("Nghe", "a/b", (1,) * 6)])
        self.assertIn("nhóm không có ở kế hoạch: nghe (đúng tên: ASR, Câu gọi)",
                      self.h("cong", "T-901", SCORE.ten, code=1))
        for marks in ((90, 90, 90, "9O", 90, 90), (90, 90, 90, 101, 90, 90)):  # một người gõ sai một dòng
            self.scored([("ASR", "a/b", marks), ("ASR", "a/c", (80,) * 6)])
            out = self.h("cong", "T-901", SCORE.ten, code=1)
            self.assertIn(f"dòng điểm sai dạng, điểm phải là số từ 0 đến 100: ASR | a/b | {marks[3]}", out)
            self.assertEqual(out.count("-nhac.md"), 1)
        self.scored([("ASR a/b", "", ("",) * 6)])
        self.assertIn("không có dòng nào đúng dạng", self.h("cong", "T-901", SCORE.ten, code=1))


class WorktreeTest(Base):
    def test_mo_hai_lan_khong_pha(self):
        self.h("mo", "T-901")
        s2 = self.tmp / "wt-T-901" / "s2"
        self.work(s2, "T-901", "rieng")
        self.write(s2 / "nhap.txt", "đang dở\n")
        head = self.git("rev-parse", "HEAD", cwd=s2)
        self.write(self.repo / "_trao-doi" / "moi-truong.sh", "# tôi đã sửa\n")
        self.h("mo", "T-901")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=s2), head)
        self.assertTrue((s2 / "nhap.txt").exists())
        self.assertEqual((self.repo / "_trao-doi" / "moi-truong.sh").read_text(), "# tôi đã sửa\n")
        shutil.rmtree(self.tmp / "wt-T-901" / "s3")  # máy tự dọn
        self.h("mo", "T-901")
        self.assertTrue((self.tmp / "wt-T-901" / "s3" / ".git").exists())

    def test_hai_ma_noi_nhau_khong_chong_nhanh(self):
        base = self.git("rev-parse", "HEAD")
        self.h("mo", "T-901")
        self.assertIn("đang mở T-901", self.h("mo", "T-902", code=1))
        self.work(self.repo, "T-901", "a")
        self.h("dong", "T-901")
        self.h("mo", "T-902")
        self.assertEqual(self.git("rev-parse", "task/T-902-thu"), base)
        self.assertEqual((self.board("T-902") / "SHA_GOC").read_text().strip(), base)

    def test_dong_bo_giu_commit_chua_ghep_va_khong_de_file_do(self):
        self.h("mo", "T-902")
        s2, s3 = (self.tmp / "wt-T-902" / x for x in ("s2", "s3"))
        self.work(s2, "T-902", "mot")
        first = self.git("rev-parse", "HEAD", cwd=s2)
        self.write(s3 / "nhap.txt", "đang dở\n")
        before = self.git("rev-parse", "HEAD", cwd=s3)
        r = rnd("viet", "V1c")
        self.h("goi", "T-902", "V1c", "--ep")
        self.play("T-902", r)
        out = self.h("cong", "T-902", "V1c")
        self.assertIn("S3: chưa đồng bộ", out)
        tip = self.git("rev-parse", "task/T-902-thu")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=s2), tip)
        self.assertEqual(self.git("rev-parse", "task/T-902-thu--s2@V1c"), first)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=s3), before)
        self.assertTrue((s3 / "nhap.txt").exists())
        # Gọi cổng lại sau khi dọn thì đồng bộ nốt, commit mới của S2 vẫn còn chỗ giữ.
        self.work(s2, "T-902", "hai")
        second = self.git("rev-parse", "HEAD", cwd=s2)
        (s3 / "nhap.txt").unlink()
        self.h("cong", "T-902", "V1c")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=s3), tip)
        self.assertIn("--s2", self.git("branch", "--contains", second))
        self.assertIn("--s2@V1c", self.git("branch", "--contains", first))
        # Máy dọn ngay sau đó: thứ vừa giữ lại phải nằm trong bản cất.
        fresh = self.tmp / "may-moi" / "repo"
        self.git("clone", "-q", "--single-branch", "--branch", "main", "--no-local", self.repo, fresh)
        self.h("phuc-hoi", "T-902", repo=fresh)
        self.git("cat-file", "-e", second, cwd=fresh)

    def test_dong_khong_xoa_file_do_va_goi_tra_du(self):
        self.h("mo", "T-901")
        self.work(self.repo, "T-901", "a")
        s2, s5 = (self.tmp / "wt-T-901" / x for x in ("s2", "s5"))
        self.write(s2 / "x.txt", "chưa commit\n")
        self.work(s5, "T-901", "chua-ghep")
        self.write(self.repo / "_trao-doi" / "LOI.md", "lỗi\n")
        self.write(self.repo / "dang-do.txt", "x\n")
        self.assertIn("repo chính còn file chưa commit", self.h("dong", "T-901", code=1))
        (self.repo / "dang-do.txt").unlink()
        out = self.h("dong", "T-901")
        self.assertIn(f"giữ lại {s2}", out)
        self.assertIn("chưa ghép ở nhánh task/T-901-thu--s5", out)
        self.assertEqual((s2 / "x.txt").read_text(), "chưa commit\n")
        self.assertFalse(s5.exists())
        self.assertTrue(self.git("rev-parse", "task/T-901-thu--s5"))
        tra = self.repo / "_trao-doi" / "tra"
        lines = (tra / "T-901.tra.txt").read_text().strip().split("\n")
        self.assertEqual(len(lines), 6)
        self.assertEqual(lines[1], "SHA cuối: " + self.git("rev-parse", "task/T-901-thu"))
        self.assertIn(hashlib.sha256((tra / "T-901.bundle").read_bytes()).hexdigest(), lines[4])
        self.assertIn("Máy thật.", lines[5])
        with zipfile.ZipFile(tra / "T-901-bang-chung.zip") as zf:
            names = set(zf.namelist())
        self.assertLessEqual({"_trao-doi/LOI.md", "_trao-doi/moi-truong.sh", "_trao-doi/T-901/SHA_GOC",
                              "nhanh-chua-ghep.bundle"}, names)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_dong_giu_so_do_bi_git_bo_qua_nhung_bo_bo_nho_dem(self):
        self.write(self.repo / ".gitignore", "_trao-doi/\n_bang-chung/\nbuild/\n")
        self.git("commit", "-qam", "bỏ qua")
        self.h("mo", "T-901")
        s2, s3 = (self.tmp / "wt-T-901" / x for x in ("s2", "s3"))
        self.write(s2 / "docs" / "_bang-chung" / "so-do.tsv", "42\n")
        self.write(s3 / "docs" / "build" / "x.class", "đệm\n")
        out = self.h("dong", "T-901")
        self.assertIn(f"giữ lại {s2}", out)
        self.assertIn("docs/_bang-chung/", out)
        self.assertEqual((s2 / "docs/_bang-chung/so-do.tsv").read_text(), "42\n")
        self.assertFalse(s3.exists())

    def test_so_tay_va_cho_thu_duoc_cat_file_lon_thi_ghi_ten(self):
        self.h("mo", "T-901")
        self.h("tiep", "T-901")
        board = self.board("T-901")
        self.assertIn("Sổ tay của S2", (board / "so-tay" / "S2.md").read_text())
        self.write(board / "so-tay" / "S2.md", "điều đã học\n")
        self.write(board / "thu" / "V0" / "S2" / "do.tsv", "1\n")
        with (board / "thu" / "V0" / "S2" / "model.bin").open("wb") as handle:
            handle.truncate(H.BIG + 1)
        self.h("tiep", "T-901")
        self.assertEqual((board / "so-tay" / "S2.md").read_text(), "điều đã học\n")
        self.h("dong", "T-901")
        with zipfile.ZipFile(self.repo / "_trao-doi/tra/T-901-bang-chung.zip") as zf:
            self.assertIn("_trao-doi/T-901/thu/V0/S2/do.tsv", zf.namelist())
            self.assertNotIn("_trao-doi/T-901/thu/V0/S2/model.bin", zf.namelist())
            self.assertIn("model.bin", zf.read("BO_QUA.txt").decode())
        self.assertLess(max(p.stat().st_size for p in (self.tmp / "luu").iterdir()), 1_000_000)

    def test_nhanh_cu_thi_tin_nhac_ghep(self):
        self.h("mo", "T-902")
        self.write(self.tmp / "wt-T-902" / "s3" / "nhap.txt", "đang dở\n")
        self.forced("T-902", "V1c", luong="viet")
        self.h("goi", "T-902", "V2")
        self.assertIn("đang cũ hơn nhánh chung", self.message("T-902", "V2", "S3"))
        self.assertNotIn("đang cũ hơn nhánh chung", self.message("T-902", "V2", "S2"))

    def test_kiem_do_thi_ghi_dung_ma_thoat(self):
        self.write(self.repo / "tasks" / "T-901.md", task_file("T-901", "tim", "exit 3"))
        self.git("commit", "-qam", "đề")
        self.h("mo", "T-901")
        out = self.h("dong", "T-901")
        self.assertIn("mã thoát 3", out)
        self.assertIn("không có bundle", out)

    def test_mo_sau_dong_thi_nhanh_con_theo_ban_moi(self):
        self.h("mo", "T-901")
        self.work(self.repo, "T-901", "a")
        self.h("dong", "T-901")
        self.h("mo", "T-901")
        tip = self.git("rev-parse", "task/T-901-thu")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.tmp / "wt-T-901" / "s6"), tip)
        self.h("dong", "T-901")


class RefuseTest(Base):
    def test_khong_goi_lai_vong_da_qua_va_khong_dung_vao_ma_dang_mo(self):
        self.h("mo", "T-901")
        self.step("T-901", rnd("tim", "V0"))
        self.assertIn("gọi lại sẽ đè bài", self.h("goi", "T-901", "V0", code=1))
        self.h("dong", "T-901")
        self.assertIn("không phải mã đang mở", self.h("goi", "T-901", "V0c", code=1))
        self.h("mo", "T-902")
        self.assertIn("đang mở T-902", self.h("dong", "T-901", code=1))
        self.assertEqual(self.git("branch", "--show-current"), "task/T-902-thu")

    def test_commit_tren_head_roi_khong_bi_bo_roi(self):
        self.h("mo", "T-901")
        s1 = self.tmp / "wt-T-901" / "s1"
        self.git("checkout", "-q", "--detach", cwd=s1)
        self.work(s1, "T-901", "roi")
        sha = self.git("rev-parse", "HEAD", cwd=s1)
        self.assertIn("HEAD rời", self.h("goi", "T-901", "V0", code=1))
        self.assertIn(f"giữ lại {s1}", self.h("dong", "T-901"))
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=s1), sha)


class BackupTest(Base):
    def fresh(self, name="may-moi"):
        fresh = self.tmp / name / "repo"
        self.git("clone", "-q", "--single-branch", "--branch", "main", "--no-local", self.repo, fresh)
        return fresh

    def upload(self, out):
        line = re.search(r"^Tải lên Drive, thư mục dang-lam: (.+)$", out, re.M)
        self.assertIsNotNone(line, out)
        path = pathlib.Path(line[1])
        self.assertTrue(path.is_file(), path)
        return path

    def test_progress_beats_local_time_for_upload_cleanup_and_restore(self):
        ma = CODES["hinh"]
        v0, v0c, v1 = flow("hinh")[:3]
        self.env["TZ"] = "Asia/Ho_Chi_Minh"
        self.h("mo", ma)
        self.h("tiep", ma)
        self.play(ma, v0)
        saved = self.upload(self.h("tiep", ma))
        # Tên kiểu cũ, đi trước đồng hồ máy sau. Đủ ba bản để buộc dọn.
        for n in range(3):
            shutil.copy(saved, saved.with_name(f"{ma}-20990101-112103-69267262{n}.tar.gz"))
        saved.unlink()
        self.env["TZ"] = "UTC"
        fresh = self.fresh()
        self.h("phuc-hoi", ma, repo=fresh)
        self.h("tiep", ma, repo=fresh)
        self.play(ma, v0c, repo=fresh)
        current = self.upload(self.h("tiep", ma, repo=fresh))
        self.assertNotIn("20990101", current.name)
        self.assertEqual(len(list(current.parent.glob("*.tar.gz"))), 3)
        third = self.fresh("may-ba")
        self.assertIn(str(current), self.h("phuc-hoi", ma, repo=third))
        self.assertTrue(self.h("tiep", ma, repo=third).startswith(f"GỬI · vòng {v1.ten} "))

    def test_legacy_name_more_submissions_and_utc(self):
        ma, r = CODES["tim"], flow("tim")[0]
        self.env["TZ"] = "Asia/Ho_Chi_Minh"
        self.h("mo", ma)
        self.h("tiep", ma)
        empty = pathlib.Path(self.h("luu", ma).strip())
        empty.rename(empty.with_name(f"{ma}-20990101-112103-692672628.tar.gz"))
        self.write(self.board(ma) / r.ten / "S1.md", self.report(r, "S1", ma))
        fmt = "%Y%m%d-%H%M%S"
        start = time.strftime(fmt, time.gmtime())
        saved = pathlib.Path(self.h("luu", ma).strip())
        stamp = saved.name.removeprefix(ma + "-")[:15]
        self.assertLessEqual(start, stamp)
        self.assertLessEqual(stamp, time.strftime(fmt, time.gmtime()))
        legacy = saved.rename(saved.with_name(f"{ma}-20260101-112103-692672628.tar.gz"))
        # Tạo thêm bản mới hơn nhưng ít bài hơn để tách tiến độ khỏi giờ cất trong tar.
        (self.board(ma) / r.ten / "S1.md").unlink()
        self.h("luu", ma)
        self.h("luu", ma)
        fresh = self.fresh()
        self.assertIn(str(legacy), self.h("phuc-hoi", ma, repo=fresh))
        self.h("soat", ma, r.ten, "S1", repo=fresh)

    def test_resume_only_missing_or_failed_roles(self):
        ma = CODES["hinh"]
        r = rnd("hinh", "V1")
        self.h("mo", ma)
        self.h("goi", ma, r.ten, "--ep")
        wt, branch, path = self.places(self.message(ma, r.ten, "S1"))
        self.work(wt, ma, "S1")
        sha = self.git("rev-parse", branch)
        original = self.report(r, "S1", ma, {"nhan": "→ S2: DẤU CŨ"})
        self.write(path, original)
        # S2 đủ chữ nhưng thiếu commit, S3 chỉ có bài dở, S4–S6 chưa nộp.
        self.write(path.with_name("S2.md"), self.report(r, "S2", ma))
        self.write(path.with_name("S3.md"), "dở")
        self.h("luu", ma)
        fresh = self.fresh()
        self.h("phuc-hoi", ma, repo=fresh)
        out = self.h("tiep", ma, repo=fresh)
        self.assertIn("· 5 con", out.splitlines()[0])
        self.assertEqual(re.findall(r"^(S\d) · đầy đủ: ", out, re.M), list(ROLES[1:]))
        for role in ROLES:
            self.assertIn(str(fresh), self.message(ma, r.ten, role, fresh))
        self.h("soat", ma, r.ten, "S1", repo=fresh)
        self.play(ma, r, repo=fresh)
        self.assertEqual(self.git("rev-parse", branch, cwd=fresh), sha)
        self.assertEqual((self.board(ma, fresh) / r.ten / "S1.md").read_text(), original)
        self.assertIn("✅ V1 ", self.h("tiep", ma, repo=fresh))

    def test_resume_ready_round_grades_immediately(self):
        ma, r = CODES["tim"], flow("tim")[0]
        self.h("mo", ma)
        self.h("tiep", ma)
        self.play(ma, r)
        self.h("luu", ma)
        fresh = self.fresh()
        self.h("phuc-hoi", ma, repo=fresh)
        out = self.h("tiep", ma, repo=fresh)
        self.assertTrue(out.startswith(f"GỬI · vòng {after('tim', r).ten} "), out)
        self.assertIn(f"✅ {r.ten} ", out)

    def test_browser_renames(self):
        ma = CODES["tim"]
        self.h("mo", ma)
        old = pathlib.Path(self.h("luu", ma).strip())
        self.h("goi", ma, "V0")
        current = pathlib.Path(self.h("luu", ma).strip())
        stem = current.name.removesuffix(".tar.gz")
        for i, suffix in enumerate((" (1).tar.gz", ".tar (1).gz", ".tar.gz (1)")):
            with self.subTest(suffix=suffix):
                current = current.rename(current.with_name(stem + suffix))
                out = self.h("phuc-hoi", ma, repo=self.fresh(str(i)))
                self.assertIn(str(current), out)
                self.assertNotIn(str(old), out)

    def test_corrupt_archives_fall_back_before_restore(self):
        ma = CODES["tim"]
        self.h("mo", ma)
        good = pathlib.Path(self.h("luu", ma).strip())
        self.h("goi", ma, "V0")
        latest = pathlib.Path(self.h("luu", ma).strip())
        data = latest.read_bytes()
        legacy = latest.with_name(f"{ma}-20260101-112103-692672628.tar.gz")
        # Đổi giờ trong tiêu đề gzip không làm sai CRC của phần giải nén.
        latest.write_bytes(data[:4] + bytes([data[4] ^ 1]) + data[5:])
        for i, damaged in enumerate((data[:len(data)//2], data[:-8],
                                     data[:-8] + bytes([data[-8] ^ 1]) + data[-7:])):
            with self.subTest(case=i):
                legacy.write_bytes(damaged)
                fresh = self.fresh(str(i))
                out = self.h("phuc-hoi", ma, repo=fresh)
                self.assertIn(f"phục hồi từ {good}", out)
                self.assertIn("CẢNH BÁO", out)
                self.assertIn(legacy.name, out)
                self.assertIn(latest.name, out)
                self.assertIn("SHA-256", out)
                self.assertFalse((self.board(ma, fresh) / "vong").exists())
        good.unlink()
        fresh = self.fresh()
        out = self.h("phuc-hoi", ma, repo=fresh, code=1)
        self.assertIn("LỖI", out)
        self.assertIn(legacy.name, out)
        self.assertNotIn("Traceback", out)
        self.assertFalse(self.board(ma, fresh).exists())

    def test_first_and_final_uploads(self):
        ma = CODES["tim"]
        first, last = flow("tim")[0], flow("tim")[-1]
        self.h("mo", ma)
        start = self.h("tiep", ma)
        with self.subTest(step="GỬI"):
            with tarfile.open(self.upload(start)) as tar:
                self.assertIn(f"bang/vong/{first.ten}.json", tar.getnames())
        self.h("goi", ma, last.ten, "--ep")
        self.play(ma, last)
        for attempt in range(3):
            out = self.h("tiep", ma)
            self.assertTrue(out.startswith("XONG"), out)
            saved = self.upload(out)
            with tarfile.open(saved) as tar:
                self.assertIn(f"✅ {last.ten} ", tar.extractfile("bang/TIEN_DO.md").read().decode())
            if attempt == 1:
                saved.unlink()  # còn bản V0, không được in nhầm nó khi chạy lại XONG

    def test_luu_xoa_bang_chung_va_nhanh_roi_phuc_hoi(self):
        self.h("mo", "T-901")
        self.step("T-901", rnd("tim", "V0"))  # cổng qua là tự cất
        self.assertEqual(len(list((self.tmp / "luu").glob("T-901-*.tar.gz"))), 1)
        s4 = self.tmp / "wt-T-901" / "s4"
        self.work(s4, "T-901", "rieng")
        sha = self.git("rev-parse", "HEAD", cwd=s4)
        for _ in range(4):
            self.h("luu", "T-901")
        self.assertEqual(len(list((self.tmp / "luu").iterdir())), 3)
        self.assertIn("không phục hồi đè", self.h("phuc-hoi", "T-901", code=1))
        # Máy dọn mất cả repo làm việc: giải nén lại repo chụp rồi phục hồi.
        fresh = self.tmp / "may-moi" / "repo"
        self.git("clone", "-q", "--single-branch", "--branch", "main", "--no-local", self.repo, fresh)
        out = self.h("phuc-hoi", "T-901", repo=fresh)
        self.assertIn("Đã mở T-901", out)
        self.assertEqual(self.git("rev-parse", "task/T-901-thu--s4", cwd=fresh), sha)
        self.assertIn("V0 · Hiểu đề từ sáu phía · đã qua", self.h("vong", "T-901", repo=fresh))
        self.assertFalse((fresh / "bundles").exists())
        self.assertEqual(self.git("status", "--porcelain", cwd=fresh), "")


    def test_chat_moi_o_may_khac_noi_tiep_giua_vong(self):
        """Đoạn chat cũ hết trí nhớ khi vòng V0c đang mở: máy mới chỉ có gói zip và bản cất."""
        self.h("mo", "T-901")
        self.h("tiep", "T-901")
        self.play("T-901", rnd("tim", "V0"))
        out = self.h("tiep", "T-901")
        saved = re.search(r"Tải lên Drive, thư mục dang-lam: (\S+)", out)[1]
        self.assertTrue(pathlib.Path(saved).is_file())
        self.h("luu", "T-901")  # cất thêm lúc vòng đang mở
        fresh = self.tmp / "may-moi" / "cho-khac"
        self.git("clone", "-q", "--single-branch", "--branch", "main", "--no-local", self.repo, fresh)
        self.h("phuc-hoi", "T-901", repo=fresh)
        out = self.h("tiep", "T-901", repo=fresh)
        self.assertTrue(out.startswith("GỬI · vòng V0c "), out)
        text = self.message("T-901", "V0c", "S1", fresh)
        self.assertIn(str(fresh), text)
        self.assertNotIn(f"{self.repo}/", text)
        self.play("T-901", rnd("tim", "V0c"), repo=fresh)
        self.assertTrue(self.h("tiep", "T-901", repo=fresh).startswith("GỬI · vòng V1 "))


class EnvTest(Base):
    def shell(self, script, **popen):
        env = self.repo / "_trao-doi" / "moi-truong.sh"
        return subprocess.Popen(["bash", "-c", f'source "{env}"; {script}'], cwd=self.tmp, env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **popen)

    def test_giu_doi_so_va_khong_lam_chet_shell(self):
        self.env.update(HTTPS_PROXY="http://ai:mat@127.0.0.1:8443")
        self.h("mo", "T-901")
        out, err = self.shell("""chay_nang printf '[%s]' 'a b' '(1+2)' '$HOME'; echo; chay_nang false; echo sau $?
                                 false; echo "$GRADLE_OPTS" """).communicate(timeout=20)
        self.assertEqual(out.split("\n")[:2], ["[a b][(1+2)][$HOME]", "sau 1"], err)
        self.assertIn("-Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=8443", out)
        self.assertNotIn("ai:mat", (self.repo / "_trao-doi" / "moi-truong.sh").read_text())

    def test_xep_hang_va_nha_khoa_khi_bi_giet(self):
        self.h("mo", "T-901")
        log = self.tmp / "log"
        job = f"chay_nang bash -c 'echo vao >>{log}; sleep 0.3; echo ra >>{log}'"
        for process in [self.shell(job), self.shell(job)]:
            process.communicate(timeout=20)
        self.assertEqual(log.read_text().split(), ["vao", "ra", "vao", "ra"])
        held = self.tmp / "giu"
        holder = self.shell(f"chay_nang bash -c 'touch {held}; sleep 60'", start_new_session=True)
        deadline = time.time() + 10
        while not held.exists() and time.time() < deadline:
            time.sleep(0.02)
        os.killpg(holder.pid, signal.SIGKILL)
        holder.communicate(timeout=10)
        out, _ = self.shell("chay_nang echo duoc").communicate(timeout=10)
        self.assertEqual(out.strip(), "duoc")


class EndToEndTest(Base):
    def test_goi_giai_nen_lam_dong_va_nhan_ca_hai(self):
        packed = self.run_(["bash", "ops/goi_dot.sh", "dot-1", "T-013", "T-012"]).stdout
        self.assertIn("ĐIỀU PHỐI CỦA dot-1", packed)
        machine = self.tmp / "may" / "o"
        machine.mkdir(parents=True)
        self.run_(["unzip", "-q", self.repo / "_trao-doi/di/dot-1_T-013_T-012.zip"], machine)
        self.run_(["sha256sum", "--quiet", "-c", "SHA256SUMS"], machine)
        dot = machine / "repo"
        for ma, luong in (("T-013", "tim"), ("T-012", "viet")):
            self.h("mo", ma, repo=dot)
            self.follow(ma, luong, repo=dot)
            self.assertIn("mã thoát", self.h("dong", ma, repo=dot))
        for ma in ("T-013", "T-012"):
            pack = dot / "_trao-doi" / "tra" / f"{ma}.bundle"
            digest = hashlib.sha256(pack.read_bytes()).hexdigest()
            out = self.run_(["bash", "ops/nhan_dot.sh", ma, "dot-1", pack, digest]).stdout
            self.assertIn("worktree:", out)
            received = self.tmp / f"dot-nhan-{ma}-dot-1"
            self.assertTrue((received / "tasks" / "ket-qua" / f"{ma}.md").exists())


if __name__ == "__main__":
    unittest.main()
