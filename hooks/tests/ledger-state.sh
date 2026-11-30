# 원장 읽기(ledger.py state · pending-hits · pending-gates) — AC3·AC5·AC6·AC13·AC16·AC17(CLI). test.sh 가 source 한다.
printf '\n[ledger-state] state · pending-hits · pending-gates\n'
LS="$HOOKS/lib/ledger.py"
LSD="$TMP/ls"; rm -rf "$LSD"; mkdir -p "$LSD"
LSL="$LSD/ledger.jsonl"
export CLAUDE_HYPOTHESIS_LEDGER="$LSL"
export CLAUDE_HYPOTHESIS_GATE_CONFIG="$LSD/gate.json"
LSN=0
# 맡김 줄 하나: lse <repo> <task|null> <gate|null> <rec> <acc> <why> [hyp] [rebut]  — ts 는 t1,t2,.. 순서
lse() {
  LSN=$((LSN+1))
  local task gate
  [ "$2" = "null" ] && task=null || task="\"$2\""
  [ "$3" = "null" ] && gate=null || gate="\"$3\""
  printf '{"ts":"t%s","repo":"%s","task":%s,"gate":%s,"area":"BE","hyp":%s,"rec":%s,"acc":%s,"why":%s,"rebut":%s,"skip":false}\n' \
    "$LSN" "$1" "$task" "$gate" "${7:-false}" "$4" "$5" "$6" "${8:-false}" >> "$LSL"
}
lsreset() { rm -f "$LSL"; LSN=0; }
lscfg() { printf '{"threshold": %s}' "$1" > "$CLAUDE_HYPOTHESIS_GATE_CONFIG"; }
lsstate() { python3 "$LS" state "${1:-r}" "${2:-t}" 2>/dev/null; }
# 이유 없는 수락 줄 n 개
lsblind() { local i; for i in $(seq "$1"); do lse "${2:-r}" "${3:-t}" api true true false; done; }
lscheck() { # $1=이름 $2=기대 $3=실제
  [ "$2" = "$3" ] && ok "$1" || bad "$1" "기대=[$2] 실제=[$3]"
}

# 읽기 전용: state 는 원장을 바꾸지 않고 상태 파일도 만들지 않는다 (ADR-004)
lsreset; lscfg 2; lsblind 3
before=$(cat "$LSL"; ls "$LSD" | sort)
python3 "$LS" state r t >/dev/null 2>&1; python3 "$LS" pending-hits r t >/dev/null 2>&1; python3 "$LS" pending-gates r t >/dev/null 2>&1
after=$(cat "$LSL"; ls "$LSD" | sort)
[ "$before" = "$after" ] && ok "읽기 서브커맨드는 원장을 쓰지 않고 새 파일도 만들지 않음" || bad "읽기 전용" "원장·폴더가 바뀜"

# AC3 연속 값 — 기준 3 에 닿으면 on
lsreset; lscfg 3; lsblind 2
lsblind 1
lscheck "AC3 3건째 닿음 → on" on "$(lsstate)"

# AC5 꺼짐 조건
lsreset; lscfg 2; lsblind 2; lse r t api false false false true; lse r t api false false false false true
lscheck "AC5 hyp → rebut 순서로 모이면 off" off "$(lsstate)"

# AC6 설정 없음 → off
lsreset; lsblind 10; rm -f "$CLAUDE_HYPOTHESIS_GATE_CONFIG"
lscheck "AC6 설정 파일 없음 → off(줄이 많아도)" off "$(lsstate)"

# AC16 보정 줄
lsreset; lscfg 3; lsblind 2; lse r t null true true false
printf '{"ref":"t3","gate":"api","by":"finn"}\n' >> "$LSL"
lscheck "AC16 null → 값 보정: 연속에 합류(2 + 보정 1 = 3 → on)" on "$(lsstate)"

# AC13 pending-hits
lsreset
lse r t api true true false true    # t1 hyp
lse r t api true true false false   # t2 hyp 아님
lse r t api true true false true    # t3 hyp
lse r other api true true false true  # t4 다른 작업
lse r2 t api true true false true   # t5 다른 repo
printf '{"ref":"t1","hit":"right","by":"model"}\n' >> "$LSL"
lscheck "AC13 pending-hits: hyp 참 · 유효한 적중 없는 줄만, 같은 (repo, task) 만" "t3" "$(python3 "$LS" pending-hits r t 2>/dev/null)"

# pending-gates (AC17 의 CLI 쪽)
lsreset
lse r t null true true false   # t1 null
lse r t api true true false    # t2
lse r t null true true false   # t3 null
lse r other null true true false  # t4 다른 작업
printf '{"ref":"t1","gate":"api","by":"finn"}\n' >> "$LSL"
lscheck "AC17 pending-gates: 유효한 gate 가 null 인 줄만(보정된 t1 은 제외)" "t3" "$(python3 "$LS" pending-gates r t 2>/dev/null)"

lsreset; rm -f "$CLAUDE_HYPOTHESIS_GATE_CONFIG"; unset CLAUDE_HYPOTHESIS_GATE_CONFIG
