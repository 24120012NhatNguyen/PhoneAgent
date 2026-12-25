#!/usr/bin/env bash
# Kiểm ops/may_ao.sh trên máy ảo thật: bật, cài app mẫu, chụp, quay, đọc nhật ký, bật lại, tắt.
# PA_HO_SO=yeu để thử hồ sơ 3 GB trên cùng Pixel6_API35.
set -Eeuo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
vm=$root/ops/may_ao.sh

# Chạy riêng bằng --mo-phong. Chỉ dùng nhóm tiến trình do bài kiểm tạo.
if [[ ${1:-} == --mo-phong ]]; then
  tmp=$(mktemp -d)
  cleanup_fake() {
    local leader
    if [[ -s $tmp/session ]] && read -r leader _ <"$tmp/session" && [[ $leader =~ ^[1-9][0-9]+$ ]]; then
      kill -KILL -- "-$leader" 2>/dev/null || :
    fi
    rm -f "$tmp"/{emulator,emulator-*.log,session,session.new,offline,host,child,lock,adb,vm,log,leak,boot,clip.mp4,clip.mp4.part}
    rmdir "$tmp"
  }
  trap cleanup_fake EXIT
  export PA_STATE=$tmp ANDROID_HOME=$tmp
  cat >"$tmp/emulator" <<'SH'
#!/usr/bin/env bash
if [[ " $* " == *" -gpu host "* || ${HANG:-} == orphan ]]; then
  # Bộ vẽ không chịu TERM, kể cả khi tiến trình chính đã thoát.
  (trap '' TERM; echo "$BASHPID" >"$PA_STATE/child"; exec sleep 10) &
  [[ $HANG == host ]] && trap '' TERM
  echo "$$" >"$PA_STATE/host"
  wait
else
  # Giữ nguyên tham số để lần gọi script sau kiểm được /proc/PID/cmdline.
  sleep 30 &
  wait
fi
SH
  chmod +x "$tmp/emulator"
  (
    # Nạp các hàm thật, thay thiết bị và đồng hồ chờ bằng mô phỏng.
    source <(sed '/^command=/,$d' "$vm")
    export PATH="$tmp:$PATH"
    sleep() { command sleep 0.02; SECONDS=$((SECONDS + 1)); }
    timeout() {
      case "$*" in
        *" adb devices")
          echo x >>"$tmp/offline"
          if [[ $(wc -l <"$tmp/offline") -le 2 || $stale == yes ]]; then
            echo "$ANDROID_SERIAL offline"
          fi ;;
        *" adb start-server") return 0 ;;
        *) return 1 ;;
      esac
    }
    alive() { [[ -s $1 && -n $(birth "$(<"$1")") ]]; }
    ss() {
      if [[ $busy == yes ]] || alive "$tmp/child"; then echo LISTEN; fi
    }
    choose_gpu() { gpu=$mode; }
    configure() { :; }
    wait_boot() {
      if [[ $gpu == host && $1 != "$expected_limit" ]]; then die "sai hạn chờ GPU host"; fi
      for _ in {1..100}; do
        if [[ $gpu != host ]] && kill -0 -- "-$pid" 2>/dev/null; then return 0; fi
        if alive "$tmp/host" && alive "$tmp/child"; then return 1; fi
        command sleep 0.01
      done
      die "không tạo được nhóm thử GPU"
    }
    pid= busy=no stale=no mode=swiftshader_indirect
    : >"$tmp/offline"
    echo "-- tắt, chờ adb bỏ dòng offline rồi bật lại"
    start_vm redmi 0
    stop_vm
    [[ $(wc -l <"$tmp/offline") == 3 ]] || die "chưa chờ adb"
    stale=yes
    start_vm redmi 0
    stop_vm
    busy=yes stale=no
    echo "-- từ chối bật nếu cổng đang có máy khác"
    if (start_vm redmi 0; stop_vm); then die "đã chiếm cổng có máy khác"; fi
    busy=no mode=host
    for HANG in host child; do
      export HANG
      if [[ $HANG == host ]]; then boot_timeout=90 expected_limit=60; else boot_timeout=4 expected_limit=4; fi
      echo "-- GPU treo ($HANG), phải dọn cả nhóm trước khi chuyển sang phần mềm"
      start_vm yeu 0
      [[ -s $tmp/host && -s $tmp/child ]] || die "chưa thử GPU host"
      if alive "$tmp/host" || alive "$tmp/child"; then die "còn tiến trình GPU"; fi
      stop_vm
      rm -f "$tmp/host" "$tmp/child"
    done
  )
  # Chạy qua cả phần nhận lệnh và khóa. Chỉ thay phần cứng, cổng và thời gian chờ.
  sed -e '\|/dev/kvm|d' -e 's/^evidence=.*/evidence=$PA_STATE/' \
      -e '/^command=/i ss() { :; }\nchoose_gpu() { gpu=swiftshader_indirect; }\nsleep() { command sleep 0.02; }' \
      "$vm" >"$tmp/vm"
  cat >"$tmp/adb" <<'SH'
#!/usr/bin/env bash
if [[ /proc/$$/fd/9 -ef $PA_STATE/lock ]]; then echo "$*" >>"$PA_STATE/leak"; fi
echo "$*" >>"$PA_STATE/log"
if [[ -n ${DELAY:-} && $* == *"$DELAY"* ]]; then
  touch "$PA_STATE/boot"
  sleep 1
  exit 1
fi
case "$*" in
  *" shell getprop sys.boot_completed") echo 1 ;;
  *" shell locksettings get-disabled") echo true ;;
  *" pull "*) echo mp4 >"${!#}" ;;
esac
SH
  chmod +x "$tmp/adb"
  export PATH="$tmp:$PATH" PA_BOOT_TIMEOUT=4
  fake() { bash "$tmp/vm" "$@"; }
  fail() { echo "HỎNG: $*" >&2; exit 1; }
  alive() { awk '$3 != "Z" {live=1} END {exit !live}' "/proc/$1/stat" 2>/dev/null; }

  echo "-- adb không được giữ khóa khi khởi động, đặt hồ sơ, ghi hình và tắt"
  fake bat yeu
  fake nhat-ky
  fake quay clip 1
  fake tat
  if [[ -s $tmp/leak ]]; then cat "$tmp/leak" >&2; fail "adb thừa kế khóa"; fi

  echo "-- rớt SSH khi chờ boot hoặc đặt hồ sơ phải dọn máy, bat phải phục hồi cả khi bị KILL"
  for interruption in HUP:getprop HUP:locksettings KILL:getprop; do
    signal=${interruption%:*}
    DELAY=${interruption#*:} setsid env --default-signal=HUP bash "$tmp/vm" bat yeu &
    job=$!
    for _ in {1..200}; do [[ ! -e $tmp/boot ]] || break; sleep 0.01; done
    [[ -e $tmp/boot ]] || fail "chưa tới bước thử $interruption"
    read -r leader _ <"$tmp/session"
    kill -"$signal" -- "-$job"
    code=0
    wait "$job" 2>/dev/null || code=$?
    rm -f "$tmp/boot"
    if [[ $signal == HUP ]]; then
      [[ $code == 129 && ! -e $tmp/session ]] && ! alive "$leader" || fail "$interruption còn để lại phiên dở (mã $code)"
    else
      [[ $code == 137 ]] && alive "$leader" || fail "chưa tạo được phiên dở"
      : >"$tmp/log"
      fake bat yeu
      for cmd in 'wm size 720x1600' 'wm density 320' 'svc power stayon true' 'locksettings set-disabled false'; do
        grep -Fq "$cmd" "$tmp/log" || fail "bat bỏ qua $cmd"
      done
      fake tat
      if alive "$leader"; then fail "sót phiên dở"; fi
    fi
  done

  echo "-- tat dọn bộ vẽ khi tiến trình chính đã chết"
  HANG=orphan fake bat
  session=$(<"$tmp/session")
  read -r leader born rest <<<"$session"
  child=$(<"$tmp/child")
  echo "$leader $((born + 1)) $rest" >"$tmp/session"
  fake tat
  echo "$session" >"$tmp/session"
  alive "$leader" && alive "$child" || fail "tat nhầm nhóm có PID đổi chủ"
  kill -KILL "$leader"
  for _ in {1..100}; do alive "$leader" || break; sleep 0.01; done
  ! alive "$leader" && alive "$child" || fail "chưa tạo được nhóm mất tiến trình chính"
  fake tat
  [[ ! -e $tmp/session ]] && ! alive "$child" || fail "tat chưa dọn hết nhóm"

  echo "-- đổi --cua-so cùng hồ sơ phải báo rõ cách đổi"
  fake bat redmi
  session=$(<"$tmp/session")
  fake bat redmi
  [[ $(<"$tmp/session") == "$session" ]] || fail "bat bật lại phiên đã sẵn sàng"
  if msg=$(fake bat redmi --cua-so 2>&1); then fail "đã nhận đổi cửa sổ"; fi
  [[ $msg == *redmi*"không có cửa sổ"*tat*--cua-so* ]] || fail "$msg"
  fake tat
  echo "ĐẠT mô phỏng"
  exit 0
fi

sdk=${ANDROID_HOME:-$HOME/Android/Sdk}
serial=emulator-5580
pkg=vn.phoneagent.mau
tmp=$(mktemp -d)
name=t003-${tmp##*/}
evidence=$root/_bang-chung/$name
started=0
profile=${PA_HO_SO:-redmi}
case $profile in
  redmi) other=yeu; size=1080x2400; density=395; swipe=(540 1800 540 600) ;;
  yeu) other=redmi; size=720x1600; density=320; swipe=(360 1200 360 400) ;;
  *) echo "Dùng PA_HO_SO=redmi hoặc yeu" >&2; rmdir "$tmp"; exit 1 ;;
esac

cleanup() {
  local code=$?
  if ((started)); then
    bash "$vm" tat || { echo "LỖI: không tắt được máy ảo" >&2; code=1; }
  fi
  rm -f "$tmp"/{AndroidManifest.xml,unaligned.apk,mau.apk,mau.apk.idsig,ks,err}
  rmdir "$tmp"
  rm -f "$evidence".{png,mp4,png.part,mp4.part}
  exit "$code"
}
trap cleanup EXIT

fail() { echo "HỎNG: $*" >&2; exit 1; }
trap 'echo "HỎNG ở dòng $LINENO, mã $?" >&2' ERR
step() { echo "-- $*"; }
on_device() { timeout 20 "$sdk/platform-tools/adb" -s "$serial" "$@"; }

check_off() {
  local code=0
  bash "$vm" trang-thai || code=$?
  [[ $code == 3 ]] || fail "cần máy tắt trước khi thử, trang-thai trả $code"
}
check_profile() {
  [[ $(on_device shell getprop sys.boot_completed | tr -d '\r') == 1 ]] || fail "máy chưa lên"
  [[ $(on_device shell getprop ro.build.version.sdk | tr -d '\r') == 35 ]] || fail "sai API"
  [[ $(on_device shell wm size | tr -d '\r' | tail -1) == *" $size" ]] || fail "sai kích thước"
  [[ $(on_device shell wm density | tr -d '\r' | tail -1) == *" $density" ]] || fail "sai mật độ"
  if [[ $profile == yeu ]]; then
    [[ $(on_device shell nproc | tr -d '\r') == 2 ]] || fail "sai số lõi"
  fi
}

step "từ chối hồ sơ lạ, không tiếp quản phiên đang chạy"
check_off
for invalid in Pixel6_API35 chuan khong-co; do
  if bash "$vm" bat "$invalid"; then fail "đã nhận hồ sơ $invalid"; fi
done
if bash "$vm" bat "$profile" --sai; then fail "đã nhận cờ lạ"; fi

step "bật $profile"
started=1
bash "$vm" bat "$profile"
check_profile
# Khóa vuốt phải bật (để thử được khóa máy) nhưng bật máy xong thì đã mở.
keyguard() {
  local out
  out=$(on_device shell dumpsys window policy)
  grep -q "^ *showing=$1" <<<"$out"
}
[[ $(on_device shell locksettings get-disabled | tr -d '\r') == false ]] || fail "máy chưa bật khóa màn hình"
keyguard false || fail "bật xong mà màn hình còn khóa"
on_device shell input keyevent KEYCODE_SLEEP
for _ in {1..20}; do if keyguard true; then break; fi; sleep 0.5; done
keyguard true || fail "KEYCODE_SLEEP không khóa máy"
on_device shell input keyevent KEYCODE_WAKEUP
on_device shell wm dismiss-keyguard
for _ in {1..20}; do if keyguard false; then break; fi; sleep 0.5; done
keyguard false || fail "không mở khóa được"
step "bật lần hai không lỗi"
session=$(bash "$vm" trang-thai)
[[ $session == "Pixel6_API35 $profile ("* ]] || fail "sai máy hoặc hồ sơ"
if [[ $profile == redmi ]]; then bash "$vm" bat; else bash "$vm" bat yeu; fi
[[ $(bash "$vm" trang-thai) == "$session" ]] || fail "bat đã bật lại máy"
if bash "$vm" bat "$other"; then fail "đang chạy $profile mà vẫn bật thêm $other"; fi

step "thử hất trong màn hình của hồ sơ"
on_device shell input swipe "${swipe[@]}" 80
on_device shell input keyevent KEYCODE_HOME

step "dựng app mẫu không có mã"
build_tools=$(printf '%s\n' "$sdk"/build-tools/* | sort -V | tail -n 1)
cat >"$tmp/AndroidManifest.xml" <<XML
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$pkg"
    android:versionCode="1" android:versionName="1">
  <uses-sdk android:minSdkVersion="29" android:targetSdkVersion="35" />
  <uses-permission android:name="android.permission.RECORD_AUDIO" />
  <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
  <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
  <application android:hasCode="false" android:label="Mau" />
</manifest>
XML
"$build_tools/aapt2" link -o "$tmp/unaligned.apk" --manifest "$tmp/AndroidManifest.xml" \
  -I "$sdk/platforms/android-35/android.jar"
"$build_tools/zipalign" -f 4 "$tmp/unaligned.apk" "$tmp/mau.apk"
# Khóa dùng một lần, mất theo thư mục tạm.
pass=tam$RANDOM$RANDOM$RANDOM
keytool -genkeypair -keystore "$tmp/ks" -storepass "$pass" -keypass "$pass" -alias a \
  -keyalg RSA -keysize 2048 -validity 2 -dname CN=mau
"$build_tools/apksigner" sign --ks "$tmp/ks" --ks-pass "pass:$pass" "$tmp/mau.apk"

step "cài"
packages=$(on_device shell pm list packages "$pkg")
[[ $packages != *"package:$pkg"* ]] || fail "máy đã có sẵn gói mẫu, dừng để tránh ghi đè"
bash "$vm" cai "$tmp/mau.apk"
on_device shell pm path "$pkg" | grep -q '^package:' || fail "cài xong không thấy gói"

step "chụp"
bash "$vm" chup "$name"
[[ $(head -c 4 "$evidence.png" | tail -c 3) == PNG ]] || fail "ảnh không phải PNG"

step "quay 5 giây"
bash "$vm" quay "$name" 5
head -c 12 "$evidence.mp4" | grep -q ftyp || fail "clip không phải MP4"
if command -v ffprobe >/dev/null; then
  frames=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 \
    "$evidence.mp4")
  ((frames > 0)) || fail "clip không có khung hình nào"
  echo "clip có $frames khung"
fi

step "nhật ký"
on_device shell log -p w -t pa-test dau-t003
bash "$vm" nhat-ky | grep -F dau-t003 >/dev/null || fail "nhật ký không thấy dòng cảnh báo vừa ghi"
# App mẫu không chạy: phải nói rõ và đưa nhật ký sập, không lỗi.
bash "$vm" nhat-ky "$pkg" >/dev/null 2>"$tmp/err"
grep -q "không chạy" "$tmp/err" || fail "nhật ký theo gói không báo app chưa chạy"

step "bật lại cùng hồ sơ, bỏ thay đổi trong phiên"
bash "$vm" sach
check_profile
new_session=$(bash "$vm" trang-thai)
[[ $new_session == "Pixel6_API35 $profile ("* && $new_session != "$session" ]] || fail "sach chưa bật lại đúng hồ sơ"
packages=$(on_device shell pm list packages "$pkg")
[[ $packages != *"package:$pkg"* ]] || fail "sạch rồi mà app mẫu vẫn còn"

step "tắt"
bash "$vm" tat
started=0
check_off
bash "$vm" tat

echo "ĐẠT"
