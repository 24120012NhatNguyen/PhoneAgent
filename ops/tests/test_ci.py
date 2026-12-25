"""Kiểm tra CI trong kho Git tạm, không cần mạng, Gradle hay thiết bị thật."""
import json
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

from ops.ci import ci, stage

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "_trao-doi/ci"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    path.chmod(0o700)


def snapshot(repo, files):
    # Chỉ nhập dữ liệu mẫu vào kho rỗng của test, không đổi lịch sử dự án.
    data = "commit refs/heads/sample\ncommitter Test <test@example.invalid> 1000000000 +0000\ndata 4\ntest\n"
    head = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"],
                          cwd=repo, stdout=subprocess.DEVNULL)
    if not head.returncode:
        data += "from refs/heads/sample^0\n"
    else:
        files = {"ops/ci/stage.py": (repo / "ops/ci/stage.py").read_text(),
                 "ops/ci/cai.sh": (repo / "ops/ci/cai.sh").read_text(), **files}
    for name, body in files.items():
        if body is None:
            data += f"D {name}\n"
            continue
        data += f"M 100755 inline {name}\ndata {len(body.encode())}\n{body}\n"
    subprocess.run(["git", "fast-import", "--quiet"], cwd=repo, input=data+"\n",
                   text=True, check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()


# Nếu chưa cài, chạy tuần tự các lệnh từ cấu hình thật để make check vẫn ngoại tuyến.
STUB = """#!/usr/bin/env python3
import json, os, subprocess, sys
def run(job):
    if "group" in job:
        return max(run(child) for child in job["group"]["jobs"])
    return subprocess.call(job["run"], shell=True)
with open(os.environ["LEFTHOOK_CONFIG"]) as f:
    sys.exit(max(run(job) for job in json.load(f)[sys.argv[2]]["jobs"]))
"""


def emulator_script(status="echo 'Pixel6_API35 redmi (emulator-5580, PID 1234)'",
                    shutdown='rm "$PA_STATE/started"'):
    # Giống T-003, trang-thai cũng lấy khóa. Chỉ máy đã bật trong PA_STATE riêng
    # mới trả trạng thái sẵn sàng cho tầng giao diện.
    return f"""echo "$*" >> "$PA_CI_HOME/order"
mkdir -p "$PA_STATE"
exec 9>"$PA_STATE/lock"
flock -n 9 || exit 9
case $1 in
    trang-thai)
        [ "$PA_STATE" = "$(dirname "$PA_CI_HOME")/shared" ] && exit 3
        [ "$PA_STATE" = "$PA_CI_RUN/vm" ] && [ -f "$PA_STATE/started" ] || exit 2
        {status} ;;
    bat)
        [ "$#" = 1 ] && [ "$PA_STATE" = "$PA_CI_RUN/vm" ] || exit 8
        touch "$PA_STATE/started" ;;
    tat) [ "$PA_STATE" = "$PA_CI_RUN/vm" ] || exit 2
         {shutdown} ;;
    *) exit 2 ;;
esac
"""


class LocalCI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="test ci ")
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.home = self.repo / "home"
        self.env = dict(os.environ, PA_CI_HOME=str(self.home), BAI="bad", LEFTHOOK="0")
        self.env.update(PA_STATE=str(self.repo / "shared"), PA_CI_UI_WAIT="2",
                        ANDROID_HOME=str(self.repo / "sdk"))
        subprocess.run(["git", "init", "-q", "-b", "sample"], cwd=self.repo, check=True)
        shutil.copytree(ROOT / "ops/ci", self.repo / "ops/ci")
        shutil.copy(ROOT / "ops/ci.sh", self.repo / "ops")
        installed = os.environ.get("PA_CI_HOME") or str(HOME)
        runner = Path(subprocess.check_output(
            ["bash", "ops/ci/cai.sh", "--path"], cwd=ROOT, text=True,
            env=dict(os.environ, PA_CI_HOME=installed)).strip())
        if runner.is_file():
            (self.home / "bin").mkdir(parents=True)
            (self.home / "bin" / runner.name).symlink_to(runner)
        else:
            write(self.repo / "stub", STUB)
            write(self.repo / "ops/ci/cai.sh", 'echo "$PA_CI_HOME/../stub"\n')

    def start(self, *args):
        proc = subprocess.Popen(["bash", "ops/ci.sh", *args], cwd=self.repo,
                                env=self.env, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        self.addCleanup(self.reap, proc)
        return proc

    def reap(self, proc):
        if proc.poll() is None:
            proc.terminate()
        proc.communicate(timeout=10)

    def finish(self, proc, code=0):
        out = proc.communicate(timeout=20)[0]
        self.assertEqual(proc.returncode, code, out)
        return out

    def result(self, sha):
        return json.loads((self.home / "ket-qua" / f"{sha}.json").read_text())

    def test_clean_sha_and_skips(self):
        stage = self.repo / "ops/ci/stage.py"
        first = snapshot(self.repo, {
            "Makefile": "check:\n\t@test -z \"$$BAI\" && git rev-parse HEAD\n",
            "ops/ci/stage.py": stage.read_text(),
        })
        write(stage, "if __name__ == '__main__': raise SystemExit(99)\n" + stage.read_text())
        write(self.repo / "ops/ci/cai.sh", "exit 99\n")
        snapshot(self.repo, {"Makefile": "check:\n\tfalse\n"})
        write(self.repo / "Makefile", "check:\n\tfalse\n")
        write(self.repo / "gradlew", "#!/bin/sh\nexit 1")
        out = self.finish(self.start("nhanh", first[:12]))
        self.assertIn("bỏ qua", out)
        report = self.result(first)
        self.assertEqual(report["sha"], first)
        stages = report["stages"]
        self.assertEqual(set(stages), {"guard", "skills", "check", "test"})
        self.assertEqual(stages["test"]["status"], "skipped")
        self.assertEqual(stages["check"]["exit_code"], 0)
        self.assertIn(first, Path(stages["check"]["log"]).read_text())
        self.assertIn(first[:12], self.finish(self.start("xem")))
        self.assertTrue((self.repo / "gradlew").is_file())

    def test_jobs_come_from_sha(self):
        source = self.repo / "ops/ci/stage.py"
        old = snapshot(self.repo, {"Makefile": "check:\n\tfalse\n"})
        newer = snapshot(self.repo, {"ops/ci/stage.py": source.read_text().replace(
            '"check": (["Makefile"], ["make", "check"])', '"extra": ([], ["false"])')})
        write(source, "\n".join(line for line in source.read_text().splitlines()
                               if '"check": (' not in line))
        for sha, name in [(old, "check"), (newer, "extra")]:
            with self.subTest(name=name):
                self.finish(self.start("nhanh", sha), 1)
                self.assertEqual(self.result(sha)["stages"][name]["status"], "failed")

    def test_no_local_fallback(self):
        for content in ["def stages(full): return {}\n", None]:
            sha = snapshot(self.repo, {"ops/ci/stage.py": content})
            self.finish(self.start("nhanh"), 1)
            self.assertEqual(self.result(sha)["exit_code"], 1)

    def test_full_and_error(self):
        write(self.repo / "sdk/platform-tools/adb", """#!/bin/sh
printf 'List of devices attached\nemulator-5554\tdevice\nemulator-5580\tdevice\nother\tdevice\n'
""")
        sha = snapshot(self.repo, {
            "Makefile": "test:\n\t./gradlew :core:test\ncheck:\n\ttrue\n",
            "ops/guard.py": "import sys\nprint(sys.argv[1:])",
            "ops/may_ao.sh": emulator_script(),
            "gradlew": """#!/bin/sh
echo "$1" >> "$PA_CI_HOME/order"
echo "$GRADLE_USER_HOME"
if [ "$1" = connectedDebugAndroidTest ]; then
    [ "$ANDROID_SERIAL" = emulator-5580 ] || exit 18
    exit 17
fi
"""})
        self.finish(self.start("day-du"), 1)
        stages = self.result(sha)["stages"]
        self.assertIn("--skills", Path(stages["skills"]["log"]).read_text())
        self.assertEqual(stages["ui"]["exit_code"], 17)
        self.assertEqual(self.result(sha)["exit_code"], 1)
        self.assertEqual((self.home / "order").read_text().splitlines(),
                         [":core:test", "lint", "assembleDebug", "assembleRelease",
                          "trang-thai", "bat", "trang-thai", "connectedDebugAndroidTest", "tat"])
        for stage in stages.values():
            self.assertGreaterEqual(stage["seconds"], 0)
            self.assertTrue(Path(stage["log"]).is_file())

    def test_ready_status(self):
        # Dòng trang-thai của ops/may_ao.sh ở fe629df, sau đó chỉ đổi thông tin phụ.
        for status in ("Pixel6_API35 redmi (emulator-5580, PID 1234)",
                       "Pixel6_API35 redmi (host, emulator-5580)",
                       "Pixel6_API35 redmi (emulator-5580)"):
            with self.subTest(status=status):
                match = stage.READY.fullmatch(status)
                self.assertIsNotNone(match)
                self.assertEqual(match.group(1), "emulator-5580")

    def test_invalid_status_after_start(self):
        for response in ("exit 3", "exit 2", "echo", "echo 'Other redmi (emulator-5580, PID 1234)'",
                         "echo 'Pixel6_API35 redmi (emulator-55800, PID 1234)'",
                         "echo 'Pixel6_API35 redmi (emulator-5582, PID 1234)'",
                         "echo 'Pixel6_API35 yeu (emulator-5580, PID 1234)'"):
            with self.subTest(response=response):
                sha = snapshot(self.repo, {"gradlew": """#!/bin/sh
if [ "$1" = connectedDebugAndroidTest ]; then touch "$PA_CI_HOME/tested"; fi
""", "ops/may_ao.sh": emulator_script(status=response)})
                self.finish(self.start("day-du"), 1)
                self.assertEqual(self.result(sha)["stages"]["ui"]["status"], "failed")
                self.assertFalse((self.home / "tested").exists())
                self.assertEqual((self.home / "order").read_text().splitlines()[-4:],
                                 ["trang-thai", "bat", "trang-thai", "tat"])

    def test_busy_emulator_timeout(self):
        self.env["PA_CI_UI_WAIT"] = "1"
        sha = snapshot(self.repo, {"gradlew": "#!/bin/sh\nexit 0\n",
                                   "ops/may_ao.sh": 'echo "$1" >> "$PA_CI_HOME/order"\n'})
        self.finish(self.start("day-du"), 1)
        order = (self.home / "order").read_text().splitlines()
        self.assertGreaterEqual(len(order), 2)
        self.assertEqual(set(order), {"trang-thai"})
        self.assertEqual(self.result(sha)["stages"]["ui"]["status"], "failed")

    def test_unknown_emulator_state_is_an_error(self):
        snapshot(self.repo, {"gradlew": "#!/bin/sh\nexit 0\n",
                             "ops/may_ao.sh": 'echo "$1" >> "$PA_CI_HOME/order"\nexit 1\n'})
        self.finish(self.start("day-du"), 1)
        self.assertEqual((self.home / "order").read_text().splitlines(), ["trang-thai"])

    def test_wait_then_failed_or_borrowed_emulator(self):
        for response in ["exit 7", 'echo "Đã chạy sẵn (emulator-5580)"']:
            with self.subTest(response=response):
                snapshot(self.repo, {"gradlew": "#!/bin/sh\nexit 0\n",
                                     "ops/may_ao.sh": f"""echo "$1" >> "$PA_CI_HOME/order"
case $1 in
    trang-thai) test -e "$PA_CI_RUN/busy" && exit 3; touch "$PA_CI_RUN/busy" ;;
    bat) {response} ;;
esac
"""})
                self.finish(self.start("day-du"), 1)
                self.assertEqual((self.home / "order").read_text().splitlines(),
                                 ["trang-thai", "trang-thai", "bat"])
                (self.home / "order").unlink()

    def test_kill_ui_stops_only_owned_emulator(self):
        script = emulator_script(shutdown='echo "$PA_STATE" >> "$PA_CI_HOME/stopped"; exit 7')
        snapshot(self.repo, {"gradlew": """#!/bin/sh
if [ "$1" = connectedDebugAndroidTest ]; then touch "$PA_CI_HOME/ready"; sleep 15; fi
""", "ops/may_ao.sh": script})
        proc = self.start("day-du")
        self.wait_for(self.home / "ready")
        proc.kill()
        self.finish(self.start("don"))
        run, result = next(ci.history(self.home))
        self.assertEqual(result["exit_code"], 130)
        self.assertEqual((self.home / "stopped").read_text().splitlines(), [str(run / "vm")])
        self.assertIn("tat", (run / "ci.log").read_text())
        self.assertFalse(list(self.home.glob("src-*")))
        self.assertFalse((self.home / "active.json").exists())

    def test_k4_broken_shutdown_does_not_block_next_run(self):
        sha = snapshot(self.repo, {"gradlew": "#!/bin/sh\nexit 0\n", "ops/may_ao.sh": """case $1 in
    trang-thai) [ -f "$PA_STATE/pid" ] || exit 3
                echo "Pixel6_API35 redmi (emulator-5580, PID $(cat "$PA_STATE/pid"))" ;;
    bat) mkdir -p "$PA_STATE"
         setsid sleep 15 </dev/null >/dev/null 2>&1 &
         echo $! > "$PA_STATE/pid"; cp "$PA_STATE/pid" "$PA_CI_HOME/started" ;;
    tat) while [ ! -f "$PA_CI_HOME/go" ] && ((SECONDS < 10)); do sleep .05; done; exit 7 ;;
esac
"""})
        proc = self.start("day-du")
        self.wait_for(self.home / "started", "\n")
        vm = os.pidfd_open(int((self.home / "started").read_text()))
        self.addCleanup(os.close, vm)
        (self.home / "go").touch()
        self.finish(proc, 1)
        self.assertTrue(select.select([vm], [], [], 1)[0])
        result = self.result(sha)
        self.assertEqual(result["exit_code"], 1)
        self.assertEqual(result["stages"]["ui"]["exit_code"], 7)
        run = self.home / "runs" / result["run"]
        self.assertFalse((run / "vm/pid").exists())
        self.assertFalse((run / "emulator").exists())
        self.assertFalse((self.home / "active.json").exists())
        self.assertFalse(list(self.home.glob("src-*")))
        snapshot(self.repo, {"ops/may_ao.sh": None})
        self.finish(self.start("nhanh"))
        self.finish(self.start("don"))
        snapshot(self.repo, {"ops/may_ao.sh": emulator_script()})
        self.finish(self.start("day-du"))

    def wait_for(self, path, part=""):
        for _ in range(500):
            if path.exists() and part in path.read_text():
                return
            time.sleep(.02)
        self.fail(f"Quá hạn chờ {path.name}")

    def test_queue(self):
        sha = snapshot(self.repo, {"Makefile": """check:
	@touch "$$PA_CI_HOME/started"
	@while [ ! -e "$$PA_CI_HOME/go" ]; do sleep .05; done
"""})
        old = snapshot(self.repo, {"Makefile": "check:\n\tfalse\n"})
        new = snapshot(self.repo, {"Makefile": "check:\n\ttrue\n"})
        first = self.start("nhanh", sha)
        self.wait_for(self.home / "started")
        waiting = self.start("nhanh", old)
        self.wait_for(self.home / "latest", old)
        last = self.start("nhanh", new)
        self.wait_for(self.home / "latest", new)
        self.assertIsNone(last.poll())
        (self.home / "go").touch()
        self.finish(first)
        self.finish(waiting, 3)
        self.finish(last)
        self.assertFalse((self.home / "ket-qua" / f"{old}.json").exists())
        self.assertEqual(len(self.finish(self.start("xem")).splitlines()), 2)

    def test_cancel_and_retry(self):
        sha = snapshot(self.repo, {"Makefile": """check:
\t@touch "$$PA_CI_HOME/started"
\t@while [ ! -e "$$PA_CI_HOME/go" ]; do sleep .05; done
"""})
        first = self.start("nhanh")
        self.wait_for(self.home / "started")
        first.terminate()
        self.finish(first, 130)
        self.assertEqual(self.result(sha)["exit_code"], 130)
        (self.home / "go").touch()
        self.finish(self.start("nhanh"))
        self.assertEqual(self.result(sha)["exit_code"], 0)
        self.assertFalse(list(self.home.glob("src-*")))
        self.assertEqual(len(list(ci.history(self.home))), 2)

    def test_missing_job_is_not_green(self):
        sha = snapshot(self.repo, {"Makefile": "check:\n\ttrue\n", "ops/ci/cai.sh": "echo /bin/true\n"})
        self.finish(self.start("nhanh"), 1)
        self.assertEqual(self.result(sha)["stages"]["check"]["status"], "failed")

    def test_kill_and_retry(self):
        sha = snapshot(self.repo, {"Makefile": """check:
\t@trap '' TERM; echo $$$$ > "$$PA_CI_HOME/pid"; sleep 3; touch "$$PA_CI_HOME/late"
"""})
        new = snapshot(self.repo, {"Makefile": """check:
\t@! grep -q '^State:.*[RS] ' /proc/$$(cat "$$PA_CI_HOME/pid")/status 2>/dev/null
"""})
        foreign = self.home / "src-foreign/file"
        write(foreign, "keep")
        other = subprocess.Popen(["sleep", "30"], start_new_session=True)
        self.addCleanup(self.reap, other)
        first = self.start("nhanh", sha)
        self.wait_for(self.home / "pid")
        first.kill()
        first.wait(timeout=2)
        self.assertEqual(first.returncode, -9)
        self.finish(self.start("nhanh", new))
        self.finish(self.start("don"))
        self.assertEqual(list(self.home.glob("src-*")), [foreign.parent])
        self.assertEqual(foreign.read_text(), "keep")
        self.assertIsNone(other.poll())
        self.assertFalse((self.home / "late").exists())
        self.assertEqual(self.result(sha)["exit_code"], 130)

    def kill_controller(self, proc):
        # K1/K2 giết cả lệnh gọi lẫn con trực tiếp (trước đây con giữ khóa).
        children = Path(f"/proc/{proc.pid}/task/{proc.pid}/children").read_text().split()
        self.assertTrue(children)
        proc.kill()
        for pid in children:
            os.kill(int(pid), signal.SIGKILL)
        self.assertEqual(proc.wait(timeout=3), -9)

    def test_k1_kill_controller_and_child(self):
        snapshot(self.repo, {"Makefile": """check:
\t@echo bat-dau >> "$$PA_CI_HOME/ev"; sleep 1; echo xong >> "$$PA_CI_HOME/ev"
"""})
        first = self.start("nhanh")
        events = self.home / "ev"
        self.wait_for(events, "bat-dau")
        run = next((self.home / "runs").iterdir())
        daemon = subprocess.Popen(["python3", "-c", "import time; time.sleep(30)",
                                   "org.gradle.launcher.daemon.bootstrap.GradleDaemon"],
                                  env=dict(self.env, PA_CI_RUN=str(run)))
        self.addCleanup(self.reap, daemon)
        other = subprocess.Popen(["sleep", "30"], env=dict(self.env, PA_CI_RUN=f"{run}-other"))
        self.addCleanup(self.reap, other)
        self.kill_controller(first)
        self.finish(self.start("nhanh"))
        self.assertEqual(events.read_text().splitlines(), ["bat-dau", "bat-dau", "xong"])
        self.assertFalse(list(self.home.glob("src-*")))
        self.assertIsNone(daemon.poll())
        self.assertIsNone(other.poll())

    def test_k2_kill_controller_and_ui(self):
        (self.repo / "sdk").mkdir()
        self.env["PA_PORT"] = "5582"
        snapshot(self.repo, {"Makefile": "check test:\n\ttrue\n", "gradlew": """#!/bin/sh
if [ "$1" = connectedDebugAndroidTest ] && [ ! -e "$PA_CI_HOME/ui" ]; then
    echo "$PPID" > "$PA_CI_HOME/ui"; sleep 3
fi
""", "ops/may_ao.sh": """case $1 in
    trang-thai) [ -f "$PA_STATE/pid" ] || exit 3
                echo "Pixel6_API35 redmi (emulator-5580, PID $(cat "$PA_STATE/pid"))" ;;
    bat) test ! -e "$ANDROID_HOME/vm" || exit 1
         mkdir -p "$PA_STATE"
         echo "$PA_PORT" > "$PA_STATE/port"
         setsid bash -c '
             sleep 15 & echo $! > "$PA_STATE/child"
             wait
             while ((SECONDS < 15)); do sleep .2; done
         ' </dev/null >/dev/null 2>&1 &
         echo $! > "$PA_STATE/pid"; cp "$PA_STATE/pid" "$ANDROID_HOME/vm" ;;
    tat) cmp "$PA_STATE/pid" "$ANDROID_HOME/vm" || exit 2
         test "$(cat "$PA_STATE/port")" = "$PA_PORT" || exit 3
         kill -0 "$(cat "$PA_STATE/child")" || exit 4
         kill -- "-$(cat "$PA_STATE/pid")" || exit 5
         echo "$PA_STATE" >> "$PA_CI_HOME/stopped"
         rm "$PA_STATE/pid" "$PA_STATE/port" "$ANDROID_HOME/vm" ;;
esac
"""})
        first = self.start("day-du")
        ui = self.home / "ui"
        self.wait_for(ui, "\n")
        run = next((self.home / "runs").iterdir())
        vm = os.pidfd_open(int((run / "vm/pid").read_text()))
        self.addCleanup(os.close, vm)
        self.kill_controller(first)
        os.kill(int(ui.read_text()), signal.SIGKILL)
        self.env["PA_PORT"] = "5584"
        self.finish(self.start("day-du"))
        self.assertTrue(select.select([vm], [], [], 1)[0])
        self.assertEqual((self.home / "stopped").read_text().splitlines()[0], str(run / "vm"))
        self.assertFalse((self.repo / "sdk/vm").exists())
        self.assertFalse(list(self.home.glob("src-*")))

    def test_k3_connected_test_screenshot(self):
        folder = "app/build/outputs/connected_android_test_additional_output/debugAndroidTest/connected/Pixel6_API35"
        sha = snapshot(self.repo, {"Makefile": "check test:\n\ttrue\n",
                                   "gradlew": f"#!/bin/sh\nmkdir -p {folder}; echo png > {folder}/screen.png\n"})
        self.finish(self.start("day-du"))
        target = self.result(sha)["artifacts"]
        self.assertIsNotNone(target)
        self.assertEqual((Path(target) / folder / "screen.png").read_text(), "png\n")

    def test_kill_during_emulator_start(self):
        snapshot(self.repo, {"gradlew": "#!/bin/sh\nexit 0\n", "ops/may_ao.sh": """case $1 in
    trang-thai) exit 3 ;;
    bat) mkdir -p "$PA_STATE"
         setsid sleep 15 </dev/null >/dev/null 2>&1 &
         echo "$! 123 redmi 0" > "$PA_STATE/session"; echo $! > "$PA_CI_HOME/starting"
         wait ;;
    tat) touch "$PA_CI_HOME/stopping"; rm "$PA_STATE/session" ;;  # Máy vẫn còn sống.
esac
"""})
        first = self.start("day-du")
        pid = self.home / "starting"
        self.wait_for(pid, "\n")
        vm = os.pidfd_open(int(pid.read_text()))
        self.addCleanup(os.close, vm)
        first.kill()
        self.finish(self.start("don"))
        self.assertTrue(select.select([vm], [], [], 1)[0])
        self.assertTrue((self.home / "stopping").exists())
        run, result = next(ci.history(self.home))
        self.assertFalse((run / "vm/session").exists())
        self.assertEqual(result["exit_code"], 130)
        self.assertFalse(list(self.home.glob("src-*")))

    def test_history(self):
        sha = "a"*40
        for i in range(23):
            run = ci.new_run(self.home)
            ci.publish(self.home, run, dict(sha=sha if i else "b"*40, mode="nhanh", exit_code=0,
                                          seconds=i, stages={}))
        foreign = self.home / "runs" / "other"
        write(foreign, "keep")
        (self.home / "runs" / ("1"*19 + "-" + "a"*32)).symlink_to(self.repo)
        self.assertEqual(len(self.finish(self.start("xem")).splitlines()), 10)
        self.finish(self.start("don"))
        self.finish(self.start("don"))
        self.assertEqual(len(list(ci.history(self.home))), 20)
        self.assertFalse((self.home / "ket-qua" / ("b"*40 + ".json")).exists())
        self.assertEqual(self.result(sha)["seconds"], 22)
        self.assertEqual(foreign.read_text(), "keep")

    def test_artifacts_on_failure_and_cleanup(self):
        sha = snapshot(self.repo, {"gradlew": """#!/bin/sh
if [ "$1" != lint ]; then exit 0; fi
mkdir -p app/build/reports/tests app/build/outputs/apk _bang-chung
echo error > app/build/lint.html
echo report > app/build/reports/tests/index.html
echo package > app/build/outputs/apk/app.apk
echo image > _bang-chung/test.png
echo clip > _bang-chung/test.mp4
ln -s "$PWD/gradlew" _bang-chung/link.png
ln -s "$PWD" app/build/reports/loop
truncate -s 199999999 app/build/outputs/apk/z.apk
exit 1
"""})
        for _ in range(2):
            self.finish(self.start("day-du"), 1)
        newest, oldest = list(ci.history(self.home))
        for run, data in (newest, oldest):
            target = Path(data["artifacts"])
            self.assertEqual(target.parent, self.home / "ket-qua")
            self.assertEqual({str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()},
                             {"app/build/lint.html", "app/build/reports/tests/index.html",
                              "app/build/outputs/apk/app.apk", "_bang-chung/test.png",
                              "_bang-chung/test.mp4"})
            self.assertIn("z.apk", (run / "ci.log").read_text())
            self.assertEqual((target / "app/build/lint.html").read_text(), "error\n")
        for i in range(19):
            ci.publish(self.home, ci.new_run(self.home),
                       dict(sha="a"*40, mode="nhanh", exit_code=0, seconds=i, stages={}))
        self.finish(self.start("don"))
        self.assertFalse(Path(oldest[1]["artifacts"]).exists())
        self.assertTrue(Path(self.result(sha)["artifacts"]).is_dir())

    def test_bad_input(self):
        self.finish(self.start("nhanh", "--help"), 2)
        self.finish(self.start(""), 2)
        self.finish(self.start("nhanh", "x"*4096), 2)

    def test_memory(self):
        self.assertFalse(ci.parallel("MemAvailable: 6291455 kB"))
        self.assertTrue(ci.parallel("MemAvailable: 6291456 kB"))
        self.assertFalse(ci.parallel(""))
        for concurrent in (True, False):
            hook = ci.configuration(stage.stages(True), concurrent)["phoneagent"]
            self.assertEqual(hook["parallel"], concurrent)
            self.assertEqual(len(hook["jobs"]), 4)
            self.assertFalse(hook["jobs"][-1]["group"].get("parallel", False))
