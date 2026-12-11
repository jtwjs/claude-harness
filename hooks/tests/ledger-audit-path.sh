# ledger-audit 저장 경로 스크립트 audit_path.py — 대상 레포 안 · 세컨드브레인 안이면 경로를 내지 않는다 · 있던 파일을 덮지 않는다(ADR-056 D2 · D4). test.sh 가 source 한다.
# 「필요한 테스트」 (나) 있던 파일 · 나란히 돈 다른 실행의 파일을 덮는 문제 · (라) 세컨드브레인 약속 · 대상 레포에 쓰지 않는 약속 + 정상 하나(AC-1).
# 스크립트는 낸 경로에 빈 파일을 만들어 자리를 잡는다 — 쓰기 전에 나란히 부른 다른 실행이 같은 경로를 받지 않게.
# 세컨드브레인 판정은 explain 의 learn_path.py 함수를 불러 쓴다 — learn_path.py 가 바뀌어도 이 파일이 고른 테스트에 든다.
# HOME · 대상 레포 · 지휘 설정은 모두 임시 폴더다. 실제 ~/.claude 와 실제 저장 폴더를 읽지 않는다.
printf '\n[ledger-audit-path] 장부 파악 저장 경로 — 대상 레포 안 · 세컨드브레인 안 막기 · 덮어쓰기 막기\n'
_la_py="$PLUGIN/skills/ledger-audit/scripts/audit_path.py"
_la_d="$(cd "$TMP" && pwd -P)/_la_"   # macOS 의 /var → /private/var 링크를 미리 푼 경로. 출력 경로와 글자로 비교한다
rm -rf "$_la_d"; mkdir -p "$_la_d"
_la_day="$(date +%F)"

_la_run() { # $1 HOME · $2 지휘 설정 · 나머지는 스크립트 인자 → _la_out · _la_err · _la_rc
  local h="$1" cc="$2"; shift 2
  # GIT_CEILING_DIRECTORIES: 임시 폴더가 git 작업 폴더 안이어도 그 위 레포를 대상 레포 최상위로 잡지 않게 한다
  _la_out="$(env HOME="$h" CLAUDE_CONDUCTOR_CONFIG="$cc" GIT_CEILING_DIRECTORIES="$_la_d" python3 "$_la_py" "$@" 2>"$_la_d/err")"; _la_rc=$?
  _la_err="$(cat "$_la_d/err")"
}
_la_case() { # $1 이름 → 새 폴더(HOME · 그 안 대상 레포 app · 세컨드브레인 ~/wiki · 지휘 설정은 ~/wiki 를 가리킨다)
  local c="$_la_d/$1"
  mkdir -p "$c/app/src" "$c/wiki" "$c/conf"
  printf 'code\n' > "$c/app/src/main.txt"
  printf 'keep\n' > "$c/wiki/note.md"
  printf '{"secondBrain":{"path":"~/wiki"}}' > "$c/conf/conductor.json"
  printf '%s' "$c"
}
_la_snap() { (cd "$1" && find . | LC_ALL=C sort); }   # 폴더 안 목록 — 새로 생긴 것이 있는지 본다

# ── 정상: 저장 폴더를 안 주면 기본 폴더 ──
_la_c="$(_la_case default)"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app"
_la_want="$_la_c/.local/share/claude-harness/ledger-audit/$_la_day-app.md"
if [ "$_la_rc" = 0 ] && [ "$_la_out" = "$_la_want" ] && [ -f "$_la_want" ] && [ ! -s "$_la_want" ]; then
  ok "la-path-default-dir — 저장 폴더 없음 → 기본 폴더 안 날짜-레포.md 를 빈 파일로 만들어 자리를 잡는다"
else bad "la-path-default-dir" "rc=$_la_rc out=[$_la_out] want=[$_la_want] err=[$_la_err]"; fi

# ── 실패 경로: 대상 레포 안 저장 폴더는 거절, 대상 레포에 아무것도 안 생긴다 ──
_la_c="$(_la_case inside)"; _la_before="$(_la_snap "$_la_c/app")"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/app/notes"
if [ "$_la_rc" = 1 ] && [ -z "$_la_out" ] && [ -n "$_la_err" ] && [ "$(_la_snap "$_la_c/app")" = "$_la_before" ]; then
  ok "la-path-inside-repo-refused — 대상 레포 안 → 종료 1 · 경로 없음 · 대상 레포에 새 파일 · 폴더 없음"
else bad "la-path-inside-repo-refused" "rc=$_la_rc out=[$_la_out] err=[$_la_err] app=[$(_la_snap "$_la_c/app" | tr '\n' ' ')]"; fi

# ── 실패 경로: 모노레포 하위 폴더를 대상으로 줘도 같은 git 레포의 옆 폴더는 거절 ──
_la_c="$(_la_case mono)"; mkdir -p "$_la_c/mono/apps/web" "$_la_c/mono/apps/admin"; printf 'code\n' > "$_la_c/mono/apps/web/main.txt"
git -C "$_la_c/mono" init -q; _la_before="$(_la_snap "$_la_c/mono")"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/mono/apps/web" "$_la_c/mono/apps/admin/audit"
if [ "$_la_rc" = 1 ] && [ -z "$_la_out" ] && [ -n "$_la_err" ] && [ "$(_la_snap "$_la_c/mono")" = "$_la_before" ]; then
  ok "la-path-subfolder-same-repo-refused — 하위 폴더 대상 + 같은 git 레포 옆 폴더 → 종료 1 · 경로 없음 · 레포에 새 파일 · 폴더 없음"
else bad "la-path-subfolder-same-repo-refused" "rc=$_la_rc out=[$_la_out] err=[$_la_err] new=[$(diff <(printf '%s\n' "$_la_before") <(_la_snap "$_la_c/mono") | tr '\n' ' ')]"; fi

# ── 경계: 대상 레포 이름으로 시작하는 옆 폴더는 레포 밖이다 ──
_la_c="$(_la_case sibling)"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/app-notes"
_la_want="$_la_c/app-notes/$_la_day-app.md"
if [ "$_la_rc" = 0 ] && [ "$_la_out" = "$_la_want" ] && [ -f "$_la_want" ]; then
  ok "la-path-sibling-prefix-ok — app 옆 app-notes 는 레포 밖 → 경로 한 줄"
else bad "la-path-sibling-prefix-ok" "rc=$_la_rc out=[$_la_out] want=[$_la_want] err=[$_la_err]"; fi

# ── 중복: 같은 이름 파일이 있으면 -2, 있던 파일은 그대로 ──
_la_c="$(_la_case dup)"; mkdir -p "$_la_c/out"; printf 'old\n' > "$_la_c/out/$_la_day-app.md"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/out"
_la_want="$_la_c/out/$_la_day-app-2.md"
if [ "$_la_rc" = 0 ] && [ "$_la_out" = "$_la_want" ] && [ "$(cat "$_la_c/out/$_la_day-app.md")" = "old" ] && [ -f "$_la_want" ] && [ ! -s "$_la_want" ]; then
  ok "la-path-existing-gets-suffix — 같은 이름이 있으면 -2 경로, 있던 파일 그대로"
else bad "la-path-existing-gets-suffix" "rc=$_la_rc out=[$_la_out] want=[$_la_want] err=[$_la_err]"; fi

# ── 나란히 돈 두 실행: 앞 실행이 아직 쓰기 전이어도 뒤 실행은 다른 경로를 받는다 ──
# 실측에서 같은 날 같은 레포 두 실행이 같은 경로를 받아, 뒤 실행 첫 쓰기가 앞 결과를 덮었다(ADR-056 D4).
_la_c="$(_la_case twice)"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/out"; _la_first="$_la_out"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/out"
if [ "$_la_first" = "$_la_c/out/$_la_day-app.md" ] && [ "$_la_rc" = 0 ] && [ "$_la_out" = "$_la_c/out/$_la_day-app-2.md" ] && [ -f "$_la_first" ] && [ -f "$_la_out" ]; then
  ok "la-path-second-call-gets-suffix — 쓰기 전 두 번 부르면 두 번째는 -2, 두 자리가 다 잡혀 있다"
else bad "la-path-second-call-gets-suffix" "first=[$_la_first] rc=$_la_rc out=[$_la_out] err=[$_la_err] ls=[$(ls "$_la_c/out" 2>/dev/null | tr '\n' ' ')]"; fi

# ── 세컨드브레인: 안이면 거절, 세컨드브레인에 아무것도 안 생긴다 ──
# 저장 폴더를 세컨드브레인 안 폴더를 가리키는 링크 아래로 준다 — 실제 경로로 풀어 판정하는지까지 본다(풀면 직접 경로와 같다).
_la_c="$(_la_case sb)"; mkdir -p "$_la_c/wiki/notes"; ln -s "$_la_c/wiki/notes" "$_la_c/lnk"; _la_before="$(_la_snap "$_la_c/wiki")"
_la_run "$_la_c" "$_la_c/conf/conductor.json" "$_la_c/app" "$_la_c/lnk/audit"
if [ "$_la_rc" = 1 ] && [ -z "$_la_out" ] && [ -n "$_la_err" ] && [ "$(_la_snap "$_la_c/wiki")" = "$_la_before" ]; then
  ok "la-path-second-brain-refused — ~/wiki 안을 가리키는 링크 아래 → 종료 1 · 경로 없음 · 세컨드브레인에 새 파일 · 폴더 없음"
else bad "la-path-second-brain-refused" "rc=$_la_rc out=[$_la_out] err=[$_la_err] wiki=[$(_la_snap "$_la_c/wiki" | tr '\n' ' ')]"; fi
