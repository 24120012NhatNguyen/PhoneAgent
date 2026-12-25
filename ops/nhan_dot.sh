#!/usr/bin/env bash
# Nhận bundle Dot trả về vào một worktree riêng. Không chạy bất cứ thứ gì trong bundle.
#   bash ops/nhan_dot.sh T-012 dot-1 đường/dẫn/T-012.bundle [sha256]
set -euo pipefail

fail() { printf 'LỖI: %s\n' "$*" >&2; exit 1; }

[[ $# -ge 3 && $# -le 4 ]] || fail 'dùng: nhan_dot.sh T-NNN dot-X file.bundle [sha256]'
task=$1 dot=$2 expected=${4-}
[[ $task =~ ^T-[0-9]{3}$ ]] || fail 'mã task không hợp lệ'
[[ $dot =~ ^(dot-[1-4]|dot-pc)$ ]] || fail 'tên Dot không hợp lệ'
[[ -f $3 ]] || fail "không thấy bundle: $3"
bundle=$(realpath -- "$3") # phải đổi trước khi cd và git -C
if [[ -n $expected ]]; then
  actual=$(sha256sum < "$bundle")
  [[ ${actual%% *} == "${expected,,}" ]] || fail 'SHA-256 không khớp'
fi

# Cấu hình git của người dùng (filter, diff.noprefix, apply.whitespace…) không được chen vào.
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
root=$(git rev-parse --show-toplevel 2>/dev/null) || fail 'không ở trong repo Git'
cd "$root"
di="$root/_trao-doi/di"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Chỉ xét các gói của đúng Dot này có chứa mã này; lấy gói mà bundle dựng trên đó.
shopt -s nullglob
names=()
for goc in "$di/${dot}_"*.goc; do
  name=${goc##*/}
  name=${name%.goc}
  [[ ${name}_ == *"_${task}_"* ]] && names+=("$name")
done
(( ${#names[@]} )) || fail "không có gói nào của $dot chứa $task trong $di"

package='' verified=''
for name in "${names[@]}"; do
  [[ -d $di/$name/repo/.git ]] || fail "thiếu repo chụp của gói $name"
  rm -rf "$tmp/repo"
  cp -a "$di/$name/repo" "$tmp/repo"
  snap=$(git -C "$tmp/repo" rev-parse HEAD)
  git -C "$tmp/repo" bundle verify "$bundle" >/dev/null 2>&1 || continue
  git -C "$tmp/repo" bundle unbundle "$bundle" > "$tmp/heads" 2>/dev/null || continue
  verified=1
  while read -r sha _; do
    if git -C "$tmp/repo" merge-base --is-ancestor "$snap" "$sha" 2>/dev/null; then package=$name; fi
  done < "$tmp/heads"
  [[ -z $package ]] || break
done
[[ -n $verified ]] || fail "bundle verify thất bại: file hỏng, hoặc không dựng trên gói ${names[*]}"
[[ -n $package ]] || fail "bundle không dựa trên repo chụp của gói ${names[*]}"

base=$(tr -d '[:space:]' < "$di/$package.goc")
[[ $base =~ ^[0-9a-f]{40}$ ]] && git cat-file -e "$base^{commit}" 2>/dev/null \
  || fail "file $package.goc không trỏ tới commit nào của repo này"
# Đề đọc ở đúng nền đã giao, không đọc bản đang nằm trên đĩa.
git show "$base:tasks/$task.md" > "$tmp/de" 2>/dev/null || fail "nền $base không có đề $task"

# Mã thoát của đoạn kiểm: 0 nhận được, 2 nội dung bị từ chối, 1 lỗi khác.
rc=0
python3 -I - "$task" "$tmp" "$base" "$snap" <<'PY' || rc=$?
import re, subprocess, sys

task, tmp, base, snap = sys.argv[1:]
repo = f"{tmp}/repo"


def die(message):
    sys.exit("LỖI: " + message)


def git(*args, at=None):
    where = ["-C", at] if at else []
    return subprocess.run(["git", *where, *args], check=True, capture_output=True).stdout


def text(raw):
    return raw.decode(errors="surrogateescape")


def scalar(value):
    match = re.match(r""""([^"]*)"|'([^']*)'|([^#]*)""", value)
    return next(group for group in match.groups() if group is not None).strip()


# Front matter của đề.
with open(f"{tmp}/de", encoding="utf-8-sig") as handle:
    lines = [line.rstrip() for line in handle]
if not lines or lines[0] != "---" or "---" not in lines[1:]:
    die("đề thiếu front matter")
front = dict(
    match.groups()
    for match in (re.match(r"(\w+):\s*(.*)", line) for line in lines[1 : lines.index("---", 1)])
    if match
)
listed = re.match(r"\[(.*)\]\s*(?:#.*)?$", front.get("write_set", ""))
allowed = [
    (double or single or bare).strip()
    for double, single, bare in re.findall(
        r""""([^"]*)"|'([^']*)'|([^,'"\s][^,]*)""", listed[1] if listed else ""
    )
]
if not allowed:
    die("đề thiếu write_set dạng [..] một dòng")
branch = scalar(front.get("nhanh", ""))
if (
    not branch
    or branch == "main"
    or branch.startswith("gom/")
    or subprocess.run(["git", "check-ref-format", f"refs/heads/{branch}"]).returncode
):
    die(f"trường nhanh của đề không dùng được: {branch!r}")

# Bundle phải mang đúng nhánh của mã này (kèm HEAD cùng SHA thì được).
with open(f"{tmp}/heads", encoding="utf-8", errors="surrogateescape") as handle:
    heads = {ref: sha for sha, ref in (line.split() for line in handle)}
wanted = f"refs/heads/{branch}"
tip = heads.get(wanted)
if not tip or any(ref != wanted and (ref, sha) != ("HEAD", tip) for ref, sha in heads.items()):
    die(
        f"bundle phải có đúng một nhánh {branch} của {task}, đang có: {', '.join(heads)}. "
        f"Tạo bằng: git bundle create {task}.bundle <commit gốc>..{branch}"
    )
if subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", snap, tip]).returncode:
    die("nhánh trong bundle không dựa trên repo chụp")

# diff-tree --no-renames: đổi tên phải hiện thành một lần xóa và một lần thêm.
raw = git("diff-tree", "-r", "-z", "--no-renames", snap, tip, at=repo).split(b"\0")[:-1]
changes = {text(path): meta.split() for meta, path in zip(raw[::2], raw[1::2])}
if not changes:
    die("bundle không có thay đổi nào")
check = scalar(front.get("check", ""))
if not check:
    # Không tự đoán "make check": xanh mà không chạy tới bài của Dot thì là báo đạt giả.
    check = "đề không có check, tự chạy theo nghiệm thu: " + scalar(front.get("acceptance", "(đề không ghi)"))
for name, value in (("tip", tip), ("branch", branch), ("check", check)):
    with open(f"{tmp}/{name}", "w", encoding="utf-8") as handle:
        handle.write(value)


def forbidden(path):
    parts = path.split("/")
    return ".." in parts or ".git" in map(str.casefold, parts) or parts[:2] == ["ops", "hooks"]


def bad_link(path, links):
    """Đi hết chuỗi liên kết trên cả cây, vì liên kết trung gian có thể dẫn ra ngoài."""
    if links[path].startswith("/"):
        return "trỏ ra ngoài"
    done, todo, hops = path.split("/")[:-1], links[path].split("/"), 0
    while todo:
        part = todo.pop(0)
        if part in ("", "."):
            continue
        if part == "..":
            if not done:
                return "trỏ ra ngoài"
            done.pop()
            continue
        done.append(part)
        target = links.get("/".join(done))
        if target is not None:
            hops += 1
            if hops > 40:
                return "tạo vòng lặp"
            if target.startswith("/"):
                return "trỏ ra ngoài"
            done.pop()
            todo = target.split("/") + todo
    return "trỏ vào vùng cấm" if forbidden("/".join(done)) else None


errors = []
for path, (_, mode, _, _, _) in sorted(changes.items()):
    if forbidden(path):
        errors.append(f"file trong vùng cấm (.git/, ops/hooks/, ..): {path}")
    if not any(path == a or (a.endswith("/") and path.startswith(a)) for a in allowed):
        errors.append(f"file ngoài write_set: {path}")
    if mode == b"160000":
        errors.append(f"không nhận repo con (gitlink): {path}")

# Liên kết của cây sau khi áp = liên kết ở nền thật, thay bằng những gì bundle đổi.
before = {}
for entry in git("ls-tree", "-r", "-z", base).split(b"\0")[:-1]:
    meta, path = entry.split(b"\t", 1)
    mode, _, sha = meta.split()
    if mode == b"120000":
        before[text(path)] = text(git("cat-file", "blob", sha.decode()))
after = {path: target for path, target in before.items() if path not in changes}
for path, (_, mode, _, sha, _) in changes.items():
    if mode == b"120000":
        after[path] = text(git("cat-file", "blob", sha.decode(), at=repo))
for path in sorted(after):
    why = bad_link(path, after)
    # Liên kết xấu có sẵn ở nền mà bundle không làm đổi thì không tính cho bài này.
    if why and (path in changes or not bad_link(path, before)):
        errors.append(f"liên kết tượng trưng {why}: {path}")

if errors:
    print("\n".join("LỖI: " + error for error in errors), file=sys.stderr)
    sys.exit(2)
PY
(( rc == 0 || rc == 2 )) || exit 1

tip=$(<"$tmp/tip")
branch=$(<"$tmp/branch")
git -C "$tmp/repo" diff-tree -r -p --binary --full-index --no-renames "$snap" "$tip" > "$tmp/diff"
parent=$(dirname "$root")
add_worktree() { git -c core.hooksPath=/dev/null worktree add -q "$@" || fail 'không tạo được worktree'; }

if (( rc == 2 )); then
  # Worktree không nhánh, không áp gì: bản sửa của Dot vẫn nhận được mà không phải dọn.
  view="$parent/dot-loi-$task-$dot-${tip:0:8}"
  [[ -e $view ]] || add_worktree --detach "$view" "$base"
  mkdir -p "$view/_trao-doi"
  cp "$tmp/diff" "$view/_trao-doi/bi-tu-choi.diff"
  fail "không nhận bài. Giữ lại để xem (chưa áp): $view/_trao-doi/bi-tu-choi.diff"
fi

work="$parent/dot-nhan-$task-$dot"
[[ ! -e $work ]] && ! git show-ref -q --verify "refs/heads/$branch" \
  || fail "đã nhận mã này (worktree $work, nhánh $branch). Muốn nhận bản mới thì gỡ cả hai trước"
add_worktree -b "$branch" "$work" "$base"
if ! git -C "$work" apply --index --binary --whitespace=nowarn "$tmp/diff"; then
  # Vừa tạo ở trên, chưa có gì của ai trong đó; gỡ để còn nhận lại được.
  git worktree remove --force "$work"
  git branch -q -D "$branch"
  fail 'không áp được phần khác biệt'
fi

printf 'worktree: %s\n' "$work"
printf 'nhánh: %s (nền %s, gói %s)\n' "$branch" "$base" "$package"
git -C "$work" -c core.quotePath=false diff --cached --stat
printf 'Tiếp theo, trong worktree đó:\n'
printf '  1. git commit -m "<một câu nêu kết quả>"\n'
printf '  2. git merge main    (ghép nền mới)\n'
printf '  3. %s\n' "$(<"$tmp/check")"
printf '  4. giao kiểm cho họ model khác GPT\n'
