"""Chạy goi_dot.sh và nhan_dot.sh thật, trên repo git thật trong thư mục tạm, có giả làm Dot.

Chuỗi giống khóa luôn được ghép lúc chạy, vì chính file này cũng nằm trong gói gửi Dot.
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
import zipfile


ROOT = pathlib.Path(__file__).resolve().parents[2]
GOI = ROOT / "ops" / "goi_dot.sh"
NHAN = ROOT / "ops" / "nhan_dot.sh"
REFS = ".agents/skills/goi-dot/references"
BRANCH = {"T-012": "task/T-012-test", "T-018": "task/T-018-test"}


def de(write_set, branch, check="make check"):
    front = f'---\nluong_dot: viet\nwrite_set: {write_set}\nnhanh: {branch}\ncheck: "{check}"\n---\n'
    return front + "Đề thử.\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="phoneagent-dot-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        home = self.tmp / "home"
        home.mkdir()
        # Bỏ mọi GIT_* thừa hưởng: chạy trong hook thì GIT_DIR trỏ vào repo thật.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "XDG_CONFIG"))}
        self.env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM="1")
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.identity(self.repo)
        self.write(".gitignore", "_trao-doi/\n*.bundle\n*.log\n")
        self.write(".dotbo", "# che\nSTATE.md\n")
        self.write("STATE.md", "chuyện nội bộ\n")
        self.write("allowed.txt", "cũ\n")
        self.write("protected.txt", "1\n2\n3\n4\n5\n")
        self.write("tasks/T-012.md", de('["allowed.txt", "dir/"]', BRANCH["T-012"]))
        self.write("tasks/T-018.md", de('["dir/"]', BRANCH["T-018"]))
        (self.repo / "ops").mkdir()
        shutil.copy(ROOT / "ops" / "dot_harness.py", self.repo / "ops" / "dot_harness.py")
        shutil.copytree(ROOT / REFS, self.repo / REFS)
        self.commit("nền")
        self.git("branch", "gom/nen")

    def run_(self, args, cwd, check=True, data=None):
        result = subprocess.run(
            [str(a) for a in args], cwd=cwd, env=self.env, input=data,
            capture_output=True, text=not isinstance(data, bytes),
        )
        if check:
            self.assertEqual(result.returncode, 0, f"{args}\n{result.stdout}\n{result.stderr}")
        return result

    def git(self, *args, cwd=None, **kw):
        return self.run_(["git", *args], cwd or self.repo, **kw).stdout.strip()

    def identity(self, repo):
        self.git("config", "user.name", "Thử", cwd=repo)
        self.git("config", "user.email", "thu@test.invalid", cwd=repo)

    def write(self, path, content, repo=None):
        target = (repo or self.repo) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def commit(self, message="thêm", repo=None):
        self.git("add", "-A", cwd=repo)
        self.git("commit", "-qm", message, cwd=repo)

    def pack(self, *tasks, dot="dot-1", check=True):
        return self.run_(["bash", GOI, dot, *(tasks or ["T-012"])], self.repo, check=check)

    def unpack(self, name="dot-1_T-012"):
        """Làm như Dot: giải nén vào thư mục trống rồi kiểm SHA256SUMS."""
        into = pathlib.Path(tempfile.mkdtemp(prefix="may-dot-", dir=self.tmp))
        self.run_(["unzip", "-q", self.repo / "_trao-doi" / "di" / f"{name}.zip"], into)
        self.run_(["sha256sum", "--quiet", "-c", "SHA256SUMS"], into)
        self.identity(into / "repo")
        return into / "repo"

    def bundle(self, dot_repo, task="T-012"):
        root = self.git("rev-list", "--max-parents=0", "HEAD", cwd=dot_repo)
        path = pathlib.Path(tempfile.mkdtemp(dir=self.tmp)) / f"{task}.bundle"
        self.git("bundle", "create", path, f"{root}..{BRANCH[task]}", cwd=dot_repo)
        return path

    def deliver(self, change, task="T-012", name=None):
        """Gói (nếu chưa), giả Dot làm trên nhánh của đề, trả bundle."""
        name = name or f"dot-1_{task}"
        if not (self.repo / "_trao-doi" / "di" / f"{name}.zip").exists():
            self.pack(task)
        dot_repo = self.unpack(name)
        self.git("checkout", "-qb", BRANCH[task], cwd=dot_repo)
        change(dot_repo)
        self.git("add", "-A", cwd=dot_repo)
        self.git("commit", "-qm", "Dot làm xong", cwd=dot_repo)
        return self.bundle(dot_repo, task)

    def receive(self, bundle, *extra, task="T-012", cwd=None):
        return self.run_(["bash", NHAN, task, "dot-1", bundle, *extra], cwd or self.repo, check=False)

    def work(self, task="T-012"):
        return self.tmp / f"dot-nhan-{task}-dot-1"

    def refs(self):
        return self.git("rev-parse", "main", "gom/nen")


class GoiTest(Base):
    def test_mot_commit_khong_lich_su_khong_file_bi_che(self):
        self.write("tam.txt", "nội dung đã xóa từ lâu\n")
        self.commit()
        (self.repo / "tam.txt").unlink()
        self.commit("xóa")
        head = self.git("rev-parse", "HEAD")
        self.assertIn(head, self.pack().stdout)
        self.assertEqual((self.repo / "_trao-doi/di/dot-1_T-012.goc").read_text().strip(), head)
        with zipfile.ZipFile(self.repo / "_trao-doi/di/dot-1_T-012.zip") as zf:
            names = set(zf.namelist())
        self.assertIn("SHA256SUMS", names)
        self.assertNotIn("repo/STATE.md", names)
        self.assertNotIn("repo/.dotbo", names)
        dot_repo = self.unpack()
        self.assertEqual(self.git("rev-list", "--all", "--count", cwd=dot_repo), "1")
        objects = self.git("cat-file", "--batch-all-objects", "--batch", cwd=dot_repo, data=b"")
        self.assertNotIn("đã xóa từ lâu".encode(), objects)
        self.assertNotIn("chuyện nội bộ".encode(), objects)

    def test_prompt_ghep_tu_harness_va_giu_thu_tu(self):
        out = self.pack("T-018", "T-012", dot="dot-2").stdout
        prompt = out.split("\n----------\n")[1]
        self.assertIn("ĐIỀU PHỐI CỦA dot-2", prompt)
        self.assertLess(prompt.index("T-018 ("), prompt.index("T-012 ("))
        self.assertNotIn("{{", prompt)
        self.assertTrue((self.repo / "_trao-doi/di/dot-2_T-018_T-012.zip").exists())

    def test_cung_dot_goi_lan_hai_duoc_nhung_khong_de_len_goi_cu(self):
        self.pack("T-012")
        self.pack("T-018")
        again = self.pack("T-012", check=False)
        self.assertEqual(again.returncode, 1)
        self.assertIn("đã có gói", again.stderr)

    def test_ten_dot_sai(self):
        for dot in ("dot-5", "Dot-1", "../dot-1"):
            result = self.pack(dot=dot, check=False)
            self.assertEqual(result.returncode, 1, dot)
            self.assertIn("tên Dot", result.stderr)

    def test_de_chua_commit(self):
        self.write("tasks/T-012.md", de('["x"]', "task/x"))
        self.assertIn("đề chưa commit", self.pack(check=False).stderr)
        self.write("tasks/T-099.md", de('["x"]', "task/x"))
        self.assertIn("đề chưa commit", self.pack("T-099", check=False).stderr)

    def test_thieu_luong_dot_thi_tu_choi_va_khong_de_lai_gi(self):
        for text in (de('["x"]', "task/x").replace("luong_dot: viet\n", ""),
                     de('["x"]', "task/x").replace("luong_dot: viet", "luong_dot: khac")):
            self.write("tasks/T-012.md", text)
            self.commit()
            result = self.pack(check=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn("thiếu luong_dot", result.stderr)
            self.assertFalse((self.repo / "_trao-doi").exists())

    def test_dotbo_ghi_sai(self):
        self.write(".dotbo", "không-tồn-tại.txt\n")
        self.commit()
        result = self.pack(check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn(".dotbo ghi sai", result.stderr)

    def test_dotbo_thu_muc_va_mau(self):
        for path in ("priv/a/kin.txt", "kho1/b.txt", "ghi chú riêng.md"):
            self.write(path, "kín\n")
        self.write(".dotbo", "STATE.md\npriv/\nkho*\nghi chú riêng.md  # ghi chú\n")
        self.commit()
        self.pack()
        dot_repo = self.unpack()
        for path in ("priv", "kho1", "ghi chú riêng.md", "STATE.md", ".dotbo"):
            self.assertFalse((dot_repo / path).exists(), path)

    def test_giu_lien_ket_va_file_khop_gitignore(self):
        self.write("skills/a/SKILL.md", "kỹ năng\n")
        (self.repo / "lien-ket").symlink_to("skills")
        self.write("ep.log", "đã git add -f\n")
        self.git("add", "-f", "ep.log")
        self.commit()
        self.pack()
        dot_repo = self.unpack()
        self.assertTrue((dot_repo / "lien-ket").is_symlink())
        self.assertTrue((dot_repo / "ep.log").exists())
        self.assertEqual(self.git("status", "--porcelain", cwd=dot_repo), "")

    def test_thu_giong_khoa_bi_chan_va_khong_in_gia_tri(self):
        value = "gia-tri-" + "gia-12345"
        samples = {
            "thường": "api_" + "key = " + value,
            "HOA": "API_" + "KEY=" + value,
            "mật khẩu HOA": "PASS" + "WORD: " + value,
            "json": '{"access_' + 'token": "' + value + '"}',
            "khóa riêng": "-----BEGIN OPENSSH " + "PRIVATE KEY-----",
            "aws": "AK" + "IA" + "A" * 16,
            "github": "gh" + "p_" + "a" * 36,
            "sk": "s" + "k-ant-" + "a1_" * 10,
        }
        for label, sample in samples.items():
            with self.subTest(label):
                self.write("cau-hinh.txt", "dòng một\n" + sample + "\n")
                self.commit(label)
                result = self.pack(check=False)
                self.assertEqual(result.returncode, 1)
                self.assertIn("giống khóa ở cau-hinh.txt:2", result.stderr)
                self.assertNotIn(value, result.stdout + result.stderr)
                self.assertFalse((self.repo / "_trao-doi/di/dot-1_T-012.zip").exists())

    def test_khai_bao_kieu_kotlin_va_gan_rong_khong_bi_chan(self):
        key, word = "api" + "Key", "pass" + "word"
        lines = [f"val {key}: String", f"data class A(val {key}: String, val x: Int)",
                 f"fun f({word}: String?) {{}}", f'val {key}: String = ""', f'{word} = ""', f"{word} = ''",
                 f"var {word}: CharArray? = null", f"val {key}: Flow<String>", f'if ({word} == "") return',
                 f'val {key} = ""  // chưa có', f"{word}: String // nhập sau"]
        self.write("A.kt", "\n".join(lines) + "\n")
        self.commit()
        self.pack()

    def test_cho_khop_vo_hai_khong_che_cho_sau(self):
        key, value = "api" + "Key", "gia-tri-" + "gia-12345"
        leaks = [f'val x = "s{"k-proj-"}{"A" * 24}"', f'val {key}: String = "{value}"', f'{key} = "{value}"',
                 f'{key} = "" + "{value}"', f"{key}: StringXyz", f'{key} = """{value}"""']
        for leak in leaks:
            with self.subTest(leak[:12]):
                self.write("Leak.kt", f'val {key}: String\n{key} = ""\n{leak}\n')
                self.commit(leak)
                result = self.pack(check=False)
                self.assertEqual(result.returncode, 1)
                self.assertIn("giống khóa ở Leak.kt:3", result.stderr)
                self.assertNotIn(value, result.stdout + result.stderr)

    def test_ten_class_va_chu_mo_ta_khong_bi_coi_la_khoa(self):
        self.write("web.css", ".sk" + "-circle-fading-dot-loading {}\nkhai báo `secretAccessKey` kiểu String\n")
        self.commit()
        self.pack()

    def test_khoa_trong_file_bi_che_khong_chan(self):
        self.write("STATE.md", "PASS" + "WORD=" + "chi-o-may-chu\n")
        self.commit()
        self.pack()

    @unittest.skipUnless((ROOT / ".dotbo").exists(), "bản chụp cho Dot không có .dotbo")
    def test_goi_duoc_chinh_repo_nay(self):
        real = self.tmp / "that"
        real.mkdir()
        listed = self.git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=ROOT)
        for path in filter(None, listed.split("\0")):
            if not os.path.lexists(ROOT / path):
                continue
            (real / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / path, real / path, follow_symlinks=False)
        self.git("init", "-q", "-b", "main", cwd=real)
        self.identity(real)
        self.git("add", "-A", "-f", cwd=real)
        self.git("commit", "-qm", "chụp", cwd=real)
        self.repo = real
        self.pack("T-012", "T-013")
        self.assertEqual(self.git("status", "--porcelain", cwd=self.unpack("dot-1_T-012_T-013")), "")


class NhanTest(Base):
    def change_allowed(self, repo):
        self.write("allowed.txt", "mới\n", repo)

    def assert_rejected(self, result, *needles):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for needle in needles:
            self.assertIn(needle, result.stderr)
        self.assertFalse(self.work().exists(), "bài bị từ chối mà vẫn có worktree nhận")
        self.assertEqual(self.git("branch", "--list", "task/T-012*"), "")

    def test_nhan_dung_bang_duong_dan_tuong_doi_va_khong_dong_main_gom(self):
        bundle = self.deliver(self.change_allowed)
        back = self.repo / "_trao-doi" / "ve"
        back.mkdir(parents=True)
        shutil.copy(bundle, back / "T-012.bundle")
        sha = self.run_(["sha256sum", bundle], self.tmp).stdout.split()[0]
        before = self.refs()
        base = self.git("rev-parse", "HEAD")
        result = self.receive("_trao-doi/ve/T-012.bundle", sha.upper())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"worktree: {self.work()}\n", result.stdout)
        self.assertRegex(result.stdout, r"allowed\.txt\s+\|")
        self.assertEqual((self.work() / "allowed.txt").read_text(), "mới\n")
        self.assertEqual((self.work() / "STATE.md").read_text(), "chuyện nội bộ\n")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.work()), base)
        self.assertEqual(self.git("branch", "--show-current", cwd=self.work()), BRANCH["T-012"])
        self.assertEqual(self.refs(), before)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_duong_dan_tuong_doi_tu_thu_muc_con(self):
        bundle = self.deliver(self.change_allowed)
        sub = self.repo / "tasks"
        result = self.receive(os.path.relpath(bundle, sub), cwd=sub)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_nen_va_de_la_cua_luc_giao_du_main_da_tien(self):
        bundle = self.deliver(self.change_allowed)
        base = self.git("rev-parse", "HEAD")
        self.write("allowed.txt", "main đã đổi\n")
        self.write("tasks/T-012.md", de('["khac.txt"]', "task/khac"))
        self.commit("main tiến")
        before = self.refs()
        result = self.receive(bundle)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.work()), base)
        self.assertEqual(self.refs(), before)

    def test_nhi_phan_quyen_chay_ten_tieng_viet_va_xoa_file(self):
        blob = b"\x89PNG\r\n\x1a\n\x00\xff  \r\n" * 100

        def change(repo):
            (repo / "dir").mkdir()
            (repo / "dir" / "ảnh mẫu.png").write_bytes(blob)
            self.write("dir/chạy thử.sh", "#!/bin/sh\necho x  \n", repo)
            (repo / "dir" / "chạy thử.sh").chmod(0o755)
            (repo / "allowed.txt").unlink()
            self.write("dir/a..b.txt", "tên có hai chấm là hợp lệ\n", repo)

        result = self.receive(self.deliver(change))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ảnh mẫu.png", result.stdout)
        self.assertEqual((self.work() / "dir" / "ảnh mẫu.png").read_bytes(), blob)
        self.assertTrue(os.access(self.work() / "dir" / "chạy thử.sh", os.X_OK))
        self.assertFalse((self.work() / "allowed.txt").exists())

    def test_hai_viec_trong_mot_goi_nhan_rieng(self):
        self.pack("T-012", "T-018")
        name = "dot-1_T-012_T-018"
        first = self.deliver(self.change_allowed, name=name)
        second = self.deliver(lambda r: self.write("dir/b.txt", "b\n", r), task="T-018", name=name)
        self.assertEqual(self.receive(first).returncode, 0)
        result = self.receive(second, task="T-018")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.work("T-018") / "dir" / "b.txt").read_text(), "b\n")

    def test_chon_dung_goi_khi_cung_ma_duoc_goi_hai_lan(self):
        self.pack("T-012")
        self.write("moi.txt", "nền mới\n")
        self.commit()
        newer = self.git("rev-parse", "HEAD")
        self.pack("T-012", "T-018")
        result = self.receive(self.deliver(self.change_allowed, name="dot-1_T-012_T-018"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.work()), newer)

    def test_de_khong_co_check_thi_in_nghiem_thu_chu_khong_doan(self):
        self.write("tasks/T-012.md", de('["allowed.txt"]', BRANCH["T-012"]).replace(
            'check: "make check"', 'acceptance: "./gradlew test xanh"'))
        self.commit()
        result = self.receive(self.deliver(self.change_allowed))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("nghiệm thu: ./gradlew test xanh", result.stdout)
        self.assertNotIn("make check", result.stdout)

    def test_sha_sai(self):
        self.assert_rejected(self.receive(self.deliver(self.change_allowed), "0" * 64), "SHA-256")

    def test_bundle_hong_hoac_cut(self):
        good = self.deliver(self.change_allowed)
        for label, data in (("rác", b"khong phai bundle\n"), ("cụt", good.read_bytes()[:-40])):
            with self.subTest(label):
                broken = self.tmp / "hong.bundle"
                broken.write_bytes(data)
                self.assert_rejected(self.receive(broken), "bundle verify")

    def test_file_ngoai_write_set_giu_ban_de_xem_va_ban_sua_nhan_duoc(self):
        before = self.refs()
        bad = self.deliver(lambda r: self.write("ngoai.txt", "x\n", r))
        result = self.receive(bad)
        self.assert_rejected(result, "file ngoài write_set: ngoai.txt")
        view, = self.tmp.glob("dot-loi-T-012-dot-1-*")
        self.assertIn(str(view), result.stderr)
        self.assertIn("ngoai.txt", (view / "_trao-doi" / "bi-tu-choi.diff").read_text())
        self.assertFalse((view / "ngoai.txt").exists())
        self.assertEqual(self.refs(), before)
        self.assert_rejected(self.receive(bad), "write_set")  # gọi lần hai vẫn y vậy
        fixed = self.receive(self.deliver(self.change_allowed))
        self.assertEqual(fixed.returncode, 0, fixed.stderr)

    def test_doi_ten_file_ngoai_vao_trong_write_set(self):
        def change(repo):
            (repo / "dir").mkdir()
            self.git("mv", "protected.txt", "dir/x.txt", cwd=repo)

        self.assert_rejected(self.receive(self.deliver(change)), "ngoài write_set: protected.txt")

    def literal_tree(self, dot_repo, entries):
        raw = b"".join(mode + b" " + name + b"\0" + bytes.fromhex(sha) for mode, name, sha in entries)
        out = self.run_(["git", "hash-object", "-t", "tree", "-w", "--literally", "--stdin"], dot_repo, data=raw)
        return out.stdout.decode().strip()

    def deliver_raw_tree(self, folder):
        """Bundle có đường dẫn mà git bình thường không cho tạo, như ../evil hay .git/evil."""
        self.pack()
        dot_repo = self.unpack()
        blob = self.git("hash-object", "-w", "allowed.txt", cwd=dot_repo)
        inner = self.literal_tree(dot_repo, [(b"100644", b"evil", blob)])
        entries = [(b"40000", folder, inner)]
        for line in self.git("ls-tree", "HEAD", cwd=dot_repo).splitlines():
            meta, name = line.split("\t", 1)
            mode, _, sha = meta.split()
            entries.append((mode.lstrip("0").encode(), name.encode(), sha))
        entries.sort(key=lambda e: e[1] + (b"/" if e[0] == b"40000" else b""))
        tree = self.literal_tree(dot_repo, entries)
        commit = self.git("commit-tree", tree, "-p", "HEAD", "-m", "xấu", cwd=dot_repo)
        self.git("update-ref", f"refs/heads/{BRANCH['T-012']}", commit, cwd=dot_repo)
        return self.bundle(dot_repo)

    def test_duong_dan_cham_cham(self):
        self.assert_rejected(self.receive(self.deliver_raw_tree(b"..")), "../evil")
        self.assertFalse((self.tmp / "evil").exists())

    def test_file_trong_dot_git(self):
        self.assert_rejected(self.receive(self.deliver_raw_tree(b".git")), ".git/evil")

    def test_file_trong_ops_hooks(self):
        bundle = self.deliver(lambda r: self.write("ops/hooks/pre-commit", "#!/bin/sh\n", r))
        self.assert_rejected(self.receive(bundle), "vùng cấm", "ops/hooks/pre-commit")

    def test_ops_hooks_co_san_khong_chan_bai_hop_le(self):
        self.write("ops/hooks/pre-commit", "#!/bin/sh\n")
        self.commit()
        result = self.receive(self.deliver(self.change_allowed))
        self.assertEqual(result.returncode, 0, result.stderr)

    def links(self, **targets):
        def change(repo):
            (repo / "dir").mkdir(exist_ok=True)
            for name, target in targets.items():
                (repo / "dir" / name).symlink_to(target)

        return change

    def test_lien_ket_tuyet_doi(self):
        bundle = self.deliver(self.links(a="/etc/passwd"))
        self.assert_rejected(self.receive(bundle), "liên kết tượng trưng trỏ ra ngoài: dir/a")

    def test_lien_ket_tuong_doi_ra_ngoai(self):
        bundle = self.deliver(self.links(a="../../ngoai"))
        self.assert_rejected(self.receive(bundle), "liên kết tượng trưng trỏ ra ngoài: dir/a")

    def test_lien_ket_long_nhau(self):
        bundle = self.deliver(self.links(a="..", b="a/.."))
        self.assert_rejected(self.receive(bundle), "liên kết tượng trưng trỏ ra ngoài: dir/b")

    def test_lien_ket_vong_lap(self):
        bundle = self.deliver(self.links(a="b", b="a"))
        self.assert_rejected(self.receive(bundle), "vòng lặp")

    def test_lien_ket_vao_git_va_hooks(self):
        bundle = self.deliver(self.links(a="../.git/config", b="../ops/hooks", c="..", d="c/.GIT"))
        self.assert_rejected(self.receive(bundle), "vùng cấm: dir/a", "vùng cấm: dir/b", "vùng cấm: dir/d")

    def test_lien_ket_moi_lam_lien_ket_cu_thoat_ra_ngoai(self):
        (self.repo / "cu").symlink_to("dir/a/..")  # lúc này dir/a chưa có, còn vô hại
        self.commit()
        bundle = self.deliver(self.links(a=".."))
        self.assert_rejected(self.receive(bundle), "trỏ ra ngoài: cu")

    def test_lien_ket_trong_repo_duoc_nhan_va_lien_ket_xau_co_san_khong_chan(self):
        (self.repo / "san-co").symlink_to("/tmp/khong-phai-cua-bai-nay")
        self.commit()
        result = self.receive(self.deliver(self.links(a="../allowed.txt")))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(os.readlink(self.work() / "dir" / "a"), "../allowed.txt")

    def test_gitlink_bi_chan(self):
        def change(repo):
            head = self.git("rev-parse", "HEAD", cwd=repo)
            (repo / "dir" / "con").mkdir(parents=True)
            self.git("update-index", "--add", "--cacheinfo", f"160000,{head},dir/con", cwd=repo)

        self.assert_rejected(self.receive(self.deliver(change)), "gitlink")

    def test_nhan_hai_lan(self):
        bundle = self.deliver(self.change_allowed)
        self.assertEqual(self.receive(bundle).returncode, 0)
        second = self.receive(bundle)
        self.assertEqual(second.returncode, 1)
        self.assertIn("đã nhận mã này", second.stderr)
        self.assertEqual((self.work() / "allowed.txt").read_text(), "mới\n")

    def test_ma_khong_nam_trong_goi(self):
        bundle = self.deliver(lambda r: self.write("dir/x.txt", "x\n", r), task="T-018")
        self.assert_rejected(self.receive(bundle), "không có gói nào của dot-1 chứa T-012")

    def test_bundle_cua_viec_khac_trong_cung_goi(self):
        self.pack("T-012", "T-018")
        bundle = self.deliver(lambda r: self.write("dir/x.txt", "x\n", r), task="T-018", name="dot-1_T-012_T-018")
        self.assert_rejected(self.receive(bundle), f"đúng một nhánh {BRANCH['T-012']}")

    def test_bundle_khong_dua_tren_goi(self):
        self.pack()
        self.git("checkout", "-qb", BRANCH["T-012"])
        self.write("allowed.txt", "làm trên repo thật\n")
        self.commit()
        bundle = self.tmp / "la.bundle"
        self.git("bundle", "create", bundle, BRANCH["T-012"])
        self.git("checkout", "-q", "main")
        self.git("branch", "-qD", BRANCH["T-012"])
        self.assert_rejected(self.receive(bundle), "không dựa trên repo chụp")

    def test_write_set_nhay_don(self):
        self.write("tasks/T-012.md", de("['allowed.txt', dir/]  # ghi chú", BRANCH["T-012"]))
        self.commit()
        result = self.receive(self.deliver(self.change_allowed))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cau_hinh_git_cua_may_khong_chen_vao_va_ma_trong_bundle_khong_chay(self):
        marker = self.tmp / "da-chay"
        hooks = self.tmp / "hooks"
        self.write("post-checkout", f"#!/bin/sh\ntouch {marker}\n", hooks)
        (hooks / "post-checkout").chmod(0o755)

        def change(repo):
            self.write("dir/.gitattributes", "*.txt filter=bay\n", repo)
            self.write("dir/x.txt", "x  \n", repo)

        bundle = self.deliver(change)
        self.write(
            ".gitconfig",
            f'[diff]\n\tnoprefix = true\n[apply]\n\twhitespace = fix\n[core]\n\thooksPath = {hooks}\n'
            f'[filter "bay"]\n\tclean = "touch {marker}; cat"\n\tsmudge = "touch {marker}; cat"\n',
            self.tmp / "home",
        )
        result = self.receive(bundle)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.work() / "dir" / "x.txt").read_text(), "x  \n")
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
