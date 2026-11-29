# 훅 8개가 발화 기록을 정확히 한 줄 남기는지 훅마다 대표 경로 하나로 본다(ADR-018 B-4). test.sh 가 source 한다.
# 기록은 EXIT trap 하나(lib/hook-log.sh)라 경로마다 보지 않는다(ADR-028 결정 7). 막거나 묻는 훅은 출력 · 종료 코드가 그대로인지도 본다.
# 호출마다 기록 파일을 따로 줘서 그 호출이 남긴 줄만 센다.
# HOME 도 임시 폴더로 둔다: 실제 ~/.claude(기록 · 원장 · 계정 목록)를 읽거나 쓰지 않게.
# 막은 경우는 결과 이름으로 가른다 — blocked(막음) · ask(사람 확인) · warn(알림) · 그 밖은 건너뜀/통과.
printf '\n[hook-log-all] 훅 8개 — 대표 경로 기록 한 줄 · 막는 출력 그대로 · 돌려 쓰기\n'
_ha_d="$TMP/_ha_"; rm -rf "$_ha_d"
mkdir -p "$_ha_d/home" "$_ha_d/plain" "$_ha_d/nocfg" "$_ha_d/repo/.claude" "$_ha_d/repo/src" "$_ha_d/fake"
(cd "$_ha_d/nocfg" && git init -q)
(cd "$_ha_d/repo" && git init -q && git -c user.email=t@t -c user.name=t commit -q --allow-empty -m init)
_ha_cfg() { printf '%s' "$1" > "$_ha_d/repo/.claude/harness.json"; }
_ha_cfg '{}'
_ha_run() { # $1 경우 · $2 폴더 · $3 훅 파일 · $4 stdin → 종료 코드. 기록은 $_ha_d/<경우>.tsv 에만. 추가 env 는 HA_ENV 로
  (cd "$2" && printf '%s' "$4" | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_d/$1.tsv" \
    GIT_CEILING_DIRECTORIES="$_ha_d" ${HA_ENV:-} bash "$HOOKS/$3" >"$_ha_d/$1.out" 2>&1); echo $?
}
_ha_one() { # $1 경우 · $2 훅 이름 · $3 결과 — 그 호출의 기록이 정확히 한 줄이고 훅 · 결과가 맞나
  local f="$_ha_d/$1.tsv" n got
  n=$(cat "$f" 2>/dev/null | awk 'END{print NR}')
  got=$(awk -F'\t' '{printf "%s %s|", $3, $4}' "$f" 2>/dev/null)
  if [ "$n" = "1" ] && [ "$got" = "$2 $3|" ]; then ok "$2 $1 → $3 한 줄"; else bad "$2 $1" "기록 ${n}줄 [$got] (기대: $3 한 줄)"; fi
}
_ha_code() { [ "$1" = "$2" ] && ok "$3 — exit $2 그대로" || bad "$3" "exit=$1 (기대 $2)"; }

# ── auto-format (PostToolUse[Write|Edit]) — prettier 는 가짜로(환경에 따라 결과가 갈리지 않게) ──
_ha_fp() { printf '{"tool_input":{"file_path":"%s"}}' "$1"; }
: > "$_ha_d/repo/src/a.ts"
printf '#!/bin/sh\nexit 0\n' > "$_ha_d/fake/npx"; chmod +x "$_ha_d/fake/npx"
HA_ENV="PATH=$_ha_d/fake:$PATH" _ha_run af-formatted "$_ha_d/repo" auto-format.sh "$(_ha_fp "$_ha_d/repo/src/a.ts")" >/dev/null; _ha_one af-formatted auto-format formatted

# ── block-dangerous-bash (PreToolUse[Bash]) — 동작은 그대로, 기록만 ──
_ha_cmd() { python3 -c 'import json,sys; print(json.dumps({"tool_input":{"command":sys.argv[1]}}))' "$1"; }
_ha_c=$(_ha_run bd-deny "$_ha_d/plain" block-dangerous-bash.sh "$(_ha_cmd 'rm -rf /')"); _ha_one bd-deny block-dangerous-bash blocked
_ha_code "$_ha_c" 2 "block-dangerous-bash deny"
grep -q '차단됨' "$_ha_d/bd-deny.out" && ok "block-dangerous-bash deny — 차단 메시지 그대로" || bad "block-dangerous-bash deny" "메시지 없음"
_ha_c=$(_ha_run bd-ask "$_ha_d/plain" block-dangerous-bash.sh "$(_ha_cmd 'gh pr merge 1 --squash')"); _ha_one bd-ask block-dangerous-bash ask
_ha_code "$_ha_c" 0 "block-dangerous-bash ask"   # JSON 판정(ask · deny)은 exit 0 일 때만 읽힌다
grep -q '"permissionDecision":"ask"' "$_ha_d/bd-ask.out" && ok "block-dangerous-bash ask — 확인 요청 그대로" || bad "block-dangerous-bash ask" "ask 출력 없음"

# ── tdd-guard (PreToolUse[Write|Edit]) ──
_ha_tw() { python3 -c 'import json,sys; print(json.dumps({"tool_input":{"file_path":sys.argv[1],"content":"function f() {}"}}))' "$1"; }
_ha_cfg '{"tdd":{"enabled":true,"include":["src/*"]}}'
_ha_c=$(_ha_run tg-blocked "$_ha_d/repo" tdd-guard.sh "$(_ha_tw "$_ha_d/repo/src/c.ts")"); _ha_one tg-blocked tdd-guard blocked
_ha_code "$_ha_c" 0 "tdd-guard blocked"
grep -q '"permissionDecision": "deny"' "$_ha_d/tg-blocked.out" && ok "tdd-guard blocked — deny 출력 그대로" || bad "tdd-guard blocked" "[$(cat "$_ha_d/tg-blocked.out")]"
_ha_cfg '{}'

# ── prod-db-check (SessionStart) ──
_ha_cfg '{"guard":{"prodDb":{"from":["spring:nope"]}}}'
_ha_run pc-warn "$_ha_d/repo" prod-db-check.sh '{}' >/dev/null; _ha_one pc-warn prod-db-check warn
_ha_cfg '{}'

# ── cadence-reminder (SessionStart) ──
seq 90 > "$_ha_d/repo/CLAUDE.md"   # 비대 축(80줄 초과)
_ha_run cr-warn "$_ha_d/repo" cadence-reminder.sh '{}' >/dev/null; _ha_one cr-warn cadence-reminder warn
rm -f "$_ha_d/repo/CLAUDE.md"

# ── weekly-readiness-check (SessionStart) ──
mkdir -p "$_ha_d/repo/.claude/reports/2026-01-01" "$_ha_d/repo/.claude/reports/2026-01-02"
echo '{"total":80,"categories":{"a":{"name":"A","score":10}}}' > "$_ha_d/repo/.claude/reports/2026-01-01/ai-readiness-score.json"
echo '{"total":70,"categories":{"a":{"name":"A","score":5}}}' > "$_ha_d/repo/.claude/reports/2026-01-02/ai-readiness-score.json"
_ha_run wr-warn "$_ha_d/repo" weekly-readiness-check.sh '{}' >/dev/null; _ha_one wr-warn weekly-readiness-check warn
rm -rf "$_ha_d/repo/.claude/reports"

# ── conductor-context (SessionStart) ──
printf '{"seat":"%s","repos":[]}' "$_ha_d/nocfg" > "$_ha_d/conductor.json"
HA_ENV="CLAUDE_CONDUCTOR_CONFIG=$_ha_d/conductor.json" _ha_run cc-shown "$_ha_d/nocfg" conductor-context.sh '{}' >/dev/null; _ha_one cc-shown conductor-context shown
grep -q '지휘 현황' "$_ha_d/cc-shown.out" && ok "conductor-context shown — 현황 출력 그대로" || bad "conductor-context shown" "[$(cat "$_ha_d/cc-shown.out")]"

# ── hypothesis-gate (UserPromptSubmit) — 원장 쓰기 실패를 한 줄로(B-11) ──
printf '{"seat":"%s","repos":[]}' "$_ha_d/repo" > "$_ha_d/seat.json"   # 판정 기록 훅은 지휘 자리에서만 켜진다(ADR-028 결정 6)
_ha_ge="CLAUDE_HYPOTHESIS_LEDGER=$_ha_d/ledger.jsonl CLAUDE_HYPOTHESIS_GATE_CONFIG=$_ha_d/gate.json CLAUDE_CONDUCTOR_CONFIG=$_ha_d/seat.json"
mkdir -p "$_ha_d/repo/phases/t"; echo '{"steps":[{"step":1,"status":"pending"}]}' > "$_ha_d/repo/phases/t/index.json"
printf '{"threshold": 3}' > "$_ha_d/gate.json"
for _ha_i in 1 2 3; do
  printf '{"ts":"h%s","repo":"repo","task":"t","gate":"api","area":"BE","hyp":false,"rec":true,"acc":true,"why":false,"rebut":false,"skip":false}\n' "$_ha_i" >> "$_ha_d/ledger.jsonl"
done
HA_ENV="$_ha_ge" _ha_run hg-on "$_ha_d/repo" hypothesis-gate.sh '{"prompt":"x"}' >/dev/null; _ha_one hg-on hypothesis-gate on
rm -rf "$_ha_d/repo/phases"
# 기록 폴더가 없어도 훅 stderr 는 비어 있다(리다이렉트 실패를 숨긴다) — 안전 훅 deny 사유 뒤에 오류가 붙지 않게
_ha_e=$(cd "$_ha_d/repo" && printf '{"tool_input":{"command":"git status"}}' | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_d/nodir/x/log.tsv" bash "$HOOKS/block-dangerous-bash.sh" 2>&1 >/dev/null)
[ -z "$_ha_e" ] && ok "기록 폴더 없음 — stderr 비어 있음" || bad "기록 폴더 없음" "stderr: $_ha_e"
# 돌려 쓰기(ADR-018 B-4): 상한을 넘은 기록은 쓰기 전에 .1 로 옮기고 새 파일에 한 줄, .1 은 하나만 남는다
_ha_rot="$_ha_d/rot.tsv"; printf 'old1\nold2\n' > "$_ha_rot"; printf 'older\n' > "$_ha_rot.1"
(cd "$_ha_d/repo" && printf '{"tool_input":{"command":"git status"}}' | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_rot" CLAUDE_HARNESS_HOOK_LOG_MAX=5 bash "$HOOKS/block-dangerous-bash.sh" >/dev/null 2>&1)
[ "$(cat "$_ha_rot.1")" = "$(printf 'old1\nold2')" ] && [ "$(awk 'END{print NR}' "$_ha_rot")" = 1 ] && grep -q $'\tblock-dangerous-bash\t' "$_ha_rot" \
  && ok "기록 돌려 쓰기 — 상한 넘으면 .1 로 옮기고 새 파일에 한 줄" || bad "기록 돌려 쓰기" "[.1=$(tr '\n' ' ' < "$_ha_rot.1")] [새=$(tr '\n' ' ' < "$_ha_rot")]"
(cd "$_ha_d/repo" && printf '{"tool_input":{"command":"git status"}}' | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_rot" bash "$HOOKS/block-dangerous-bash.sh" >/dev/null 2>&1)
[ "$(awk 'END{print NR}' "$_ha_rot")" = 2 ] && ok "기록 돌려 쓰기 — 상한 아래면 덧붙인다(기본 상한)" || bad "기록 덧붙이기" "[$(tr '\n' ' ' < "$_ha_rot")]"
_ha_sz=$(wc -c < "$_ha_rot" | tr -d ' ')   # 상한과 정확히 같은 크기면 넘은 것이 아니다 — 덧붙인다
(cd "$_ha_d/repo" && printf '{"tool_input":{"command":"git status"}}' | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_rot" CLAUDE_HARNESS_HOOK_LOG_MAX="$_ha_sz" bash "$HOOKS/block-dangerous-bash.sh" >/dev/null 2>&1)
[ "$(awk 'END{print NR}' "$_ha_rot")" = 3 ] && ok "기록 돌려 쓰기 — 상한과 같은 크기면 덧붙인다" || bad "기록 경계" "[$(tr '\n' ' ' < "$_ha_rot")]"
# 잠금(<기록>.lock): 다른 훅이 잡고 있으면 이번에는 돌려 쓰지 않고 덧붙인다. 1분 넘은 낡은 잠금은 치우고 돌려 쓴다
_ha_lk="$_ha_d/lk.tsv"; printf 'a\nb\n' > "$_ha_lk"; mkdir "$_ha_lk.lock"
_ha_lkrun() { (cd "$_ha_d/repo" && printf '{"tool_input":{"command":"git status"}}' | env HOME="$_ha_d/home" CLAUDE_HARNESS_HOOK_LOG="$_ha_lk" CLAUDE_HARNESS_HOOK_LOG_MAX=1 bash "$HOOKS/block-dangerous-bash.sh" >/dev/null 2>&1); }
_ha_lkrun
[ "$(awk 'END{print NR}' "$_ha_lk")" = 3 ] && [ ! -e "$_ha_lk.1" ] && ok "기록 돌려 쓰기 — 잠금이 잡혀 있으면 건너뛰고 덧붙인다" || bad "잠금 잡힘" "[$(tr '\n' ' ' < "$_ha_lk")] .1=$([ -e "$_ha_lk.1" ] && echo 있음)"
python3 -c 'import os,sys,time; t=time.time()-300; os.utime(sys.argv[1],(t,t))' "$_ha_lk.lock"
_ha_lkrun
[ "$(awk 'END{print NR}' "$_ha_lk.1")" = 3 ] && [ "$(awk 'END{print NR}' "$_ha_lk")" = 1 ] && [ ! -e "$_ha_lk.lock" ] \
  && ok "기록 돌려 쓰기 — 낡은 잠금(5분)은 치우고 돌려 쓴다" || bad "낡은 잠금" "lock=$([ -e "$_ha_lk.lock" ] && echo 남음) [$(tr '\n' ' ' < "$_ha_lk")]"
# 집계(scripts/hook-usage.sh)는 돌려 쓴 .1 도 읽는다
printf '%s\trepo\thookA\tpass\t\t\n' "$(date +%Y-%m-%dT%H:%M:%S)" > "$_ha_d/use.tsv.1"
printf '%s\trepo\thookB\tpass\t\t\n' "$(date +%Y-%m-%dT%H:%M:%S)" > "$_ha_d/use.tsv"
_ha_u=$(CLAUDE_HARNESS_HOOK_LOG="$_ha_d/use.tsv" bash "$ROOT/scripts/hook-usage.sh" 1 2>&1)
printf '%s' "$_ha_u" | grep -q '^hookA ' && printf '%s' "$_ha_u" | grep -q '^hookB ' && ok "hook-usage.sh — .1 과 본 파일을 같이 센다" || bad "hook-usage .1" "[$_ha_u]"
rm -rf "$_ha_d"
