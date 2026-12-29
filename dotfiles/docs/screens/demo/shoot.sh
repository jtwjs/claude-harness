#!/bin/bash
# README의 그림(seat.png)을 다시 만든다: shoot.sh [그림을 둘 폴더]. 새 Ghostty 창이 20초쯤 앞에 뜬다
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(git -C "$here" rev-parse --show-toplevel)
out=$(cd "${1:-$here/..}" && pwd); seat=$repo/dotfiles/herdr/seat/seat.py; term=""
# 소켓 경로는 길이 제한이 있어 짧은 자리에 만든다
H=$(cd "$(mktemp -d /tmp/seat.XXXXXX)" && pwd -P)
E() { "$here/env.sh" "$H" "$@"; }
win() { osascript -l JavaScript "$here/window.js" "$@"; }
# 자기가 띄운 것만 끈다. 가짜 홈에서는 가짜 세션만 보여서 쓰던 herdr에는 닿지 않는다
finish() { [ -z "$term" ] || kill "$term" || true; E herdr session stop demo || true; echo "가짜 홈: $H (다 봤으면 지운다)"; }
trap finish EXIT

# 1. 지어낸 자료와 가짜 명령 셋
python3 "$here/mock_home.py" "$H" "$repo"
mkdir "$H/bin"
cp "$here/fake_gh.py" "$H/bin/gh"; cp "$here/fake_claude.py" "$H/bin/claude"; printf '#!/bin/sh\necho "[]"\n' > "$H/bin/plannotator"
chmod +x "$H"/bin/*

# 2. 따로 띄운 herdr에 지휘 자리와 트랙
E nohup herdr --session demo server > "$H/server.log" 2>&1 &
for _ in $(seq 50); do E herdr --session demo status 2>/dev/null | grep -q "status: running" && break; sleep 0.1; done
E python3 "$seat" up --session demo --cwd "$H/conductor" --conductor conductor --timeout-min 60
track() { E python3 "$seat" track "$1" --session demo --cwd "$H/repos/$2" --role "$3" -- -n "$1-$3"; }
# 하나씩 띄운다. 같이 띄우면 탭 차례가 매번 바뀌고, 신뢰 값을 같은 파일에 쓰다 부딪친다
track shop-web-search-filter shop-web-search verify
track shop-web-search-filter shop-web-search impl
track shop-web-cart-coupon shop-web-cart solo
track shop-api-order-export shop-api-order solo
sleep 8  # 상태판이 GitHub · 장부 · 워크트리를 한 번씩 읽을 때까지

# 3. 레포의 터미널 설정으로 새 창을 열어 그 창만 찍는다
front=$(win front); before=$(pgrep -x ghostty || true)
open -na Ghostty.app --args --config-default-files=false --config-file="$repo/dotfiles/ghostty/config.ghostty" \
  --window-save-state=never --auto-update=off --window-width=170 --window-height=48 --confirm-close-surface=false \
  --quit-after-last-window-closed=true --initial-command="direct:$here/env.sh $H herdr --session demo"
sleep 2.5
term=$(pgrep -x ghostty | grep -vxF "${before:-none}" || true)
[ -n "$term" ] || { echo "Ghostty 창이 안 떴다" >&2; exit 1; }
id=$(win id "$term")
[ -n "$id" ] || { echo "창을 못 찾았다" >&2; exit 1; }
# 창 크기에 맞춰 다 그릴 때까지 앞에 둔다. 짧으면 상태판이 옛 폭으로 찍히고, 다른 창에 다 가려지면 빈 화면이 찍힌다
sleep 14
screencapture -x -o -l "$id" "$out/seat.png"
win focus "$front" > /dev/null
