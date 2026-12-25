"""Một job Lefthook ghi nhật ký và mã thoát riêng, kể cả khi thiếu lệnh."""
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def stages(full):
    # Tên tầng -> (file cần có, lệnh). Các tác vụ Gradle dùng chung thư mục build.
    jobs = {
        "guard": (["ops/guard.py"], ["python3", "ops/guard.py"]),
        "skills": (["ops/guard.py"], ["python3", "ops/guard.py", "--skills"]),
        "check": (["Makefile"], ["make", "check"]),
        "test": (["Makefile", "gradlew"], ["make", "test"]),
    }
    if full:
        for task in ("lint", "assembleDebug", "assembleRelease"):
            jobs[task] = (["gradlew"], ["./gradlew", task])
        jobs["ui"] = (["gradlew", "ops/may_ao.sh"], None)
    return jobs


EMULATOR = ["bash", "ops/may_ao.sh"]
READY = re.compile(r"Pixel6_API35 redmi \((?:[^,()\r\n]+, )*(emulator-5580)(?:, [^,()\r\n]+)*\)")


def wait_for_emulator(lock, log):
    # trang-thai tự lấy khóa chung. Chỉ giữ khóa sau khi script đã nhả,
    # bat vẫn kiểm tra cổng nếu có người khác vừa bật máy.
    deadline = time.monotonic() + min(300, int(os.environ.get("PA_CI_UI_WAIT", "120")))
    while (remaining := deadline - time.monotonic()) > 0:
        code = subprocess.call([*EMULATOR, "trang-thai"], timeout=remaining,
                               stdout=log, stderr=log)
        if code == 3:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except BlockingIOError:
                pass
        elif code != 0:
            raise RuntimeError(f"Không đọc được trạng thái máy ảo, mã {code}")
        time.sleep(min(.5, remaining))
    raise RuntimeError("Hết hạn chờ máy ảo đang bận")


def ui(run, log):
    shared = Path(os.environ.get("PA_STATE") or Path.home() / ".cache/phoneagent/may-ao")
    shared.mkdir(parents=True, exist_ok=True)
    with (shared / "lock").open("a") as lock:
        wait_for_emulator(lock, log)
        # T-003 chỉ tắt máy có PID và hồ sơ trong PA_STATE của chính lượt này.
        os.environ["PA_STATE"] = str(run / "vm")
        started = subprocess.run([*EMULATOR, "bat"], stdout=subprocess.PIPE,
                                 text=True, stderr=log)
        print(started.stdout, file=log, flush=True)
        started.check_returncode()
        if "đã chạy sẵn" in started.stdout.casefold():
            raise RuntimeError("Máy ảo đã có người dùng")
        return test_device(run, log)


def test_device(run, log):
    marker = run / "emulator"
    marker.touch()
    try:
        status = subprocess.check_output([*EMULATOR, "trang-thai"], text=True, stderr=log, timeout=15)
        print(status, file=log, flush=True)
        match = READY.fullmatch(status.strip())
        if not match:
            raise RuntimeError("Cần Pixel6_API35 hồ sơ redmi trên emulator-5580")
        env = dict(os.environ, ANDROID_SERIAL=match.group(1))
        code = subprocess.call(["./gradlew", "connectedDebugAndroidTest"], env=env, stdout=log, stderr=log)
    finally:
        shutdown = subprocess.call([*EMULATOR, "tat"], stdout=log, stderr=log, timeout=45)
        if shutdown:
            print(f"Tắt máy ảo lỗi {shutdown}", file=log)
        else:
            marker.unlink()
    return code or shutdown


def main(name):
    run = Path(os.environ["PA_CI_RUN"])
    log_path = run / f"{name}.log"
    files, command = stages(os.environ.get("PA_CI_MODE", "day-du") == "day-du")[name]
    start = time.monotonic()
    code = None
    with log_path.open("w") as log:
        missing = [path for path in files if not Path(path).is_file()]
        if missing:
            print("bỏ qua vì thiếu", ", ".join(missing), file=log)
        else:
            try:
                code = subprocess.call(command, stdout=log, stderr=log) if command else ui(run, log)
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
                print(exc, file=log)
                code = getattr(exc, "returncode", 1)
    status = "skipped" if missing else ("failed" if code else "passed")
    result = dict(exit_code=code, status=status, log=str(log_path),
                  seconds=round(time.monotonic() - start, 4))
    tmp = run / f"{name}.tmp"
    tmp.write_text(json.dumps(result))
    tmp.replace(run / f"{name}.json")
    return int(bool(code))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
