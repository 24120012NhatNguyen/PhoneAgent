#!/usr/bin/env python3
"""Ghép sẵn tin nhắn cho sáu subagent của máy cloud và gác cổng từng vòng.

Nội dung nằm trong `.agents/skills/goi-dot/references/*.md`. File này chỉ ghép chữ, giữ git
ngăn nắp và đo bài nộp. Nguyên tắc: thà từ chối và nói rõ còn hơn làm mất bài của ai.
"""
import argparse
import difflib
import gzip
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time
import unicodedata
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / ".agents/skills/goi-dot/references"
TRAO_DOI = ROOT / "_trao-doi"
ENV = TRAO_DOI / "moi-truong.sh"
ROLES = ("S1", "S2", "S3", "S4", "S5", "S6")
LIMIT, LIMIT_SHORT = 48_000, 20_000  # ký tự của tin đầy đủ và tin ngắn
MAX_LAP = 3  # số lượt tối đa của một đoạn lặp, luồng muốn nhiều hơn thì ghi toida= ở dòng cổng
QUIET = 90 * 60  # giây im lặng thì mới nghi một người đã dừng
BIG = 20 * 1024 * 1024  # file thử lớn hơn thì không cất, không gói
CACHES = {"build", ".gradle", ".kotlin", "target", "__pycache__", ".pytest_cache", "node_modules"}
NOTE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?\**→\s*((?:S[1-6](?:\s*(?:,|và|\+|&)\s*)?)+)\**\s*:(.+)$", re.M)
DISPUTE = re.compile(r"\[([A-Z]\d+-\d+)\]\W{0,6}(MỞ|XÁC NHẬN|ĐÃ BÁC|ĐÃ SỬA)\b(.*)")
OPEN = ("MỞ", "XÁC NHẬN")
RAN = re.compile(r"\[ĐÃ CHẠY\][ \t]*(.+?)[ \t]*(?:→|->)[ \t]*mã thoát[ \t]*[`*]*(-?\d+)")


class Loi(Exception):
    pass


def git(*args, cwd=None, check=True):
    done = subprocess.run(["git", *args], cwd=cwd or ROOT, capture_output=True, text=True, errors="replace")
    if check and done.returncode:
        raise Loi(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout.rstrip("\n") if not done.returncode else ""


def ref(branch):
    return git("rev-parse", "-q", "--verify", f"refs/heads/{branch}", check=False)


def is_ancestor(old, new):
    return not subprocess.run(["git", "merge-base", "--is-ancestor", old, new], cwd=ROOT).returncode


def commits(old, new):
    return int(git("rev-list", "--count", f"{old}..{new}"))


def dirty(path):
    return git("status", "--porcelain", cwd=path)


def ignored(path):
    """File Git bỏ qua mà không phải bộ nhớ đệm dựng lại được: thường là số đo của ai đó."""
    listed = git("status", "--porcelain", "--ignored=matching", "-z", cwd=path).split("\0")
    return [x[3:] for x in listed if x.startswith("!! ") and not CACHES & set(Path(x[3:]).parts)]


def worktrees():
    """Đường dẫn worktree → nhánh đang đứng ('' nếu HEAD rời)."""
    found, path = {}, None
    for line in git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = Path(line[9:])
            found[path] = ""
        elif line.startswith("branch refs/heads/"):
            found[path] = line[18:]
    return found


def orphaned(path):
    """HEAD rời đang giữ commit mà không nhánh nào có."""
    head = git("rev-parse", "HEAD", cwd=path)
    return not git("for-each-ref", "--contains", head, "refs/heads")


def stand_on(path, branch):
    """Đưa một chỗ làm về đúng nhánh, chỉ khi không bỏ rơi thứ gì."""
    if git("branch", "--show-current", cwd=path) == branch:
        return
    if dirty(path):
        raise Loi(f"{path} còn file chưa commit, không đổi sang nhánh {branch}:\n{dirty(path)}")
    if orphaned(path):
        raise Loi(f"{path} có commit trên HEAD rời: đặt tên nhánh cho nó rồi chạy lại")
    git("checkout", "-q", branch, cwd=path)


def read(path):
    return unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig", errors="replace"))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    part.replace(path)


@dataclass
class Task:
    ma: str
    title: str
    luong: str
    write_set: list
    check: str
    acceptance: str
    nhanh: str
    than: str


def load_task(ma):
    if not re.fullmatch(r"T-\d{3}", ma):
        raise Loi(f"mã đề không hợp lệ: {ma}")
    path = ROOT / "tasks" / f"{ma}.md"
    if not path.is_file():
        raise Loi(f"không có đề {path}")
    match = re.match(r"---\n(.*?)\n---[ \t]*\n(.*)", read(path), re.S)
    if not match:
        raise Loi(f"{ma}: đề thiếu phần đầu giữa hai dòng ---")
    front = dict(re.findall(r"^(\w+):[ \t]*(.*)$", match[1], re.M))

    def scalar(key):
        found = re.match(r""""([^"]*)"|'([^']*)'|([^#]*)""", front.get(key, ""))
        return next(part for part in found.groups() if part is not None).strip()

    listed = re.match(r"\[(.*)\][ \t]*(?:#.*)?$", front.get("write_set", ""))
    items = re.findall(r""""([^"]*)"|'([^']*)'|([^,'"\s][^,]*)""", listed[1] if listed else "")
    write_set = [(a or b or c).strip() for a, b, c in items]
    nhanh, luong = scalar("nhanh"), scalar("luong_dot")
    if luong not in ("tim", "viet", "soi", "hinh", "phan"):
        raise Loi(f"{ma}: đề thiếu luong_dot (tim, viet, soi, hinh hoặc phan)")
    if not write_set:
        raise Loi(f"{ma}: đề thiếu write_set dạng [..] một dòng")
    if not nhanh or nhanh == "main" or nhanh.startswith("gom/"):
        raise Loi(f"{ma}: trường nhanh không dùng được: {nhanh!r}")
    return Task(ma, scalar("title") or ma, luong, write_set, scalar("check"), scalar("acceptance"),
                nhanh, match[2].strip())


@dataclass
class Round:
    ten: str
    title: str
    min: int
    muc: list
    vai: list
    co: set
    viec: dict  # vai → (việc, tên file nộp)
    dan: str
    chay: int = 0  # số lệnh khác nhau phải chạy
    nguon: int = 0  # số nguồn khác nhau phải mở
    lap: str = ""  # còn CHẶN thì quay lại vòng này
    toida: int = MAX_LAP

    @property
    def chot(self):
        return self.ten.endswith("c")


THEM = Round("THEM", "Làm thêm", 400, ["Đã kiểm", "Kết luận"], list(ROLES), set(), {},
             "Gỡ các điểm còn mở của cả mã bằng phép thử, không lặp lại điều đã chốt.")
THEMC = Round("THEMc", "Đưa kết quả làm thêm vào bài", 200, ["Đã sửa", "Không sửa và vì sao"], ["S1"],
              {"commit", "write_set"},
              {"S1": ("Đọc sáu bài của vòng THEM. Điều nào đã rõ thì đưa vào các file trong `write_set`, điều nào vẫn "
                      "mờ thì ghi là chưa kiểm được. Chạy lại `check` sau lần sửa cuối, commit", "THEMc/S1.md")}, "")


def load_flow(t):
    name = f"LUONG_{t.luong.upper()}.md"
    parts = re.split(r"^##[ \t]+(.*)$", read(REFS / name), flags=re.M)[1:]
    rounds, submitted = [], set()
    for heading, body in zip(parts[::2], parts[1::2]):
        head = re.fullmatch(r"(V\d+c?)[ \t]+·[ \t]+(.+?)\s*", heading)
        if not head:
            raise Loi(f"{name}: tiêu đề vòng sai dạng: {heading!r}")
        ten, where = head[1], f"{name} {head[1]}"
        gate = re.search(r"<!--\s*cong:(.*?)-->", body, re.S)
        if not gate:
            raise Loi(f"{where}: thiếu dòng cổng <!-- cong: … -->")
        tokens = re.findall(r'(\w+)(?:=(?:"([^"]*)"|(\S+)))?', gate[1])
        values = {key: quoted or bare for key, quoted, bare in tokens}
        if not values.get("min", "").isdigit():
            raise Loi(f"{where}: dòng cổng thiếu min=<số>")
        vai = [v.strip() for v in values.get("vai", ",".join(ROLES)).split(",")]
        table = re.search(r"^\|[ \t]*Ai[ \t]*\|.*\n((?:\|.*(?:\n|$))+)", body, re.M)
        if not table:
            raise Loi(f"{where}: thiếu bảng Ai | Việc | Nộp")
        jobs = {}
        for row in table[1].splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            if len(cells) != 3 or cells[0] in jobs:
                raise Loi(f"{where}: dòng bảng sai hoặc lặp người: {row}")
            jobs[cells[0]] = (cells[1], cells[2].strip("` "))
        if set(jobs) != set(vai) or not set(vai) <= set(ROLES):
            raise Loi(f"{where}: bảng có {', '.join(sorted(jobs))} nhưng cổng đòi đúng {', '.join(vai)}")
        for _, nop in jobs.values():
            if nop in submitted:
                raise Loi(f"{where}: file nộp trùng: {nop}")
            submitted.add(nop)
        dan = re.sub(r"<!--.*?-->", "", body.replace(table[0], ""), flags=re.S).strip()
        muc = [quoted or bare for key, quoted, bare in tokens if key == "muc"]
        flags = {key for key, _, _ in tokens if key in ("doclap", "commit", "write_set", "diem")}
        need = {}
        for key in ("chay", "nguon"):
            text = values.get(key, "0") or "1"  # viết trơn `chay` nghĩa là một
            if not text.isdigit():
                raise Loi(f"{where}: {key}= phải là số")
            need[key] = int(text)
        lap = values.get("lap", "")
        if lap and lap not in [r.ten for r in rounds]:
            raise Loi(f"{where}: lap={lap} không trỏ tới vòng nào ở trước")
        toida = values.get("toida", str(MAX_LAP))
        if not toida.isdigit() or int(toida) < 1:
            raise Loi(f"{where}: toida= phải là số từ 1")
        rounds.append(Round(ten, head[2], int(values["min"]), muc, vai, flags, jobs, dan, **need, lap=lap,
                            toida=int(toida)))
    if not rounds:
        raise Loi(f"{name}: không có vòng nào")
    return rounds


def template_of(name):
    path = REFS / name
    if not path.is_file():
        raise Loi(f"thiếu {path}")
    return re.sub(r"<!--.*?-->\n?", "", read(path), flags=re.S).strip()


def viewpoint(role, luong=""):
    # Luồng nào có bộ vai riêng (ví dụ sáu kiểu người dùng) thì dùng bộ đó.
    name = f"GOC_NHIN_{luong.upper()}.md"
    if not luong or not (REFS / name).is_file():
        name = "GOC_NHIN.md"
    found = re.search(rf"^##[ \t]+{role}\b[^\n]*\n(.*?)(?=^##[ \t]|\Z)", template_of(name), re.M | re.S)
    if not found or not found[1].strip():
        raise Loi(f"{name} thiếu mục ## {role} · …")
    return found[1].strip()


def fill(name, values):
    """Bỏ chú thích của khuôn rồi thay {{…}} một lượt, không động vào chữ vừa đưa vào."""
    template = template_of(name)

    def value(match):
        if match[1] not in values:
            raise Loi(f"{name}: chỗ thay thế chưa có dữ liệu: {match[0]}")
        return values[match[1]]

    return re.sub(r"\{\{(.*?)\}\}", value, template).strip() + "\n"


def bang(t):
    return TRAO_DOI / t.ma


def base_of(t):
    path = bang(t) / "SHA_GOC"
    if not path.is_file():
        raise Loi(f"{t.ma} chưa mở hoặc mất bảng chung: chạy `mo {t.ma}` (mất bài cũ thì `phuc-hoi {t.ma}`)")
    return read(path).strip()


def folder(ten, lap):
    return ten if lap == 1 else f"{ten}-{lap}"


def split_name(name):
    ten, _, lap = name.partition("-")
    return ten, int(lap or 1)


def states(t):
    """Trạng thái các vòng đã gọi, theo thứ tự gọi."""
    found = {p.stem: json.loads(read(p)) for p in (bang(t) / "vong").glob("*.json")}
    return dict(sorted(found.items(), key=lambda item: item[1]["tt"]))


def save_state(t, name, state):
    write(bang(t) / "vong" / f"{name}.json", json.dumps(state, ensure_ascii=False))


def submissions(t, name):
    paths = [(role, bang(t) / name / f"{role}.md") for role in ROLES]
    return {role: read(path) for role, path in paths if path.is_file()}


def sections(text):
    """Tên mục `## …` → nội dung. Dòng # trong khối mã không tính là tiêu đề."""
    found, name, fence = {}, None, False
    for line in text.split("\n"):
        fence ^= line.lstrip().startswith(("```", "~~~"))
        head = None if fence else re.match(r"(#{1,2})[ \t]+(.*?)[ \t:]*$", line)
        if head:
            name = head[2].casefold() if head[1] == "##" else None
            if name:
                found.setdefault(name, "")
        elif name:
            found[name] += line + "\n"
    return found


def find_round(t, name):
    for r in (THEM, THEMC):
        if name.casefold() == r.ten.casefold():
            return 0, r, []
    rounds = load_flow(t)
    for index, r in enumerate(rounds):
        if r.ten.casefold() == name.casefold():
            return index, r, rounds
    raise Loi(f"luồng {t.luong} không có vòng {name}")


def looping(rounds, index):
    """(vòng đầu, vòng cuối) của đoạn lặp chứa vòng này, None nếu nó nằm ngoài."""
    names = [r.ten for r in rounds]
    for end, r in enumerate(rounds):
        if r.lap and names.index(r.lap) <= index <= end:
            return r.lap, r.ten
    return None


def next_step(t, name):
    """(vòng, lượt) phải gọi khi `name` đã qua, None là hết luồng."""
    ten, lap = split_name(name)
    if ten == THEM.ten:
        return THEMC.ten, lap
    if ten == THEMC.ten:
        return None
    index, r, rounds = find_round(t, ten)
    if r.lap and lap < r.toida and write_disputes(t):
        return r.lap, lap + 1
    if index + 1 == len(rounds):
        return None
    return rounds[index + 1].ten, lap if looping(rounds, index + 1) and not r.lap else 1


def place(t, r, role):
    """Vòng chốt làm ở repo chính trên nhánh của đề, vòng thường ở worktree riêng."""
    return (ROOT, t.nhanh) if r.chot else (work_dir(t, role), child(t, role))


# ── mở chỗ làm ──────────────────────────────────────────────────────────────

def child(t, role):
    return f"{t.nhanh}--{role.lower()}"


def work_dir(t, role):
    return ROOT.parent / f"wt-{t.ma}" / role.lower()


def spare_name(wanted, sha):
    name, n = wanted, 2
    while ref(name) not in ("", sha):
        name, n = f"{wanted}.{n}", n + 1
    return name


def sync(t, label=None):
    """Đưa nhánh con lên đầu nhánh của đề. Không có label thì chỉ tua tới, không đụng nhánh lệch."""
    warnings, tip, trees = [], ref(t.nhanh), worktrees()
    for role in ROLES:
        branch, path = child(t, role), work_dir(t, role)
        old = ref(branch)
        if not old or old == tip:
            continue
        holders = [where for where, name in trees.items() if name == branch]
        here = path in trees
        if holders != ([path] if here else []) or (here and (not (path / ".git").exists() or dirty(path))):
            warnings.append(f"{role}: chưa đồng bộ vì {path} còn file chưa commit hoặc đứng nhánh khác")
            continue
        if not is_ancestor(old, tip):
            if not label:
                continue
            spare = spare_name(f"{branch}@{label}", old)
            if not ref(spare):
                git("branch", spare, old)
            warnings.append(f"{role}: commit chưa ghép được giữ ở nhánh {spare}")
        if path in trees:
            git("reset", "-q", "--keep", tip, cwd=path)
        else:
            git("update-ref", f"refs/heads/{branch}", tip, old)
    return warnings


def env_text():
    flags = []
    for scheme in ("http", "https"):
        value = os.environ.get(f"{scheme}_proxy") or os.environ.get(f"{scheme.upper()}_PROXY")
        if value:
            url = urlsplit(value if "://" in value else f"http://{value}")
            flags += [f"-D{scheme}.proxyHost={url.hostname}", f"-D{scheme}.proxyPort={url.port or 80}"]
    exports = {
        "GRADLE_USER_HOME": str(ROOT.parent / "gradle-home"),
        "CARGO_HOME": str(ROOT.parent / "cargo-home"),
        "GRADLE_OPTS": " ".join(["-Xmx1536m", "-Dorg.gradle.daemon=false", *flags]),
    }
    if flags:
        exports["JAVA_TOOL_OPTIONS"] = " ".join(flags)
    lines = ["# Nạp bằng `source`. Chạy trong shell của người gọi nên không đặt set -e, không exec."]
    lines += [f"export {key}={shlex.quote(value)}" for key, value in exports.items()]
    lock = shlex.quote(str(TRAO_DOI / "KHOA_NANG.lock"))
    # -o: tiến trình con không thừa hưởng khóa, nên daemon sót lại không giữ khóa mãi.
    lines += ["chay_nang() {", f'  flock -o {lock} "$@"', "}"]
    return "\n".join(lines) + "\n"


def mo(t):
    if opened() not in ("", t.ma):
        raise Loi(f"đang mở {opened()}: chạy `dong` mã đó trước rồi mới mở {t.ma}")
    # Mọi mã đều xuất phát từ cùng một commit gốc, không chồng lên mã làm trước.
    goc = git("rev-parse", "-q", "--verify", "refs/dot/goc", check=False) or git("rev-parse", "HEAD")
    git("update-ref", "refs/dot/goc", goc)
    exclude = ROOT / git("rev-parse", "--git-path", "info/exclude")
    if "/_trao-doi/" not in (read(exclude) if exclude.is_file() else ""):
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with exclude.open("a", encoding="utf-8") as handle:
            handle.write("\n/_trao-doi/\n")
    if not ref(t.nhanh):
        git("branch", t.nhanh, goc)
    elif not is_ancestor(goc, t.nhanh):
        raise Loi(f"nhánh {t.nhanh} đã có nhưng không dựng trên commit gốc {goc}")
    stand_on(ROOT, t.nhanh)
    for role in ROLES:
        path, branch = work_dir(t, role), child(t, role)
        if path in worktrees():
            if (path / ".git").exists():
                continue
            git("worktree", "remove", str(path))  # thư mục đã bị dọn, chỉ còn đăng ký
        if path.exists() and any(path.iterdir()):
            raise Loi(f"{path} có file nhưng không phải worktree của {t.ma}: xem rồi dời đi")
        new = [] if ref(branch) else ["-b", branch]
        git("worktree", "add", "-q", *new, str(path), t.nhanh if new else branch)
    warnings = sync(t)
    if not (bang(t) / "SHA_GOC").is_file():
        write(bang(t) / "SHA_GOC", goc + "\n")
    if not ENV.is_file():
        write(ENV, env_text())
    write(TRAO_DOI / "DANG_MO", t.ma + "\n")
    rounds = "\n".join(f"{r.ten} · {r.title}" for r in load_flow(t))
    return "\n".join([f"Đã mở {t.ma} · bảng chung {bang(t)}", *warnings, rounds])


# ── ghép tin nhắn ───────────────────────────────────────────────────────────

def bounded(items, limit=6000):
    lines, used = [], 0
    for n, item in enumerate(items):
        item = item if len(item) <= 400 else item[:400] + "…"
        used += len(item)
        if used > limit:
            lines.append(f"- … còn {len(items) - n} mục nữa, mở bảng chung mà đọc.")
            break
        lines.append(f"- {item}")
    return "\n".join(lines)


def unanswered(t, role, before):
    """Lời nhắn gửi cho `role` ở các vòng gọi trước vòng `before` mà chưa được trả lời."""
    order = list(states(t))
    order = order[: order.index(before)] if before in order else order
    files = [submissions(t, name) for name in order]
    pending = []
    for i, name in enumerate(order):
        later = [f[role] for f in files[i + 1:] if role in f]
        for source, text in files[i].items():
            for who, message in NOTE.findall(text):
                if source == role or role not in who:
                    continue
                tag = f"{name}/{source}"
                if re.search(r"trả lời\W{0,4}V\d", message, re.I):
                    done = bool(later)  # câu trả lời chỉ cần đọc một lần
                else:
                    done = any(re.search(rf"trả lời\b.*(?<![\w-]){re.escape(tag)}(?!\d)", x, re.I) for x in later)
                if not done:
                    pending.append(f"[{tag}] {message.strip()}")
    return pending


def score_groups(t):
    """Nhóm chấm do vòng chốt kế hoạch khai, lượt mới nhất. Không khai thì mỗi mảng tìm là một nhóm."""
    found = {}
    for name in states(t):
        parts = sections(submissions(t, name).get("S1", ""))
        found = parse_groups(parts.get("nhóm chấm", "")) or parse_groups(parts.get("sáu mảng", "")) or found
    return found


def group_lines(text):
    """[(tên, mô tả)] của các dòng `- tên: mô tả`. Thiếu vế nào thì vế đó rỗng."""
    found = []
    for item in re.findall(r"^(?:[-*+]|\d+[.)])[ \t]+(.+)$", text, re.M):
        name, _, about = re.sub(r"[`*]", "", item).partition(":")
        found.append((name.partition(" (")[0].strip(" ."), about.strip(" .…")))
    return found


def parse_groups(text):
    names = {}
    for name, about in group_lines(text):
        if name and re.search(r"\w", about):
            names.setdefault(name.casefold(), name)
    return names


def gate_text(t, r, branch):
    lines = [f"- Ít nhất {r.min} ký tự, không tính hai dòng đầu.",
             "- Đủ các mục, không mục nào rỗng: " + ", ".join(f"`## {m}`" for m in r.muc) + ".",
             "- Ngay dưới tiêu đề là dòng `bat_dau: … | ket_thuc: … | lenh_da_chay: <số> | nguon_da_mo: <số> | "
             "ma_tin: …`, mã chép từ dòng cuối của tin này."]
    if r.chay:
        lines.append(f"- Ít nhất {r.chay} lệnh **khác nhau** ghi dạng `[ĐÃ CHẠY] <lệnh> → mã thoát <số>`, "
                     "trong đó có lệnh thoát 0. Lệnh hỏng cũng tính, miễn ghi đúng mã thoát.")
    if r.nguon:
        lines.append(f"- Ít nhất {r.nguon} nguồn **khác nhau**: đường link, `chu-kho/ten-kho @ <SHA>` "
                     "hoặc `đường/dẫn/file.kt:dòng`.")
    if "commit" in r.co:
        lines.append(f"- Có commit mới trên nhánh `{branch}`, chỉ đụng file trong `write_set`.")
        if r.chot:
            lines.append("- Không có gì phải sửa thì vẫn `git commit --allow-empty` với một câu nói rõ.")
    if not r.chot:
        lines.append("- Hết vòng thì để worktree sạch (commit trên nhánh của bạn, hoặc dọn file nháp mình tạo). "
                     "Còn file chưa commit thì vòng sau bạn phải làm trên mã cũ.")
    if "write_set" in r.co:
        lines.append(f"- Mọi file trong `write_set` đã có trên nhánh `{t.nhanh}`.")
    for muc in ("Sáu mảng", "Nhóm chấm"):
        if muc in r.muc:
            lines.append(f"- Mục `## {muc}`: mỗi dòng một cái, dạng `- <tên ngắn>: <mô tả>`."
                         + (" Tên này được dùng nguyên văn khi chấm điểm." if muc == "Nhóm chấm" else ""))
    if "diem" in r.co:
        lines.append("- Trong `## Bảng điểm`, mỗi ứng viên một dòng ba cột cách nhau bằng DẤU TAB: "
                     "`nhóm<TAB>chu-kho/ten-kho<TAB>điểm 0-100`. Tên nhóm đúng một trong: "
                     + ", ".join(score_groups(t).values()) + ".")
    if r.lap:
        lines.append(f"- Còn mã CHẶN chưa đóng thì cả nhóm quay lại {r.lap}: ghi đủ trạng thái mới của từng mã.")
    return "\n".join(lines)


def chosen(t):
    path = bang(t) / "XEP_HANG.md"
    text = read(path) if path.is_file() else ""
    return {uv: f"{name} (nhóm {group})" for uv, name, group in re.findall(r"^(UV\d)\t(.+)\t(.+)$", text, re.M)}


def card(t, r, role, jobs, name, branch):
    names = chosen(t)

    def real(text):
        text = text.replace("<mã>", t.ma).replace("_trao-doi/", f"{TRAO_DOI}/")
        return re.sub(r"\bUV[1-6]\b", lambda m: names.get(m[0], m[0]), text)

    parts = [f"**Lời dẫn của vòng:**\n{real(r.dan)}" if r.dan else ""]
    if "doclap" in r.co:
        parts.append("**Vòng này ĐỘC LẬP:** không mở bài của người khác trong cùng vòng.")
    if name != r.ten:
        parts.append(f"**Đây là lượt lặp {name}:** chỉ làm trên phần đã đổi, đọc `TRANH_CAI.md` trước. "
                     f"Bài cùng lượt nằm ở các thư mục có đuôi `-{split_name(name)[1]}`.")
    if not r.chot and not is_ancestor(t.nhanh, branch):
        parts.append(f"**Nhánh của bạn đang cũ hơn nhánh chung.** Trước khi làm: commit hoặc dọn file dở, rồi "
                     f"`git merge --no-edit {t.nhanh}`.")
    parts.append(f"**Việc của bạn ({role}):**\n{real(jobs[role])}")
    # Vòng làm thêm thì việc của mỗi người là một danh sách dài: chỉ nói chỗ xem, không chép cả sáu phần.
    others = [f"- {who}: " + (real(job) if r.viec else f"{job.count(chr(10))} điểm khác, xem `goi/{name}-{who}.md`")
              for who, job in jobs.items() if who != role]
    if others:
        parts.append("**Người khác trong cùng vòng (đừng làm trùng):**\n" + "\n".join(others))
    parts.append("**Cổng của vòng này:**\n" + gate_text(t, r, branch))
    notes = unanswered(t, role, name)
    parts.append("**Lời nhắn gửi cho bạn, chưa trả lời:**\n" + (
        bounded(notes) + "\nTrả lời từng cái trong mục `## Nhắn`, ví dụ "
        "`→ S1: trả lời V0/S1 · nội dung`." if notes else "Không có."))
    return "\n\n".join(p for p in parts if p)


def them_jobs(t, lap):
    """Chia điều còn ngờ cho sáu người. Lượt sau chỉ lấy điều mà lượt trước để lại."""
    last = {folder(r.ten, lap - 1) for r in (THEM, THEMC)}
    items = []
    for name in states(t):
        if name in last if lap > 1 else split_name(name)[0] not in (THEM.ten, THEMC.ten):
            for role, text in submissions(t, name).items():
                for line in sections(text).get("chưa chắc", "").split("\n"):
                    line = line.strip().lstrip("-*+ ")
                    if line and line.casefold().rstrip(".") not in ("không", "không có"):
                        items.append(f"{name}/{role}: {line}")
    items += [f"Tranh cãi còn mở: {line}" for line, is_open, _ in disputes(t) if is_open]
    return {role: "Gỡ các điểm sau bằng phép thử:\n" + (bounded(items[i::6]) or "- Không còn điểm mở nào "
            "được giao: tự tìm một chỗ kết luận còn yếu nhất rồi thử phá nó.") for i, role in enumerate(ROLES)}


def opened():
    path = TRAO_DOI / "DANG_MO"
    return read(path).strip() if path.is_file() else ""


def require_previous(t, r, rounds, index, lap, skip):
    name, done = folder(r.ten, lap), states(t)
    loop = looping(rounds, index)
    if lap > 1 and rounds and not loop:
        raise Loi(f"vòng {r.ten} không nằm trong đoạn lặp nào, không có lượt {lap}")
    if r is THEMC:
        need = folder(THEM.ten, lap)
    elif r is THEM or not index:
        return
    elif loop and lap > 1 and r.ten == loop[0]:
        need = folder(loop[1], lap - 1)
    else:
        prev = rounds[index - 1]
        # Ngay sau đoạn lặp thì nối vào lượt cuối đã gọi, chỗ khác thì cùng lượt.
        laps = [split_name(n)[1] for n in done if split_name(n)[0] == prev.ten]
        need = folder(prev.ten, max(laps, default=1) if prev.lap else lap)
    if done.get(need, {}).get("qua"):
        return
    if not skip:
        raise Loi(f"{name} bị từ chối: vòng {need} chưa qua cổng (muốn bỏ qua thì thêm --ep)")
    note_missing(t, f"Gọi {name} khi {need} chưa qua cổng.")


def note_missing(t, text):
    with (bang(t) / "THIEU.md").open("a", encoding="utf-8") as handle:
        handle.write(f"- {text}\n")


def message_paths(t, name, role):
    home = bang(t) / "goi"
    return home / f"{name}-{role}.md", home / f"{name}-{role}.ngan.md"


def notebook(t, role):
    return bang(t) / "so-tay" / f"{role}.md"


def goi(t, vong, skip=False, lap=1, recipients=None):
    goc = base_of(t)
    if opened() != t.ma:
        raise Loi(f"{t.ma} không phải mã đang mở: chạy `mo {t.ma}` trước")
    index, r, rounds = find_round(t, vong)
    name = folder(r.ten, lap)
    if states(t).get(name, {}).get("qua"):
        raise Loi(f"vòng {name} đã qua cổng, gọi lại sẽ đè bài. Đi tiếp thì chạy `tiep {t.ma}`")
    require_previous(t, r, rounds, index, lap, skip)
    jobs = them_jobs(t, lap) if r is THEM else {role: r.viec[role][0] for role in r.vai}
    places = {}
    for role in r.vai:
        path, branch = place(t, r, role)
        if not (path / ".git").exists():
            raise Loi(f"chưa có chỗ làm {path}: chạy `mo {t.ma}`")
        stand_on(path, branch)
        places[role] = (path, branch)
    known = states(t)
    # Gọi lại thì giữ mốc cũ, kẻo commit đã làm trong vòng bị coi là có từ trước.
    state = known.get(name) or {
        "tt": len(known) + 1, "luc": time.time(),
        "goc": {role: ref(branch) or goc for role, (_, branch) in places.items()},
    }
    de = (f"- write_set: {json.dumps(t.write_set, ensure_ascii=False)}\n"
          f"- check: {t.check or '(trống, chạy theo acceptance)'}\n"
          f"- acceptance: {t.acceptance or '(đề không ghi)'}\n- nhanh: {t.nhanh}\n\n{t.than}")
    how, messages = template_of(f"CACH_{t.luong.upper()}.md"), {}
    for role, (path, branch) in places.items():
        full_path, short_path = message_paths(t, name, role)
        nop = r.viec[role][1].rpartition("/")[2] if r.viec else f"{role}.md"
        values = {
            "S": role, "MA": t.ma, "WT": str(path), "NHANH_LAM": branch, "NHANH": t.nhanh, "BANG": str(bang(t)),
            "TRAO_DOI": str(TRAO_DOI), "VONG": f"{name} · {r.title}", "MA_VONG": name, "NOP": f"{name}/{nop}",
            "DE": de, "GOC_NHIN": viewpoint(role, t.luong), "CACH_LAM": how, "SO_TAY": str(notebook(t, role)),
            "FILE_TIN": str(full_path), "THE_VIEC": card(t, r, role, jobs, name, branch),
            "LENH_SOAT": shlex.join(["python3", str(ROOT / "ops/dot_harness.py"), "soat", t.ma, r.ten, role,
                                     *(["--lan", str(lap)] if lap > 1 else [])]),
        }
        full, short = fill("HARNESS_SUB.md", values) + "\n", fill("HARNESS_NHAC.md", values) + "\n"
        code = hashlib.sha256(full.encode()).hexdigest()[:8]  # mọi thứ đứng trước dòng cuối
        end = f"=== HẾT TIN {name}-{role} · ma_tin: {code} ===\n"
        for kind, text, limit in (("đầy đủ", full, LIMIT), ("ngắn", short, LIMIT_SHORT)):
            if len(text + end) > limit:
                raise Loi(f"tin {kind} của {role} dài {len(text + end)} ký tự, quá {limit}. Dừng và báo người giao việc")
        codes = state.setdefault("tin", {}).setdefault(role, [])
        if code not in codes:
            codes.append(code)
        messages[full_path], messages[short_path] = full + end, short + end
    save_state(t, name, state)
    (bang(t) / name).mkdir(exist_ok=True)
    for role in r.vai:
        (bang(t) / "thu" / name / role).mkdir(parents=True, exist_ok=True)
        if not notebook(t, role).exists():
            write(notebook(t, role), f"# Sổ tay của {role} · {t.ma}\n")
    for path, message in messages.items():
        write(path, message)
    return send_list(t, name, r.vai if recipients is None else recipients)


def send_list(t, name, recipients):
    """Mỗi người một dòng: gửi bản nào cho ai. Vòng đầu của một mã thì ai cũng là người mới."""
    first = states(t)[name]["tt"] == 1
    lines = []
    for role in recipients:
        full, short = message_paths(t, name, role)
        line = f"{role} · đầy đủ: {full} ({len(read(full))} ký tự)"
        lines.append(line if first else f"{line} · ngắn: {short} ({len(read(short))} ký tự)")
    return "\n".join(lines)


# ── gác cổng ────────────────────────────────────────────────────────────────

def body_of(text):
    """Phần được tính độ dài: bỏ tiêu đề đầu và dòng bat_dau."""
    lines = text.strip().split("\n")
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(x for x in lines if not x.lstrip().startswith("bat_dau:")).strip()


def header(text):
    head, fields = [*(x for x in text.split("\n") if x.strip()), "", ""][:2]
    values = {}
    for key, pattern in (("bat_dau", r"[^|<\s]"), ("ket_thuc", r"[^|<\s]"),
                         ("lenh_da_chay", r"\d+"), ("nguon_da_mo", r"\d+"), ("ma_tin", r"[0-9a-f]{8}\b")):
        found = re.search(rf"\b{key}:[ \t`]*({pattern})", fields)
        if found:
            values[key] = found[1]
    return head, values


def scores(text):
    """(dòng điểm đúng dạng, dòng có dấu tab mà sai dạng) trong mục Bảng điểm."""
    rows, bad = [], []
    for line in sections(text).get("bảng điểm", "").split("\n"):
        cells = [c.strip().strip("`") for c in line.strip().split("\t")]
        if len(cells) < 2 or cells[-1].casefold().startswith("điểm"):  # câu chữ, hoặc dòng tiêu đề của bảng
            continue
        if len(cells) == 3 and all(cells) and re.fullmatch(r"\d+(\.\d+)?", cells[2]) and float(cells[2]) <= 100:
            name = re.sub(r"^https?://github\.com/|\.git$|/$", "", cells[1].casefold())
            rows.append((cells[0].casefold(), name, float(cells[2])))
        else:
            bad.append(line.strip().replace("\t", " | "))
    return rows, bad


def commands_run(text):
    """Lệnh → mã thoát, lệnh giống nhau tính một."""
    return {re.sub(r"[\s`*]+", " ", command).strip(): int(code) for command, code in RAN.findall(text)}


def sources_read(text):
    links = {x.rstrip(".,;:)]*`'\"") for x in re.findall(r"https?://[^\s<>|`)\]]+", text)}
    rest = re.sub(r"https?://\S+", " ", text)
    return links | set(re.findall(r"[\w./-]+\.\w+:\d+", rest)) | set(
        re.findall(r"[\w.-]+/[\w.-]+[ \t]*@[ \t]*`?[0-9a-f]{7,40}", rest))


def check_text(t, r, text, codes):
    errors = []
    head, values = header(text)
    if not head.startswith("# "):
        errors.append("thiếu tiêu đề `# …` ở dòng đầu")
    missing = [k for k in ("bat_dau", "ket_thuc", "lenh_da_chay", "nguon_da_mo", "ma_tin") if k not in values]
    if missing:
        errors.append("dòng ngay dưới tiêu đề thiếu: " + ", ".join(missing))
    if values.get("ma_tin", codes[0]) not in codes:
        errors.append("ma_tin không khớp: tin bạn nhận có thể đã bị cắt. Mở file tin đầy đủ, đọc tới dòng HẾT TIN, "
                      "làm nốt phần còn sót rồi chép mã ở đó")
    if len(body_of(text)) < r.min:
        errors.append(f"mới {len(body_of(text))} ký tự, cần ít nhất {r.min}")
    found = sections(text)
    errors += [f"thiếu hoặc rỗng mục ## {m}" for m in r.muc if not found.get(m.casefold(), "").strip()]
    if not re.search(r"\[ĐÃ (?:CHẠY|ĐỌC)\]", text):
        errors.append("thiếu nhãn bằng chứng [ĐÃ CHẠY] hoặc [ĐÃ ĐỌC]")
    ran = commands_run(text)
    if len(ran) < r.chay:
        errors.append(f"mới {len(ran)} lệnh khác nhau dạng `[ĐÃ CHẠY] <lệnh> → mã thoát <số>`, cần ít nhất {r.chay}")
    if r.chay and 0 not in ran.values():
        errors.append("chưa có lệnh nào ghi `→ mã thoát 0`")
    if len(sources_read(text)) < r.nguon:
        errors.append(f"mới {len(sources_read(text))} nguồn khác nhau, cần ít nhất {r.nguon}")
    for muc in ("Sáu mảng", "Nhóm chấm"):
        if muc in r.muc:
            text_of = found.get(muc.casefold(), "")
            bare = [name for name, about in group_lines(text_of) if not name or not re.search(r"\w", about)]
            if not parse_groups(text_of) or bare:
                errors.append(f"mục {muc} phải gồm các dòng `- <tên ngắn>: <mô tả hoặc câu hỏi>`"
                              + (f", thiếu vế sau ở: {', '.join(bare[:5])}" if bare else ""))
    if "diem" in r.co:
        (rows, bad), groups = scores(text), score_groups(t)
        if not rows:
            errors.append("Bảng điểm không có dòng nào đúng dạng nhóm<TAB>chu-kho/ten-kho<TAB>điểm")
        if bad:
            errors.append("dòng điểm sai dạng, điểm phải là số từ 0 đến 100: " + "; ".join(bad[:5]))
        unknown = sorted({g for g, _, _ in rows if groups and g not in groups})
        if unknown:
            errors.append(f"nhóm không có ở kế hoạch: {', '.join(unknown)} (đúng tên: {', '.join(groups.values())})")
    return errors


def check_one(t, r, role, name, state):
    """Mọi điều cổng đòi ở một người, trừ chuyện chép bài. `soat` và `cong` dùng chung."""
    text = submissions(t, name).get(role)
    if text is None:
        return [f"thiếu file {bang(t) / name / (role + '.md')}"]
    return check_text(t, r, text, state["tin"][role]) + check_git(t, r, role, state)


def check_git(t, r, role, state):
    errors = []
    if "commit" in r.co:
        branch = place(t, r, role)[1]
        old = state["goc"][role]
        if not ref(branch) or not commits(old, branch):
            errors.append(f"chưa có commit mới trên nhánh {branch}")
        else:
            names = git("diff", "--name-only", "--no-renames", "-z", old, branch).split("\0")
            bad = [p for p in names if p and not any(
                p == a or (a.endswith("/") and p.startswith(a)) for a in t.write_set)]
            if bad:
                errors.append("file ngoài write_set: " + ", ".join(bad))
        if r.chot and dirty(ROOT):
            errors.append(f"repo chính còn file chưa commit:\n{dirty(ROOT)}")
    if "write_set" in r.co:
        absent = [p for p in t.write_set if not set(p) & set("*?[")
                  and not git("ls-tree", "-r", "--name-only", t.nhanh, "--", p)]
        if absent:
            errors.append(f"nhánh {t.nhanh} thiếu: {', '.join(absent)}")
    return errors


def ranking(t, texts):
    groups, table = score_groups(t), {}
    for role, text in texts.items():
        for group, name, score in scores(text)[0]:
            table.setdefault((group, name), {})[role] = score
    rows = [(group, name, statistics.median(v.values()), statistics.pstdev(v.values()), len(v))
            for (group, name), v in table.items()]
    if not rows:
        return
    by_median = sorted(rows, key=lambda x: (-x[2], x[1]))
    by_spread = sorted(rows, key=lambda x: (-x[3], -x[2], x[1]))
    keys = list(dict.fromkeys(x[0] for x in by_median))
    share, picked = max(1, 6 // len(keys)), []

    def take(order, total):
        picked.extend([row for row in order if row not in picked][:max(0, total - len(picked))])

    # Nhóm nào cũng có suất: hai phần ba cho điểm cao, còn lại cho cái bị chấm lệch nhau nhất.
    for key in keys:
        start = len(picked)
        take([x for x in by_median if x[0] == key], min(6, start + math.ceil(share * 2 / 3)))
        take([x for x in by_spread if x[0] == key], min(6, start + share))
    take(by_spread, 6)  # suất lẻ, hoặc nhóm thiếu ứng viên
    picked.sort(key=by_median.index)
    lines = ["# Xếp hạng"]
    for key in keys:
        lines += ["", f"## {groups.get(key, key)}", "ứng viên\ttrung vị\tđộ lệch\tsố người chấm"]
        lines += [f"{n}\t{m:g}\t{d:.1f}\t{c}" for g, n, m, d, c in by_median if g == key]
    lines += ["", "## Chọn"]
    for i in range(6):
        group, name, *_ = picked[i % len(picked)]
        lines.append(f"UV{i + 1}\t{name}\t{groups.get(group, group)}")
    write(bang(t) / "XEP_HANG.md", "\n".join(lines) + "\n")


def disputes(t):
    """[(dòng, còn mở, là CHẶN)] dựng lại từ mục Tranh cãi của mọi bài, vòng sau thắng."""
    codes = {}
    for name in states(t):
        this_round = {}
        for role, text in submissions(t, name).items():
            for code, status, rest in DISPUTE.findall(sections(text).get("tranh cãi", "")):
                # Cùng một vòng mà hai người nói khác nhau thì giữ là còn mở.
                if code in this_round and this_round[code][0] in OPEN and status not in OPEN:
                    continue
                this_round[code] = (status, rest.strip(" ·|:-*"), f"{name}/{role}")
        for code, (status, rest, source) in this_round.items():
            level = re.match(r"(CHẶN|NÊN|GỢI Ý)\b[ ·|:-]*", rest)
            entry = codes.setdefault(code, {"level": "", "first": ""})
            if level:
                entry["level"], rest = level[1], rest[level.end():]
            entry.update(status=status, last=f"{rest} ({source})")
            entry["first"] = entry["first"] or entry["last"]
    result = []
    for code, e in sorted(codes.items()):
        parts = [f"[{code}] {e['status']}", e["level"], e["first"]]
        if e["last"] != e["first"]:
            parts.append("mới nhất: " + e["last"])
        result.append((" · ".join(p for p in parts if p), e["status"] in OPEN, e["level"] == "CHẶN"))
    return result


def write_disputes(t):
    entries = disputes(t)
    write(bang(t) / "TRANH_CAI.md", "# Tranh cãi\n\n" + "".join(f"- {line}\n" for line, _, _ in entries))
    return sum(is_open and blocker for _, is_open, blocker in entries)


def remind(t, r, name, errors):
    out = []
    for role, problems in errors.items():
        full, _ = message_paths(t, name, role)
        path, (work, branch) = full.with_name(f"{name}-{role}-nhac.md"), place(t, r, role)
        write(path, f"# {role} · {t.ma} · vòng {name} CHƯA QUA CỔNG\n\nCòn thiếu:\n"
              + "".join(f"- {p}\n" for p in problems)
              + f"\nLàm nốt đúng những điểm này rồi nộp lại `{bang(t) / name / (role + '.md')}`. Thiếu bằng chứng thì "
              "chạy thật rồi ghi, không thêm chữ cho đủ số.\n"
              f"Chỗ làm: `{work}`, nhánh `{branch}`. Luật cũ còn nguyên; người mới thì đọc trước `{full}`.\n\n"
              f"Cổng của vòng này:\n{gate_text(t, r, branch)}\n\nXong trả lời: `NỘP {role} {name}`.\n")
        out.append(f"{role} · {path}\n     thiếu: {'; '.join(problems)}")
    return "\n".join(out)


def grade(t, r, name, state):
    """Vai → các điểm chưa đạt. Rỗng là cả vòng đạt."""
    errors = {role: found for role in r.vai if (found := check_one(t, r, role, name, state))}
    words = {role: body_of(text).split() for role, text in submissions(t, name).items() if role in r.vai}
    for a in words:
        for b in words:
            if a < b:
                match = difflib.SequenceMatcher(None, words[a], words[b], autojunk=False)
                if match.quick_ratio() > 0.8 and match.ratio() > 0.8:
                    for role, other in ((a, b), (b, a)):
                        errors.setdefault(role, []).append(f"bài giống {other} trên 80% (chép bài)")
    return errors


def close_round(t, r, name, state, errors):
    """Ghi vòng này đã qua (hoặc bị ép qua khi còn `errors`), đồng bộ nhánh, cất bản sao."""
    texts = {role: text for role, text in submissions(t, name).items() if role in r.vai}
    if "diem" in r.co:
        ranking(t, texts)
    blockers = write_disputes(t)
    warnings = sync(t, name) if r.chot and "commit" in r.co else []
    stats = [header(text)[1] for text in texts.values()]
    line = (f"{'⚠️' if errors else '✅'} {name} {r.title} · {len(r.vai) - len(errors)}/{len(r.vai)} · "
            f"{sum(int(s.get('lenh_da_chay', 0)) for s in stats)} lệnh, "
            f"{sum(int(s.get('nguon_da_mo', 0)) for s in stats)} nguồn, "
            f"{sum(len(NOTE.findall(text)) for text in texts.values())} lời nhắn · "
            f"{round((time.time() - state['luc']) / 60)} phút")
    if r.lap:
        line += f" · CHẶN còn mở: {blockers}"
    if errors:
        line += f" · đi tiếp dù còn thiếu ở {', '.join(errors)}"
        note_missing(t, f"{name} đi tiếp khi còn thiếu: "
                     + "; ".join(f"{role}: {', '.join(found)}" for role, found in errors.items()))
    state.update(qua=True, dong=line)
    save_state(t, name, state)
    with (bang(t) / "TIEN_DO.md").open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return "\n".join([line, *warnings, *keep_copy(t, name, state)])


def keep_copy(t, name=None, state=None):
    """Cất bản sao. Hỏng thì vẫn đi tiếp, nhưng nhớ là chưa cất để lần sau làm lại."""
    try:
        saved = luu(t)
    except (Loi, OSError) as error:
        return [f"CẢNH BÁO: chưa cất được bản sao: {error}"]
    if state is not None:
        save_state(t, name, {**state, "cat": True})
    return [upload_line(saved)]


def cong(t, vong, lap=1):
    base_of(t)
    _, r, _ = find_round(t, vong)
    name = folder(r.ten, lap)
    known = states(t)
    state = known.get(name)
    if not state:
        raise Loi(f"vòng {name} chưa được gọi: chạy `goi {t.ma} {vong}` trước")
    if state.get("qua"):
        # Chạy lại sau khi ai đó dọn cây: đồng bộ nốt, và cất ngay thứ vừa giữ lại.
        before, late = branches_of(t), []
        if r.chot and "commit" in r.co and name == list(known)[-1]:
            late = sync(t, name)
        if branches_of(t) != before or not state.get("cat"):
            late += keep_copy(t, name, state)
        return 0, "\n".join([state["dong"], *late])
    errors = grade(t, r, name, state)
    if errors:
        return 1, f"❌ {name} chưa qua cổng\n" + remind(t, r, name, errors)
    return 0, close_round(t, r, name, state, {})


def soat(t, vong, role, lap=1):
    """Một người tự chấm bài mình trước khi nộp. Chỉ đọc."""
    base_of(t)
    _, r, _ = find_round(t, vong)
    name = folder(r.ten, lap)
    state = states(t).get(name)
    if not state or role not in r.vai:
        raise Loi(f"{role} không có việc ở vòng {name}, hoặc vòng này chưa được gọi")
    errors = check_one(t, r, role, name, state)
    if errors:
        return 1, f"CHƯA ĐẠT · {role} {name}\n" + "\n".join(f"- {e}" for e in errors)
    return 0, f"ĐẠT · gửi phiên chính: NỘP {role} {name} · <điều quan trọng nhất, dưới 20 chữ>"


def vong_status(t):
    base_of(t)
    done, out = states(t), []
    for r in [*load_flow(t), THEM, THEMC]:
        laps = sorted(split_name(n)[1] for n in done if split_name(n)[0] == r.ten)
        for lap in laps or ([] if r in (THEM, THEMC) else [1]):
            name = folder(r.ten, lap)
            count = sum(role in submissions(t, name) for role in r.vai)
            if done.get(name, {}).get("qua"):
                status = "đã qua"
            else:
                status = f"đang làm {count}/{len(r.vai)}" if count or name in done else "chưa"
            out.append(f"{name} · {r.title} · {status}")
    return "\n".join(out)


# ── một lệnh cho phiên chính ────────────────────────────────────────────────

def quiet_seconds(*paths):
    """Số giây từ lần cuối một trong các file này đổi."""
    return time.time() - max((p.stat().st_mtime for p in paths if p.exists()), default=0)


def upload_line(path):
    return f"Tải lên Drive, thư mục dang-lam: {path}"


def send(t, step, before="", recipients=None):
    vong, lap = step
    _, r, _ = find_round(t, vong)
    if recipients is None:
        recipients = r.vai
    listing = goi(t, vong, skip=True, lap=lap, recipients=recipients)
    name = folder(r.ten, lap)
    lines = [f"GỬI · vòng {name} · {r.title} · {len(recipients)} con"]
    if before:
        lines.append(f"Báo chủ: {before}")
    else:
        lines.extend(keep_copy(t))  # lần đầu, mở thêm hoặc vừa ghép lại tin sau khi đổi máy
    return "\n".join([*lines, listing])


def tiep(t, stopped=False):
    """Chấm vòng đang mở rồi nói đúng một việc phải làm: GỬI, NHẮC, CHỜ hoặc XONG."""
    base_of(t)
    if opened() != t.ma:
        raise Loi(f"{t.ma} không phải mã đang mở: chạy `mo {t.ma}` trước")
    known = states(t)
    if not known:
        return send(t, (load_flow(t)[0].ten, 1))
    name, state = list(known.items())[-1]
    vong, lap = split_name(name)
    _, r, _ = find_round(t, vong)
    if not state.get("qua"):
        if not all(path.is_file() for role in r.vai for path in message_paths(t, name, role)):
            # Đổi máy hoặc ghi tin dở. Ghép lại đủ tin để NHẮC còn dùng được,
            # nhưng chỉ gọi người chưa đạt soat theo mốc và mã tin cũ.
            pending = [role for role in r.vai if check_one(t, r, role, name, state)]
            if pending:
                return send(t, (vong, lap), recipients=pending)
            goi(t, vong, skip=True, lap=lap)
            state = states(t)[name]
        handed = submissions(t, name)
        waiting = [role for role in r.vai if role not in handed]
        quiet = {role: quiet_seconds(notebook(t, role), *(bang(t) / "thu" / name / role).rglob("*")) for role in r.vai}
        if waiting and not stopped and (len(waiting) == len(r.vai) or min(quiet[x] for x in waiting) < QUIET):
            lines = [f"CHỜ · vòng {name} · còn {len(waiting)}/{len(r.vai)} con chưa nộp"]
            for role in r.vai:
                full, _ = message_paths(t, name, role)
                note = f"sổ tay ghi {quiet_seconds(notebook(t, role)) / 60:.0f} phút trước"
                if role in handed:
                    age = quiet_seconds(bang(t) / name / f"{role}.md") / 60
                    lines.append(f"{role} · đã nộp, bài sửa {age:.0f} phút trước, {note}")
                else:
                    lines.append(f"{role} · CHƯA NỘP, {note} · tin đầy đủ: {full}")
            lines.append("Còn đang chạy thì chờ. Đã dừng hẳn thì mở con mới cùng vai với tin đầy đủ. Chưa gửi thì gửi. "
                         f"Chắc chắn mọi con đã dừng mà vẫn muốn chấm: `tiep {t.ma} --xong`.")
            return "\n".join(lines)
        errors = grade(t, r, name, state)
        state["truot"] = state.get("truot", 0) + bool(errors)
        # Vòng ghép mã mà bỏ dở, hay chấm điểm mà không ai chấm, thì mọi vòng sau hỏng theo.
        patience = 6 if r.chot and "commit" in r.co or "diem" in r.co and len(errors) == len(r.vai) else 3
        if errors and state["truot"] < patience:
            save_state(t, name, state)
            hint = " · nhắc nhiều lần rồi, nên mở con mới với tin đầy đủ" if state["truot"] >= 3 else ""
            return (f"NHẮC · vòng {name} · {len(errors)} con · lần {state['truot']}{hint}\n"
                    + remind(t, r, name, errors))
        before = close_round(t, r, name, state, errors)
    else:
        # Lần trước bị giết khi đang cất, hoặc cất hỏng: cất lại rồi mới đi.
        saved = archives(t, completed=state["tt"]) if state.get("cat") else []
        copy = [upload_line(saved[0])] if saved else keep_copy(t, name, state)
        before = "\n".join([state["dong"], *copy])
    step = next_step(t, name)
    if step:
        return send(t, step, before)
    return f"XONG · {t.ma}\nBáo chủ: {before}\nChạy: python3 ops/dot_harness.py dong {t.ma}"


def them(t):
    """Mở một lượt làm thêm sau khi luồng đã xong, rồi `tiep` đi tiếp như thường."""
    if opened() != t.ma:
        mo(t)
    known = states(t)
    last = list(known)[-1] if known else ""
    if not known or not known[last].get("qua") or next_step(t, last):
        raise Loi(f"{t.ma} chưa đi hết luồng: chạy `tiep {t.ma}`")
    laps = [split_name(name)[1] for name in known if split_name(name)[0] == THEM.ten]
    return send(t, (THEM.ten, max(laps, default=0) + 1))


# ── cất, lấy lại, đóng ──────────────────────────────────────────────────────

def archive_dir():
    return Path(os.environ.get("PA_LUU") or "/var/tmp/pa-luu")


def branches_of(t):
    names = git("for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads").splitlines()
    return {n: ref(n) for n in names if n == t.nhanh or n.startswith(t.nhanh + "--s")}


def bundle(path, goc, names):
    """Gói phần mới hơn commit gốc của các nhánh. Không có gì mới thì không tạo."""
    ahead = [f"refs/heads/{n}" for n in names if commits(goc, n)]
    if ahead:
        git("bundle", "create", str(path), *ahead, f"^{goc}")
    return bool(ahead)


def packable(t, skipped):
    """Bộ lọc của tar: liên kết trong bảng chung thành tương đối, thứ không mở lại được thì bỏ và ghi tên."""
    home = bang(t).resolve()

    def keep(entry):
        path = bang(t) / Path(entry.name).relative_to("bang")
        if entry.issym():
            target = path.resolve()
            if target.exists() and target.is_relative_to(home):
                entry.linkname = os.path.relpath(target, path.parent.resolve())
                return entry
        elif entry.isdir() or entry.size <= BIG and (entry.isreg() or entry.islnk()):
            return entry
        skipped.append(str(path.relative_to(bang(t))))
        return None

    return keep


def archive_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archive_progress(path, filename):
    """Thứ tự gọi đã tính cả lượt lặp. Chỉ so giờ cất trong tar khi tiến độ bằng nhau."""
    latest, passed, name = 0, False, ""
    handed = set()
    stamp = None
    if "-sha256-" in filename:
        expected = filename.removesuffix(".tar.gz").rpartition("-sha256-")[2]
        if archive_digest(path) != expected:
            raise ValueError("SHA-256 không khớp")
    with gzip.open(path, "rb") as stream, tarfile.open(fileobj=stream, mode="r:") as tar:
        for entry in tar:
            if entry.name == "refs.json":
                if not entry.isfile():
                    raise ValueError("refs.json không phải file")
                saved = json.load(tar.extractfile(entry))
                if not saved["goc"] or not isinstance(saved["nhanh"], dict):
                    raise ValueError("thiếu thông tin nhánh")
                stamp = entry.mtime
            elif match := re.fullmatch(r"bang/vong/([^/]+)\.json", entry.name):
                if not entry.isfile():
                    raise ValueError("trạng thái vòng không phải file")
                state = json.load(tar.extractfile(entry))
                if not isinstance(state["tt"], int) or not isinstance(state.get("qua", False), bool):
                    raise ValueError("sai trạng thái vòng")
                if state["tt"] > latest:
                    latest, passed, name = state["tt"], state.get("qua", False), match[1]
            elif re.fullmatch(r"bang/[^/]+/S[1-6]\.md", entry.name):
                handed.add(entry.name)
        # tar dừng ở khối rỗng, trước CRC và độ dài cuối gzip của cả bản cũ lẫn mới.
        while stream.read(1024 * 1024):
            pass
        if stamp is None or not tar.getmember("bang/SHA_GOC").isfile():
            raise ValueError("thiếu thông tin nhánh hoặc bảng chung")
    count = sum(f"bang/{name}/{role}.md" in handed for role in ROLES)
    return latest, passed, count, stamp


def archives(t, warnings=None, exclude=None, completed=None):
    ranked = []
    for path in archive_dir().glob(f"{t.ma}-*"):
        filename = re.sub(r" ?\(\d+\)(?=\.tar\.gz$|\.gz$|$)", "", path.name)
        if not filename.endswith(".tar.gz") or path == exclude or not path.is_file():
            continue
        try:
            progress = archive_progress(path, filename)
            if completed is None or progress[:2] == (completed, True):
                ranked.append((progress, path))
        except (OSError, EOFError, tarfile.TarError, zlib.error, ValueError, KeyError, TypeError) as error:
            warning = f"CẢNH BÁO: bỏ qua bản cất hỏng {path.name}: {error}"
            if warnings is None:
                print(warning, file=sys.stderr)  # stdout của luu chỉ có đường dẫn
            else:
                warnings.append(warning)
    return [path for _, path in sorted(ranked, key=lambda pair: pair[0], reverse=True)]


def luu(t):
    goc, found, skipped = base_of(t), branches_of(t), []
    store = archive_dir()
    store.mkdir(parents=True, exist_ok=True, mode=0o700)
    seconds, nanos = divmod(time.time_ns(), 10**9)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime(seconds))
    stem = f"{t.ma}-{stamp}-{nanos:09d}"
    part = store / f"{stem}.tar.gz.part"
    with tempfile.TemporaryDirectory() as tmp:
        refs = Path(tmp, "refs.json")
        with tarfile.open(part, "w:gz") as tar:
            tar.add(bang(t), arcname="bang", filter=packable(t, skipped))
            refs.write_text(json.dumps({"goc": goc, "nhanh": found, "bo_qua": skipped}), encoding="utf-8")
            tar.add(refs, arcname="refs.json")
            if bundle(Path(tmp, "nhanh.bundle"), goc, found):
                tar.add(Path(tmp, "nhanh.bundle"), arcname="nhanh.bundle")
    target = store / f"{stem}-sha256-{archive_digest(part)}.tar.gz"
    os.replace(part, target)
    for left in store.glob(f"{t.ma}-*.part"):  # của lần cất bị giết giữa chừng
        left.unlink()
    for old in archives(t, exclude=target)[2:]:
        old.unlink()
    return str(target)


def phuc_hoi(t):
    if bang(t).exists() and any(bang(t).iterdir()):
        raise Loi(f"đang có bảng chung {bang(t)}, không phục hồi đè")
    warnings = []
    found = archives(t, warnings)
    with tempfile.TemporaryDirectory() as tmp:
        for index, selected in enumerate(found):
            home = Path(tmp, str(index))
            try:
                with tarfile.open(selected) as tar:
                    tar.extractall(home, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
                saved = json.loads(read(home / "refs.json"))
                break
            except (OSError, EOFError, tarfile.TarError, zlib.error, ValueError) as error:
                warnings.append(f"CẢNH BÁO: không giải nén được {selected.name}: {error}")
        else:
            raise Loi("\n".join([f"không có bản lưu nguyên vẹn của {t.ma} trong {archive_dir()}", *warnings]))
        if saved.get("bo_qua"):
            warnings.append("không có trong bản cất (quá lớn, hoặc liên kết ra ngoài): " + ", ".join(saved["bo_qua"][:10]))
        if (home / "nhanh.bundle").is_file():
            git("bundle", "unbundle", str(home / "nhanh.bundle"))
        if not git("rev-parse", "-q", "--verify", "refs/dot/goc", check=False):
            git("update-ref", "refs/dot/goc", saved["goc"])
        for name, sha in saved["nhanh"].items():
            if not ref(name):
                git("branch", name, sha)
            elif not is_ancestor(sha, name):
                spare = spare_name(f"{name}@phuc-hoi", sha)
                if not ref(spare):
                    git("branch", spare, sha)
                warnings.append(f"nhánh {name} đang khác bản lưu: giữ nguyên, bản lưu ở {spare}")
        shutil.copytree(home / "bang", bang(t), dirs_exist_ok=True, symlinks=True)
    # Tin của vòng dở ghi đường dẫn của máy cũ: bỏ đi để `tiep` ghép lại theo chỗ mới.
    for name, state in states(t).items():
        if not state.get("qua"):
            for path in (bang(t) / "goi").glob(f"{name}-S*.md"):
                path.unlink()
    try:
        warnings.append(mo(t).split("\n")[0])
    except Loi as error:
        warnings.append(f"chưa dựng được chỗ làm, sửa rồi chạy `mo {t.ma}`: {error}")
    return "\n".join([f"phục hồi từ {selected}", *warnings])


def run_check(t):
    if not t.check:
        return f"không có check, chưa chạy tự động; nghiệm thu theo acceptance: {t.acceptance}"
    if not ENV.is_file():
        write(ENV, env_text())
    with (bang(t) / "CHECK.log").open("w", encoding="utf-8") as log:
        done = subprocess.run(["bash", "-c", 'source "$1" && chay_nang bash -c "$2"', "_", str(ENV), t.check],
                              cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    return f"mã thoát {done.returncode} của `{t.check}`"


def dong(t):
    goc = base_of(t)
    if opened() not in ("", t.ma):
        raise Loi(f"đang mở {opened()}: đóng mã đó trước")
    if dirty(ROOT):
        raise Loi(f"repo chính còn file chưa commit, chưa đóng được:\n{dirty(ROOT)}")
    stand_on(ROOT, t.nhanh)
    result = run_check(t)
    out = TRAO_DOI / "tra"
    out.mkdir(exist_ok=True)
    pack, proof, slip = (out / f"{t.ma}{end}" for end in (".bundle", "-bang-chung.zip", ".tra.txt"))
    pack.unlink(missing_ok=True)
    digest = "không có bundle: nhánh của đề chưa có commit nào"
    if bundle(pack, goc, [t.nhanh]):
        digest = hashlib.sha256(pack.read_bytes()).hexdigest()
    blockers = write_disputes(t)
    unknown = re.search(r"^## Bạn không tự kiểm được\n(.*?)(?=^## |\Z)", t.than, re.M | re.S)
    write(slip, "\n".join([
        f"mã và nhánh: {t.ma} · {t.nhanh}", f"SHA cuối: {ref(t.nhanh)}", f"kiểm: {result}",
        f"CHẶN còn mở: {blockers}", f"SHA-256 bundle: {digest}",
        "chưa kiểm được: " + (" ".join(unknown[1].split()) if unknown else "máy ảo, điện thoại thật"),
    ]) + "\n")
    found = branches_of(t)
    unmerged = [n for n in found if n != t.nhanh and not is_ancestor(n, t.nhanh)]
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(proof, "w", zipfile.ZIP_DEFLATED) as zf:
        extra = [TRAO_DOI / "CAI_THEM.md", TRAO_DOI / "LOI.md", ENV]
        files = [path for path in [*bang(t).rglob("*"), *extra] if path.is_file()]
        big = [f"{path.relative_to(ROOT)} · {path.stat().st_size} byte" for path in files if path.stat().st_size > BIG]
        for path in files:
            if path.stat().st_size <= BIG:
                zf.write(path, path.relative_to(ROOT))
        if big:
            zf.writestr("BO_QUA.txt", "File quá lớn, còn trên máy cloud:\n" + "\n".join(big) + "\n")
        if bundle(Path(tmp, "b"), goc, unmerged):
            zf.write(Path(tmp, "b"), "nhanh-chua-ghep.bundle")
    luu(t)
    notes = [f"CẢNH BÁO: còn commit chưa ghép ở nhánh {n} (giữ nguyên)" for n in unmerged]
    trees = worktrees()
    for role in ROLES:
        path = work_dir(t, role)
        if path not in trees or not path.exists():
            continue
        left = ignored(path)
        if dirty(path) or orphaned(path) or left:
            notes.append(f"CẢNH BÁO: giữ lại {path} vì còn file chưa commit hoặc commit ngoài mọi nhánh "
                         "(không nằm trong bundle)" + (f". File Git bỏ qua: {', '.join(left[:5])}" if left else ""))
        else:
            git("worktree", "remove", str(path))
    home = work_dir(t, "S1").parent
    if home.is_dir() and not any(home.iterdir()):
        home.rmdir()
    if not dirty(ROOT):
        git("checkout", "-q", *(["main"] if ref("main") == goc else ["--detach", goc]))
    else:
        notes.append("CẢNH BÁO: lệnh kiểm để lại file trong repo chính, dọn trước khi mở mã sau")
    (TRAO_DOI / "DANG_MO").unlink(missing_ok=True)
    return "\n".join([str(p) for p in (pack, proof, slip) if p.exists()] + notes) + "\n\n" + read(slip)


def prompt(dot, codes):
    if not re.fullmatch(r"dot-(?:[1-4]|pc)", dot):
        raise Loi(f"tên Dot không hợp lệ: {dot}")
    tasks = [load_task(ma) for ma in codes]
    for t in tasks:
        load_flow(t)
    listing = "; ".join(f"{t.ma} ({t.title}, luồng {t.luong})" for t in tasks)
    return fill("HARNESS_CHINH.md", {"DOT": dot, "DANH_SACH": listing})


def main(argv=None):
    parser = argparse.ArgumentParser(prog="dot_harness.py")
    sub = parser.add_subparsers(dest="lenh", required=True)
    one = sub.add_parser("prompt")
    one.add_argument("dot")
    one.add_argument("ma", nargs="+")
    for command, more in (("mo", ""), ("tiep", "xong"), ("them", ""), ("soat", "vong role lan"), ("dong", ""),
                          ("vong", ""), ("goi", "vong lan ep"), ("cong", "vong lan"), ("luu", ""), ("phuc-hoi", "")):
        one = sub.add_parser(command)
        one.add_argument("ma")
        if "vong" in more:
            one.add_argument("vong")
        if "role" in more:
            one.add_argument("role", choices=ROLES)
        if "lan" in more:
            one.add_argument("--lan", type=int, default=1)
        for flag in {"ep", "xong"} & set(more.split()):
            one.add_argument(f"--{flag}", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.lenh == "prompt":
            print(prompt(args.dot, args.ma), end="")
            return 0
        t = load_task(args.ma)
        if args.lenh == "tiep":
            print(tiep(t, args.xong))
        elif args.lenh == "goi":
            print(goi(t, args.vong, args.ep, args.lan))
        elif args.lenh in ("cong", "soat"):
            code, text = (cong(t, args.vong, args.lan) if args.lenh == "cong"
                          else soat(t, args.vong, args.role, args.lan))
            print(text)
            return code
        else:
            commands = {"mo": mo, "them": them, "vong": vong_status, "luu": luu, "phuc-hoi": phuc_hoi, "dong": dong}
            print(commands[args.lenh](t))
    except (Loi, OSError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
