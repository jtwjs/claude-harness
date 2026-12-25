#!/usr/bin/env bash
# hypothesis-gate — UserPromptSubmit. 사람 프롬프트마다 판정 지시 한 줄을 모델 컨텍스트에 넣는다 (ADR-002).
#   집계가 읽는 세 칸(hyp · rec · acc)만 묻는다. 지휘 대화가 천천히 차게 하려는 것이다. 되묻기(ADR-001 · 005)는 뺐다 (ADR-083).
# 원장은 읽지도 쓰지도 않는다(쓰기는 모델 → ledger.py append). 어떤 실패에도 exit 0, 프롬프트를 막지 않는다.
# 지휘 자리(lib/conductor.py is-seat)에서만 돈다. 그 밖(하네스 레포 · 트랙 · 작업자 세션 포함) · git 밖은 무출력 exit 0(ADR-028 결정 6).
# 칸 의미 정본은 lib/ledger.py 머리 주석이다.
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit hypothesis-gate   # 끝나는 모든 경로에서 기록 한 줄 — off · ledgerfail · noseat · nonhuman
_in="$(cat 2>/dev/null)"   # 훅 입력(프롬프트 원문)은 세션 간 메시지 턴 판별에만 쓰고 어디에도 남기지 않는다
# 기록의 세션 칸에 쓸 session_id 만 HOOK_INPUT 에 옮긴다 — 프롬프트 글은 담지 않는다
hook_sid "$_in" 2>/dev/null && HOOK_INPUT="{\"session_id\":\"$HOOK_SID\"}"
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
# 지휘 자리가 아니면 조용히 빠진다 — 사람 프롬프트는 지휘로 온다(ADR-028 결정 6). 트랙 · 작업자 세션의 지시문 · 알림이
# 원장에 섞이지 않고, 그 세션들의 턴마다 붙던 append 호출도 사라진다. 원장 안내를 내지 않아 원장도 쌓이지 않는다
_top="$(git rev-parse --show-toplevel 2>/dev/null)"
python3 "$HERE/lib/conductor.py" is-seat "$PWD" >/dev/null 2>&1 || { REPO_ROOT="${_top:-$PWD}"; HOOK_RESULT=noseat; exit 0; }
# 사람이 친 게 아닌 턴(세션 간 메시지만 등)은 판정 지시를 내지 않는다. 판별은 lib/prompt_kind.py
printf '%s' "$_in" | python3 "$HERE/lib/prompt_kind.py" 2>/dev/null
_kind=$?   # 0 거름 · 3 plannotator 답(머리 줄 없음) · 4 plannotator 답(머리 줄 있음) · 그 밖 사람
if [ "$_kind" = 0 ]; then
  REPO_ROOT="${_top:-$PWD}"; HOOK_RESULT=nonhuman; exit 0
fi
unset _in
_inbox=""; _srcdet=""
if [ "$_kind" = 3 ]; then _inbox=" inbox"; _srcdet="inbox:raw"; fi
if [ "$_kind" = 4 ]; then _inbox=" inbox"; _srcdet="inbox:header"; fi

repo="${_top:-$PWD}"; repo="${repo##*/}"   # git 최상위 폴더 이름. ledger.py 가 받지 않는 글자가 있으면 unknown
printf '%s' "$repo" | LC_ALL=C grep -qE '^[A-Za-z0-9._-]{1,100}$' || repo=unknown
REPO_ROOT="$repo"   # 기록의 레포 칸

HOOK_RESULT=off   # 판정을 시켰다는 뜻. 되묻기가 있던 때의 낱말이지만, 앞뒤 기록을 같은 낱말로 세려고 그대로 둔다
HOOK_DETAIL="$_srcdet"   # 아래 원장 쓰기 실패 상세가 있으면 그쪽이 덮는다
# 원장 쓰기 실패를 미리 한 줄로 (ADR-018 B-11). append 는 모델이 나중에 부르므로 훅은 그 실패를 직접 못 본다 —
# 대신 안내하는 harness-judged 가 실패할 조건 세 가지를 본다: ① ledger.py 가 없다(옛 설치 캐시 폴더가 지워진 오래된 세션)
# ② 원장 파일 · 폴더에 쓸 수 없다. 경로 규칙은 lib/ledger.py ledger_path() 와 같다. ③ bin/harness-judged 가 실행 파일이 아니다. 판정 지시는 그대로 낸다.
LEDGER="${CLAUDE_HYPOTHESIS_LEDGER:-$HOME/.claude/hypothesis-ledger.jsonl}"
if [ ! -f "$HERE/lib/ledger.py" ]; then
  HOOK_RESULT=ledgerfail HOOK_DETAIL="ledger.py 없음 $HERE/lib"
elif [ ! -x "$HERE/../bin/harness-judged" ]; then
  HOOK_RESULT=ledgerfail HOOK_DETAIL="harness-judged 없음"
elif [ -e "$LEDGER" ]; then
  [ -f "$LEDGER" ] && [ -w "$LEDGER" ] || { HOOK_RESULT=ledgerfail HOOK_DETAIL="원장 쓰기 불가 $LEDGER"; }
else
  _p="$LEDGER"   # 있는 가장 가까운 상위 폴더에 쓸 수 있어야 mkdir -p 가 된다
  while [ -n "$_p" ] && [ ! -e "$_p" ]; do case "$_p" in */*) _p="${_p%/*}" ;; *) _p=. ;; esac; done
  [ -d "${_p:-/}" ] && [ -w "${_p:-/}" ] || { HOOK_RESULT=ledgerfail HOOK_DETAIL="원장 폴더 못 만듦 $LEDGER"; }
fi

printf '%s\n' "[판정 지시] 이 프롬프트를 맡김 한 건으로 보고, 응답 중에 Bash 로 harness-judged <t|f><t|f><t|f>${_inbox} 를 불러(세 글자는 차례로 hyp · rec · acc) 판정 한 줄을 붙여라(사용자 지시를 대체하지 않는다. 이름·원문·코드는 적지 않는다). hyp: 사용자 본인의 예상·가설이 한 줄이라도 있음(\"모르겠다\"는 false). rec: 직전 AI 응답에 추천·권장안이 있었고 이 프롬프트가 그에 응답함. acc: rec 이고 그대로 받아들임."
exit 0
