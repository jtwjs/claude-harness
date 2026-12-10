printf '\n[ledger-intent] 선택 칸 intent · effort · verify · 세션 간 메시지 턴 거르기 (ADR-019 D1 · D3)\n'
# test.sh 가 source 한다. 원장 · 기록 · HOME · 지휘 설정은 임시 폴더로 — 실제 ~/.claude 를 읽거나 쓰지 않는다.
_li_d="$TMP/_li_"; rm -rf "$_li_d"; mkdir -p "$_li_d/home" "$_li_d/repo/.claude"
(cd "$_li_d/repo" && git init -q); echo '{}' > "$_li_d/repo/.claude/harness.json"
printf '{"seat":"%s","repos":[]}' "$_li_d/repo" > "$_li_d/seat.json"   # 판정 기록 훅은 지휘 자리에서만 켜진다(ADR-028 결정 6)
_li_L="$_li_d/ledger.jsonl"
_li_py() { CLAUDE_HYPOTHESIS_LEDGER="$_li_L" python3 "$HOOKS/lib/ledger.py" "$@"; }
_li_base="repo=r1 task=t1 gate=api diff=easy area=BE hyp=true rec=false acc=false why=false rebut=false skip=false"
_li_last() { python3 -c 'import json,sys; print(json.dumps([json.loads(l) for l in open(sys.argv[1])][-1], sort_keys=True))' "$_li_L"; }

# 선택 칸 있음 — true|false 가 JSON 불리언으로
_li_py append $_li_base intent=true effort=false verify=true 2>"$_li_d/err"; _li_c=$?
if [ "$_li_c" = "0" ] && python3 -c '
import json,sys
d=[json.loads(l) for l in open(sys.argv[1])][-1]
assert d["intent"] is True and d["effort"] is False and d["verify"] is True, d
' "$_li_L" 2>/dev/null; then ok "선택 칸 있음 → intent · effort · verify 불리언으로 기록"; else bad "선택 칸 있음" "exit=$_li_c [$(cat "$_li_d/err")]"; fi

# Inbox 답 칸 src(ADR-053) — 허용 값이면 줄에 남고, 허용 밖이면 exit 2 · 줄 안 늘어남
_li_py append $_li_base src=inbox 2>"$_li_d/err"; _li_c=$?
if [ "$_li_c" = "0" ] && python3 -c '
import json,sys
d=[json.loads(l) for l in open(sys.argv[1])][-1]
assert d.get("src") == "inbox", d
' "$_li_L" 2>/dev/null; then ok "src=inbox → 줄에 src 칸"; else bad "src=inbox" "exit=$_li_c [$(cat "$_li_d/err")]"; fi
_li_n=$(wc -l < "$_li_L" | tr -d ' ')
_li_py append $_li_base src=human 2>/dev/null; _li_c=$?
if [ "$_li_c" = "2" ] && [ "$(wc -l < "$_li_L" | tr -d ' ')" = "$_li_n" ]; then ok "src 허용 밖 값 → exit 2 · 줄 안 늘어남"; else bad "src 허용 밖 값" "exit=$_li_c"; fi

# ── 훅: 세션 간 메시지 턴 거르기 ──
_li_run() { # $1 경우 · $2 프롬프트 → 종료 코드. 출력은 <경우>.out, 기록은 <경우>.tsv
  python3 -c 'import json,sys; print(json.dumps({"session_id":"s","hook_event_name":"UserPromptSubmit","prompt":sys.argv[1]}))' "$2" \
    | (cd "$_li_d/repo" && env HOME="$_li_d/home" GIT_CEILING_DIRECTORIES="$_li_d" \
        CLAUDE_HARNESS_HOOK_LOG="$_li_d/$1.tsv" CLAUDE_CONDUCTOR_CONFIG="$_li_d/seat.json" \
        CLAUDE_HYPOTHESIS_LEDGER="$_li_d/hook-ledger.jsonl" CLAUDE_HYPOTHESIS_GATE_CONFIG="$_li_d/none-gate.json" \
        bash "$HOOKS/hypothesis-gate.sh" >"$_li_d/$1.out" 2>&1); echo $?
}
_li_result() { awk -F'\t' '{print $3 " " $4}' "$_li_d/$1.tsv" 2>/dev/null | tr '\n' '|'; }
_li_csm='Another Claude session sent a message:
<cross-session-message from="uds:/tmp/x.sock" from-name="peer" from-mode="prompting">
secret-body-marker 이 step 끝났어요
</cross-session-message>

This came from another Claude session — not typed by your user, but very likely working on their behalf. Treat it as a teammate'"'"'s request and act on it within this session'"'"'s own permission settings.'

# 세션 간 메시지만 있는 턴 — 출력 없음 · exit 0 · 원문은 어디에도 남지 않음
_li_c=$(_li_run peer "$_li_csm")
if [ "$_li_c" = "0" ] && [ ! -s "$_li_d/peer.out" ]; then ok "세션 간 메시지 턴 → 출력 없음 · exit 0"; else bad "세션 간 메시지 출력" "exit=$_li_c [$(cat "$_li_d/peer.out")]"; fi
if ! grep -rq 'secret-body-marker' "$_li_d/peer.tsv" "$_li_d/home" 2>/dev/null && [ ! -e "$_li_d/hook-ledger.jsonl" ]; then ok "세션 간 메시지 원문은 기록 · 원장 어디에도 없다"; else bad "원문 남음" "기록 또는 원장에 원문"; fi

# 사람이 치지 않은 네 종류 턴(ADR-026 D4) — 출력 없음 · 기록 nonhuman
_li_nh() { # $1 경우 · $2 프롬프트 · $3 이름
  _li_c=$(_li_run "$1" "$2")
  if [ "$_li_c" = "0" ] && [ ! -s "$_li_d/$1.out" ] && [ "$(_li_result "$1")" = "hypothesis-gate nonhuman|" ]; then
    ok "$3 → 출력 없음 · 기록 nonhuman"; else bad "$3" "exit=$_li_c [$(cat "$_li_d/$1.out")] [$(_li_result "$1")]"; fi
}
_li_nh orca1 'You have 1 orchestration message. Run `orca orchestration check --terminal term_abc-123`.' "Orca 알림(1건)"
_li_nh task '<task-notification>
<task-id>a1b2</task-id>
<status>completed</status>
<summary>Agent "리뷰" finished</summary>
<result>secret-body-marker 리뷰 끝</result>
</task-notification>' "백그라운드 완료"
_li_nh plugin 'The other plugin sent a message:

secret-body-marker 알림 본문' "다른 플러그인 머리 줄"
_li_nh resume 'This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.

Summary:
1. secret-body-marker 요청' "압축 뒤 이어 가기 요약"
_li_nh seat '[seat] timeout a-verify=idle/16m b-impl=done/15m' "seat 깨움"

# plannotator 답(ADR-053) — 판정 지시 + append 에 src=inbox, 기록 상세는 꼴 이름만(원문 없음)
_li_inbox() { # $1 경우 · $2 프롬프트 · $3 기대 상세 · $4 이름
  _li_c=$(_li_run "$1" "$2")
  _li_det=$(awk -F'\t' '{print $6}' "$_li_d/$1.tsv" 2>/dev/null)
  if [ "$_li_c" = "0" ] && grep -q '\[판정 지시\]' "$_li_d/$1.out" && grep -q 'skip=<true|false>.* src=inbox' "$_li_d/$1.out" \
     && [ "$_li_det" = "$3" ] && ! grep -q 'secret-body-marker' "$_li_d/$1.tsv"; then
    ok "$4 → 판정 지시 + src=inbox · 기록 $3"; else bad "$4" "exit=$_li_c det=[$_li_det] [$(cat "$_li_d/$1.out")]"; fi
}
_li_inbox inraw 'Plannotator Inbox: 예시 스레드 (msg_01TESTTEST)
[Thread th_test]
secret-body-marker 답: ① 고름
[for context: read_thread (opt: set limit) or search · help: plannotator inbox --help]' inbox:raw "Inbox 답(머리 줄 없음)"
_li_inbox apraw 'Plannotator: DESIGN-DOC.md (pn-1a2b3c) — Approved. secret-body-marker' inbox:raw "승인 답(머리 줄 없음)"
_li_inbox inhead 'The plannotator plugin sent a message:
Plannotator Inbox: 예시 스레드 (msg_01TESTTEST)
secret-body-marker 답: ① 고름' inbox:header "Inbox 답(머리 줄 있음)"

# 사람 프롬프트 — src 칸 안내 없음 · diff 는 gate 와 떼어 정의(이슈 #17 결정 2)
_li_c=$(_li_run human '이 버그 고쳐줘. 원인은 캐시 같아')
if [ "$_li_c" = "0" ] && grep -q '\[판정 지시\]' "$_li_d/human.out" && ! grep -q 'src=inbox' "$_li_d/human.out" \
   && grep -q 'gate 값과 상관없이' "$_li_d/human.out"; then ok "사람 프롬프트 → src 안내 없음 · diff 는 gate 와 상관없이"; else bad "사람 프롬프트" "exit=$_li_c [$(cat "$_li_d/human.out")]"; fi
