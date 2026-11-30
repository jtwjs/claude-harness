# 가설 게이트 훅(plugins/claude-harness/hooks/hypothesis-gate.sh, UserPromptSubmit) — AC1·AC7. test.sh 가 source 한다.
printf '\n[gate-hook] UserPromptSubmit 훅 · 판정 지시 · 가설 요구\n'
GH="$HOOKS/hypothesis-gate.sh"
GHD="$TMP/gh"; rm -rf "$GHD"; mkdir -p "$GHD/repo1/.claude"
(cd "$GHD/repo1" && git init -q)
echo '{}' > "$GHD/repo1/.claude/harness.json"
# 지휘 자리에서만 켜진다(ADR-028 결정 6) — 판정 지시 단정은 repo1 을 지휘 자리로 두고 돈다. 끝에서 test.sh 값으로 되돌린다
printf '{"seat":"%s","repos":[]}' "$GHD/repo1" > "$GHD/seat1.json"
export CLAUDE_CONDUCTOR_CONFIG="$GHD/seat1.json"
GHL="$GHD/ledger.jsonl"
export CLAUDE_HYPOTHESIS_LEDGER="$GHL"
export CLAUDE_HYPOTHESIS_GATE_CONFIG="$GHD/gate.json"
ghrun() { (cd "$GHD/repo1" && printf '{"prompt":"x"}' | bash "$GH" 2>&1); }
ghblind() { # 이유 없는 수락 줄 n 개 (repo1, task null 아닌 t)
  local i
  for i in $(seq "$1"); do
    printf '{"ts":"g%s","repo":"repo1","task":"t","gate":"api","area":"BE","hyp":false,"rec":true,"acc":true,"why":false,"rebut":false,"skip":false}\n' "$i" >> "$GHL"
  done
}

# AC1: hooks.json 에 UserPromptSubmit 이 있고 이 훅을 부른다
if python3 - "$HOOKS/hooks.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))["hooks"]
cmds = [h["command"] for g in d.get("UserPromptSubmit", []) for h in g["hooks"]]
sys.exit(0 if any("hypothesis-gate.sh" in c for c in cmds) else 1)
PY
then ok "AC1 hooks.json 에 UserPromptSubmit → hypothesis-gate.sh"; else bad "AC1" "UserPromptSubmit 등록 없음"; fi

# 원장 없음·설정 없음: 판정 지시에 append 안내
rm -f "$GHL" "$CLAUDE_HYPOTHESIS_GATE_CONFIG"
out=$(ghrun); code=$?
if printf '%s' "$out" | grep -qE 'ledger.py"? append'; then ok "판정 지시에 ledger.py append 안내"; else bad "append 안내" "[$out]"; fi

# 이유 없는 수락 5줄 — 아래 AC7 on 이 쓴다
ghblind 5
# AC7 on: 기준 횟수에 닿으면 가설 요구 한 줄 + 판정 지시
printf '{"threshold": 3}' > "$CLAUDE_HYPOTHESIS_GATE_CONFIG"
out=$(ghrun); code=$?
n=$(printf '%s\n' "$out" | grep -c '\[가설 요구\]')
if [ "$code" = "0" ] && [ "$n" = "1" ] && printf '%s' "$out" | grep -q '\[판정 지시\]'; then ok "AC7 on 이면 가설 요구 한 줄(+판정 지시)"; else bad "AC7 on" "exit=$code n=$n out=[$out]"; fi

rm -f "$GHL"; printf '{"threshold": 1}' > "$CLAUDE_HYPOTHESIS_GATE_CONFIG"
# task: 활성 phase(미완료 step 이 있는 phases/*)가 있으면 그 이름
mkdir -p "$GHD/repo1/phases/p1"
printf '{"phase":"p1","steps":[{"step":1,"status":"completed"},{"step":2,"status":"pending"}]}' > "$GHD/repo1/phases/p1/index.json"
out=$(ghrun)
if printf '%s' "$out" | grep -q 'task=p1'; then ok "활성 phase 이름이 task 로 안내된다"; else bad "task=p1" "[$out]"; fi
unset CLAUDE_HYPOTHESIS_LEDGER CLAUDE_HYPOTHESIS_GATE_CONFIG
export CLAUDE_CONDUCTOR_CONFIG="$TMP/conductor.json"
