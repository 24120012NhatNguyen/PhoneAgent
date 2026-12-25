"""Thử Git thật trong kho tạm, không dùng cấu hình hay nhánh của chủ."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

OPS = Path(__file__).resolve().parents[1]
TASK = "tasks/T-123.md"
REVIEW = "tasks/ket-qua/T-123.kiem.md"


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "kho thử"
        self.root.mkdir()
        self.pool = self.root.parent / "các cây"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        PA_WT_DIR=str(self.pool))
        self.git("init", "-q", "-b", "gom/a")
        self.git("config", "user.name", "Chủ")
        self.git("config", "user.email", "test@example.invalid")
        self.put("file", "gốc\n")
        self.put(TASK, "---\nnhanh: task/T-123-thu\n---\n")
        self.base = self.save()
        self.git("branch", "main")

    def call(self, *args, cwd=None, code=0, data=""):
        result = subprocess.run(args, cwd=cwd or self.root, env=self.env, input=data,
                                capture_output=True, text=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        if code:
            self.assertNotIn("Traceback", output)
            self.assertTrue(output.strip())
        return output.strip()

    def git(self, *args, cwd=None):
        return self.call("git", *args, cwd=cwd)

    def put(self, name, text, cwd=None):
        path = (cwd or self.root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def save(self, cwd=None):
        self.git("add", "-A", cwd=cwd)
        tree = self.git("write-tree", cwd=cwd)
        parents = ["-p", "HEAD"] if hasattr(self, "base") else []
        sha = self.git("commit-tree", tree, *parents, "-m", "Bài thử", cwd=cwd)
        self.git("update-ref", "-m", "commit: Bài thử", "HEAD", sha, cwd=cwd)
        return sha

    def worker(self, name="betterapp/thử"):
        path = self.pool / name
        self.git("worktree", "add", "-q", "-b", name, path)
        return path


class Worktrees(Repo):
    def wt(self, *args, **kwargs):
        return self.call(sys.executable, OPS / "wt.py", *args, **kwargs)

    def test_new_check(self):
        self.wt("check", code=1)
        old = self.worker()
        self.put("khác", "a")
        latest = self.save()
        self.assertIn("betterapp/", self.wt("check", cwd=old, code=1))
        path = Path(self.wt("new", "T-123", cwd=old))
        self.assertEqual(path.parent, self.pool)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=path), latest)
        self.put("lạ", "", path)
        self.assertIn("lạ", self.wt("check", cwd=path))
        self.wt("new", "T-123", code=1)

    def test_uncommitted_limit_and_bad_input(self):
        self.wt("new", "", code=1)
        self.wt("new", "T-444", code=1)
        self.put(TASK, "nhanh: task/b")
        self.wt("new", "T-123", code=1)
        self.save()
        for i in range(3):
            self.worker(f"betterapp/{i}")
        self.git("worktree", "add", "-q", "-b", "task/ngoai", self.root.parent / "ngoài")
        self.wt("new", "T-123")

    def test_concurrent_new_respects_limit(self):
        self.put("tasks/T-124.md", "nhanh: task/T-124\n")
        self.save()
        for i in range(3):
            self.worker(f"task/{i}")
        jobs = [subprocess.Popen([sys.executable, OPS / "wt.py", "new", task],
                                 cwd=self.root, env=self.env, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True) for task in ("T-123", "T-124")]
        results = [job.communicate(timeout=15) for job in jobs]
        self.assertEqual(sorted(job.returncode for job in jobs), [0, 1], results)
        self.assertIn("4 worktree", "".join(err for _, err in results))
        self.assertEqual(len(list(self.pool.glob("T-*"))), 1)

    def test_main_fallback(self):
        self.git("branch", "-m", "khac")
        self.put("chỉ ở nhánh khác", "")
        self.save()
        path = Path(self.wt("new", "T-123"))
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=path), self.base)
        self.assertIn("main", self.wt("check", cwd=path))

    def adopt(self, **kwargs):
        return self.wt("adopt", "betterapp/thử", "T-123", "-m", "Lấy bài", **kwargs)

    def review(self, worker, sha):
        self.put(REVIEW, f"---\nverdict: pass\nreviewed: {sha}\n---\n", worker)
        self.save(worker)

    def test_squash_and_gc(self):
        worker = self.worker()
        self.put("file", "sửa", worker)
        self.save(worker)
        self.put("mới", "mới", worker)
        self.review(worker, self.save(worker))
        self.put("độc lập", "giữ")
        parent = self.save()
        self.env["GIT_AUTHOR_NAME"] = "Khác"
        self.adopt()
        self.assertEqual(self.git("log", "-1", "--format=%P|%an|%s"), parent + "|Chủ|Lấy bài")
        self.assertEqual((self.root / "file").read_text(), "sửa")
        self.assertTrue((self.root / "mới").exists())
        self.assertTrue((self.root / "độc lập").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.adopt(code=1)
        self.assertIn("DỌN ĐƯỢC", self.wt("gc"))
        self.assertTrue(worker.exists())
        self.wt("gc", "--apply")
        self.assertFalse(worker.exists())

    def test_review_cannot_be_bypassed(self):
        worker = self.worker()
        self.put("file", "sửa", worker)
        sha = self.save(worker)
        self.adopt(code=1)
        self.review(worker, "a" * 40)
        self.adopt(code=1)
        self.review(worker, sha)
        self.put("sau", "mã mới", worker)
        self.save(worker)
        self.adopt(code=1)
        (worker / "sau").unlink()
        self.save(worker)
        self.adopt(code=1)
        self.put(REVIEW, "---\nverdict: block\nphan_xu: nguoi-viet\n---\n", worker)
        self.save(worker)
        self.adopt(code=1)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)

    def test_current_verdict_and_conflict(self):
        worker = self.worker()
        self.put("file", "a", worker)
        self.put("mới", "mới", worker)
        sha = self.save(worker)
        self.put("file", "b")
        self.review(self.root, sha)
        before = self.git("rev-parse", "HEAD")
        self.assertIn("file", self.adopt(code=1))
        self.assertEqual(before, self.git("rev-parse", "HEAD"))
        self.assertEqual((self.root / "file").read_text(), "b")
        self.assertFalse((self.root / "mới").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_review_allows_only_report_merges(self):
        worker = self.worker()
        reports = self.worker("task/kiem")
        self.put("file", "đã kiểm", worker)
        checked = self.save(worker)
        self.review(reports, checked)
        side = self.git("rev-parse", "HEAD", cwd=reports)
        self.put(REVIEW, (reports / REVIEW).read_text(), worker)

        def combine(first, second):
            self.git("add", "-A", cwd=worker)
            tree = self.git("write-tree", cwd=worker)
            tip = self.git("commit-tree", tree, "-p", first, "-p", second, "-m", "Ghép")
            self.git("update-ref", "HEAD", tip, cwd=worker)
            return tip

        self.put("file", "chèn thêm", worker)
        bad = combine(checked, side)
        self.adopt(code=1)
        self.put("file", "đã kiểm", worker)
        combine(bad, side)
        self.adopt(code=1)
        self.put("file", "gốc\n", worker)
        combine(side, checked)
        self.adopt(code=1)
        self.put("file", "đã kiểm", worker)
        combine(checked, side)
        self.adopt()
        self.assertEqual((self.root / "file").read_text(), "đã kiểm")

    def test_refusal_preserves_local_work(self):
        worker = self.worker()
        self.put("mới", "task", worker)
        self.review(worker, self.save(worker))
        local = self.put("mới", "chưa lưu")
        self.assertIn("mới", self.adopt(code=1))
        self.assertEqual(local.read_text(), "chưa lưu")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_adopt_protects_private_files_in_both_directions(self):
        self.put(".gitignore", "data\nriêng\n")
        head = self.save()
        worker = self.worker()
        for name in ["data", "riêng/mới", "chưa lưu", "khác/mới"]:
            self.put(name, "bài", worker)
            self.git("add", "-f", name, cwd=worker)
        self.review(worker, self.save(worker))
        private = [self.put(name, "của tôi") for name in
                   ["data/quy", "riêng", "chưa lưu/con", "khác"]]
        result = self.adopt(code=1)
        for path in private:
            self.assertIn(str(path.relative_to(self.root)), result)
            self.assertEqual(path.read_text(), "của tôi")
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.git("write-tree"), self.git("rev-parse", "HEAD^{tree}"))

    def test_automatic_merge_and_hook(self):
        self.put("file", "1\n2\n3\n4\n5\n")
        self.save()
        worker = self.worker()
        self.put("file", "x\n2\n3\n4\n5\n", worker)
        self.review(worker, self.save(worker))
        self.put("file", "1\n2\n3\n4\ny\n")
        self.save()
        (self.root / "ops").symlink_to(OPS, target_is_directory=True)
        self.git("config", "core.hooksPath", "ops/hooks")
        self.wt("adopt", "betterapp/thử", "T-123", "-m", "Codex", code=1)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        self.adopt()
        self.assertEqual((self.root / "file").read_text(), "x\n2\n3\n4\ny\n")

    def test_gc_preserves_work(self):
        dirty = self.worker()
        self.put("lạ", "x", dirty)
        ignored = self.worker("task/ignored")
        self.put("file", "sửa")
        self.put(".gitignore", "ẩn\n")
        self.save()
        self.put("file", "chưa lấy", ignored)
        self.save(ignored)
        locked = self.worker("task/locked")
        self.git("worktree", "lock", locked)
        hidden = self.worker("task/hidden")
        self.put("ẩn", "x", hidden)
        fresh = self.worker("task/clean")
        result = self.wt("gc", "--apply")
        self.assertIn(f"{fresh} GIỮ · mới tạo", result)
        for path in [self.root, dirty, ignored, locked, hidden, fresh]:
            self.assertTrue(path.exists(), path)

    def test_gc_fresh_after_base_advances(self):
        fresh = Path(self.wt("new", "T-123"))
        kernel = self.worker()
        self.put("nền mới", "x")
        self.save()
        for _ in range(2):
            result = self.wt("gc", "--apply")
            for path in (fresh, kernel):
                self.assertIn(f"{path} GIỮ · mới tạo", result)
                self.assertTrue(path.exists())

    def check_base_update(self, action):
        worker = Path(self.wt("new", "T-123"))
        self.put("nền mới", "x")
        tip = self.save()
        if action == "pull":
            self.git("pull", "--ff-only", self.root, "gom/a", cwd=worker)
        else:
            # Dựng cây, index và nhật ký sau khi cập nhật nền, không gọi lệnh cấm của worker.
            self.git("read-tree", "-m", "-u", self.base, tip, cwd=worker)
            self.git("update-ref", "-m", action, "HEAD", tip, self.base, cwd=worker)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=worker), tip)
        self.assertEqual(self.git("status", "--porcelain", cwd=worker), "")
        self.wt("check", cwd=worker)
        result = self.wt("gc", "--apply")
        self.assertTrue(worker.is_dir(), result)
        self.assertIn(f"{worker} GIỮ · mới tạo", result)

    def test_gc_after_merge(self):
        self.check_base_update("merge gom/a: Fast-forward")

    def test_gc_after_rebase(self):
        self.check_base_update("rebase (finish): returning to refs/heads/task/T-123-thu")

    def test_gc_after_reset_hard(self):
        self.check_base_update("reset: moving to gom/a")

    def test_gc_after_pull(self):
        self.check_base_update("pull")

    def test_gc_ignores_commit_from_another_branch(self):
        worker = self.worker()
        self.put("file", "bài khác", worker)
        tip = self.save(worker)
        self.git("read-tree", "-m", "-u", tip, self.base, cwd=worker)
        self.git("symbolic-ref", "HEAD", "refs/heads/main", cwd=worker)
        self.assertIn(f"{worker} GIỮ · mới tạo", self.wt("gc", "--apply"))
        self.assertTrue(worker.is_dir())

    def test_gc_requires_own_commit_even_when_tip_is_on_base(self):
        worker = self.worker()
        self.put("bài", "x", worker)
        tip = self.save(worker)
        self.git("read-tree", "-m", "-u", self.base, tip)
        self.git("update-ref", "HEAD", tip, self.base)
        fresh = self.worker("task/mới")
        result = self.wt("gc", "--apply")
        self.assertIn(f"{fresh} GIỮ · mới tạo", result)
        self.assertTrue(fresh.is_dir())
        self.assertFalse(worker.exists(), result)

    def test_gc_keeps_tracked_evidence(self):
        worker = self.worker()
        evidence = self.put("_bang-chung/x/build/ảnh", "giữ", worker)
        self.review(worker, self.save(worker))
        self.adopt()
        self.assertIn(f"{worker} GIỮ · còn file", self.wt("gc", "--apply"))
        self.assertEqual(evidence.read_text(), "giữ")

    def test_gc_keeps_unrelated_build_and_private_files(self):
        self.put(".gitignore", "build/\n.gradle/\n_bang-chung/\n_trao-doi/\n")
        self.put("app/build.gradle.kts", "")
        self.put("_bang-chung/x/build.gradle", "")
        self.save()
        names = ("app/docs/build/ghi chú", "_bang-chung/x/build/anh.png",
                 "_trao-doi/.gradle/x", "build/_trao-doi/x")
        files = {}
        for i, name in enumerate(names):
            worker = self.worker(f"task/{i}")
            self.put("file", "đã nhận", worker)
            self.save(worker)
            files[worker] = self.put(name, "giữ", worker)
        self.put("file", "đã nhận")
        self.save()
        result = self.wt("gc", "--apply")
        for worker, private in files.items():
            with self.subTest(path=private):
                self.assertIn(f"{worker} GIỮ · còn file", result)
                self.assertEqual(private.read_text(), "giữ")

    def test_gc_removes_only_merged_tree_with_ignored_builds(self):
        self.put(".gitignore", "__pycache__/\n.gradle/\nbuild/\n.pytest_cache/\nriêng\n")
        self.put("app/build.gradle.kts", "")
        self.put("libs/core/build.gradle", "")
        self.save()
        worker = self.worker()
        self.put("file", "đã nhận", worker)
        self.review(worker, self.save(worker))
        self.adopt()
        for folder in ("app/__pycache__", "app/.gradle", "app/.pytest_cache",
                       "build", "app/build", "libs/core/build"):
            self.put(f"{folder}/x", "rác", worker)
        for name in ("app/riêng", "app/x.pyc", "app/build2/file"):
            private = self.put(name, "giữ", worker)
            self.wt("gc", "--apply")
            self.assertEqual(private.read_text(), "giữ")
            private.unlink()
        self.assertIn(f"{worker} DỌN ĐƯỢC", self.wt("gc", "--apply"))
        self.assertFalse(worker.exists())
