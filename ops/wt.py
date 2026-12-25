#!/usr/bin/env python3
"""Quản các cây làm việc và nhận bài đã kiểm vào nhánh gom."""
import argparse
import fcntl
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

CACHE_DIRS = {"__pycache__", ".gradle", ".pytest_cache"}
PRIVATE_DIRS = {"_bang-chung", "_trao-doi"}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.exit("Sai tham số, chạy python3 ops/wt.py -h để xem cách dùng.")


def git(*args, cwd=None, env=None, allow=(0,)):
    result = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True)
    if result.returncode not in allow:
        raise ValueError(f"Git không chạy được {args[0]}, kiểm tra nhánh, file và quyền truy cập.")
    return os.fsdecode(result.stdout).removesuffix("\n")


def inventory():
    trees = []
    for record in git("worktree", "list", "--porcelain", "-z").split("\0\0"):
        if record:
            trees.append(dict(field.partition(" ")[::2] for field in record.split("\0")))
    branch = trees[0].get("branch", "").removeprefix("refs/heads/")
    return trees, branch if branch.startswith("gom/") else "main"


def field(text, key):
    if text.startswith("---\n"):
        text = text[4:].split("\n---", 1)[0]
    matches = re.findall(rf"^{key}:[ \t]*(.*)$", text, re.M)
    return matches[0].strip().strip("\"'") if len(matches) == 1 else ""


def new(task, pool, trees, base):
    count = sum(Path(t["worktree"]).resolve().is_relative_to(pool) for t in trees[1:]
                if not t.get("branch", "").startswith("refs/heads/betterapp/"))
    if count >= 4:
        sys.exit("Đã có ít nhất 4 worktree, chạy wt.py gc và kiểm tra trước khi dọn.")
    file = f"tasks/{task}.md"
    root = trees[0]["worktree"]
    spec = git("show", f"refs/heads/{base}:{file}", allow=(0, 128))
    if not spec or any(git("status", "--porcelain", "--", file, cwd=p) for p in {root, Path.cwd()}):
        sys.exit(f"Đề chưa có trên nền hoặc còn thay đổi, hãy commit {file} trước.")
    branch = field(spec, "nhanh")
    if not branch or git("check-ref-format", "--branch", branch, allow=(0, 128)) != branch:
        sys.exit("Tên nhánh không hợp lệ, sửa nhanh trong đề rồi commit lại.")
    if git("branch", "--list", branch):
        sys.exit("Nhánh đã tồn tại, dùng worktree cũ hoặc đổi tên trong đề.")
    path = pool / task
    if path.exists():
        sys.exit("Thư mục đích đã tồn tại, kiểm tra bài cũ hoặc đổi PA_WT_DIR.")
    git("worktree", "add", "-b", branch, str(path), f"refs/heads/{base}")
    print(path)


def check(root, base):
    branch = git("branch", "--show-current") or "HEAD rời"
    behind, ahead = git("rev-list", "--left-right", "--count", f"refs/heads/{base}...HEAD").split()
    files = git("status", "--porcelain", "-z", "-uall").strip("\0")
    print(f"{Path.cwd()} · {branch} · sau {base} {behind} commit, đi trước {ahead} commit")
    print("File lạ hoặc đã đổi:", files.replace("\0", "\n") or "không")
    if Path(root).resolve() == Path.cwd():
        sys.exit("Bạn đang ở thư mục gốc, vào worktree của task trước.")
    if int(behind):
        sys.exit("Nền đã cũ, cập nhật từ nhánh gốc rồi kiểm lại.")


def approved(task, tip):
    file = Path(f"tasks/ket-qua/{task}.kiem.md")
    local = file.read_text() if file.is_file() and not file.is_symlink() else ""
    for text in (local, git("show", f"{tip}:{file}", allow=(0, 128))):
        sha = field(text, "reviewed")
        if field(text, "verdict") != "pass" or not re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", sha):
            continue
        if not git("rev-parse", "--verify", "-q", sha + "^{commit}", allow=(0, 1)):
            continue
        if git("merge-base", sha, tip, allow=(0, 1)) != sha:
            continue
        # Bắt cả mã đã hoàn tác. So từng lần ghép với bản đã kiểm để bắt mã chèn.
        span, code = f"{sha}..{tip}", ("--", ".", ":(exclude)tasks/ket-qua/")
        if git("rev-list", "-1", "--full-history", "--no-merges", span, *code):
            continue
        merges = git("rev-list", "--merges", span).splitlines()
        if not any(git("diff", "--name-only", "--no-renames", "-z", sha, m, *code) for m in merges):
            return True
    return False


def merged_tree(head, tip):
    result = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "-z", head, tip],
                            capture_output=True)
    tree, _, details = os.fsdecode(result.stdout).partition("\0")
    if result.returncode == 1:
        files = details.split("\0\0", 1)[0].replace("\0", ", ") or "cấu trúc thư mục"
        sys.exit(f"Đụng độ ở {files}, sửa trên nhánh task rồi kiểm lại.")
    if result.returncode:
        sys.exit("Không thể ghép hai cây, kiểm tra gốc chung và phiên bản Git.")
    return tree


def protect_local_files(head, tree):
    # Không thêm --exclude-standard, cần bảo vệ cả file bị Git bỏ qua.
    writes = {Path(name) for name in changed(head, tree)}
    targets = writes | {parent for path in writes for parent in path.parents}
    conflicts = []
    for name in git("ls-files", "--others", "-z").split("\0"):
        if name and (Path(name) in targets or writes.intersection(Path(name).parents)):
            conflicts.append(name)
    if conflicts:
        sys.exit("Đụng file chưa lưu, chuyển file này ra trước: " + ", ".join(conflicts))


def record(head, tree, message):
    # Chạy hook trên vùng chờ tạm để lỗi kiểm tra không làm bẩn cây đang đứng.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_"))}
    with TemporaryDirectory() as tmp:
        env["GIT_INDEX_FILE"] = str(Path(tmp) / "index")
        msg = Path(tmp) / "msg"
        msg.write_text(message)
        git("read-tree", tree, env=env)
        for hook, args in [("pre-commit", []), ("commit-msg", ["--", str(msg)])]:
            if subprocess.run(["git", "hook", "run", "--ignore-missing", hook, *args], env=env).returncode:
                sys.exit(f"Hook {hook} từ chối bài, kiểm tra file và lời commit.")
        commit = git("-c", "user.useConfigOnly=true", "commit-tree", tree, "-p", head, "-F", str(msg), env=env)
    protect_local_files(head, tree)
    git("read-tree", "-m", "-u", head, tree)
    try:
        git("update-ref", "-m", "Nhận bài", "HEAD", commit, head)
    except ValueError:
        git("read-tree", "-m", "-u", tree, head)
        raise
    print(commit)


def adopt(args):
    if not git("branch", "--show-current").startswith("gom/"):
        sys.exit("Bạn chưa ở nhánh gom, hãy mở đúng nhánh gom trước.")
    dirty = git("status", "--porcelain", "--untracked-files=no", "-z")
    if dirty:
        sys.exit("Lưu thay đổi trước khi nhận bài: " + dirty.strip("\0").replace("\0", ", "))
    if not args.message.strip():
        sys.exit("Lời commit trống, thêm nội dung sau -m.")
    head = git("rev-parse", "HEAD")
    ref = "refs/heads/" + args.branch
    git("check-ref-format", ref)
    tip = git("rev-parse", "--verify", ref)
    if not approved(args.task, tip):
        sys.exit("Thiếu kết luận hợp lệ hoặc mã đã đổi, kiểm lại bài và ghi đúng reviewed.")
    tree = merged_tree(head, tip)
    if tree == git("rev-parse", "HEAD^{tree}"):
        sys.exit("Không có thay đổi mới, kiểm tra bài đã nhận.")
    record(head, tree, args.message)


def changed(a, b):
    return set(git("diff", "--no-renames", "--name-only", "-z", a, b, "--").split("\0")) - {""}


def has_own_commit(path, branch, tip):
    # HEAD có thể từng ở nhánh khác, nhánh cũng có thể từng ở cây khác.
    def commits(ref):
        log = git("reflog", "show", "--format=%H %gs", ref, cwd=path)
        for line in log.split("\n"):
            sha, _, action = line.partition(" ")
            if action.startswith(("commit:", "commit (amend):", "commit (initial):", "cherry-pick:")):
                yield sha

    if not branch:
        return False
    latest = next(commits(branch), None)
    return (latest is not None and latest in commits("HEAD")
            and git("merge-base", latest, tip, allow=(0, 1)) == latest)


def build_artifact(root, name):
    folders = Path(name).parts[:-1]
    if PRIVATE_DIRS.intersection(folders):
        return False
    if CACHE_DIRS.intersection(folders):
        return True
    for i, folder in enumerate(folders):
        if folder == "build":
            module = root.joinpath(*folders[:i])
            if not i or any((module / f).is_file() for f in ("build.gradle", "build.gradle.kts")):
                return True
    return False


def keep(entry, base):
    path = Path(entry["worktree"])
    if "locked" in entry or "prunable" in entry or not (path / ".git").exists():
        return "đang khóa hoặc mất liên kết"
    if Path.cwd().is_relative_to(path.resolve()):
        return "đang đứng ở đây"
    if git("ls-files", "-z", "--", *(f":(glob)**/{d}/**" for d in PRIVATE_DIRS), cwd=path):
        return "còn file bằng chứng hoặc trao đổi"
    status = git("status", "--porcelain", "-z", "--ignored", "-uall", "--ignore-submodules=none", cwd=path)
    for item in status.split("\0"):
        if item.startswith("!! ") and build_artifact(path, item[3:]):
            continue
        if item:
            return "còn file chưa lưu hoặc bị bỏ qua"
    tip = git("rev-parse", "HEAD", cwd=path)
    if not has_own_commit(path, entry.get("branch"), tip):
        return "mới tạo"
    common = git("merge-base", tip, base, allow=(0, 1))
    if not common:
        return "khác lịch sử"
    if common != tip:
        # Nhận gộp làm đổi SHA. Chỉ dọn nếu từng file của bài đã giống hệt nền.
        edits = changed(common, tip)
        if not edits or edits & changed(tip, base):
            return "chưa lấy hết bài"
    return ""


def gc(trees, base, apply):
    failed = False
    for index, entry in enumerate(trees):
        path = entry["worktree"]
        try:
            reason = keep(entry, f"refs/heads/{base}") if index else "thư mục gốc"
            if not reason and apply:
                git("worktree", "remove", path)
        except (ValueError, OSError):
            failed = True
            reason = "không kiểm tra hoặc dọn được, kiểm tra lại bằng Git"
        print(path, "GIỮ · " + reason if reason else f"DỌN ĐƯỢC · sạch và đã có trên {base}")
    if failed:
        sys.exit(1)


def main():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("new").add_argument("task")
    commands.add_parser("check")
    take = commands.add_parser("adopt")
    take.add_argument("branch")
    take.add_argument("task")
    take.add_argument("-m", dest="message", required=True)
    commands.add_parser("gc", allow_abbrev=False).add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if hasattr(args, "task") and not re.fullmatch(r"T-\d{3}", args.task):
        sys.exit("Sai mã task, dùng dạng T-001.")
    os.chdir(git("rev-parse", "--show-toplevel"))
    if args.cmd == "new":
        pool = Path(os.getenv("PA_WT_DIR", "~/projects/wt/PhoneAgent")).expanduser().resolve()
        pool.mkdir(parents=True, exist_ok=True)
        lock = os.open(pool, os.O_DIRECTORY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            trees, base = inventory()
            new(args.task, pool, trees, base)
        finally:
            os.close(lock)
        return
    trees, base = inventory()
    if args.cmd == "check":
        check(trees[0]["worktree"], base)
    elif args.cmd == "adopt":
        adopt(args)
    else:
        gc(trees, base, args.apply)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"Không thể tiếp tục, kiểm tra kho Git và đường dẫn. {error}")
