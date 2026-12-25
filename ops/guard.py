#!/usr/bin/env python3
"""Chặn dữ liệu kín, kiểm phạm vi task, tên nhánh, lời commit và skill."""
import argparse
import ast
from fnmatch import fnmatchcase
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

LIMIT = 5 * 1024**2
BANNED = (".apk", ".jks", ".keystore", ".zip", ".bundle", ".onnx", ".tflite",
          ".litertlm", ".gguf", ".safetensors")
PRIVATE = {".env", "auth.json", "credentials", "kaggle.json", "id_rsa", "id_ed25519"}
SECRET = re.compile(
    rb"(?:AKIA|ASIA|AIDA|AROA)[A-Z0-9]{16}"
    rb"|(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{30,}"
    rb"|AIza[\w-]{35}|GOCSPX-[\w-]{20,}|hf_[a-zA-Z0-9]{30,}"
    # Loại tên lớp CSS gồm các từ ngắn và tham chiếu trong mã nguồn.
    rb"|(?<![a-zA-Z])(?!(?<=class=['\"])sk-(?:[a-z]{1,12}-){2,}[a-z]{1,12}['\"])"
    rb"sk-[\w-]{20,}|KGAT_[\w-]{16,}"
    rb"|(?i:aws_secret_access_key|SecretAccessKey|kaggle_(?:key|api_token|username))"
    rb"[\"']?\s*[:=]\s*(?![a-zA-Z_]\w*\.(?:kaggle_(?:key|api_token|username)\b|\w+\())"
    rb"[\"']?[\w+/=-]{4,}"
    rb"|[\"']key[\"']\s*:\s*[\"'][a-fA-F0-9]{32}[\"']"
    rb"|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
)
CREDIT = re.compile(r"co-authored-by|generated\s+(?:with|by)|🤖|claude|codex|chatgpt|"
                    r"gpt[-_ ]?\d|gemini|antigravity|anthropic|openai|sonnet|opus|neon|"
                    r"helium|copilot|dot[-_ ]?\d", re.I)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.exit("Sai tham số, chạy python3 ops/guard.py -h để xem cách dùng.")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def paths(*args):
    return set(os.fsdecode(git(*args)).split("\0")) - {""}


def issue(file, line, reason):
    safe = os.fsdecode(SECRET.sub(b"***", os.fsencode(file)))
    return f"{safe}:{line}: {reason}"


def scan(staged):
    changes = paths("diff", "--cached", "--name-only", "--no-renames", "-z", "--")
    for record in git("ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        meta, raw = record.split(b"\t", 1)
        mode, oid, stage = meta.decode().split()
        name = os.fsdecode(raw)
        file = Path(name)
        if (staged and name not in changes) or mode == "160000":
            continue
        if stage != "0":
            yield issue(name, 1, "Hãy xử lý xung đột trước.")
            continue
        leaf = file.name.lower()
        if leaf.endswith(BANNED) or leaf in PRIVATE or leaf.startswith(".env."):
            yield issue(name, 1, "File bị cấm, bỏ khỏi Git.")
            continue
        exists = os.path.lexists(file)
        if name in changes or not exists:
            if int(git("cat-file", "-s", oid)) > LIMIT:
                yield issue(name, 1, "File chờ commit trên 5 MB, chuyển ra ngoài Git.")
            else:
                yield from inspect(name, git("cat-file", "blob", oid))
        if not staged and exists:
            if file.is_symlink():
                data = os.fsencode(os.readlink(file))
            elif file.is_file() and file.resolve() == file.absolute():
                with file.open("rb") as stream:
                    data = stream.read(LIMIT + 1)
            else:
                yield issue(name, 1, "Kiểm tra lại loại file và liên kết.")
                continue
            if len(data) > LIMIT:
                yield issue(name, 1, "File trên 5 MB, chuyển ra ngoài Git.")
            else:
                yield from inspect(name, data)


def inspect(name, data):
    for number, line in enumerate(data.split(b"\n"), 1):
        if SECRET.search(line):
            yield issue(name, number, "Phát hiện dữ liệu kín ***, gỡ và đổi khóa trước khi lưu.")


def scope(task, base):
    sha = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
    # Nếu đề đã ghi trong nền, dùng bản đó để bài nộp không tự mở rộng quyền.
    if task.is_relative_to(Path.cwd()) and git("ls-tree", "-z", sha, "--", str(task)):
        text = git("show", f"{sha}:{task.relative_to(Path.cwd())}").decode()
    else:
        text = task.read_text()
    text = text.split("\n---", 1)[0]
    match = re.search(r"^write_set:[ \t]*(\[.*?\])[ \t]*$", text, re.M | re.S)
    if not match:
        sys.exit("Thiếu write_set, kiểm tra phần đầu đề bài.")
    rules = ast.literal_eval(match[1])
    if not isinstance(rules, list) or not all(isinstance(r, str) and r for r in rules):
        sys.exit("Sai write_set, dùng danh sách đường dẫn trong ngoặc vuông.")
    changed = paths("ls-files", "--others", "--exclude-standard", "-z")
    for revision in [(sha, "HEAD"), ("--cached", "HEAD"), ()]:
        changed |= paths("diff", "--name-only", "--no-renames", "-z", *revision, "--")
    for name in sorted(changed):
        if not any(fnmatchcase(name, rule + "*" if rule.endswith("/") else rule) for rule in rules):
            yield issue(name, 1, "Ngoài write_set, kiểm tra lại phạm vi task.")


def skills():
    guide = Path("AGENTS.md").read_text()
    section = re.search(r"^## +5\b.*?(?=^## |\Z)", guide, re.M | re.S)
    table = set()
    if section:
        for row in section[0].splitlines():
            if row.startswith("|"):
                table.update(cell.strip().strip("`") for cell in row.split("|"))
    for file in sorted(Path(".agents/skills").glob("*/SKILL.md")):
        text = file.read_text()
        folder = file.parent
        header = re.match(r"---\n(.*?)\n---(?:\n|$)", text, re.S)
        if not header:
            yield issue(file, 1, "Bổ sung phần đầu giữa hai dòng --- của skill.")
            continue
        for key in ("name", "description"):
            values = re.findall(rf"^{key}:[ \t]*(.*)$", header[1], re.M)
            raw = values[0].strip() if len(values) == 1 else ""
            quoted = len(raw) >= 2 and raw[0] in "\"'" and raw[-1] == raw[0]
            value = raw[1:-1] if quoted else raw
            if key == "name" and value != folder.name:
                yield issue(file, 1, "Sửa name cho trùng tên thư mục.")
            if key == "description" and not 40 <= len(value) <= 1024:
                yield issue(file, 1, "Viết description từ 40 đến 1.024 ký tự.")
            if key == "description" and not quoted and re.search(r":(?:\s|$)|(?:^|\s)#", raw):
                yield issue(file, 1, "Bọc description trong dấu nháy để YAML đọc đúng.")
        if folder.name not in table:
            yield issue(file, 1, "Thêm tên skill vào bảng mục 5 trong AGENTS.md.")
        if len(text.splitlines()) > 500:
            yield issue(file, 501, "Tách tài liệu phụ để skill còn tối đa 500 dòng.")
        for n, line in enumerate(text.splitlines(), 1):
            targets = re.findall(r"\]\(\s*(<[^>]+>|[^)\s]+)", line)
            targets.extend(re.findall(
                r"(?<!\])\(((?:[.\w-]+/)+[^()\s]+|[\w.-]+\.[a-zA-Z]\w*)\)", line))
            for target in targets:
                target = re.split("[?#]", target.strip("<>"))[0]
                if target and not re.match(r"^[a-zA-Z][\w+.-]*:|/", target):
                    if not (folder / unquote(target)).exists():
                        yield issue(file, n, "Sửa liên kết đến file tương đối bị thiếu.")


def message_body(file):
    lines = []
    for line in file.read_text().splitlines():
        if line.rstrip() == "# ------------------------ >8 ------------------------":
            break
        if not line.startswith("#"):
            lines.append(line)
    return "\n".join(lines)


def main():
    parser = Parser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--message", type=Path)
    mode.add_argument("--branch")
    mode.add_argument("--task", type=Path)
    mode.add_argument("--skills", action="store_true")
    mode.add_argument("--staged", action="store_true")
    parser.add_argument("--base")
    args = parser.parse_args()
    if bool(args.task) != bool(args.base):
        sys.exit("Phải dùng --task FILE cùng --base SHA.")
    if args.message or args.branch is not None:
        content = message_body(args.message) if args.message else args.branch
        if CREDIT.search(content):
            sys.exit("Bỏ chữ ký, tên công cụ hoặc tên model khỏi lời commit và tên nhánh.")
        if not args.message:
            if not re.fullmatch(r"main|(?:gom|task)/.+", content):
                sys.exit("Sai tên nhánh, dùng main, gom/... hoặc task/...")
            git("check-ref-format", "--branch", content)
        return
    task = args.task.absolute() if args.task else None
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel")).removesuffix("\n"))
    errors = set(skills() if args.skills else scan(args.staged))
    if task:
        errors.update(scope(task, args.base))
    for error in sorted(errors):
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (SyntaxError, OSError, ValueError, subprocess.CalledProcessError):
        sys.exit("Không đọc được dữ liệu, kiểm tra đường dẫn, định dạng đề, nhánh và SHA trong Git.")
