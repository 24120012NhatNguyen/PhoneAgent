#!/usr/bin/env bash
# Gói chừng 17 MB mất một hai phút để tải lên: chạy nền.
# Hộp thư tự động giữa PC và các Dot trên Drive. Chỉ THÊM file vào hop-thu/, không sửa hay xóa thứ khác.
#   bash ops/tram.sh cau  dot-3               in câu chủ dán một lần
#   bash ops/tram.sh gui  dot-3 T-050 [...]   đóng gói rồi bỏ vào hộp thư
#   bash ops/tram.sh nhan dot-3 loi.md        gửi lời nhắn cho cả sáu con
#   bash ops/tram.sh xem  dot-3               liệt kê thứ mình đã gửi
set -euo pipefail

fail() { printf 'LỖI: %s\n' "$*" >&2; exit 1; }
[[ $# -ge 2 ]] || fail 'dùng: tram.sh cau|gui|nhan|xem dot-X …'
viec=$1 dot=$2
shift 2
[[ $dot =~ ^(dot-[1-4]|dot-pc)$ ]] || fail "tên Dot không hợp lệ: $dot"
root=$(git rev-parse --show-toplevel) || fail 'không ở trong repo Git'
cd "$root"

# ID thư mục Drive nằm ngoài git: DOT=<id>, HOP_THU=<id>, GOC=<id>, mỗi dòng một khóa.
cau_hinh=${PA_DRIVE:-$HOME/.config/phoneagent/drive.env}
[[ -f $cau_hinh ]] || fail "thiếu $cau_hinh"
id() {
  local gia_tri
  gia_tri=$(sed -n "s/^$1=//p" "$cau_hinh")
  [[ $gia_tri =~ ^[A-Za-z0-9_-]{20,}$ ]] || fail "thiếu hoặc sai $1 trong $cau_hinh"
  printf '%s' "$gia_tri"
}
goc=$(id GOC)
drive() { timeout 900 rclone "$@" --drive-root-folder-id "$goc"; }
kenh="gdrive:hop-thu/$dot"

case $viec in
  cau)
    dot_id=$(id "$(tr 'a-z-' 'A-Z_' <<<"$dot")")
    hop=$(drive lsf "gdrive:hop-thu" --dirs-only --format pi --separator $'\t' | awk -F'\t' -v d="$dot/" '$1==d{print $2}')
    [[ -n $hop ]] || fail "chưa có hộp thư cho $dot, gửi một việc trước"
    sed -e '1d' -e "s|{{DOT}}|${dot^^}|g" \
      -e "s|{{LINK_HOP_THU}}|https://drive.google.com/drive/folders/$hop|g" \
      -e "s|{{LINK_DOT}}|https://drive.google.com/drive/folders/$dot_id|g" \
      .agents/skills/goi-dot/references/HARNESS_TRAM.md
    ;;
  gui)
    [[ $# -ge 1 ]] || fail 'thiếu mã task'
    tam=$(mktemp -d)
    trap 'rm -rf "$tam"' EXIT
    bash ops/goi_dot.sh "$dot" "$@" > "$tam/PROMPT.md"
    ten="${dot}_$(IFS=_; printf '%s' "$*")"
    zip="_trao-doi/di/$ten.zip"
    [[ -f $zip ]] || fail "không thấy $zip"
    so=$(( $(drive lsf "$kenh" --dirs-only 2>/dev/null | grep -cE '^[0-9]+_' || true) + 1 ))
    cho="$kenh/$(printf '%02d' "$so")_$(IFS=_; printf '%s' "$*")"
    drive copy "$zip" "$cho"
    drive copy "$tam/PROMPT.md" "$cho"
    bam=$(sha256sum < "$zip")
    printf '%s  %s\n' "${bam%% *}" "${zip##*/}" > "$tam/SAN_SANG.txt"
    # Đọc lại từ Drive rồi mới cắm cờ: Dot thấy cờ là lấy ngay.
    xa=$(drive md5sum "$cho/${zip##*/}") gan=$(md5sum < "$zip")
    [[ -n $xa && ${xa%% *} == "${gan%% *}" ]] || fail 'file trên Drive khác bản gốc'
    drive copy "$tam/SAN_SANG.txt" "$cho"
    printf 'Đã gửi %s\n' "$cho"
    ;;
  nhan)
    [[ -s ${1-} ]] || fail 'thiếu file lời nhắn'
    drive copyto "$1" "$kenh/LOI_NHAN.md"
    printf 'Đã nhắn %s\n' "$dot"
    ;;
  xem) drive lsf -R "$kenh" --format pst ;;
  *) fail "không có lệnh $viec" ;;
esac
