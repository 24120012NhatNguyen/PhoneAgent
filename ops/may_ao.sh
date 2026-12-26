#!/usr/bin/env bash
# Một phiên chỉ đọc của Pixel6_API35, dùng chung giữa các worktree.
set -euo pipefail
umask 077
export ANDROID_HOME=${ANDROID_HOME:-$HOME/Android/Sdk}
export ANDROID_SDK_ROOT=$ANDROID_HOME
export PATH=$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH
# Cùng một máy Pixel6_API35, bật chỉ đọc nên chạy được vài bản song song: PA_MAY=1, 2 hoặc 3.
may=${PA_MAY:-1}
[[ $may =~ ^[1-3]$ ]] || { echo "Lỗi: PA_MAY phải là 1, 2 hoặc 3" >&2; exit 1; }
port=$((5578 + 2 * may))
export ANDROID_SERIAL=emulator-$port
hau_to=
((may == 1)) || hau_to=-$may
state=${PA_STATE:-$HOME/.cache/phoneagent/may-ao$hau_to}
evidence=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/_bang-chung
boot_timeout=${PA_BOOT_TIMEOUT:-300}

die() { echo "Lỗi: $*" >&2; exit 1; }
# Bất kỳ lệnh adb nào cũng có thể khởi động lại máy chủ. Không truyền khóa cho nó.
device() { timeout 30 adb -s "$ANDROID_SERIAL" "$@" 9>&-; }
[[ $boot_timeout =~ ^[1-9][0-9]{0,3}$ ]] || die "PA_BOOT_TIMEOUT phải từ 1 tới 9999 giây"

# PID có thể được dùng lại. So thêm thời điểm tiến trình ra đời (tick từ lúc PC bật).
birth() { awk '$3 != "Z" {print $22}' "/proc/$1/stat" 2>/dev/null; }
valid_id() { [[ ${pid:-} =~ ^[1-9][0-9]{0,6}$ && $pid != 1 && $born =~ ^[0-9]+$ ]]; }
running() { valid_id && [[ $(birth "$pid") == "$born" ]]; }

group_running() {
  # Sau TERM, tiến trình chính có thể thoát trước bộ vẽ. Bỏ qua xác tiến trình (Z).
  local stamp groups
  stamp=$(birth "$pid") || stamp=
  if [[ -n $stamp ]]; then
    [[ $stamp == "$born" ]] || die "PID $pid đã đổi chủ, giữ nguyên"
    return 0
  fi
  kill -0 -- "-$pid" 2>/dev/null || return 1
  groups=$(ps -eo pgid=,sid=,stat=) || die "không kiểm tra được nhóm $pid"
  awk -v id="$pid" '$1 == id && $2 == id && $3 !~ /^Z/ {live=1} END {exit !live}' <<<"$groups"
}

stop_vm() {
  local signal devices end
  [[ -n ${pid:-} ]] || return 0
  for signal in TERM KILL; do
    group_running || break
    # Chỉ gửi cho nhóm do setsid tạo, kể cả khi adb đang trỏ tới máy khác.
    kill -"$signal" -- "-$pid" 2>/dev/null || ! group_running || die "không tắt được nhóm $pid"
    for _ in {1..40}; do group_running || break; sleep 0.25; done
  done
  ! group_running || die "máy ảo chưa tắt"
  rm -f "$state/session" "$state/session.new"
  pid=
  # adb có thể còn giữ dòng offline vài giây sau khi máy đã nhả cổng.
  end=$((SECONDS + 10))
  while ((SECONDS < end)); do
    if devices=$(timeout -k 1 2 adb devices 9>&-) &&
        ! grep -q "^$ANDROID_SERIAL[[:space:]]" <<<"$devices"; then
      return 0
    fi
    sleep 0.25
  done
  echo "Quá hạn chờ adb bỏ $ANDROID_SERIAL, khi bật sẽ kiểm tra cổng." >&2
}

wait_boot() {
  local end=$((SECONDS + $1)) remaining ready
  while running && ((SECONDS < end)); do
    remaining=$((end - SECONDS))
    ((remaining > 0)) || break
    # adb có thể chưa thấy thiết bị khi Android đang khởi động.
    if ready=$(timeout "$((remaining < 5 ? remaining : 5))" adb -s "$ANDROID_SERIAL" \
        shell getprop sys.boot_completed 9>&- 2>/dev/null | tr -d '\r') && [[ $ready == 1 ]]; then
      return 0
    fi
    sleep 1
  done
  return 1
}

choose_gpu() {
  gpu=swiftshader_indirect
  local auth
  for auth in /run/user/"$UID"/.mutter-Xwaylandauth.*; do
    [[ -r $auth ]] || continue
    export DISPLAY=:0 XAUTHORITY=$auth QT_QPA_PLATFORM=xcb
    gpu=host
    break
  done
  [[ $window == 0 || -n ${DISPLAY:-} || -n ${WAYLAND_DISPLAY:-} ]] || die "mở phiên đồ họa trước khi dùng --cua-so"
}

save_session() {
  printf '%s %s %s %s %s\n' "$pid" "$born" "$profile" "$window" "$1" >"$state/session.new"
  mv "$state/session.new" "$state/session"
}

launch() {
  local listeners interrupted=0
  listeners=$(ss -H -ltn "sport = :$port or sport = :$((port + 1))") || die "không kiểm tra được cổng máy ảo"
  [[ -z $listeners ]] || die "$ANDROID_SERIAL đã có máy khác, giữ nguyên máy đó"
  # Khởi động adb khi đã đóng fd 9 để máy chủ không giữ khóa của script.
  timeout 15 adb start-server 9>&- || die "không bật được máy chủ adb"
  # Nếu mất SSH đúng lúc tạo nhóm, lấy xong PID rồi mới dọn.
  trap 'interrupted=129' HUP
  trap 'interrupted=130' INT
  trap 'interrupted=143' TERM
  setsid emulator -avd Pixel6_API35 -read-only -no-snapshot -port "$port" \
    -no-audio -no-boot-anim -gpu "$gpu" "${options[@]}" \
    >"$state/emulator-$gpu.log" 2>&1 </dev/null 9>&- &
  pid=$!
  # HUP gửi cho cả nhóm cũng có thể làm gián đoạn lần đọc /proc đầu tiên.
  born=$(birth "$pid") || born=$(birth "$pid") || born=
  trap 'trap "" HUP INT TERM; stop_vm' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  ((interrupted == 0)) || exit "$interrupted"
  save_session starting
}

locked() {
  local policy
  policy=$(device shell dumpsys window policy) || die "không đọc được màn khóa"
  grep -q '^ *showing=true' <<<"$policy"
}

configure() {
  local disabled
  device shell wm size "$size"
  device shell wm density "$density"
  device shell svc power stayon true
  # Màn khóa có thể hiện vài giây sau boot_completed. Chỉ bật vuốt trong phiên tạm.
  disabled=$(device shell locksettings get-disabled | tr -d '\r')
  if [[ $disabled == true ]]; then
    device shell locksettings set-disabled false
  else
    for _ in {1..60}; do locked && break; sleep 0.5; done
  fi
  for _ in {1..20}; do
    device shell wm dismiss-keyguard
    sleep 0.5
    if ! locked; then sleep 5; return; fi
  done
  die "không mở được màn khóa"
}

start_vm() {
  local profile=$1 window=$2 gpu size density options limit=$boot_timeout
  if running && [[ $phase == ready ]]; then
    local display_mode="không có cửa sổ"
    [[ $visible == 0 ]] || display_mode="có cửa sổ"
    [[ $current == "$profile" && $visible == "$window" ]] ||
      die "đang chạy hồ sơ $current, $display_mode. Hãy chạy tat trước khi đổi hồ sơ hoặc --cua-so"
    wait_boot "$boot_timeout" || die "máy đang chạy nhưng chưa khởi động xong"
    echo "Đã chạy sẵn ($ANDROID_SERIAL)"
    return
  fi
  # Dọn nhóm mất tiến trình chính hoặc phiên bị ngắt trước khi đặt xong hồ sơ.
  if [[ -n $pid ]]; then stop_vm; fi
  awk '/^MemAvailable:/ {exit ($2 < 6291456)}' /proc/meminfo || die "còn dưới 6 GB RAM trống"
  if [[ $profile == yeu ]]; then
    options=(-memory 3072 -cores 2); size=720x1600; density=320
  else
    options=(-memory 6144); size=1080x2400; density=395
  fi
  [[ $window == 1 ]] || options+=(-no-window)
  choose_gpu
  if [[ $gpu == host ]] && ((limit > 60)); then limit=60; fi
  launch
  if ! wait_boot "$limit"; then
    [[ $gpu == host ]] || die "máy không lên, xem $state/emulator-$gpu.log"
    echo "GPU host không lên trong hạn $limit giây, chuyển sang đồ họa phần mềm. Xem $state/emulator-host.log" >&2
    stop_vm
    gpu=swiftshader_indirect
    launch
    wait_boot "$boot_timeout" || die "máy không lên, xem $state/emulator-$gpu.log"
  fi
  configure
  running || die "máy tự tắt, xem $state/emulator-$gpu.log"
  save_session ready
  trap - EXIT HUP INT TERM
  echo "Pixel6_API35 sẵn sàng ($profile, $gpu, $ANDROID_SERIAL)"
}

capture() {
  [[ $1 =~ ^[A-Za-z0-9_-][A-Za-z0-9._-]*$ ]] || die "tên chỉ gồm chữ không dấu, số, . _ -"
  mkdir -p "$evidence"
  local out=$evidence/$1.png remote
  if [[ $command == chup ]]; then
    device exec-out screencap -p >"$out.part"
  else
    [[ $2 =~ ^[1-9][0-9]{0,2}$ ]] && (($2 <= 180)) || die "số giây từ 1 tới 180"
    out=$evidence/$1.mp4
    remote=/sdcard/pa-$$-$RANDOM.mp4
    timeout "$(($2 + 30))" adb -s "$ANDROID_SERIAL" shell screenrecord --time-limit "$2" "$remote" 9>&-
    device pull "$remote" "$out.part" >/dev/null
    device shell rm -f "$remote"
  fi
  [[ -s $out.part ]] || die "tệp rỗng"
  mv "$out.part" "$out"
  echo "$out"
}

app_log() {
  local app_pid
  if [[ -z $1 ]]; then device logcat -d '*:W'; return; fi
  [[ $1 =~ ^[A-Za-z0-9_.]+$ ]] || die "tên gói không hợp lệ"
  if app_pid=$(device shell pidof -s "$1" | tr -d '\r'); then
    device logcat -d --pid="$app_pid" '*:W'
  else
    [[ $? == 1 ]] || die "không đọc được PID"
    echo "$1 không chạy, in nhật ký sập của cả máy" >&2
    device logcat -d -b crash
  fi
}

command=${1:-}
if [[ $command == bat ]]; then
  shift
  profile=redmi window=0
  if [[ ${1:-} == redmi || ${1:-} == yeu ]]; then profile=$1; shift; fi
  if [[ ${1:-} == --cua-so ]]; then window=1; shift; fi
  (($# == 0)) || die "dùng bat [redmi|yeu] [--cua-so]"
  [[ -r /dev/kvm && -w /dev/kvm ]] || die "không dùng được /dev/kvm"
  mkdir -p "$state"
fi

pid= phase=
if [[ -d $state ]]; then
  exec 9>"$state/lock"
  flock -w "$boot_timeout" 9 || die "chờ khóa máy ảo quá lâu"
  if [[ -s $state/session ]]; then
    read -r pid born current visible phase <"$state/session"
    if running; then
      args=$(tr '\0' ' ' <"/proc/$pid/cmdline")
      [[ $args == *" -avd Pixel6_API35 "* && $args == *" -read-only "* && $args == *" -port $port "* ]] ||
        die "tiến trình lạ, giữ nguyên"
      [[ $phase == ready || $command == bat || $command == tat ]] ||
        die "hồ sơ chưa đặt xong, chạy bat để bật lại hoặc tat để dọn"
    elif ! valid_id || [[ -n $(birth "$pid") ]] || ! group_running; then
      # Chỉ giữ PID đã mất nếu còn thành viên trong đúng nhóm và phiên của setsid.
      pid=
    fi
  fi
fi
case $command in
  bat) start_vm "$profile" "$window" ;;
  tat) if [[ -n $pid ]]; then stop_vm; echo "Đã tắt"; else echo "Không có máy do script bật"; fi ;;
  trang-thai)
    running || { echo "Đang tắt"; exit 3; }
    echo "Pixel6_API35 $current ($ANDROID_SERIAL, PID $pid)" ;;
  sach) running || die "máy chưa bật"; stop_vm; start_vm "$current" "$visible" ;;
  cai|chup|quay|nhat-ky)
    running || die "máy chưa bật"
    case $command in
      cai) [[ -f ${2:-} ]] || die "không thấy APK"; device install -r -t "$2" ;;
      chup|quay) capture "${2:-}" "${3:-}" ;;
      nhat-ky) app_log "${2:-}" ;;
    esac ;;
  *) die "dùng bat [redmi|yeu] [--cua-so] | tat | trang-thai | sach | cai <apk> | chup <tên> | quay <tên> <giây> | nhat-ky [gói]" ;;
esac
