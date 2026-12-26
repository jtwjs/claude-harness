#!/usr/bin/env bash
# PreToolUse(Read|Grep|Bash) — [whole-read] 프롬프트 글을 줄 수를 정하거나 검색 도구 · 셸로 잘라 읽지 못하게 막는다 (하네스 레포 ADR-090 · ADR-104)
# 배경 사고: 프롬프트 파일을 앞 몇 줄만 읽으면 뒤쪽 지시가 안 보인 채 일한다. 사용자가 그 폴더의 파일은 통째로 읽게 정했다(2026-12-21).
#   켜야 도는 훅이라 켠 프로젝트가 0곳이었다. 그래서 설정 없이도 돈다(2026-12-23)
# 경계: Read · Grep · Bash 만. 지금 폴더의 git 최상위에 .claude/harness.json 이 있는 레포의 프로젝트 자리 + 설치된 이 플러그인의 글(어느 폴더에서나) /
#   프로젝트 자리는 hooks.wholeRead 목록이 정하고, 키가 없거나 빈 목록이면 .claude/references/ 아래 글이다. false 면 둘 다 보지 않는다.
#   플러그인을 만드는 레포의 원본 글 · 다른 플러그인의 글은 보지 않는다
# 판정: 파일의 실제 경로가 위 자리의 패턴에 맞고 아래 하나면 막는다. 파일 크기는 보지 않는다
#   Read 는 입력에 limit 이 있을 때 · Grep 은 output_mode 가 content 이고 path 가 그 파일 하나일 때 ·
#   Bash 는 조각의 첫 낱말이 읽는 명령(READERS)이고 그 파일을 인자로 받을 때. 변수로 시작하는 경로는
#   앞에 그 이름의 대입이 하나 있고 값이 글자 그대로거나 $(claude-harness root)로 시작할 때만 그 글자를 넣어 본다.
#   못 풀거나, 명령 어디에든 변수를 바꿀 수 있는 것(제어 낱말 · 묶음 · read · export · 같은 이름 대입 둘 등)이나
#   주석 · 작은따옴표 안의 그 변수가 있거나 명령이 길면 지나간다
# 예외(이유): offset 만 준 호출은 끝까지 이어 읽는 것이라 지나간다. 범위가 전체를 덮으면(offset 1 이하 · limit 이 줄 수 이상) 막지 않는다.
#   Grep 이 파일 이름 · 개수만 내거나 폴더를 찾으면 지나간다. 자리를 찾는 일이지 읽는 일이 아니다.
#   Bash 는 고쳐 쓰기(sed -i) · 자리나 수만 내기(grep -l · -c, 바로 뒤가 wc) · 여러 곳을 찾는 grep 종류 · 폴더와 별표 인자 · 쓰는 자리(>)를 지나간다
#   명령 전체가 cat · cd · echo 뿐이고 낼 크기의 합이 셸 출력 한도(바이트) 안이면 지나간다. 다 보여서 잘라 읽은 것이 아니다. 한도를 모르면 막는다
# 오탐 방지: 셸 명령은 실행하지도 풀지도 않고 정해진 글자만 본다. 따옴표 · heredoc · 커밋 메시지 안 글자는 공통 함수
#   (worktree_session.py pieces)가 가린다. cd 뒤에는 지금 폴더를 모르는 것으로 두고 절대 경로만 본다. 링크는 실제 경로로 풀어 판정한다. 없는 파일 · 폴더는 지나간다
# 틀리는 방향: 덜 막기 — 잘못 막으면 프롬프트가 아닌 파일까지 통째로 읽어 차례가 느려지고 훅을 끄게 된다
# 오류 처리: python3 없음 · 설정이 JSON 이 아님 · 키의 꼴이 다름 · 판정 예외면 지나간다(종료 0, 기록 skip). 판정은 lib/whole_read.py
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit whole-read   # 끝나는 모든 경로에서 기록 한 줄 — pass · blocked(partial · grep · bash:<명령> 뒤에 :<파일 바이트 수>) · skip(off · error)
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=skip HOOK_DETAIL=error; exit 0; }
input=$(cat 2>/dev/null || true)
HOOK_INPUT="$input"   # 기록의 세션 칸 · 막았을 때 거절 줄(lib/rule_log.py deny)이 쓴다
# 빠른 길: 읽는 명령의 낱말이 하나도 없는 셸 입력은 python 을 띄우지 않고 지나간다. 낱말은 lib/whole_read.py READERS 와 같다
#   (egrep · fgrep 은 grep 에 들어 있다). 다른 도구의 입력은 둘째 줄에 안 맞아 늘 python 으로 간다
case "$input" in
  *cat*|*head*|*tail*|*less*|*more*|*bat*|*nl*|*sed*|*awk*|*grep*|*rg*) ;;
  *'"tool_name":"Bash"'*)
    REPO_ROOT="$PWD"
    while [ -n "$REPO_ROOT" ] && [ ! -e "$REPO_ROOT/.git" ]; do REPO_ROOT="${REPO_ROOT%/*}"; done
    [ -n "$REPO_ROOT" ] || REPO_ROOT="$PWD"
    HOOK_RESULT=pass; exit 0 ;;
esac
# stdout 은 기록용 한 줄(결과 \t 상세 \t git 최상위), 막을 때 알림은 python 이 stderr 에 바로 쓴다
out=$(printf '%s' "$input" | python3 "$HERE/lib/whole_read.py")
rc=$?
IFS=$'\t' read -r HOOK_RESULT HOOK_DETAIL REPO_ROOT <<EOF
$out
EOF
[ "$HOOK_DETAIL" = - ] && HOOK_DETAIL=""   # python 은 빈 칸을 - 로 낸다(이어진 탭이 합쳐져 칸이 밀리지 않게)
[ "$REPO_ROOT" = - ] && REPO_ROOT=""
[ -n "$REPO_ROOT" ] || REPO_ROOT="$PWD"
if [ "$rc" = 2 ]; then
  HOOK_RESULT=blocked
  exit 2
fi
[ "$rc" = 0 ] || { HOOK_RESULT=skip HOOK_DETAIL=error; }
exit 0
