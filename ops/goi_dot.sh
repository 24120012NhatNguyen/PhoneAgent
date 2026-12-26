#!/usr/bin/env bash
# Đóng gói cây ở HEAD (trừ những gì trong .dotbo) thành repo đúng một commit cho Dot.
#   bash ops/goi_dot.sh dot-1 T-012 T-018
set -euo pipefail

fail() { printf 'LỖI: %s\n' "$*" >&2; exit 1; }

[[ $# -ge 2 ]] || fail 'dùng: goi_dot.sh dot-1 T-NNN [T-NNN ...]'
dot=$1
shift
[[ $dot =~ ^(dot-[1-4]|dot-pc)$ ]] || fail "tên Dot không hợp lệ: $dot"

root=$(git rev-parse --show-toplevel 2>/dev/null) || fail 'không ở trong repo Git'
cd "$root"
head=$(git rev-parse --verify -q 'HEAD^{commit}') || fail 'repo chưa có commit'
[[ -f .dotbo ]] || fail 'thiếu .dotbo'
[[ -f ops/dot_harness.py ]] || fail 'thiếu ops/dot_harness.py'

joined=
for task in "$@"; do
  [[ $task =~ ^T-[0-9]{3}$ ]] || fail "mã task không hợp lệ: $task"
  [[ " $joined " != *" $task "* ]] || fail "mã task lặp: $task"
  git cat-file -e "$head:tasks/$task.md" 2>/dev/null && git diff --quiet HEAD -- "tasks/$task.md" \
    || fail "đề chưa commit: $task"
  # Kiểm sớm: thiếu hai trường này thì tới lúc nhận bài mới vỡ.
  de=$(git show "$head:tasks/$task.md")
  grep -q '^write_set:[[:space:]]*\[.*\]' <<<"$de" && grep -q '^nhanh:[[:space:]]*[^[:space:]]' <<<"$de" \
    || fail "đề thiếu write_set hoặc nhanh: $task"
  grep -qE '^luong_dot:[[:space:]]*["'\'']?(tim|viet|soi|hinh|phan)["'\'']?[[:space:]]*(#.*)?$' <<<"$de" \
    || fail "đề thiếu luong_dot (tim, viet, soi, hinh hoặc phan): $task"
  joined+=" $task"
done
[[ -z $(git status --porcelain --untracked-files=all) ]] || fail 'cây có thay đổi chưa commit'

# In prompt trước khi tạo bất cứ thứ gì: hỏng ở đây thì không để lại gói dở.
prompt=$(python3 -I ops/dot_harness.py prompt "$dot" "$@") || fail 'không ghép được prompt'

name="${dot}_$(IFS=_; printf '%s' "$*")"
di="$root/_trao-doi/di"
[[ ! -e $di/$name && ! -e $di/$name.zip && ! -e $di/$name.goc ]] \
  || fail "đã có gói $name. Chỉ xóa $di/$name (cả .zip, .goc) khi chắc không còn chờ bài của gói đó"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Tính danh sách file phải che, rồi quét khóa trên đúng những gì sẽ vào gói.
python3 -I - "$head" "$tmp/che" <<'PY'
import fnmatch, re, subprocess, sys

head, out = sys.argv[1:]
KEY = re.compile(
    rb"BEGIN (?:[A-Z]+ )*PRIVATE KEY"
    rb"|(?P<ten>(?i:api[_-]?key|access[_-]?token|secret[_-]?key|password)[\"']?[ \t]*(?=[:=][ \t]*\S))"
    rb"|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_\w{22,}"
    rb"|\bAIza[\w-]{35}|\bsk-(?:proj-|ant-|svcacct-)[\w-]{20,}|\bsk-[A-Za-z0-9]{32,}"
)
# Sau tên khóa mà chỉ là gán rỗng hay khai báo kiểu Kotlin thì không có gì để lộ.
RONG = rb"(?:\"\"|''|null\b|None\b)"
HET = rb"(?=[ \t\r]*(?:[,;)}\]{#\n]|//|$))"
KIEU = rb"(?:[A-Z]\w*<)?(?:String|CharSequence|CharArray|ByteArray)\??>?\??"
VO_HAI = re.compile(
    rb"(?:[:=]|==)[ \t]*" + RONG + HET
    + rb"|:[ \t]*" + KIEU + rb"(?:[ \t]*=[ \t]*" + RONG + rb")?" + HET
)


def git(*args, data=None):
    return subprocess.run(["git", *args], input=data, check=True, capture_output=True).stdout


files = {}
for entry in git("ls-tree", "-r", "-z", head).split(b"\0")[:-1]:
    meta, path = entry.split(b"\t", 1)
    files[path.decode(errors="surrogateescape")] = meta.split()

hidden = {".dotbo"} & files.keys()
with open(".dotbo", encoding="utf-8-sig") as dotbo:
    for line in dotbo:
        pattern = re.sub(r"(^|\s)#.*", "", line).strip()
        if not pattern:
            continue
        inside = pattern.rstrip("/") + "/*"
        hit = {
            f for f in files
            if fnmatch.fnmatchcase(f, inside)
            or (not pattern.endswith("/") and (f == pattern or fnmatch.fnmatchcase(f, pattern)))
        }
        if not hit:
            sys.exit(f"LỖI: .dotbo ghi sai: {pattern}")
        hidden |= hit

shipped = [f for f, meta in files.items() if f not in hidden and meta[1] == b"blob"]
blobs = git("cat-file", "--batch", data=b"".join(files[f][2] + b"\n" for f in shipped))
found, at = [], 0
for f in shipped:
    end = blobs.index(b"\n", at)
    size = int(blobs[at:end].split()[2])
    body = blobs[end + 1 : end + 1 + size]
    at = end + 2 + size
    # Xét mọi chỗ khớp: chỗ đầu vô hại không được che chỗ sau.
    for match in KEY.finditer(body):
        if match["ten"] is None or not VO_HAI.match(body, match.end()):
            # Chỉ in vị trí, không in giá trị.
            found.append(f"{f}:{body.count(10, 0, match.start()) + 1}")
if found:
    sys.exit("LỖI: cây có thứ giống khóa ở " + ", ".join(found[:10]))

with open(out, "wb") as handle:
    handle.write(b"".join(f.encode(errors="surrogateescape") + b"\0" for f in hidden))
PY

# Dựng cây đã lọc bằng index tạm rồi chép đúng các object đó sang repo mới.
# Không qua `git archive` hay `git add`, nên .gitattributes và .gitignore không làm lệch nội dung.
GIT_INDEX_FILE="$tmp/index" git read-tree "$head"
GIT_INDEX_FILE="$tmp/index" git update-index -z --force-remove --stdin < "$tmp/che"
tree=$(GIT_INDEX_FILE="$tmp/index" git write-tree)

export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
git init -q --template= -b main "$tmp/repo"
git rev-list --objects "$tree" | git pack-objects -q --stdout | git -C "$tmp/repo" unpack-objects -q
git -C "$tmp/repo" config user.name Dot
git -C "$tmp/repo" config user.email dot@localhost
commit=$(git -C "$tmp/repo" commit-tree "$tree" -m "Chụp cây giao việc $name")
git -C "$tmp/repo" update-ref refs/heads/main "$commit"
git -C "$tmp/repo" reset -q --hard

(
  cd "$tmp"
  find repo -type f ! -path 'repo/.git/*' -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
  zip -qry goi.zip repo SHA256SUMS # -y: liên kết tượng trưng vẫn là liên kết
)

# Giữ lại repo chụp để lúc nhận còn có commit gốc mà đối chiếu.
mkdir -p "$di/$name"
mv "$tmp/repo" "$di/$name/repo"
mv "$tmp/goi.zip" "$di/$name.zip"
printf '%s\n' "$head" > "$di/$name.goc"

printf 'SHA gốc: %s\n' "$head"
printf 'File đính kèm: %s\n' "$di/$name.zip"
printf 'Prompt cho chủ dán là mọi dòng sau dòng kẻ:\n----------\n'
printf '%s\n' "$prompt"
