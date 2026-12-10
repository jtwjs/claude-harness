#!/usr/bin/env bash
# hypothesis-gate — UserPromptSubmit. 프롬프트마다 판정 지시를 모델 컨텍스트에 넣고,
#   재요구 상태(ledger.py state)가 on 일 때만 가설 요구 한 줄을 더한다 (ADR-001·002·005).
# 원장은 읽기만 한다(쓰기는 모델 → ledger.py append). 어떤 실패에도 exit 0, 프롬프트를 막지 않는다.
# 지휘 자리(lib/conductor.py is-seat)에서만 돈다. 그 밖(하네스 레포 · 트랙 · 작업자 세션 포함) · git 밖은 무출력 exit 0(ADR-028 결정 6).
# 칸 의미·skip 기준 정본은 하네스 레포 docs/desk-hypothesis-gate-2026-11-12/SDD-SIDE.md.
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit hypothesis-gate   # 끝나는 모든 경로에서 기록 한 줄 — off · on · ledgerfail · noseat · nonhuman
_in="$(cat 2>/dev/null)"   # 훅 입력(프롬프트 원문)은 세션 간 메시지 턴 판별에만 쓰고 어디에도 남기지 않는다
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
# 지휘 자리가 아니면 조용히 빠진다 — 사람 프롬프트는 지휘로 온다(ADR-028 결정 6). 트랙 · 작업자 세션의 지시문 · 알림이
# 원장에 섞이지 않고, 그 세션들의 턴마다 붙던 append 호출도 사라진다. 원장 안내를 내지 않아 원장도 쌓이지 않는다
_top="$(git rev-parse --show-toplevel 2>/dev/null)"
python3 "$HERE/lib/conductor.py" is-seat "$PWD" >/dev/null 2>&1 || { REPO_ROOT="${_top:-$PWD}"; HOOK_RESULT=noseat; exit 0; }
# 사람이 친 게 아닌 턴(세션 간 메시지만)은 판정 지시를 내지 않는다(ADR-019 D3 · #17) — 줄 수 · hyp 비율이 희석되지 않게.
# 표식: CLI 가 그 턴의 프롬프트를 「Another Claude session sent a message:」 + <cross-session-message …>…</cross-session-message>
#   + 「This came from another Claude session …」 안내 문단으로 감싼다. 같은 세션의 서브에이전트 · 팀원 보고는 같은 머리에
#   <agent-message …>…</agent-message> + 「That "other Claude session" is an agent …」 문단. 셋을 걷어 내고 남는 글이 없을 때만 거른다.
#   ADR-026 D4: Orca 알림(「You have N orchestration message」) · 백그라운드 완료(<task-notification> 블록만) ·
#   플러그인 메시지(「The … plugin sent a message:」 머리 줄 + 본문) · 압축 뒤 이어 가기 요약(머리 문장 + 본문)도 거른다.
#   ADR-028 결정 6: 세션 간 전달 알림(「[Cross-session delivery notice]」로 시작)도 거른다 — 지휘 자리에도 그대로 온다.
#   머리 문구를 말로 꺼낸 한 줄 프롬프트는 거르지 않는다(머리 줄 뒤 줄바꿈까지 요구한다).
#   #17: 상태판의 `[seat] <낱말> …` 깨움 줄만 있는 턴도 거른다(보낸 쪽이 human 으로 기록돼 글 꼴로만 가른다).
#   ADR-053: plannotator 답(Inbox 답 · 설계서 · 계획 승인 답)은 거르지 않고 판정 지시의 append 에 src=inbox 를 붙인다.
#   훅은 CLI 가 머리 줄을 붙이기 전 원래 글을 받는 것으로 본다(추정, #17 — 대화 기록에는 머리 줄 붙은 글이 남는다).
#   그래서 머리 줄 있는 꼴(종료 4)과 없는 꼴(종료 3)을 둘 다 알아보고, 기록 상세에 어느 꼴이었는지만 남긴다.
#   입력이 깨졌거나 판별이 안 되면 사람 프롬프트로 본다(판정 지시를 그대로 낸다).
printf '%s' "$_in" | python3 -c '
import json, re, sys
try:
    p = json.loads(sys.stdin.read()).get("prompt")
except Exception:
    sys.exit(1)
if not isinstance(p, str):
    sys.exit(1)
t = p.strip()
# ADR-026 D4 — 사람이 치지 않은 턴 다섯 종류. 통째로 그 꼴일 때만 거른다(사람 글이 붙으면 사람 입력)
if re.fullmatch(r"(?:You have \d+ orchestration messages?\. Run `orca orchestration check[^`\n]*`\.?\s*)+", t):
    sys.exit(0)   # Orca 알림
# plannotator 답 본문 첫 줄: 「Plannotator Inbox: <제목> (<id>)」 · 「Plannotator: <이름> (pn-<hex>) …」
pn = re.compile(r"Plannotator Inbox: [^\n]*\([^)\n]+\)[ \t]*(?:\n|\Z)|Plannotator: [^\n]*\(pn-[0-9a-f]+\)")
if pn.match(t):
    sys.exit(3)   # plannotator 답, 머리 줄 없음
m = re.match(r"The ([\w.@/-]+) plugin sent a message:[ \t]*\n", t)
if m:
    sys.exit(4 if m.group(1) == "plannotator" and pn.match(t[m.end():].lstrip()) else 0)   # 그 밖 플러그인 메시지는 거른다
if re.fullmatch(r"(?:\[seat\] [a-z]+ [^\n]*\s*)+", t):
    sys.exit(0)   # 상태판 깨움(#17)
if re.match(r"This session is being continued from a previous conversation that ran out of context\.[^\n]*\n", t):
    sys.exit(0)   # 압축 뒤 이어 가기 요약
if re.fullmatch(r"\[Cross-session delivery notice\][^\n]*", t):
    sys.exit(0)   # 세션 간 전달 알림 — CLI 가 보내는 한 줄. 아래에 사람 글이 붙으면 사람 입력
task = re.compile(r"<task-notification>.*?</task-notification>", re.S)
if task.search(t) and not task.sub("", t).strip():
    sys.exit(0)   # 백그라운드 완료
block = re.compile(r"<(cross-session-message|agent-message)\b[^>]*>.*?</\1>", re.S)
if not block.search(p):
    sys.exit(1)
rest = block.sub("", p).replace("Another Claude session sent a message:", "")
rest = re.sub(r"(?:This came from another Claude session\b|That \x22other Claude session\x22 is an agent\b).*?(?:\n\s*\n|\Z)", "", rest, flags=re.S)
sys.exit(1 if rest.strip() else 0)
' 2>/dev/null
_kind=$?   # 0 거름 · 3 plannotator 답(머리 줄 없음) · 4 plannotator 답(머리 줄 있음) · 그 밖 사람
if [ "$_kind" = 0 ]; then
  REPO_ROOT="${_top:-$PWD}"; HOOK_RESULT=nonhuman; exit 0
fi
unset _in
_src=""; _srcdet=""
if [ "$_kind" = 3 ]; then _src=" src=inbox"; _srcdet="inbox:raw"; fi
if [ "$_kind" = 4 ]; then _src=" src=inbox"; _srcdet="inbox:header"; fi

# repo = git toplevel 이름, task = 미완료 step 이 있는 phases/*/index.json 의 폴더 이름(없으면 null)
ident="$(python3 - <<'PY' 2>/dev/null
import json, os, re, subprocess
from pathlib import Path
try:
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5).stdout.strip()
except Exception:
    top = ""
ok = re.compile(r"[A-Za-z0-9._-]{1,100}")
repo = Path(top).name if top else Path(os.getcwd()).name
if not ok.fullmatch(repo):
    repo = "unknown"
task = "null"
cands = []
if top:
    for p in sorted(Path(top, "phases").glob("*/index.json")):
        try:
            steps = json.loads(p.read_text()).get("steps", [])
        except Exception:
            continue
        if any(s.get("status") != "completed" for s in steps) and ok.fullmatch(p.parent.name):
            cands.append(p.parent.name)
if len(cands) == 1:
    task = cands[0]
elif len(cands) > 1:
    # 후보가 여럿이면 브랜치 마지막 / 뒤 부분이 {task} 로 끝나는 것 중 가장 긴 이름. 없으면 null(모호하면 연속에서 빠진다)
    try:
        br = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        br = ""
    tail = br.rsplit("/", 1)[-1]
    hit = [c for c in cands if tail.endswith(c)]
    if hit:
        task = max(hit, key=len)
print(repo, task)
PY
)"
set -- $ident
repo="${1:-unknown}"; task="${2:-null}"
REPO_ROOT="$repo"   # 기록의 레포 칸

state="$(python3 "$HERE/lib/ledger.py" state "$repo" "$task" 2>/dev/null)"; src=$?
state="${state%%$'\n'*}"
HOOK_RESULT="${state:-off}"
HOOK_DETAIL="$_srcdet"   # 아래 원장 쓰기 실패 상세가 있으면 그쪽이 덮는다
# 원장 쓰기 실패를 미리 한 줄로 (ADR-018 B-11). append 는 모델이 나중에 부르므로 훅은 그 실패를 직접 못 본다 —
# 대신 안내하는 append 가 실패할 조건 두 가지를 본다: ① ledger.py 가 없다(옛 설치 캐시 폴더가 지워진 오래된 세션)
# ② 원장 파일 · 폴더에 쓸 수 없다. 경로 규칙은 lib/ledger.py ledger_path() 와 같다. 판정 지시는 그대로 낸다.
LEDGER="${CLAUDE_HYPOTHESIS_LEDGER:-$HOME/.claude/hypothesis-ledger.jsonl}"
if [ "$src" -ne 0 ] || [ ! -f "$HERE/lib/ledger.py" ]; then
  HOOK_RESULT=ledgerfail HOOK_DETAIL="ledger.py 없음 $HERE/lib"
elif [ -e "$LEDGER" ]; then
  [ -f "$LEDGER" ] && [ -w "$LEDGER" ] || { HOOK_RESULT=ledgerfail HOOK_DETAIL="원장 쓰기 불가 $LEDGER"; }
else
  _p="$LEDGER"   # 있는 가장 가까운 상위 폴더에 쓸 수 있어야 mkdir -p 가 된다
  while [ -n "$_p" ] && [ ! -e "$_p" ]; do case "$_p" in */*) _p="${_p%/*}" ;; *) _p=. ;; esac; done
  [ -d "${_p:-/}" ] && [ -w "${_p:-/}" ] || { HOOK_RESULT=ledgerfail HOOK_DETAIL="원장 폴더 못 만듦 $LEDGER"; }
fi

printf '%s\n' "[판정 지시] 이 프롬프트를 맡김 한 건으로 보고, 응답 중에 Bash 로 python3 \"${HERE}/lib/ledger.py\" append repo=${repo} task=${task} gate=<schema|api|error|delete|security|null> diff=<easy|mid|hard|null> area=<FE|BE|infra|domain|unknown> hyp=<true|false> rec=<true|false> acc=<true|false> why=<true|false> rebut=<true|false> skip=<true|false> intent=<true|false> effort=<true|false> verify=<true|false>${_src} 를 불러 판정 한 줄을 붙여라(사용자 지시를 대체하지 않는다. 이름·원문·코드는 적지 않는다). hyp: 사용자 본인의 예상·가설이 한 줄이라도 있음(\"모르겠다\"는 false). rec: 직전 AI 응답에 추천·권장안이 있었고 이 프롬프트가 그에 응답함. acc: rec 이고 그대로 받아들임. why: 선택의 근거를 설명하는 말이 있음(\"기억 안 난다\"·\"모르겠다\"는 false). rebut: 직전 AI 응답이 사용자의 가설에 반박·이견을 냈음. skip: 가설 요구를 받은 동안 hyp=false 로 넘어감. gate: 설계 결정(스키마·API 계약·에러 처리·삭제·보안)이 아니면 null. diff: 가설을 맞히기 어려운 정도. hyp=true 면 gate 값과 상관없이 easy·mid·hard 중 하나 — 범위(여러 레이어에 걸침)·되돌리기 어려움(마이그레이션·삭제·공개 API 계약)·선례 없음(레포에 같은 패턴이 없음) 중 하나라도 해당하면 hard, 하나도 해당하지 않으면 easy, 해당 여부가 애매하면 mid. hyp=false 면 null. intent: 맡기는 말에 무엇을 왜(의도)가 있음. effort: 얼마나 깊이 볼지 말함(수준이 아니라 말했는지). verify: 끝을 어떻게 확인할지 말함."
if [ "$state" = "on" ]; then
  printf '%s\n' "[가설 요구] 이유 없는 수락이 이어졌다. 진행하기 전에 사용자에게 본인의 가설(예상과 이유)을 먼저 물어라. 막지는 말고, 가설 없이 넘어가면 skip=true 로 남겨라."
fi
exit 0
