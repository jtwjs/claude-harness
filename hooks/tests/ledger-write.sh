# 원장 쓰기(ledger.py append · hit · gate-fix) — AC8·AC9·AC12·AC15. test.sh 가 source 한다.
printf '\n[ledger-write] append · hit · gate-fix\n'
LW="$HOOKS/lib/ledger.py"
LWL="$TMP/lw/ledger.jsonl"
export CLAUDE_HYPOTHESIS_LEDGER="$LWL"
rm -rf "$TMP/lw"
GOOD="repo=r1 task=t1 gate=schema diff=easy area=BE hyp=true rec=true acc=true why=false rebut=false skip=false"

# append: 파일·폴더가 없으면 만들고 끝에 한 줄
python3 "$LW" append $GOOD 2>"$TMP/lw.err"; code=$?
[ "$code" = "0" ] && [ "$(wc -l < "$LWL" 2>/dev/null | tr -d ' ')" = "1" ] && ok "append: 폴더·파일 만들고 한 줄 추가" || bad "append 기본" "exit=$code"
TS1=$(python3 -c 'import json,sys; print(json.loads(open(sys.argv[1]).readline())["ts"])' "$LWL" 2>/dev/null)

# 둘째 줄 — 아래 gate-fix 가 가리킨다
python3 "$LW" append repo=r1 task=null gate=null diff=easy area=unknown hyp=false rec=false acc=false why=false rebut=false skip=false 2>/dev/null; code=$?

# 거부 — 줄 수가 늘지 않고 exit 비0 · stderr 한 줄
lw_reject() { # $1=이름  나머지=인자
  local name="$1"; shift
  local before after err code
  before=$(wc -l < "$LWL" | tr -d ' ')
  err=$(python3 "$LW" "$@" 2>&1 >/dev/null); code=$?
  after=$(wc -l < "$LWL" | tr -d ' ')
  if [ "$code" != "0" ] && [ "$before" = "$after" ] && [ -n "$err" ] && [ "$(printf '%s\n' "$err" | wc -l | tr -d ' ')" = "1" ]; then ok "거부: $name"; else bad "거부 실패: $name" "exit=$code before=$before after=$after err=[$err]"; fi
}
lw_reject "허용 밖 area" append repo=r1 task=t1 gate=api diff=easy area=mobile hyp=true rec=true acc=true why=false rebut=false skip=false
lw_reject "허용 밖 칸(prompt 원문)" append $GOOD prompt=hello
lw_reject "repo 에 공백·경로 문자" append repo=a/b task=t1 gate=api diff=easy area=BE hyp=true rec=true acc=true why=false rebut=false skip=false

# hit
python3 "$LW" hit "$TS1" right model 2>/dev/null; code=$?
python3 -c '
import json,sys
l=[json.loads(x) for x in open(sys.argv[1])][-1]
assert l=={"ref":sys.argv[2],"hit":"right","by":"model"}, l
' "$LWL" "$TS1" 2>/dev/null && [ "$code" = "0" ] && ok "hit: {ref,hit,by} 한 줄 추가" || bad "hit" "exit=$code"
# 둘째 줄의 ts
TSF=$(python3 -c 'import json,sys; print([json.loads(l) for l in open(sys.argv[1]) if "ts" in l][1]["ts"])' "$LWL" 2>/dev/null)

# gate-fix
python3 "$LW" gate-fix "$TSF" api 2>/dev/null; code=$?
python3 -c '
import json,sys
l=[json.loads(x) for x in open(sys.argv[1])][-1]
assert l=={"ref":sys.argv[2],"gate":"api","by":"finn"}, l
' "$LWL" "$TSF" 2>/dev/null && [ "$code" = "0" ] && ok "gate-fix: {ref,gate,by:finn} 한 줄 추가" || bad "gate-fix" "exit=$code"

# 기존 줄 무변경
before_hash=$(cat "$LWL" | shasum | cut -d' ' -f1)
n=$(wc -l < "$LWL" | tr -d ' ')
python3 "$LW" hit "$TS1" partial finn 2>/dev/null
head -n "$n" "$LWL" | shasum | cut -d' ' -f1 | grep -qx "$before_hash" && ok "기존 줄은 그대로(끝에만 붙는다)" || bad "기존 줄 변경" "앞 ${n}줄이 달라짐"

# AC12: 쓸 수 없는 경로 — 비0 + stderr 한 줄
err=$(CLAUDE_HYPOTHESIS_LEDGER="/dev/null/x/ledger.jsonl" python3 "$LW" append $GOOD 2>&1 >/dev/null); code=$?
[ "$code" != "0" ] && [ -n "$err" ] && [ "$(printf '%s\n' "$err" | wc -l | tr -d ' ')" = "1" ] && ok "쓰기 실패: 비0 종료 + stderr 한 줄" || bad "쓰기 실패" "exit=$code err=[$err]"

# 사용자 원장은 건드리지 않는다
export CLAUDE_HYPOTHESIS_LEDGER="$LWL"
