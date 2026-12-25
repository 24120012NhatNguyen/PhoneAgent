#!/usr/bin/env python3
"""Chia job GPU lên nhiều tài khoản Kaggle. Chữ `kaggle` in ra chỉ để so mẫu. Cách dùng: docs/gpu.md."""
import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from guard import SECRET

ROOT = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("PA_GPU_SO") or Path.home() / ".local/share/phoneagent/gpu.json")
RESULTS = Path(os.environ.get("PA_GPU_BANG_CHUNG") or ROOT / "_bang-chung" / "gpu")
LOG = STATE.with_name("kaggle.log")
WAITS = [float(x) for x in os.environ.get("PA_KAGGLE_CHO", "2,8").split(",") if x]
ACTIVE = ("dang-day", "dang-chay")
UNKNOWN = "chua-ro"
BATCH_KEYS = {"ten", "goc", "cau_hinh", "gio_uoc_tinh", "gio_toi_da", "internet"}
# Bổ sung cho bộ lọc khóa của guard.py: phép gán mật khẩu, token.
ASSIGNED = (r"""(?i)(api[_-]?key|token|secret|password|mat_khau)["']?\s*[:=]\s*"""
            r"""["'](?=[^"']*\d)(?=[^"']*[A-Za-z])[A-Za-z0-9_+/=-]{16,}["']""")
TEMPLATE = '{"ten": "thu-router", "goc": "train.py", "gio_uoc_tinh": 1.5, "cau_hinh": [{"ten": "lr1", "lr": 0.001}]}'


def require(condition, message, code=2):
    """Không đạt thì in một dòng rồi thoát."""
    if not condition:
        print(f"Từ chối: {message}" if code == 2 else message, file=sys.stderr)
        raise SystemExit(code)


class Kaggle:
    """Lệnh `kaggle` dưới từng token. Chữ nó in ra chỉ để so mẫu, không bao giờ được in lại."""

    def __init__(self):
        folder = Path(os.environ.get("PA_KAGGLE_TOKENS") or Path.home() / ".kaggle" / "tokens")
        files = sorted(p for p in folder.glob("[!.]*") if p.is_file())
        require(files, "không thấy file token nào trong thư mục token")
        self.tokens = {f"k{i:02d}": path for i, path in enumerate(files, 1)}
        self.users = {}  # tên tài khoản chỉ nằm trong bộ nhớ

    def run(self, label, args, timeout=120, pass_fds=()):
        """Trả (mã thoát, chữ thô); bản thô ghi thêm vào nhật ký 0600."""
        try:
            token = self.tokens[label].read_text(encoding="utf-8").strip()
        except (KeyError, OSError, UnicodeError):
            token = ""
        if len(token.split()) != 1:
            return 1, ""
        env = {k: v for k, v in os.environ.items() if not k.startswith("KAGGLE_")}
        env["KAGGLE_API_TOKEN"] = token
        try:
            done = subprocess.run(["kaggle", *args], env=env, stdin=subprocess.DEVNULL, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=timeout, pass_fds=pass_fds)
            code, text = done.returncode, done.stdout + done.stderr
        except subprocess.TimeoutExpired:
            code, text = 124, "quá giờ\n"
        except OSError:
            require(False, "không chạy được lệnh kaggle; kiểm PATH")
        with open(os.open(LOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600), "a", encoding="utf-8") as log:
            os.fchmod(log.fileno(), 0o600)
            log.write(f"=== {time.strftime('%F %T')} {label} {' '.join(args)} -> {code}\n{text.replace(token, '***')}\n")
        return code, text

    def ask(self, label, args, pattern, timeout=120):
        """Lệnh chỉ đọc: lỗi thì thử lại có giãn cách. Trả dòng khớp `pattern`, hoặc None."""
        for wait in [*WAITS, None]:
            code, text = self.run(label, args, timeout)
            if code == 0:
                return re.search(pattern, text, re.M)
            if wait is not None:
                time.sleep(wait)

    def user(self, label):
        """Tên tài khoản của token. None nếu token hỏng, để không mượn tài khoản khác trên máy."""
        if label not in self.users:
            found = self.ask(label, ["config", "view"], r"^- username: (\S+)\n- auth_method: (\w+)$")
            self.users[label] = found[1] if found and found[2] == "ACCESS_TOKEN" else None
        return self.users[label]

    def status(self, label, slug):
        """Trạng thái Kaggle báo, hoặc "chua-ro". Tham số không kèm tên tài khoản."""
        line = rf'^{re.escape(slug)} has status "KernelWorkerStatus\.([A-Z_]+)"$'
        found = self.user(label) and self.ask(label, ["kernels", "status", slug], line)
        return found[1] if found else UNKNOWN

    def short_of_quota(self, label, hours):
        """True khi `kaggle quota` báo còn ít hơn `hours` giờ GPU. Không đọc được thì coi như còn."""
        found = self.ask(label, ["quota", "-v"], r"^GPU,[^,]*,([\d.]+)h,")
        return bool(found) and float(found[1]) < hours


def open_ledger():
    """Khóa sổ (chờ tối đa 10 giây, giữ tới khi thoát). Trả (file khóa, dữ liệu, hàm ghi nguyên tử)."""
    STATE.parent.mkdir(parents=True, exist_ok=True)
    lock = open(f"{STATE}.lock", "a")
    signal.signal(signal.SIGALRM, lambda *_: require(False, "sổ đang bận vì một lệnh khác; chạy lại sau", 1))
    signal.setitimer(signal.ITIMER_REAL, float(os.environ.get("PA_GPU_KHOA") or 10))
    fcntl.flock(lock, fcntl.LOCK_EX)
    signal.setitimer(signal.ITIMER_REAL, 0)
    try:
        data = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"da_thu": {}, "dot": {}}
    except ValueError:
        require(False, "sổ hỏng; không ghi đè, hãy xem lại bằng tay")

    def save():
        handle, temp = tempfile.mkstemp(dir=STATE.parent, prefix=".gpu-")  # quyền 0600
        with open(handle, "w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=1)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, STATE)

    return lock, data, save


def build_code(source, suffix, config):
    """Chèn cấu hình vào đầu bản sao script (sau `from __future__`) hoặc notebook. CLI tự xóa đầu ra cũ."""
    payload = json.dumps(config, ensure_ascii=False, sort_keys=True)
    preamble = (f"import os, pathlib\nos.environ['PA_CAU_HINH'] = {payload!r}\n"
                "pathlib.Path('cau_hinh.json').write_text(os.environ['PA_CAU_HINH'], encoding='utf-8')\n")
    if suffix == ".ipynb":
        notebook = json.loads(source)
        first = {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": preamble}
        if notebook.get("nbformat_minor", 0) >= 5:
            first["id"] = "pa-cau-hinh"
        notebook["cells"].insert(0, first)
        return json.dumps(notebook, ensure_ascii=False)
    after = max((m.end() for m in re.finditer(r"(?m)^from __future__ import .*\n", source)), default=0)
    code = source[:after] + preamble + source[after:]
    compile(code, "goc", "exec")  # lỗi cú pháp thì báo ngay, đừng tốn một phiên GPU
    return code


def load_batch(file):
    """Đọc và kiểm file đợt. Mọi lý do từ chối đều xảy ra ở đây, trước khi gửi bất cứ gì."""
    try:
        file = Path(file)
        spec = json.loads(file.read_text(encoding="utf-8"))
        # Không chép tên trường lạ ra: nó có thể là thứ bị dán nhầm.
        require(isinstance(spec, dict) and not set(spec) - BATCH_KEYS,
                f"file đợt phải là object JSON, chỉ nhận: {', '.join(sorted(BATCH_KEYS))}")
        name, items = spec.get("ten"), spec.get("cau_hinh")
        require(isinstance(items, list) and items and all(isinstance(x, dict) for x in items),
                "`cau_hinh` phải là danh sách object, không rỗng")
        names = [str(item.get("ten", f"j{i:02d}")) for i, item in enumerate(items, 1)]
        require(re.fullmatch(r"[a-z0-9-]{1,24}", str(name)) and len(set(names)) == len(names)
                and all(re.fullmatch(r"[a-z0-9-]{1,14}", x) for x in names),
                "tên chỉ gồm a-z, 0-9, gạch nối; `ten` đợt tối đa 24 ký tự, job tối đa 14 và không trùng")
        hours, cap = spec.get("gio_uoc_tinh"), spec.get("gio_toi_da")
        require(all(type(x) in (int, float) and 0 < x <= 1000 for x in (hours, 1 if cap is None else cap)),
                "`gio_uoc_tinh`, `gio_toi_da` phải là số giờ trên 0, không quá 1000")
        require(isinstance(spec.get("internet", False), bool), "`internet` phải là true hoặc false")
        source_path = file.parent / spec["goc"]
        suffix = source_path.suffix
        require(suffix in (".py", ".ipynb"), "`goc` phải là .py hoặc .ipynb")
        source = source_path.read_text(encoding="utf-8")
        configs = {job: {**item, "ten": job} for job, item in zip(names, items)}
        # Soát đúng thứ sẽ gửi cho từng job; bỏ dấu thoát để dấu nháy không che được phép gán.
        texts = [str(file.resolve()), str(source_path.resolve())]
        texts += [build_code(source, suffix, config).replace("\\", "") for config in configs.values()]
        for text in texts:
            require("phoneagent-kin" not in text.lower(), "đường dẫn hay nội dung dính thư mục kín, không đẩy")
            require(not SECRET.search(text.encode()) and not re.search(ASSIGNED, text),
                    "nội dung có thứ giống khóa, không đẩy")
        stamp = (json.dumps(spec, sort_keys=True, ensure_ascii=False) + "\0" + source).encode()
    except (OSError, ValueError, SyntaxError, KeyError, TypeError, AttributeError) as error:
        require(False, f"không đọc được file đợt hoặc `goc` ({type(error).__name__})")
    return {"ten": name, "hash": hashlib.sha256(stamp).hexdigest(), "source": source, "suffix": suffix,
            "configs": configs, "internet": spec.get("internet", False), "hours": hours, "cap": cap}


def push_lock(name, job):
    """Chỉ lệnh đẩy giữ khóa này khi cha chết. Khóa sổ vẫn được nhả."""
    lock = open(f"{STATE}.{name}.{job['ten']}.lock", "a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        require(False, f"Job {job['ten']} đang bận đẩy, chờ rồi chạy lại day.", 1)
    return lock


def send(kaggle, batch, job, save):
    """Đẩy job đã gán token và mã kernel. Trả trạng thái mới; "dang-day" nghĩa là chưa rõ đã tới hay chưa."""
    job["trang_thai"] = "dang-day"
    save()  # ghi trước khi gửi: bị giết giữa chừng thì lần sau biết phải hỏi mã nào
    notebook, code_file = batch["suffix"] == ".ipynb", "goc" + batch["suffix"]
    metadata = {"id": f"{kaggle.user(job['token'])}/{job['slug']}", "title": job["slug"], "code_file": code_file,
                "language": "python", "kernel_type": "notebook" if notebook else "script",
                "is_private": True, "enable_gpu": True, "enable_internet": batch["internet"]}
    with push_lock(batch["ten"], job) as lock, tempfile.TemporaryDirectory(prefix="pa-kg-") as folder:
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
        code = build_code(batch["source"], batch["suffix"], batch["configs"][job["ten"]])
        Path(folder, code_file).write_text(code, encoding="utf-8")
        args = ["kernels", "push", "-p", folder, "--accelerator", "NvidiaTeslaT4"]
        args += ["-t", str(int(batch["cap"] * 3600))] if batch["cap"] else []
        exit_code, text = kaggle.run(job["token"], args, timeout=300, pass_fds=(lock.fileno(),))
    # Kaggle từ chối vẫn thoát 0, nên chỉ tin đúng hai dòng này; không thấy thì hỏi trạng thái.
    if exit_code == 0 and re.search(r"^Kernel version (\d+ )?successfully pushed\.", text, re.M):
        job["trang_thai"] = "dang-chay"
    elif exit_code == 0 and re.search(r"^Kernel push error: ", text, re.M):
        job["trang_thai"] = "loi"
    elif kaggle.status(job["token"], job["slug"]) != UNKNOWN:
        job["trang_thai"] = "dang-chay"
    save()
    if job["trang_thai"] != "dang-chay":
        print(f"{job['token']} {job['ten']}: {UNKNOWN if job['trang_thai'] == 'dang-day' else 'loi'}; xem {LOG}")
    return job["trang_thai"]


def refresh(kaggle, data, save, retry=None):
    """Hỏi Kaggle về mọi job chưa ngã ngũ, của mọi đợt, để biết token nào đã rảnh."""
    for name, record in data["dot"].items():
        for job in record["jobs"]:
            if job["trang_thai"] not in ACTIVE:
                continue
            if retry == (name, job["ten"]) and job["trang_thai"] == "dang-day":
                # Thử trước khi hỏi trạng thái. Khóa sổ ngăn lệnh mới tới khi gửi lại.
                push_lock(name, job).close()
            state = kaggle.status(job["token"], job["slug"])
            if state == UNKNOWN:
                print(f"{job['token']} {name}/{job['ten']}: {state}")
                continue
            done = {"COMPLETE": "xong", "ERROR": "loi", "CANCEL_ACKNOWLEDGED": "huy"}
            job["trang_thai"] = done.get(state, "dang-chay")
            if state == "ERROR" and kaggle.short_of_quota(job["token"], 0.05):
                print(f"{job['token']} {name}/{job['ten']}: hết giờ GPU, lệnh day sẽ tìm token khác")
                job["het_gio"] = True  # giữ mã lần lỗi cho lay tới khi có lượt đẩy mới
            save()


def fetch(kaggle, batch_name, job):
    """True/False: bản tải có `ket_qua.json` đọc được hay không; None: tải hỏng."""
    target = RESULTS / batch_name / job["ten"]
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():  # lần trước bị giết giữa hai lệnh đổi tên
        backups = (p for p in target.parent.glob(f".{target.name}-*-cu")
                   if p.name.rsplit("-", 2)[0] == f".{target.name}" and p.is_dir() and not p.is_symlink())
        backup = max(backups, key=lambda p: p.stat().st_ctime_ns, default=None)
        if backup:
            os.replace(backup, target)
    folder = Path(tempfile.mkdtemp(prefix=f".{job['ten']}-", dir=target.parent))
    old = folder.with_name(folder.name + "-cu")
    try:
        args = ["kernels", "output", job["slug"], "-p", str(folder), "-o"]
        if not (kaggle.user(job["token"]) and kaggle.ask(job["token"], args, "^", 1800)):
            print(f"{job['token']} {job['ten']}: không tải được; xem {LOG}")
            return None
        try:
            good = json.loads((folder / "ket_qua.json").read_text(encoding="utf-8")) is not None
        except (OSError, ValueError):
            good = False
        if good or not target.exists():  # bản thiếu kết quả không được thay bản cũ
            if target.exists():
                os.replace(target, old)
            try:
                os.replace(folder, target)
            except OSError:
                if old.exists():
                    os.replace(old, target)
                raise
            shutil.rmtree(old, ignore_errors=True)  # chỉ xóa bản cũ khi bản mới đã vào chỗ
        return good
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def dispatch(kaggle, batch, data, record, save, push_all):
    """Đẩy job đang chờ cho token còn rảnh. Trả False khi phải dừng vì có việc cần người xem."""
    jobs = record["jobs"]
    pending = [job for job in jobs if job["trang_thai"] == "cho" or job.get("het_gio")]
    if push_all:
        record["mo"] = True  # nhớ lại, để lần `day` sau đẩy tiếp các job còn chờ
    if pending and not record.get("mo"):
        gate = jobs[0]  # job dò đường: xong và có kết quả thì mới mở phần còn lại
        if gate in pending:
            pending = [gate]
        elif gate["trang_thai"] != "xong":
            print(f"Job dò đường {gate['ten']}: {gate['trang_thai']}, chưa đẩy phần còn lại.")
            return gate["trang_thai"] in ACTIVE
        else:
            good = fetch(kaggle, batch["ten"], gate)
            if good is False:
                gate["trang_thai"] = "loi"
                print(f"Job dò đường {gate['ten']}: xong nhưng không có ket_qua.json đọc được.")
            if not good:
                return False
            record["mo"] = True
    busy = {j["token"] for r in data["dot"].values() for j in r["jobs"] if j["trang_thai"] in ACTIVE}
    free = [label for label in kaggle.tokens if label not in busy]
    for job in pending:
        while free:
            label = free.pop(0)
            if not kaggle.user(label) or kaggle.short_of_quota(label, batch["hours"]):
                print(f"{label}: nghỉ (token không vào được hoặc không đủ giờ GPU)")
                continue
            job.pop("het_gio", None)
            job.update(token=label, slug=f"pa-{batch['ten']}-{job['ten']}-{os.urandom(3).hex()}")
            if send(kaggle, batch, job, save) == "dang-day":
                return False
            break
    if pending and not busy and all(job["trang_thai"] == "cho" for job in pending):
        print("Không còn token nào dùng được lúc này.")
        return False
    return True


def show(name, record):
    states = [job["trang_thai"] for job in record["jobs"]]
    print(f"Đợt {name}: " + ", ".join(f"{state} {states.count(state)}" for state in sorted(set(states))))
    for job in record["jobs"]:
        print(f"  {job['ten']:<14} {job['trang_thai']:<10} {job['token'] or '-'}")


def cmd_thu(args, data, save):
    batch = args.batch
    data["da_thu"][batch["ten"]] = batch["hash"]
    save()
    total = len(batch["configs"]) * batch["hours"]
    print(f"Đợt {batch['ten']}: {len(batch['configs'])} job, khoảng {total:g} giờ GPU tổng cộng.")
    print(f"GPU T4, kernel riêng tư, internet {'BẬT' if batch['internet'] else 'tắt'}.")
    for name, config in batch["configs"].items():
        print(f"  {name}: {json.dumps(config, ensure_ascii=False)}")
    print("Chưa gửi gì. Đẩy bằng lệnh `day` với đúng file này.")
    return 0


def cmd_day(args, data, save):
    batch, name = args.batch, args.batch["ten"]
    require(data["da_thu"].get(name) == batch["hash"],
            "nội dung này chưa được xem trước hoặc đã đổi; chạy `thu` với file này đã")
    kaggle = Kaggle()
    refresh(kaggle, data, save, retry=(name, args.day_lai))
    record = data["dot"].get(name)
    if record and record["hash"] != batch["hash"]:
        require(not any(job["trang_thai"] in (*ACTIVE, "xong") for job in record["jobs"]),
                "đợt này đã có job chạy hoặc xong với nội dung khác; đổi tên đợt")
        require(args.lai or not any(job["trang_thai"] == "huy" for job in record["jobs"]),
                "đợt này có job đã hủy, dùng --lai để mở lại hoặc đổi tên đợt")
        record = None
    if record is None:
        record = data["dot"][name] = {"hash": batch["hash"], "jobs": [
            {"ten": job, "trang_thai": "cho", "token": None, "slug": None} for job in batch["configs"]]}
    for job in record["jobs"]:
        if args.lai and job["trang_thai"] in ("loi", "huy") and not job.get("het_gio"):
            job.update(trang_thai="cho", token=None, slug=None)
        # Người dùng đã tự xem trên web: gửi lại đúng token và mã cũ, không sinh kernel thứ hai.
        if job["ten"] == args.day_lai and job["trang_thai"] == "dang-day" and kaggle.user(job["token"]):
            send(kaggle, batch, job, save)
    save()
    advanced = not any(job["trang_thai"] == "dang-day" for job in record["jobs"])
    if advanced:
        advanced = dispatch(kaggle, batch, data, record, save, args.tat_ca)
    stuck = next((job["ten"] for job in record["jobs"] if job["trang_thai"] == "dang-day"), None)
    if stuck:
        print(f"Job {stuck} chưa rõ đã tới Kaggle hay chưa. Chờ lệnh đẩy cũ kết thúc, xem trang Kaggle, "
              f"chắc chưa có thì chạy `day <file> --day-lai {stuck}`.")
    save()
    show(name, record)
    return 1 if not advanced or any(job["trang_thai"] == "loi" for job in record["jobs"]) else 0


def cmd_xem(args, data, save):
    if data["dot"]:
        refresh(Kaggle(), data, save)
    for name, record in data["dot"].items():
        show(name, record)
    return 0


def cmd_lay(args, data, save):
    kaggle, problem = Kaggle(), False
    refresh(kaggle, data, save)
    for job in data["dot"][args.muc]["jobs"]:
        state = job["trang_thai"]
        good = fetch(kaggle, args.muc, job) if state in ("xong", "loi") and job["slug"] else None
        problem = problem or state == "loi" or (state == "xong" and not good)
        where = RESULTS / args.muc / job["ten"]
        print(f"{job['ten']}: {state}" + (f", {where}" if good else ", chưa có ket_qua.json mới"))
    return int(problem)


def cmd_dung(args, data, save):
    record = data["dot"][args.muc]
    for job in record["jobs"]:
        if job["trang_thai"] == "cho" or job.pop("het_gio", False):
            job["trang_thai"] = "huy"
    save()
    show(args.muc, record)
    running = [job for job in record["jobs"] if job["trang_thai"] in ACTIVE]
    for job in running:  # đường dẫn không kèm tên tài khoản
        print(f"Còn chạy: đăng nhập tài khoản của {job['token']}, mở https://www.kaggle.com/work/code, "
              f"chọn {job['slug']} rồi dừng tay.")
    return int(bool(running))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Đẩy job GPU song song lên Kaggle.")
    parser.add_argument("lenh", choices=("thu", "day", "xem", "lay", "dung"))
    parser.add_argument("muc", nargs="?", help="file đợt JSON (thu, day) hoặc tên đợt (lay, dung)")
    parser.add_argument("--tat-ca", action="store_true", help="day: đẩy hết, không chờ job dò đường")
    parser.add_argument("--lai", action="store_true", help="day: xếp lại job lỗi hoặc đã huỷ")
    parser.add_argument("--day-lai", metavar="JOB", help="day: gửi lại job chưa rõ, sau khi đã xem trên Kaggle")
    args = parser.parse_args(argv)
    require(bool(args.muc) != (args.lenh == "xem"), "`xem` không kèm gì; lệnh khác cần file đợt hoặc tên đợt")
    if args.lenh == "thu" and not Path(args.muc).exists():
        print("Chưa có file đợt. Mẫu:\n" + TEMPLATE)
        return 2
    args.batch = load_batch(args.muc) if args.lenh in ("thu", "day") else None
    try:
        _lock, data, save = open_ledger()
        require(args.lenh not in ("lay", "dung") or args.muc in data["dot"], "sổ không có đợt tên đó")
        return globals()[f"cmd_{args.lenh}"](args, data, save)
    except OSError as error:  # không in đường dẫn: có thể là file token
        print(f"Lỗi hệ thống: {type(error).__name__}: {error.strerror}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
