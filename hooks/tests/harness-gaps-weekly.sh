# harness-gaps weekly.sh — PRD AC1·AC10·AC11·AC12·AC13. test.sh 가 source 한다.
printf '\n[harness-gaps-weekly] weekly.sh\n'
WK="$HOOKS/../skills/harness-gaps/scripts/weekly.sh"
WPROMPT="$HOOKS/../skills/harness-gaps/references/weekly-prompt.md"
TOW="$TMP/tow"
rm -rf "$TOW"; mkdir -p "$TOW/tmp"
export CLAUDE_HARNESS_GAPS_CONFIG="$TOW/harness-gaps.json"
export CLAUDE_HARNESS_GAPS_PROJECTS="$TOW/projects"
export HARNESS_GAPS_NOW="2026-11-23T12:00:00+09:00"
export HARNESS_GAPS_CLAUDE="$TOW/fake-claude"

# 가짜 claude — 인자(한 줄에 [값])와 stdin 을 남기고, reply 파일 내용을 내고 rc 파일 값으로 끝난다
cat > "$TOW/fake-claude" <<EOF
#!/bin/sh
: > "$TOW/args"
for a in "\$@"; do printf '[%s]\n' "\$a" >> "$TOW/args"; done
cat > "$TOW/stdin"
cat "$TOW/reply"
exit \$(cat "$TOW/rc" 2>/dev/null || echo 0)
EOF
chmod +x "$TOW/fake-claude"
tow_reset() { rm -f "$TOW/args" "$TOW/stdin"; echo 0 > "$TOW/rc"; }

# 픽스처: git 레포 2개 · 대화 기록(두 레포) · 가짜 원장
gq() { git -c user.email=t@t -c user.name=t "$@" >/dev/null 2>&1; }
mkdir -p "$TOW/repoA" "$TOW/repoB"
(cd "$TOW/repoA" && gq init -q && gq commit -q --allow-empty -m init)
(cd "$TOW/repoB" && gq init -q && gq commit -q --allow-empty -m init)
mkdir -p "$TOW/projects/p1"
python3 - "$TOW" > "$TOW/projects/p1/s.jsonl" <<'PY'
import json, sys
t = sys.argv[1]
for cwd, ts, text in [(t + "/repoA", "2026-11-20T01:00:00Z", "주간재료A말"), (t + "/repoB", "2026-11-21T01:00:00Z", "주간재료B말")]:
    print(json.dumps({"type": "user", "cwd": cwd, "timestamp": ts, "message": {"content": text}}, ensure_ascii=False))
PY

mkdir -p "$TOW/vault/.obsidian" "$TOW/vault/ledger"
LEDW="$TOW/vault/ledger/index.md"
MONW="$TOW/vault/ledger/2026-11.md"
cat > "$LEDW" <<'EOF'
# 원장

| ID | 패턴 | 유형 | 대상 | 프로젝트 | 횟수 | 처음 | 마지막 | 방향 | 상태 | 연결 |
|---|---|---|---|---|---|---|---|---|---|---|
| F-002 | 옛 패턴 | 재지시 | 레포(x) | ⚠️ | 1 | 2026-10-01 | 2026-10-01 | direct | 열림 | [[2026-10]] |

끝.
EOF

CANDJ='[{"pattern": "주간 후보 패턴", "kind": "재지시", "repos": ["repoA", "repoB"], "count": 2, "first": "2026-11-20", "last": "2026-11-21", "direction": "direct", "evidence": ["repoA 2026-11-20 세션", "repoB 2026-11-21 세션"]}]'
tow_reply() { # $1 = result 문자열(모델 출력)  $2 = is_error(true|false)
  python3 -c 'import json,sys; print(json.dumps({"type": "result", "is_error": sys.argv[2] == "true", "result": sys.argv[1]}, ensure_ascii=False))' "$1" "${2:-false}" > "$TOW/reply"
}
LASTRE='^harness-gaps weekly: 후보 [0-9]+ · 쓴 행 [0-9]+ · 소요 [0-9]+s$'

# ── AC1 설정 없음 → claude 안 부름 · '원장 설정 없음' · exit 0 ──
rm -f "$CLAUDE_HARNESS_GAPS_CONFIG"; tow_reset; tow_reply "$CANDJ"
out=$(TMPDIR="$TOW/tmp" bash "$WK" 2>&1); code=$?
[ "$code" = "0" ] && printf '%s' "$out" | grep -q '원장 설정 없음' && [ ! -e "$TOW/args" ] \
  && ok "weekly: 설정 없음 → 가짜 claude 안 불림 · '원장 설정 없음' · exit 0(AC1)" || bad "설정 없음" "exit=$code out=[$out]"

printf '{"ledger": "%s"}' "$LEDW" > "$CLAUDE_HARNESS_GAPS_CONFIG"

# ── 정상 결과 → 원장에 후보 행 ──
tow_reset; tow_reply "$CANDJ"
out=$(TMPDIR="$TOW/tmp" bash "$WK" 2>"$TOW/err"); code=$?
[ "$code" = "0" ] && grep -q '^| F-003 | 주간 후보 패턴 | 재지시 | 레포(repoA, repoB) |' "$LEDW" && grep -F '| F-003 |' "$LEDW" | grep -qF '| 후보 |' \
  && ok "weekly: 정상 결과 → 원장에 F-003 후보 행" || bad "정상 결과" "exit=$code out=[$out] err=$(cat "$TOW/err")"

# ── AC11 인자 ──
[ -f "$TOW/args" ] && grep -qx '\[-p\]' "$TOW/args" && grep -A1 -x '\[--tools\]' "$TOW/args" | sed -n 2p | grep -qx '\[\]' \
  && grep -qx '\[--no-session-persistence\]' "$TOW/args" && grep -A1 -x '\[--output-format\]' "$TOW/args" | sed -n 2p | grep -qx '\[json\]' \
  && ok "weekly: claude -p --tools \"\" --no-session-persistence --output-format json(AC11)" || bad "인자" "$(cat "$TOW/args" 2>/dev/null)"

# ── stdin = 지시문 + 재료 ──
python3 -c '
import sys
s = open(sys.argv[1], encoding="utf-8").read(); p = open(sys.argv[2], encoding="utf-8").read().strip()
assert p and p in s, "지시문 없음"
assert "주간재료A말" in s and "주간재료B말" in s and "\"repos\"" in s, "재료 없음"
' "$TOW/stdin" "$WPROMPT" 2>/dev/null && ok "weekly: stdin 에 지시문과 재료 JSON" || bad "stdin" "$(head -c 300 "$TOW/stdin" 2>/dev/null)"

# ── 임시 폴더 정리 ──
[ -z "$(ls -A "$TOW/tmp" 2>/dev/null)" ] && ok "weekly: 재료 · 결과 임시 파일을 지움" || bad "임시 파일 남음" "$(ls -A "$TOW/tmp")"

# ── F-004 를 먼저 쓴다(아래 dry-run 이 F-005 를 기대한다) ──
cp "$LEDW" "$TOW/led1"; tow_reset
tow_reply "$(printf '후보는 아래와 같다.\n```json\n%s\n```\n' "$(printf '%s' "$CANDJ" | sed 's/주간 후보 패턴/펜스 후보 패턴/')")"
out=$(TMPDIR="$TOW/tmp" bash "$WK" 2>"$TOW/err"); code=$?

# ── 아래 두 테스트가 비교할 원장 ──
cp "$LEDW" "$TOW/led2"

# ── AC12 실패 결과 → exit 1 · 원장 무변경 ──
tow_fail() { # $1=이름
  out=$(TMPDIR="$TOW/tmp" bash "$WK" 2>&1); code=$?
  [ "$code" = "1" ] && cmp -s "$LEDW" "$TOW/led2" && ! printf '%s' "$out" | grep -q Traceback \
    && ok "weekly: $1 → exit 1 · 원장 무변경(AC12)" || bad "$1" "exit=$code out=[$out]"
}
tow_reset; tow_reply "$CANDJ"; echo 3 > "$TOW/rc"; tow_fail "claude 비0 종료"

# ── AC10 --dry-run → 원장 · 월별 무변경, 행은 stdout ──
cp "$MONW" "$TOW/mon2" 2>/dev/null; tow_reset; tow_reply "$CANDJ"
out=$(TMPDIR="$TOW/tmp" bash "$WK" --dry-run 2>&1); code=$?
[ "$code" = "0" ] && cmp -s "$LEDW" "$TOW/led2" && cmp -s "$MONW" "$TOW/mon2" && printf '%s' "$out" | grep -q '| F-005 | 주간 후보 패턴 |' \
  && printf '%s\n' "$out" | tail -n1 | grep -Eq "$LASTRE" \
  && ok "weekly --dry-run: 원장 · 월별 무변경 · 쓸 행을 stdout(AC10)" || bad "dry-run" "exit=$code out=[$out]"

# ── AC13 공개 레포: 원장 경로 · 볼트 폴더 이름 하드코딩 0 ──
P1="1_My""Brain"; P2="brain/""friction"
hits=$(grep -rIlE "$P1|$P2" "$HOOKS/../skills/harness-gaps" "$TDIR"/tests/harness-gaps-*.sh 2>/dev/null)
[ -z "$hits" ] && ok "AC13: skills/harness-gaps · tests 에 볼트 경로 grep 0" || bad "AC13 하드코딩" "$hits"

rm -f "$CLAUDE_HARNESS_GAPS_CONFIG"
unset CLAUDE_HARNESS_GAPS_CONFIG CLAUDE_HARNESS_GAPS_PROJECTS HARNESS_GAPS_NOW HARNESS_GAPS_CLAUDE
