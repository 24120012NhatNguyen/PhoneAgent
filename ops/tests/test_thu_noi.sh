#!/usr/bin/env bash
# Chạy riêng khi đã giữ máy: make check BAI=ops/tests/test_thu_noi.sh
set -Eeuo pipefail
if [[ ${MAKELEVEL:-0} != 0 && -z ${BAI:-} ]]; then
  echo "Bỏ qua T-030 trong make check chung, bài cần máy ảo riêng."
  exit 0
fi
cd "$(dirname "$0")/../.."
export ANDROID_HOME=~/Android/Sdk ANDROID_SERIAL=emulator-$((5578 + 2 * ${PA_MAY:-1}))
export PATH="$ANDROID_HOME/platform-tools:$PATH"
pkg=vn.rongmay.app
run="T030-$(date +%Y%m%d-%H%M%S)-$$"
out="_bang-chung/$run"
mkdir -p "$out"
vm() { bash ops/may_ao.sh "$@"; }
device() { timeout 20 adb -s "$ANDROID_SERIAL" shell "$@" | tr -d '\r'; }
own=0 failed=0 clip= restore=0
cleanup() {
  local result=$?
  trap - EXIT ERR
  set +e
  if [[ -n $clip ]]; then wait "$clip" || result=1; fi
  if ((own)); then
    vm tat || result=1
  elif ((restore)); then
    device input keyevent KEYCODE_WAKEUP
    device wm dismiss-keyguard
    device settings put system user_rotation "$rotation" || result=1
    device settings put system accelerometer_rotation "$auto" || result=1
    device settings put global animator_duration_scale "$scale" || result=1
    if [[ $dialogs == null ]]; then
      device settings delete global hide_error_dialogs || result=1
    else
      device settings put global hide_error_dialogs "$dialogs" || result=1
    fi
    if [[ -n $nav ]]; then
      device cmd overlay enable-exclusive --user current --category "$nav" || result=1
    fi
    device appops set "$pkg" SYSTEM_ALERT_WINDOW "$mode" || result=1
  fi
  exit "$result"
}
trap cleanup EXIT
trap 'echo "HỎNG khâu chuẩn bị hoặc đo tại dòng $LINENO" >&2' ERR
trap 'exit 130' INT TERM
if vm trang-thai; then
  echo "Giữ máy đã chạy."
else
  rc=$?
  if ((rc != 3)); then exit "$rc"; fi
  started=$(vm bat "${PA_HO_SO:-redmi}")
  if [[ $started != *"Đã chạy sẵn"* ]]; then own=1; fi
fi
vm cai "${1:-app/build/outputs/apk/debug/app-debug.apk}"
rotation=$(device settings get system user_rotation)
auto=$(device settings get system accelerometer_rotation)
scale=$(device settings get global animator_duration_scale)
dialogs=$(device settings get global hide_error_dialogs)
nav=$(device cmd overlay list | awk '/^\[x\] com.android.internal.systemui.navbar\./ && !chosen {print $2; chosen=1}')
mode=$(device appops get "$pkg" SYSTEM_ALERT_WINDOW | sed -nE 's/.*SYSTEM_ALERT_WINDOW: ([a-z_]+).*/\1/p' | head -1)
mode=${mode:-default}
restore=1
device settings put system accelerometer_rotation 0
device settings put system user_rotation 0
device settings put global animator_duration_scale 1
# App có sẵn trên máy ảo hay sập, hộp thoại của nó che mất màn đang thử. App mình sập thì dò riêng ở cuối.
device settings put global hide_error_dialogs 1
device am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS >/dev/null
crash_since=$(device date "+%s.000")
device cmd overlay enable-exclusive --user current --category com.android.internal.systemui.navbar.gestural
device input keyevent KEYCODE_WAKEUP
device wm dismiss-keyguard
device am force-stop "$pkg"
device appops set "$pkg" SYSTEM_ALERT_WINDOW deny
read -r width height < <(device wm size | tail -1 | sed -E 's/.* ([0-9]+)x([0-9]+)/\1 \2/')
dpi=$(device wm density | awk 'END{print $NF}')
unit=$(((52*dpi+80)/160))
limit=$((2*dpi/160)) # làm tròn xuống để không chấp nhận quá 2 dp
poll() {
  local end=$((SECONDS+$1))
  shift
  until "$@"; do
    if ((SECONDS>=end)); then return 1; fi
    sleep .12
  done
}
# API 35. Cạnh vẽ trừ tai thỏ và thanh hệ thống, kể cả thanh tạm ẩn.
# Không trừ systemGestures vì dải Back chỉ chi phối phần chạm.
safe_area() {
  local bounds
  bounds=$(device dumpsys window displays | python3 -c '
import re,sys
w,h=map(int,sys.argv[1:])
data=sys.stdin.read()
state=re.search(r"mDisplayFrame=Rect\(0, 0 - %d, %d\)(.*?)(?=mDisplayFrame=|\Z)"%(w,h),data,re.S)
if not state: sys.exit(1)
data=state[1]
cut=re.search(r"mDisplayCutout=.*?insets=Rect\((\d+), (\d+) - (\d+), (\d+)\)",data)
if not cut: sys.exit(1)
left,top,right,bottom=map(int,cut.groups())
right,bottom=w-right,h-bottom
bars=re.findall(r"InsetsSource .*?type=(statusBars|navigationBars|captionBar) frame=\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]",data)
if not bars: sys.exit(1)
for _,a,b,c,d in bars:
    a,b,c,d=map(int,(a,b,c,d))
    if a<=0 and c>=w:
        if b==0: top=max(top,d)
        if d==h: bottom=min(bottom,b)
    elif b<=0 and d>=h:
        if a==0: left=max(left,c)
        if c==w: right=min(right,a)
if left>=right or top>=bottom: sys.exit(1)
print(left,top,right,bottom)' "$1" "$2") || return 1
  read -r sl st sr sb <<<"$bounds"
}
# Thú có hình sát mép phải không: so hai ảnh màn chính đứng yên, một lúc thú đang
# bám mép, một lúc đã dời đi. screencap API 35 xuất 4 số 32 bit rồi từng hàng RGBA.
visible_gap() {
  python3 - "$1" "$2" "$sr" "$y" "$bottom" "$limit" <<'PY'
import struct,sys
a,b=(open(p,'rb').read() for p in sys.argv[1:3])
edge,top,bottom,limit=map(int,sys.argv[3:])
w,h,fmt,_=struct.unpack_from("<4I",a)
if fmt not in (1,2) or len(a)!=16+w*h*4 or len(b)!=len(a) or not (limit<edge<=w):
    sys.exit(1)
for gap in range(limit+1):
    x=edge-1-gap
    n=0
    for row in range(max(top,0),min(bottom,h)):
        i=16+4*(row*w+x)
        n+=max(abs(p-q) for p,q in zip(a[i:i+3],b[i:i+3]))>=12
    if n>=2:
        print(gap)
        break
else: sys.exit(1)
PY
}

# Lấy đúng khung hiện hành, tránh đọc parent, display hay lastFrame.
frame() {
  device dumpsys window windows | awk '
    /Window #[0-9]+ Window\{/ {pet=($0 ~ /RongMayPet/); seen=1}
    !found && pet && match($0,/(frame|mFrame)=\[-?[0-9]+,-?[0-9]+\]\[-?[0-9]+,-?[0-9]+\]/) {
      coords=substr($0,RSTART,RLENGTH); gsub(/[^0-9-]+/," ",coords)
      print coords; found=1
    }
    END{if (!seen) exit 2; if (!found) print "-1 -1 -1 -1"}'
}
measure() {
  local box
  x=-1 y=-1 right=-1 bottom=-1 cx=-1 cy=-1
  box=$(frame) || return 1
  read -r x y right bottom <<<"$box"
  cx=$(((x+right)/2))
  cy=$(((y+bottom)/2))
}
check_case() {
  local label=$1 ok=$2 details=${3:-} service pss verdict=ĐẠT
  service=$(device dumpsys activity services "$pkg") || ok=0
  pss=$(device dumpsys meminfo "$pkg" | awk '/TOTAL PSS:/ && !seen {print $3; seen=1}') || pss=''
  local fg=0
  if [[ $service == *"PetService"* && $service == *"isForeground=true"* ]]; then fg=1; fi
  if [[ $label == mat-quyen || $label == tu-choi || $label == dung ]]; then
    if [[ $service == *"PetService"* ]]; then ok=0; fi
  elif (( !fg )); then ok=0
  fi
  if [[ -z $pss && $fg == 1 ]]; then ok=0; fi
  if ! timeout 15 adb exec-out screencap -p > "$out/$label.png" || [[ ! -s $out/$label.png ]]; then ok=0; fi
  if ((!ok)); then verdict=HỎNG; failed=1; fi
  echo "$verdict $label khung=[$x,$y][$right,$bottom] FGS=$fg PSS=${pss:-vắng}KB $details" | tee -a "$out/do.txt"
}
# Có tiêu điểm chưa phải đã xong: cảnh mở app còn chạy chừng nửa giây, vuốt lúc đó
# hệ thống hủy cử chỉ Back.
idle() {
  local dump
  dump=$(device dumpsys activity service SystemUIService WMShell) || return 1
  [[ $dump =~ Pending\ Transitions:[[:space:]]+none && $dump != *'active=(#'* ]]
}
# Màn chờ của Android còn phủ trên Tổ một lúc sau khung đầu, chạm lúc đó rơi vào nó.
no_splash() {
  local windows
  windows=$(device dumpsys window windows) && [[ $windows != *"Splash Screen $pkg"* ]]
}
open_nest() {
  device am start -W -n "$pkg/.MainActivity" >/dev/null && poll 3 focused "$pkg" && poll 3 idle &&
    poll 6 no_splash
}
find_label() {
  device "uiautomator dump /sdcard/$run.xml >/dev/null && cat /sdcard/$run.xml && rm /sdcard/$run.xml" | python3 -c '
import re,sys
xml=sys.stdin.read()
for node in re.findall(r"<node [^>]+",xml):
    if "text=\""+sys.argv[1]+"\"" in node:
        a,b,c,d=map(int,re.search(r"bounds=\"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",node).groups())
        print((a+c)//2,(b+d)//2)
        break
else: sys.exit("Không thấy nút "+sys.argv[1])' "$1"
}
tap_label() {
  local xy
  xy=$(find_label "$1") || return 1
  device input tap $xy
}
focus() { device dumpsys window | awk '/mCurrentFocus=/ && !seen {print;seen=1}'; }
focused() { [[ $(focus) == *"$1"* ]]; }
left_nest() {
  local current
  current=$(focus) && [[ -n $current && $current != *"$pkg"* && $current != *null* ]]
}
visible() { measure && ((x>=0 && right>x && bottom>y)); }
absent() { measure && ((x==-1)); }
stopped() {
  local service
  absent && service=$(device dumpsys activity services "$pkg") && [[ $service != *PetService* ]]
}
# Mỗi ca tự dựng trạng thái đầu: tiến trình mới, máy thức, màn dọc, thú đậu mép phải.
# Không ca nào dùng lại vị trí hay cửa sổ do ca trước để lại.
keyguard() {
  local policy
  policy=$(device dumpsys window policy) && grep -q "^ *showing=$1" <<<"$policy"
}
# Lỗi khâu chuẩn bị ghi rõ bước nào hỏng.
step() { "$@" || { details+=" chuẩn bị hỏng ở: $*"; return 1; }; }
# Màn chính luôn dọc nên không nói được máy đang khóa hướng nào. Đặt lại hướng khi
# Tổ đang hiện rồi mới tắt app: đặt lúc app đã tắt thì mở lại vẫn theo hướng ngang cũ.
upright() {
  step open_nest && step device settings put system user_rotation 0 &&
    step poll 4 safe_area "$width" "$height"
}
clean_state() {
  step device input keyevent KEYCODE_WAKEUP && step device wm dismiss-keyguard &&
    step poll 4 keyguard false && upright && step device am force-stop "$pkg" &&
    step device cmd statusbar collapse && step poll 3 stopped
}
# Cửa sổ đã có trong dumpsys chưa đủ để chạm: chờ bộ phát sự kiện nhận vùng chạm.
touchable() {
  local input
  input=$(device dumpsys input) && grep -q 'RongMayPet.*touchableRegion=\[' <<<"$input"
}
ready() { visible && touchable; }
# Tổ lúc chưa ra ngoài và đã có quyền luôn cùng bố cục, chỉ dò nút một lần.
start_xy=
tap_start() {
  if [[ -z $start_xy ]]; then start_xy=$(find_label 'Cho Lượm ra ngoài') || return 1; fi
  device input tap $start_xy
}
fresh_pet() {
  clean_state && step device appops set "$pkg" SYSTEM_ALERT_WINDOW allow && open_nest &&
    step tap_start && step poll 8 ready && step move_right
}
at_rest() {
  visible || return 1
  if ((x==lastX && y==lastY)); then return 0; fi
  lastX=$x lastY=$y
  return 1
}
settled() {
  local lastX=-1 lastY=-1
  poll 4 at_rest
}
go_home() { device input keyevent HOME && poll 3 left_nest && poll 3 idle && settled; }
on_side() {
  visible || return 1
  if [[ $1 == trai ]]; then ((x<=limit)); else ((right<=width && width-right<=limit)); fi
}
# Đếm Back mà hệ thống đã thật sự kích kể từ mốc giờ máy.
now_on_device() { device date +%s.%3N; }
backs() {
  local log
  log=$(timeout 10 adb logcat -d -T "$1" -s ShellBackPreview:D) || return 1
  awk '/mTriggerBack == true/{n++} END{print n+0}' <<<"$log"
}
backed() { local n; n=$(backs "$1") && ((n>0)); }
# Thú ra ngoài ở mép dưới. Các ca bắt đầu từ mép phải: kéo nó lên đó rồi thả đứng yên.
move_right() {
  local tx=$((width-unit/2)) ty=$((height*36/100))
  visible || return 1
  device "input motionevent DOWN $cx $cy && input motionevent MOVE $tx $ty && sleep .3 && input motionevent UP $tx $ty" &&
    poll 3 on_side phai && settled
}
# Dựng thế đứng bên trái: nắm giữa thân thú kéo sang, không được kích Back.
move_left() {
  local since n
  visible || return 1
  since=$(now_on_device) || return 1
  device "input motionevent DOWN $cx $cy && input motionevent MOVE $((unit/2)) $cy && sleep .15 && input motionevent UP $((unit/2)) $cy" &&
    poll 3 on_side trai && settled || return 1
  n=$(backs "$since") && ((n==0)) || { details+=" dựng thế kích Back=$n"; return 1; }
}
# Lấy mẫu cửa sổ ngay trên máy ảo (vài chục ms một mẫu), không qua adb từng lượt.
# catch=1: khi thú còn chạy chậm vừa đủ thì đặt ngón xuống đúng chỗ nó sắp tới.
fling_trace() {
  timeout 25 adb shell "awk -v cx=$1 -v cy=$2 -v ey=$3 -v catch=$4 -v unit=$unit -v w=$width -v h=$height -v lim=$limit -f -" <<'AWK' | tr -d '\r'
function now(   c,t) { c="date +%s.%N"; c | getline t; close(c); return t+0 }
function frame(   c,line,pet,done,s,a) {
  # Chỉ hỏi cửa sổ thú: đọc cả danh sách thì máy yếu lấy mẫu quá thưa để đoán chỗ chạm.
  c="dumpsys window RongMayPet"; fx=fy=fr=fb=-1
  while ((c | getline line) > 0) {
    if (line ~ /Window #[0-9]+ Window[{]/) pet = (line ~ /RongMayPet/)
    if (pet && !done && match(line, / (frame|mFrame)=\[-?[0-9]+,-?[0-9]+\]\[-?[0-9]+,-?[0-9]+\]/)) {
      s=substr(line,RSTART,RLENGTH); gsub(/[^0-9-]+/," ",s); split(s,a," ")
      fx=a[1]; fy=a[2]; fr=a[3]; fb=a[4]; done=1
    }
  }
  close(c)
}
function show(tag, t) { printf "%s %.3f %d %d %d %d\n", tag, t, fx, fy, fr, fb; fflush() }
function finger(action, x, y) { system("input motionevent " action " " int(x) " " int(y)) }
BEGIN {
  system("input swipe " cx " " cy " " cx " " ey " 100")
  t0=now(); n=0; same=0
  while (now()-t0 < 4) {
    before=now(); frame(); t=(before+now())/2
    show("mau", t-t0)
    n++; T[n]=t; X[n]=fx; Y[n]=fy
    if (n>1 && fx==X[n-1] && fy==Y[n-1]) same++; else same=0
    if (!catch) { if (same>=5) exit; continue }
    if (n<3 || fx<=unit) continue
    dt=T[n]-T[n-2]; if (dt<=0) continue
    vx=(X[n]-X[n-2])/dt; vy=(Y[n]-Y[n-2])/dt; v=sqrt(vx*vx+vy*vy)
    if (v<300 || v>900) continue
    # Mốc khung cách lúc ngón chạm chừng 50 ms. Nắm đúng tâm.
    lead=now()-t+0.03
    gx=(fx+fr)/2+vx*lead
    gy=(fy+fb)/2+vy*lead
    finger("DOWN", gx, gy)
    printf "cham %.0f %d %d %.0f\n", v, gx, gy, (T[n]-T[n-2])*500
    system("sleep .15"); frame(); show("giu1", now()-t0)
    system("sleep .40"); frame(); show("giu2", now()-t0)
    ny = gy + (gy < h/2 ? unit*2 : -unit*2)
    finger("MOVE", gx, ny)
    system("sleep .25"); frame(); show("theo", now()-t0)
    printf "doi %d\n", int(ny)-int(gy)
    finger("UP", gx, ny)
    exit
  }
}
AWK
}
drag() {
  local since n dest=$((unit/2))
  fresh_pet && go_home || return 1
  since=$(now_on_device) || return 1
  # Người dùng nắm giữa con rồng rồi kéo vào trong. Không được thành Back.
  details="nắm=$cx,$cy"
  device input swipe "$cx" "$cy" "$dest" "$cy" 900 && settled || return 1
  poll 1 backed "$since" || true
  n=$(backs "$since") || return 1
  details+=" đậu=$x,$y Back bị kích=$n"
  on_side trai && ((n==0))
}
fling() {
  local trace
  fresh_pet && go_home && move_left || return 1
  top=$((cy-height/4))
  trace=$(fling_trace "$cx" "$cy" "$top" 0) || return 1
  printf '%s\n' "$trace" >"$out/hat-qua-goc.mau"
  # Cửa sổ lúc bay rộng nên không xét mép: phải lên tới phần trên bên trái rồi sang nửa phải.
  details=$(awk -v w="$width" -v h="$height" '
    $1=="mau" && $3>=-1 {
      cx=($3+$5)/2; cy=($4+$6)/2
      if (!up && cx<w/2 && cy<h/3) up=int(cx) "," int(cy)
      if (up && !past && cx>w*.6) past=int(cx) "," int(cy)
      rest=int(cx) "," int(cy)
    }
    END{printf "chạy lên=%s qua góc=%s đậu=%s", up?up:"không", past?past:"không", rest}' <<<"$trace")
  [[ $details != *=không* ]] && settled
}
catch_pet() {
  local trace
  fresh_pet && go_home && move_left || return 1
  trace=$(fling_trace "$cx" "$cy" "$((cy-height/4))" 1) || return 1
  printf '%s\n' "$trace" >"$out/bat-giua-duong.mau"
  # Đạt khi lúc chạm thú còn chạy, khung đứng yên dưới ngón, rồi đi theo ngón
  # đúng quãng đã dời. Chạm trượt thì thú không đi theo.
  details=$(awk -v unit="$unit" -v lim="$limit" '
    $1=="mau"{mx=$3; my=$4}
    $1=="cham"{v=$2; gap=$5}
    $1=="giu1"{ax=$3; ay=$4}
    $1=="giu2"{bx=$3; by=$4}
    $1=="theo"{cx=$3; cy=$4}
    $1=="doi"{d=$2}
    END{
      if (v=="") {print "không lần nào đủ điều kiện để chạm"; exit}
      off=cy-by-d; if (off<0) off=-off
      near=(ax-mx)^2+(ay-my)^2
      ok=(ax>=0 && ax==bx && ay==by && near<=unit*unit && off<=lim)
      printf "tốc độ lúc chạm=%dpx/s mẫu cách=%dms mẫu cuối=%d,%d giữ=%d,%d→%d,%d ngón dời=%d thú dời=%d %s", v,gap,mx,my,ax,ay,bx,by,d,cy-by, ok?"BẮT ĐƯỢC":"TRƯỢT"
    }' <<<"$trace")
  [[ $details == *"BẮT ĐƯỢC"* ]]
}
# Vuốt ngang từ mép vào giữa màn ở Tổ. Ngoài chỗ thú đứng thì phải là Back.
swipe_in() { device input swipe "$1" "$2" "$((width/2))" "$2" 250; }
expect_back() {
  local name=$1 since
  open_nest && since=$(now_on_device) && swipe_in "$2" "$3" || return 1
  # Vừa là điều kiện đạt, vừa chứng tỏ cách dò Back của ca keo còn nhìn thấy.
  if poll 3 left_nest && poll 2 backed "$since"; then details+=" $name=Back"; return 0; fi
  details+=" $name($2,$3)=KHÔNG Back"
  return 1
}
# Bốn phép quanh chỗ thú đứng: sát trên, sát dưới, mép bên kia cùng độ cao thì
# Back ăn; đúng trên thú thì không.
back() {
  local side=$1 near far inset px py above under middle since n ok=1
  fresh_pet && { [[ $side == phai ]] || move_left; } && visible || return 1
  px=$x py=$y middle=$cy above=$((y-limit-1)) under=$((bottom+limit))
  inset=$((6*dpi/160)) # trong vùng chạm, gần mép hơn tâm thú
  if [[ $side == phai ]]; then
    near=$((width-3)) far=2 inset=$((width-inset))
  else
    near=2 far=$((width-3))
  fi
  details="khung trước=$px,$py"
  expect_back trên-thú "$near" "$above" || ok=0
  expect_back dưới-thú "$near" "$under" || ok=0
  expect_back mép-kia "$far" "$middle" || ok=0
  visible && ((x==px && y==py)) || { details+=" thú bị dời tới $x,$y"; ok=0; }
  open_nest && since=$(now_on_device) && swipe_in "$inset" "$middle" && settled || return 1
  poll 1 backed "$since" || true
  n=$(backs "$since") || return 1
  details+=" đúng-thú(x=$inset) Back=$n"
  ((ok && n==0)) && focused "$pkg"
}
# Mỗi ca trả kết quả riêng. Lỗi nút, đo hay hết hạn vẫn chụp và chạy ca kế.
run_case() {
  local label=$1 ok=0 details=
  shift
  if "$@"; then ok=1; fi
  measure || { ok=0; details+=" lỗi đo khung"; }
  check_case "$label" "$ok" "$details"
}
deny() {
  clean_state && device appops set "$pkg" SYSTEM_ALERT_WINDOW deny && open_nest &&
    tap_label 'Cho Lượm ra ngoài' && poll 3 focused settings &&
    device input keyevent BACK && poll 3 focused "$pkg" && stopped
}
grant() {
  clean_state && device appops set "$pkg" SYSTEM_ALERT_WINDOW deny && open_nest &&
    tap_label 'Cho Lượm ra ngoài' && poll 3 focused settings &&
    device appops set "$pkg" SYSTEM_ALERT_WINDOW allow && device input keyevent BACK &&
    poll 3 focused "$pkg" && poll 8 ready &&
    [[ $(device appops get "$pkg" SYSTEM_ALERT_WINDOW) == *allow* ]]
}
# Cửa sổ sát mép và hình trong đó cũng sát mép, không phải khoảng trong suốt.
attached_to_edge() {
  local gap='' shown gone
  fresh_pet && go_home || return 1
  details="mép phải=$sr giới hạn=${limit}px khung=$x..$right"
  ((right<=sr && sr-right<=limit)) || return 1
  shown=$(mktemp) gone=$(mktemp)
  sleep 1
  timeout 8 adb exec-out screencap >"$shown" || return 1
  local top_row=$y bottom_row=$bottom
  move_left || return 1
  sleep 1
  timeout 8 adb exec-out screencap >"$gone" || return 1
  local y=$top_row bottom=$bottom_row
  gap=$(visible_gap "$shown" "$gone") || { rm -f "$shown" "$gone"; details+=" không thấy hình sát mép"; return 1; }
  rm -f "$shown" "$gone"
  details+=" hình cách mép=${gap}px"
  ((gap<=limit))
}

run_case tu-choi deny
run_case cap-quyen grant
run_case bam-mep attached_to_edge

# Quay giữ khóa may_ao.sh, trong 20 giây này chỉ gọi adb trực tiếp.
vm quay "$run" 20 &
clip=$!
run_case keo drag
run_case hat-qua-goc fling
run_case bat-giua-duong catch_pet
run_case back-trai back trai
run_case back-phai back phai

# Khi nằm ngang, tai thỏ bên trái có thể rộng đúng bằng cả cửa sổ.
# So x với lề thật và tỷ lệ y trên quãng đường cửa sổ đi được, trừ cả chiều cao thú.
rotated() {
  local span=$((sb-st))
  visible && ((span>0 && x>=sl && x-sl<=limit && y>=st && bottom<=sb)) || return 1
  diff=$((100*(cy-st)/span-before))
  ((diff>=-10 && diff<=10))
}
rotate() {
  local before diff=?
  fresh_pet && move_left && safe_area "$width" "$height" && ((sb-st>unit)) || return 1
  before=$((100*(cy-st)/(sb-st)))
  device settings put system user_rotation 1 && poll 4 safe_area "$height" "$width" || return 1
  details="vùng ngang=[$sl,$st][$sr,$sb] dọc=$before%"
  poll 4 rotated || return 1
  details+=" lệch=$diff%"
}
run_case xoay rotate
asleep() { absent && [[ $(device dumpsys power) =~ mWakefulness=(Asleep|Dozing) ]] && keyguard true; }
# Đặt ox, oy rồi khóa. Cả hai ca khóa và mở khóa tự đi từ thú mới.
lock_fresh() {
  fresh_pet && settled || return 1
  ox=$x oy=$y
  device input keyevent KEYCODE_SLEEP && poll 4 asleep
}
lock() {
  local ox=-1 oy=-1
  lock_fresh || return 1
  details="trước khóa=$ox,$oy"
}
awake_locked() { [[ $(device dumpsys power) == *mWakefulness=Awake* ]] && keyguard true && absent; }
restored() { visible && ((x==ox && y==oy)); }
unlock() {
  local ox=-1 oy=-1 locked=0
  lock_fresh || return 1
  details="trước khóa=$ox,$oy"
  device input keyevent KEYCODE_WAKEUP || return 1
  if poll 3 awake_locked; then locked=1; fi
  details+=" sáng còn khóa và ẩn=$locked"
  device wm dismiss-keyguard && poll 4 keyguard false && poll 5 restored && ((locked))
}
run_case khoa lock
run_case mo-khoa unlock

hide_pet() { fresh_pet && tap_label 'Ẩn 30 phút' && poll 3 absent; }
show_again() { fresh_pet && tap_label 'Ẩn 30 phút' && poll 3 absent && tap_label 'Hiện lại' && poll 8 ready; }
stop_pet() { fresh_pet && tap_label 'Dừng' && poll 3 stopped; }
revoke() { fresh_pet && device appops set "$pkg" SYSTEM_ALERT_WINDOW deny && poll 4 stopped; }
run_case an hide_pet
run_case hien-lai show_again
run_case dung stop_pet
run_case mat-quyen revoke
if ! wait "$clip" || ! mv "_bang-chung/$run.mp4" "$out/thu-noi.mp4"; then
  echo "HỎNG quay clip"; failed=1
fi
clip=
if ! crashes=$(adb logcat -d -b crash -T "$crash_since" | awk -v app="Process: $pkg," 'index($0,app){n++} END{print n+0}'); then
  echo "HỎNG đọc nhật ký sập"; failed=1
elif ((crashes)); then
  echo "HỎNG app sập trong lúc thử"; failed=1
fi
echo "Bằng chứng ở $out"
exit "$failed"
