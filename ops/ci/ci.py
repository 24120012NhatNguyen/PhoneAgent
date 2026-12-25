"""CI cục bộ. Chỉ bộ điều phối chạy bên ngoài bản sao SHA cần kiểm."""
import argparse
import fcntl
from itertools import islice
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
import uuid

RUN_NAME = re.compile(r"\d{19}-[a-f0-9]{32}")
STAGE_NAME = re.compile(r"[a-zA-Z0-9_-]+")
LABELS = {"skipped": "bỏ qua", "passed": "đạt", "failed": "lỗi"}


def parallel(meminfo):
    match = re.search(r"^MemAvailable:\s+(\d+) kB", meminfo, re.M)
    return bool(match and int(match[1]) >= 6 * 1024 * 1024)


def configuration(jobs, concurrent):
    independent, gradle = [], []
    for name, (files, _) in jobs.items():
        group = gradle if "gradlew" in files else independent
        group.append({"name": name, "run": f'python3 "$PA_CI_STAGE" {name}'})
    if gradle:
        independent.append({"name": "gradle", "group": {"jobs": gradle}})
    return {"phoneagent": {"parallel": concurrent, "jobs": independent}}


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def new_run(home):
    run = home / "runs" / f"{time.time_ns()}-{uuid.uuid4().hex}"
    run.mkdir(parents=True)
    return run


def publish(home, run, result):
    result["run"] = run.name
    save(run / "result.json", result)
    index = home / "ket-qua"
    index.mkdir(exist_ok=True)
    save(index / f"{result['sha']}.json", result)


def history(home, prefix=""):
    for path in sorted((home / "runs").glob("*/result.json"), reverse=True):
        run = path.parent
        if run.is_symlink() or path.is_symlink() or not RUN_NAME.fullmatch(run.name):
            continue
        record = json.loads(path.read_text())
        if (record.get("run") == run.name and re.fullmatch("[0-9a-f]{40,64}", record["sha"])
                and record["sha"].startswith(prefix)):
            yield run, record


def useful(path):
    suffix = path.suffix.lower()
    if suffix == ".apk":
        return True
    if "_bang-chung" in path.parts or "/build/outputs/connected_android_test_additional_output/" in f"/{path}":
        return suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".mkv"}
    if "build" not in path.parts[:-1]:
        return False
    output = path.parts[path.parts.index("build") + 1:]
    report = output[0] in {"reports", "test-results"} or output[:2] == ("outputs", "androidTest-results")
    return (report or path.name.startswith(("lint", "test"))) and (
        suffix in {".html", ".htm", ".xml", ".txt", ".json", ".sarif", ".css", ".js", ".png", ".svg"})


def collect(source, target, log):
    remaining = 200_000_000
    candidates = []

    def fail(error):
        raise error

    for root, dirs, files in os.walk(source, onerror=fail):
        dirs[:] = [name for name in dirs if not name.startswith(".")]
        for name in files:
            if name.startswith(".") or name.lower() in {"auth.json", "credentials.json"}:
                continue
            path = Path(root) / name
            relative = path.relative_to(source)
            if not useful(relative):
                continue
            info = path.lstat()
            if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                candidates.append((info.st_size, relative))
    # Giữ nhiều báo cáo nhỏ trước APK hay clip lớn.
    for size, relative in sorted(candidates):
        if size > remaining:
            print(f"Bỏ qua vì vượt 200 MB: {relative}", file=log)
            continue
        dest = target / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, dest)
        remaining -= size
    if target.exists():
        print(f"Sản phẩm: {target}", file=log)


def clean(home):
    # Không dùng đường dẫn log từ JSON để quyết định nơi xóa.
    for run, item in list(history(home))[20:]:
        latest = home / "ket-qua" / f"{item['sha']}.json"
        if latest.is_file() and json.loads(latest.read_text()).get("run") == run.name:
            latest.unlink()
        target = home / "ket-qua" / run.name
        if item.get("artifacts") == str(target) and target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        for name in item["stages"]:
            if not STAGE_NAME.fullmatch(name):
                continue
            for ext in ("log", "json", "tmp"):
                (run / f"{name}.{ext}").unlink(missing_ok=True)
        for file in ("ci.log", "lefthook.json", "emulator", "result.json"):
            (run / file).unlink(missing_ok=True)
        vm = run / "vm"
        if (vm.is_dir() and not vm.is_symlink() and not (vm / "pid").exists()
                and not (vm / "session").exists()):
            for name in ("lock", "emulator.log", "emulator-host.log", "emulator-swiftshader_indirect.log"):
                (vm / name).unlink(missing_ok=True)
            if not any(vm.iterdir()):
                vm.rmdir()
        if not any(run.iterdir()):
            run.rmdir()


def ticket(home, sha):
    # Hai yêu cầu cùng SHA được xếp nối đuôi. Đổi SHA tạo vé mới kể cả A → B → A.
    with (home / "queue.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = home / "latest"
        if path.exists():
            previous = json.loads(path.read_text())
            if previous["sha"] == sha:
                return previous
        current = dict(sha=sha, id=uuid.uuid4().hex)
        save(path, current)
        return current


def stop_jobs(run, owner=None):
    # Lefthook và máy ảo có thể tách nhóm. Chỉ dừng đúng lượt, kể cả khi PID được dùng lại.
    marker = os.fsencode(f"PA_CI_RUN={run}")
    deadline = time.monotonic() + 1
    while True:
        found = False
        for entry in Path("/proc").glob("[0-9]*"):
            try:
                if entry.name == owner or entry.stat().st_uid != os.getuid():
                    continue
                pid = int(entry.name)
                fd = os.pidfd_open(pid)
                try:
                    if marker not in (entry / "environ").read_bytes().split(b"\0"):
                        continue
                    # Trước tat, giữ cả nhóm do setsid tạo để máy không sinh lại tiến trình con.
                    if owner and str(os.getpgid(pid)) == owner:
                        continue
                    args = (entry / "cmdline").read_bytes().split(b"\0")
                    if b"org.gradle.launcher.daemon.bootstrap.GradleDaemon" in args or b"fork-server" in args:
                        continue
                    sig = signal.SIGTERM if time.monotonic() < deadline else signal.SIGKILL
                    signal.pidfd_send_signal(fd, sig)
                    found = True
                finally:
                    os.close(fd)
            except (FileNotFoundError, ProcessLookupError, PermissionError):
                continue
        if not found:
            return
        if time.monotonic() > deadline + 5:
            raise TimeoutError(f"Không dừng được tiến trình của {run}")
        time.sleep(.05)


def load_jobs(source, mode, env, log):
    stage = source / "ops/ci/stage.py"
    if not stage.is_file():
        raise ValueError("SHA thiếu ops/ci/stage.py")
    listing = subprocess.check_output(
        [sys.executable, "-B", "-c", "import json, sys; from stage import stages; "
         "print(json.dumps(stages(sys.argv[1] == 'day-du')))", mode],
        env=env, cwd=stage.parent, stderr=log)
    plan = json.loads(listing)
    if not plan or not isinstance(plan, dict) or not all(map(STAGE_NAME.fullmatch, plan)):
        raise ValueError("Danh sách tầng rỗng hoặc không hợp lệ")
    env.update(PA_CI_STAGE=str(stage), PA_CI_MODE=mode)
    return plan


def stage_result(run, job, log):
    try:
        result = json.loads((run / f"{job}.json").read_text())
        if result["status"] in LABELS and {"exit_code", "seconds", "log"} <= result.keys():
            return result
    except (FileNotFoundError, ValueError, TypeError, KeyError) as exc:
        print(exc, file=log)
    print(f"Thiếu hoặc hỏng kết quả {job}", file=log)
    return dict(status="failed", exit_code=None, seconds=0, log=str(run / "ci.log"))


def finish(home, env, record, code):
    # Chỉ gọi khi giữ run.lock. Dùng mã lượt để suy ra đường dẫn, không xóa theo đường dẫn từ JSON.
    name = record["run"]
    run = home / "runs" / name
    source = home / f"src-{name}"
    target = home / "ket-qua" / name
    vm = run / "vm"
    # T-003 ghi PID ở đầu session. Lượt từ SHA cũ có thể chỉ có tệp pid.
    sessions = (vm / "session", vm / "pid")
    if (not RUN_NAME.fullmatch(name) or not re.fullmatch("[0-9a-f]{40,64}", record["sha"])
            or not all(map(STAGE_NAME.fullmatch, record["stages"]))
            or any(p.is_symlink() for p in (run, source, target, vm, *sessions))):
        raise ValueError("Dấu lượt CI không hợp lệ")
    env = dict(env, PA_CI_RUN=str(run), PA_STATE=str(vm), PA_PORT=record.pop("port"))
    with (run / "ci.log").open("a") as log:
        if code:
            state = next((p for p in sessions if p.is_file()), None)
            fields = state.read_text(errors="replace").split(maxsplit=1) if state else []
            stop_jobs(run, fields[0] if fields else None)
        if (run / "emulator").exists() or any(p.is_file() for p in sessions):
            try:
                subprocess.run(["bash", "ops/may_ao.sh", "tat"], env=env, cwd=source,
                               stdout=log, stderr=log, check=True, timeout=45)
            except (OSError, subprocess.SubprocessError) as exc:
                print(f"may_ao.sh tat lỗi, dừng tiến trình theo dấu lượt: {exc}", file=log)
                code = code or 1
            # Kể cả khi tat lỗi hoặc bat bị ngắt giữa chừng, chỉ dừng theo PA_CI_RUN.
            stop_jobs(run)
            for path in sessions:
                path.unlink(missing_ok=True)
            (run / "emulator").unlink(missing_ok=True)
        if source.exists():
            collect(source, target, log)
            shutil.rmtree(source)
        results = {job: stage_result(run, job, log) for job in record["stages"]}
    if any(result["status"] == "failed" for result in results.values()):
        code = code or 1
    record.update(exit_code=code, seconds=round((time.time_ns() - int(name[:19])) / 1e9, 4),
                  stages=results, artifacts=str(target) if target.exists() else None)
    publish(home, run, record)
    (home / "active.json").unlink()
    if code == 130:
        print(f"Đã dọn lượt bị ngắt (mã 130) → {run}/ci.log")
        return code
    for job, result in results.items():
        label = LABELS[result["status"]]
        print(f"{job}: {label} ({result['seconds']}s) {result['log']}")
    if target.exists():
        print(f"Sản phẩm: {target}")
    return code


def execute(home, sha, mode, env):
    run = new_run(home)
    source = home / f"src-{run.name}"
    config = run / "lefthook.json"
    env.update(LEFTHOOK_CONFIG=str(config), OTEL_SDK_DISABLED="true", PA_CI_RUN=str(run))
    record = dict(run=run.name, sha=sha, mode=mode, stages=[], port=env.get("PA_PORT", ""),
                  parallel=parallel(Path("/proc/meminfo").read_text()))
    save(home / "active.json", record)
    print(f"{mode} {sha} → {run}/ci.log", flush=True)
    code = 0
    with (run / "ci.log").open("w") as log:
        try:
            subprocess.run(["git", "-c", "advice.detachedHead=false", "clone", "--quiet",
                            "--no-local", f"--revision={sha}", str(Path.cwd()), source],
                           env=env, stdout=log, stderr=log, check=True)
            jobs = load_jobs(source, mode, env, log)
            record["stages"] = list(jobs)
            save(home / "active.json", record)
            save(config, configuration(jobs, record["parallel"]))
            runner = subprocess.check_output(["bash", "ops/ci/cai.sh"], env=env, cwd=source,
                                             stderr=log, text=True).strip()
            subprocess.run([runner, "run", "phoneagent", "--no-auto-install", "--no-tty"],
                           env=env, cwd=source, stdout=log, stderr=log, check=True)
        except KeyboardInterrupt:
            code = 130
            print("Đã hủy", file=log)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(exc, file=log)
            code = 1
    return finish(home, env, record, code)


def main():
    parser = argparse.ArgumentParser(prog="ops/ci.sh", add_help=False)
    parser.add_argument("mode", choices=["nhanh", "day-du", "xem", "don"])
    parser.add_argument("sha", nargs="?")
    args = parser.parse_args()
    home = Path(os.environ["PA_CI_HOME"])
    home.mkdir(parents=True, exist_ok=True)
    if any((home / name).is_symlink() for name in ("runs", "ket-qua", "active.json")):
        parser.error("Thư mục kết quả và dấu lượt CI không được là liên kết")
    if args.mode == "xem":
        for run, item in islice(history(home, args.sha or ""), 10):
            stamp = time.strftime("%F %T", time.localtime(int(run.name[:19]) / 1e9))
            print(stamp, item["sha"][:12], item["mode"], f"mã {item['exit_code']}",
                  f"{item['seconds']}s", run)
        return 0
    if args.mode == "don" and args.sha:
        parser.error("don giữ 20 lượt mới nhất trên mọi SHA")
    env = {key: os.environ[key] for key in ("HOME", "PATH", "LANG", "PA_CI_HOME", "JAVA_HOME",
           "ANDROID_HOME", "ANDROID_SDK_ROOT", "ANDROID_USER_HOME", "ANDROID_AVD_HOME",
           "GRADLE_USER_HOME", "PA_CI_UI_WAIT", "PA_STATE", "PA_PORT") if key in os.environ}
    env.setdefault("ANDROID_HOME", env.get("ANDROID_SDK_ROOT", str(Path.home() / "Android/Sdk")))
    env.setdefault("GRADLE_USER_HOME", str(Path.home() / ".gradle"))
    if args.mode != "don":
        if args.sha is not None and not re.fullmatch("[a-fA-F0-9]{4,64}", args.sha):
            parser.error("Cần SHA Git hợp lệ")
        rev = (args.sha or "HEAD") + "^{commit}"
        try:
            sha = subprocess.check_output(["git", "rev-parse", "--verify", rev],
                                          text=True, env=env).strip()
        except subprocess.CalledProcessError:
            parser.error("Không tìm thấy commit")
        current = ticket(home, sha)
    with (home / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        active = home / "active.json"
        if active.exists():
            finish(home, env, json.loads(active.read_text()), 130)
        if args.mode == "don":
            clean(home)
            return 0
        if json.loads((home / "latest").read_text()) != current:
            print(f"SHA mới đã thay lượt chờ {sha}")
            return 3
        return execute(home, sha, args.mode, env)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    signal.signal(signal.SIGHUP, signal.default_int_handler)
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Lỗi CI: {exc}")
