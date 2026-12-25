"""Kiểm ops/kaggle_day.py bằng một lệnh kaggle giả. Không bài nào chạm tới Kaggle thật.

Lệnh giả in đúng dạng chữ của kaggle 2.2.5. Lần gọi nào nó cũng in kèm token và tên tài khoản,
để chứng minh script không chép chữ của nó ra màn hình hay sổ.
"""
import fcntl
import json
import os
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "kaggle_day.py"

FAKE_KAGGLE = r'''
import json, os, sys, time
from pathlib import Path

root = Path(os.environ["FAKE_DIR"])
args = sys.argv[1:]
token = os.environ.get("KAGGLE_API_TOKEN", "")
user = json.loads((root / "accounts.json").read_text()).get(token)

def read(name):
    path = root / name
    return json.loads(path.read_text()) if path.exists() else {}

rules = read("rules.json")

with open(root / "argv.log", "a") as log:
    log.write(json.dumps({"args": args, "user": user,
                          "extra": sorted(k for k in os.environ if k.startswith("KAGGLE_"))}) + "\n")
sys.stderr.write("debug account=%s token=%s\n" % (user, token))

if args == ["config", "view"]:
    if rules.get("offline") or (user is None and not rules.get("legacy")):
        sys.exit(1)
    name, method = (user, "ACCESS_TOKEN") if user else ("chumay", "LEGACY_API_KEY")
    print("Configuration values from /x\n- username: %s\n- auth_method: %s\n- path: None" % (name, method))
elif args == ["quota", "-v"]:
    left = rules.get("quota", {}).get(user, 29)
    print("resource,used,remaining,total,refreshAt\nGPU,1.00h,%.2fh,30.00h,2027-01-02T00:00:00+00:00" % left)
elif args[:2] == ["kernels", "push"]:
    folder = Path(args[args.index("-p") + 1])
    meta = json.loads((folder / "kernel-metadata.json").read_text())
    owner, slug = meta["id"].split("/")
    assert owner == user
    job = slug.split("-")[-2]  # tên job trong bài kiểm không có gạch nối
    (root / "dang-day").touch()
    time.sleep(rules.get("push_delay", 0))
    while rules.get("hold") and not (root / "tha").exists():
        time.sleep(0.02)
    how = rules.get("push", {}).get(job)
    if how == "fail":
        sys.exit("requests.exceptions.ConnectionError: Max retries exceeded")
    if how == "reject":
        print("Kernel push error: Notebook not allowed for " + user)
        sys.exit(0)
    kernels = read("kernels.json")
    kernels[meta["id"]] = {"job": job, "meta": meta, "code": (folder / meta["code_file"]).read_text()}
    (root / "kernels.json").write_text(json.dumps(kernels))
    if how == "lost":
        sys.exit("requests.exceptions.ReadTimeout: Read timed out")
    print("Kernel version 1 successfully pushed.  Please check progress at https://www.kaggle.com/code/" + meta["id"])
else:
    verb, slug = args[1], args[2]
    kernel = read("kernels.json").get("%s/%s" % (user, slug))
    if kernel is None:
        sys.exit("Cannot access kernel '%s' (Permission 'kernels.get' was denied)." % slug)
    job = kernel["job"]
    if verb == "status":
        state = rules.get("status", {}).get(job, "RUNNING")
        if state == "garbled":
            print('%s has status "KernelWorkerStatus.COMPLETE" (cached)' % slug)
        else:
            print('%s has status "KernelWorkerStatus.%s"' % (slug, state))
            print('Failure message: "hỏng ở máy %s"' % user)
    else:
        assert verb == "output"
        out = Path(args[args.index("-p") + 1])
        if job not in rules.get("no_result", []):
            (out / "ket_qua.json").write_text(json.dumps({"job": job}))
        (out / "log.log").write_text("ok")
        print("Output file downloaded to %s" % out)
'''

FAIL_INSTALL = """
import os, signal, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import kaggle_day
real = os.replace
def replace(source, target):
    if Path(source).name == "c01" and "kill" in sys.argv:
        real(source, target)
        os.kill(os.getpid(), signal.SIGKILL)
    if Path(target).name == "c01" and not Path(source).name.endswith("-cu"):
        raise PermissionError(13, "denied")
    real(source, target)
os.replace = replace
sys.exit(kaggle_day.main(["lay", "thu-router"]))
"""


class KaggleTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.fake = self.tmp / "fake"
        self.fake.mkdir()
        (self.tmp / "bin").mkdir()
        binary = self.tmp / "bin" / "kaggle"
        binary.write_text(f"#!{sys.executable}\n{textwrap.dedent(FAKE_KAGGLE)}")
        binary.chmod(0o755)

        self.tokens = self.tmp / "tokens"
        self.tokens.mkdir()
        self.secrets, accounts = [], {}
        for i in range(1, 11):
            token, user, filename = "bimat" + f"{i:02d}" * 8, f"nguoidung{i:02d}", f"nhanvien-{i:02d}.txt"
            (self.tokens / filename).write_text(token + "\n")
            accounts[token] = user
            self.secrets += [token, user, filename]
        (self.fake / "accounts.json").write_text(json.dumps(accounts))

        self.ledger = self.tmp / "so" / "gpu.json"
        self.results = self.tmp / "ket-qua"
        self.env = {
            "PATH": f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(self.tmp),
            "TMPDIR": str(self.tmp),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PA_KAGGLE_TOKENS": str(self.tokens),
            "PA_KAGGLE_CHO": "0,0",
            "PA_GPU_SO": str(self.ledger),
            "PA_GPU_BANG_CHUNG": str(self.results),
            "FAKE_DIR": str(self.fake),
            "KAGGLE_" + "KEY": "khong-duoc-lot-xuong-tien-trinh-con",
            "PYTHONIOENCODING": "utf-8",
        }
        self.printed = ""

    # --- tiện ích ---

    def batch(self, n=13, source="print('chay')\n", name="thu-router", suffix=".py", **extra):
        (self.tmp / ("goc" + suffix)).write_text(source)
        spec = {"ten": name, "goc": "goc" + suffix, "gio_uoc_tinh": 0.5,
                "cau_hinh": [{"ten": f"c{i:02d}", "hat_giong": i} for i in range(1, n + 1)], **extra}
        path = self.tmp / f"{name}.json"
        path.write_text(json.dumps(spec))
        return path

    def run_cli(self, *args, code=0):
        done = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              env=self.env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        output = done.stdout + done.stderr
        self.printed += output
        self.assertEqual(done.returncode, code, output)
        return output

    def start(self, *args, code=0, **batch):
        path = self.batch(**batch)
        self.run_cli("thu", path)
        self.run_cli("day", path, *args, code=code)
        return path

    def rules(self, **value):
        (self.fake / "rules.json").write_text(json.dumps(value))

    def jobs(self, name="thu-router"):
        return {job["ten"]: job for job in json.loads(self.ledger.read_text())["dot"][name]["jobs"]}

    def count(self, state, name="thu-router"):
        return sum(job["trang_thai"] == state for job in self.jobs(name).values())

    def calls(self, verb):
        log = self.fake / "argv.log"
        lines = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return [line for line in lines if line["args"][:2] == ["kernels", verb]]

    def kernels(self):
        path = self.fake / "kernels.json"
        return json.loads(path.read_text()) if path.exists() else {}

    def result(self, job="c01"):
        return self.results / "thu-router" / job / "ket_qua.json"

    def assert_no_leak(self):
        """Token, tên tài khoản và tên file token không ở đầu ra, sổ hay dòng lệnh."""
        argv = "".join(json.dumps(json.loads(line)["args"])
                       for line in (self.fake / "argv.log").read_text().splitlines())
        for secret in self.secrets:
            self.assertNotIn(secret, self.printed)
            self.assertNotIn(secret, self.ledger.read_text())
            self.assertNotIn(secret, argv)

    # --- câu "Xong khi" ---

    def test_thirteen_jobs_on_ten_tokens_end_to_end(self):
        path = self.start("--tat-ca")
        self.assertEqual((self.count("dang-chay"), self.count("cho")), (10, 3))
        used = sorted(job["token"] for job in self.jobs().values() if job["token"])
        self.assertEqual(used, [f"k{i:02d}" for i in range(1, 11)])

        self.rules(status={f"c{i:02d}": "COMPLETE" for i in range(1, 14)} | {"c04": "ERROR"})
        self.run_cli("day", path, code=1)  # đẩy nốt 3 job chờ, không cần nhắc lại --tat-ca
        self.assertEqual(len(self.calls("push")), 13)
        self.run_cli("xem")
        self.assertEqual((self.count("xong"), self.count("loi"), self.count("cho")), (12, 1, 0))

        self.assertIn("c04: loi", self.run_cli("lay", "thu-router", code=1))
        for i in range(1, 14):
            if i != 4:
                self.assertEqual(json.loads(self.result(f"c{i:02d}").read_text()), {"job": f"c{i:02d}"})
        self.assert_no_leak()

    def test_pushes_are_private_t4_offline_and_token_only_in_child_env(self):
        self.start("--tat-ca", n=2)
        for ref, kernel in self.kernels().items():
            meta = kernel["meta"]
            self.assertEqual((meta["is_private"], meta["enable_gpu"], meta["enable_internet"]), (True, True, False))
            self.assertEqual(meta["title"], ref.split("/")[1])
            self.assertLessEqual(len(meta["title"]), 50)
        for call in self.calls("push"):
            self.assertIn("NvidiaTeslaT4", call["args"])
            self.assertEqual(call["extra"], ["KAGGLE_API_TOKEN"])
        log = self.ledger.with_name("kaggle.log")
        self.assertEqual((log.stat().st_mode & 0o777, self.ledger.stat().st_mode & 0o777), (0o600, 0o600))
        self.assertIn("debug account", log.read_text())  # bản thô chỉ nằm trong tệp riêng
        self.assertNotIn("bimat", log.read_text())
        self.assert_no_leak()

    def test_existing_log_becomes_private_before_append(self):
        self.ledger.parent.mkdir()
        log = self.ledger.with_name("kaggle.log")
        log.write_text("cũ\n")
        log.chmod(0o644)
        self.start(n=1)
        self.assertEqual(log.stat().st_mode & 0o777, 0o600)
        self.assertTrue(log.read_text().startswith("cũ\n==="))
        self.assertNotIn("bimat", log.read_text())
        self.assert_no_leak()

    def test_internet_and_session_limit_when_asked(self):
        self.start(n=1, internet=True, gio_toi_da=2)
        (kernel,) = self.kernels().values()
        self.assertIs(kernel["meta"]["enable_internet"], True)
        args = self.calls("push")[0]["args"]
        self.assertEqual(args[args.index("-t") + 1], "7200")

    def test_injected_code_runs_and_keeps_future_import_first(self):
        source = '"""Tài liệu."""\nfrom __future__ import annotations\nimport json, os\n' \
                 "print(json.loads(os.environ['PA_CAU_HINH'])['hat_giong'])\n"
        self.start(n=1, source=source)
        (kernel,) = self.kernels().values()
        done = subprocess.run([sys.executable, "-c", kernel["code"]], cwd=self.tmp,
                              capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "1")

    def test_notebook_gets_a_config_cell_first(self):
        notebook = {"nbformat": 4, "nbformat_minor": 5, "metadata": {},
                    "cells": [{"cell_type": "code", "id": "a", "metadata": {}, "source": ["print(1)"]}]}
        self.start(n=1, source=json.dumps(notebook), suffix=".ipynb")
        (kernel,) = self.kernels().values()
        self.assertEqual(kernel["meta"]["kernel_type"], "notebook")
        first, second = json.loads(kernel["code"])["cells"]
        self.assertIn("PA_CAU_HINH", first["source"])
        self.assertEqual(second["id"], "a")

    # --- thu trước, một job dò đường, không đẩy trùng ---

    def test_thu_sends_nothing_and_prints_a_usable_template(self):
        self.assertIn("13 job", self.run_cli("thu", self.batch()))
        out = self.run_cli("thu", self.tmp / "chua-co.json", code=2)
        (self.tmp / "train.py").write_text("print(1)\n")
        (self.tmp / "mau.json").write_text(out[out.index("{"):])
        self.run_cli("thu", self.tmp / "mau.json")
        self.assertFalse((self.fake / "argv.log").exists())

    def test_day_requires_thu_of_the_same_content(self):
        path = self.batch(n=2)
        self.run_cli("day", path, code=2)
        self.run_cli("thu", path)
        (self.tmp / "goc.py").write_text("print('bản hai')\n")
        self.run_cli("day", path, code=2)
        self.assertEqual(self.calls("push"), [])
        self.run_cli("thu", path)
        self.run_cli("day", path)
        (self.tmp / "goc.py").write_text("print('bản ba')\n")
        self.run_cli("thu", path)
        self.assertIn("đổi tên", self.run_cli("day", path, code=2))

    def test_first_job_gates_the_rest(self):
        path = self.start()
        self.assertEqual((self.count("dang-chay"), self.count("cho")), (1, 12))
        self.run_cli("day", path)  # job dò đường còn chạy
        self.assertEqual(len(self.calls("push")), 1)
        self.rules(status={"c01": "COMPLETE"})
        self.run_cli("day", path)
        self.assertEqual((self.count("xong"), self.count("dang-chay"), self.count("cho")), (1, 10, 2))
        self.run_cli("day", path)  # job dò đường đã qua thì không tải lại để xét
        self.assertEqual(len(self.calls("output")), 1)

    def test_failed_first_job_blocks_then_lai_retries_it(self):
        path = self.start()
        self.rules(status={"c01": "ERROR"})
        self.run_cli("day", path, code=1)
        self.assertEqual(len(self.calls("push")), 1)
        self.rules()
        self.run_cli("day", path, "--lai")
        self.assertEqual((len(self.calls("push")), self.count("dang-chay"), self.count("cho")), (2, 1, 12))

    def test_first_job_rejected_although_exit_zero_blocks(self):
        self.rules(push={"c01": "reject"})
        self.start(code=1)
        self.assertEqual(len(self.calls("push")), 1)
        self.assertEqual((self.count("loi"), self.count("cho")), (1, 12))
        self.assert_no_leak()

    def test_first_job_without_result_file_blocks(self):
        path = self.start()
        self.rules(status={"c01": "COMPLETE"}, no_result=["c01"])
        self.assertIn("ket_qua.json", self.run_cli("day", path, code=1))
        self.assertEqual((len(self.calls("push")), self.count("loi")), (1, 1))

    def test_two_processes_do_not_push_the_same_job(self):
        path = self.batch(n=4)
        self.run_cli("thu", path)
        self.rules(push_delay=0.2)
        command = [sys.executable, str(SCRIPT), "day", str(path), "--tat-ca"]
        both = [subprocess.Popen(command, env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for _ in range(2)]
        self.assertEqual([process.wait(timeout=60) for process in both], [0, 0])
        self.assertEqual(len(self.calls("push")), 4)

    def test_busy_ledger_says_so_instead_of_waiting_forever(self):
        self.env["PA_GPU_KHOA"] = "0.2"
        self.ledger.parent.mkdir()
        with open(f"{self.ledger}.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn("đang bận", self.run_cli("xem", code=1))

    # --- đẩy không rõ kết quả ---

    def kill_mid_push(self, n):
        path = self.batch(n=n)
        self.run_cli("thu", path)
        self.rules(hold=True)
        first = subprocess.Popen([sys.executable, str(SCRIPT), "day", str(path), "--tat-ca"], env=self.env,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 10
            while not (self.fake / "dang-day").exists():
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.01)
        finally:
            first.kill()
            first.wait(timeout=10)
        self.assertEqual(first.returncode, -signal.SIGKILL)
        return path

    def release_push(self):
        (self.fake / "tha").touch()
        deadline = time.monotonic() + 10
        while not (self.fake / "kernels.json").exists():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.01)

    def test_killed_mid_push_is_never_pushed_again(self):
        path = self.kill_mid_push(n=2)
        try:
            out = self.run_cli("day", path, "--tat-ca", code=1)
            self.assertIn("--day-lai c01", out)
            self.assertEqual((len(self.calls("push")), self.count("dang-day"), self.count("cho")), (1, 1, 1))
        finally:
            self.release_push()
        self.run_cli("day", path, "--tat-ca")  # thấy đúng mã đó thì nhận
        self.assertEqual((len(self.calls("push")), self.count("dang-chay")), (2, 2))

    def test_day_lai_refuses_while_orphan_is_still_pushing(self):
        path = self.kill_mid_push(n=1)
        try:
            self.run_cli("day", path, code=1)
            self.assertFalse(self.kernels())
            self.rules()
            self.assertIn("bận", self.run_cli("day", path, "--day-lai", "c01", code=1))
            self.assertEqual(self.count("dang-day"), 1)
        finally:
            self.release_push()
        self.run_cli("xem")
        self.assertEqual((len(self.calls("push")), self.count("dang-chay")), (1, 1))

    def test_first_unknown_push_already_explains_manual_retry(self):
        self.rules(push={"c01": "fail"})
        path = self.batch(n=1)
        self.run_cli("thu", path)
        out = self.run_cli("day", path, code=1)
        self.assertIn("--day-lai c01", out)
        self.assertIn("Kaggle", out)
        self.assertEqual(len(self.calls("push")), 1)

    def test_unknown_push_stops_until_day_lai_reuses_token_and_kernel(self):
        self.rules(push={"c01": "fail"})
        path = self.start("--tat-ca", n=3, code=1)
        before = self.jobs()["c01"]
        self.assertEqual((before["trang_thai"], self.count("cho")), ("dang-day", 2))
        self.rules()
        self.run_cli("day", path, code=1)  # chưa rõ thì không tự đẩy lại
        self.assertEqual(len(self.calls("push")), 1)
        self.run_cli("day", path, "--day-lai", "c01")
        after = self.jobs()["c01"]
        self.assertEqual((after["token"], after["slug"]), (before["token"], before["slug"]))
        self.assertEqual((len(self.calls("push")), self.count("dang-chay")), (4, 3))

    def test_lost_reply_is_found_by_status(self):
        self.rules(push={"c01": "lost"})
        self.start(n=1)
        self.assertEqual((len(self.calls("push")), self.count("dang-chay")), (1, 1))

    def test_status_only_trusts_the_exact_line(self):
        path = self.start("--tat-ca", n=1)
        self.rules(status={"c01": "garbled"})
        self.assertIn("chua-ro", self.run_cli("day", path))
        self.assertEqual((self.count("dang-chay"), len(self.calls("push"))), (1, 1))

    # --- token và hạn mức ---

    def test_token_without_enough_quota_rests(self):
        self.rules(quota={"nguoidung01": 0.2})
        self.assertIn("k01: nghỉ", self.run_cli("thu", self.batch(n=1)) + self.run_cli("day", self.batch(n=1)))
        self.assertEqual(self.jobs()["c01"]["token"], "k02")

    def test_quota_running_out_moves_the_job_to_another_token(self):
        path = self.start(n=1)
        self.rules(status={"c01": "ERROR"}, quota={"nguoidung01": 0})
        self.run_cli("day", path)
        self.assertEqual((self.jobs()["c01"]["token"], self.jobs()["c01"]["trang_thai"]), ("k02", "dang-chay"))

    def test_broken_token_never_borrows_another_account(self):
        (self.tokens / "nhanvien-01.txt").write_text("hong" * 8)
        (self.tokens / "nhanvien-02.txt").write_text("")
        for legacy in (False, True):
            self.rules(legacy=legacy)
            self.start(n=1, name=f"dot-{int(legacy)}")
        self.assertEqual({c["user"] for c in self.calls("push")}, {"nguoidung03", "nguoidung04"})
        self.assertNotIn("hong" * 8, self.printed)
        self.assert_no_leak()

    def test_offline_pushes_nothing(self):
        self.rules(offline=True)
        self.assertIn("Không còn token", self.run_cli("thu", self.batch(n=1))
                      + self.run_cli("day", self.batch(n=1), code=1))
        self.assertEqual((self.calls("push"), self.count("cho")), ([], 1))

    # --- lấy kết quả và dừng ---

    def test_lay_keeps_failed_kernel_at_zero_quota_until_next_push(self):
        path = self.start(n=1)
        before = self.jobs()["c01"]
        self.rules(status={"c01": "ERROR"}, quota={self.secrets[1]: 0})
        self.assertIn("c01: loi", self.run_cli("lay", "thu-router", code=1))
        self.assertEqual(self.calls("output")[0]["args"][2], before["slug"])
        self.assertTrue(self.result().is_file())
        self.run_cli("xem")
        self.rules(quota={user: 0 for user in self.secrets[1::3]})
        self.run_cli("day", path, code=1)
        self.assertEqual(self.jobs()["c01"]["slug"], before["slug"])
        self.assertEqual(self.jobs()["c01"]["token"], before["token"])
        self.rules(quota={self.secrets[1]: 0})
        self.run_cli("day", path)
        self.assertEqual(self.jobs()["c01"]["token"], "k02")
        self.assertNotEqual(self.jobs()["c01"]["slug"], before["slug"])

    def test_cancel_acknowledged_stays_cancelled_even_at_low_quota(self):
        path = self.start(n=2)
        self.run_cli("dung", "thu-router", code=1)
        self.rules(status={"c01": "CANCEL_ACKNOWLEDGED"}, quota={self.secrets[1]: 0.02})
        self.run_cli("xem")
        self.run_cli("day", path)
        self.assertEqual((self.count("huy"), len(self.calls("push"))), (2, 1))
        self.batch(n=2, source="print(2)")
        self.run_cli("thu", path)
        self.run_cli("day", path, code=2)
        self.assertEqual((self.count("huy"), len(self.calls("push"))), (2, 1))
        self.run_cli("day", path, "--lai")
        self.assertEqual((self.count("dang-chay"), len(self.calls("push"))), (1, 2))
        self.assertEqual(self.jobs()["c01"]["token"], "k02")

    def test_lay_restores_backup_after_kill_before_incomplete_download(self):
        self.start(n=1)
        self.rules(status={"c01": "COMPLETE"})
        self.run_cli("lay", "thu-router")
        self.result().write_text('{"old": true}')
        done = subprocess.run([sys.executable, "-c", FAIL_INSTALL, str(SCRIPT.parent), "kill"],
                              env=self.env, capture_output=True, timeout=60)
        self.assertEqual(done.returncode, -signal.SIGKILL)
        self.assertFalse(self.result().exists())
        self.rules(no_result=["c01"])
        self.run_cli("lay", "thu-router", code=1)
        self.assertEqual(json.loads(self.result().read_text()), {"old": True})

    def test_lay_keeps_the_good_result_when_the_new_one_is_incomplete(self):
        self.start(n=1)
        self.rules(status={"c01": "COMPLETE"})
        self.run_cli("lay", "thu-router")
        self.rules(status={"c01": "COMPLETE"}, no_result=["c01"])
        self.run_cli("lay", "thu-router", code=1)
        self.assertTrue(self.result().is_file())
        self.assertEqual([p.name for p in (self.results / "thu-router").iterdir()], ["c01"])

    def test_lay_keeps_the_old_copy_when_the_rename_fails(self):
        self.start(n=1)
        self.rules(status={"c01": "COMPLETE"})
        self.run_cli("lay", "thu-router")
        done = subprocess.run([sys.executable, "-c", FAIL_INSTALL, str(SCRIPT.parent)],
                              env=self.env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertTrue(self.result().is_file())

    def test_dung_cancels_waiting_and_only_points_to_the_web_for_running(self):
        path = self.start("--tat-ca")
        out = self.run_cli("dung", "thu-router", code=1)
        self.assertEqual((self.count("huy"), self.count("dang-chay")), (3, 10))
        self.assertIn("https://www.kaggle.com/work/code", out)
        self.assertIn(self.jobs()["c01"]["slug"], out)
        self.run_cli("day", path)
        self.assertEqual(len(self.calls("push")), 10)
        self.run_cli("dung", "khong-co", code=2)
        self.assert_no_leak()

    # --- nội dung cấm ---

    def test_refuses_things_that_look_like_keys(self):
        samples = ["KGAT_" + "0a" * 16, "sk-" + "a1B2" * 8, "-----BEGIN " + "PRIVATE KEY-----",
                   "api_" + "key = '" + "q9" * 12 + "'"]
        for sample in samples:
            out = self.run_cli("thu", self.batch(n=1, source=f"# {sample}\n"), code=2)
            self.assertNotIn(sample, out)

    def test_json_escapes_and_config_values_hide_nothing(self):
        for word in ("phoneagent" + "-kin", "KGAT_" + "0a" * 16):
            notebook = {"nbformat": 4, "nbformat_minor": 5, "cells": [], "metadata": {"x": word}}
            source = json.dumps(notebook).replace(word, "".join(f"\\u{ord(c):04x}" for c in word))
            self.assertNotIn(word, source)
            self.run_cli("thu", self.batch(n=1, source=source, suffix=".ipynb"), code=2)
        quoted = "pass" + 'word = "' + "x7" * 12 + '"'
        cell = {"cell_type": "code", "metadata": {}, "source": [quoted]}
        notebook = {"nbformat": 4, "nbformat_minor": 4, "metadata": {}, "cells": [cell]}
        self.run_cli("thu", self.batch(n=1, source=json.dumps(notebook), suffix=".ipynb"), code=2)
        self.run_cli("thu", self.batch(n=1, cau_hinh=[{"ghi_chu": quoted}]), code=2)

    def test_refuses_private_folder(self):
        self.run_cli("thu", self.batch(n=1, source="open('~/phone" + "agent-kin/de.txt')\n"), code=2)
        private = self.tmp / ("phoneagent" + "-kin")
        private.mkdir()
        (private / "a.py").write_text("print(1)\n")
        self.run_cli("thu", self.batch(n=1, goc=str(private / "a.py")), code=2)

    def test_refuses_bad_batch_files_without_crashing_or_echoing(self):
        for change in ({"ten": "Có Dấu"}, {"cau_hinh": []}, {"internett": True}, {self.secrets[0]: 1},
                       {"cau_hinh": [{"ten": "a"}, {"ten": "a"}]}, {"gio_uoc_tinh": 0}, {"gio_toi_da": 1e308},
                       {"goc": "\0.py"}, {"goc": chr(0xD800) + ".py"}, {"goc": 5}):
            out = self.run_cli("thu", self.batch(n=1, **change), code=2)
            self.assertIn("Từ chối", out)
            self.assertNotIn(self.secrets[0], out)
        self.run_cli("thu", self.batch(n=1, source="def (\n"), code=2)


if __name__ == "__main__":
    unittest.main()
