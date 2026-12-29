#!/usr/bin/env bash
# UserPromptSubmit — [관측 화면에서 넘어온 줄] 관측 도구가 남긴 넘길 줄을 지휘 세션의 문맥에 한 번 싣는다. 막지 않는다 (ADR-136)
# 배경 사고: 사용자가 관측 도구의 화면에서 「규칙 보자」를 눌러도, 그 줄을 지휘 세션으로 옮기는 부품이 하네스에 없어 도구의 넘기기 화면을 만들지 못했다.
# 경계: 지휘 자리에서 도는 대화형 세션 / 지휘 자리가 아닌 폴더와, 한 번 묻고 끝나는 실행(CLAUDE_CODE_ENTRYPOINT 가 sdk 로 시작)은 싣지 않고 표시도 쓰지 않는다.
# 판정: 넘길 줄 파일에서 받은 표시(handoff-taken.jsonl)에 없는 줄. 받은 표시를 다 쓴 뒤에만 싣는다. 차례와 받는 꼴은 lib/handoff.py 에 있다.
# 예외(이유): 줄바꿈으로 끝나지 않은 마지막 줄은 쓰는 중이라 다음 차례에 본다. 세션 시작에는 걸지 않는다: 차례 없이 닫으면 실린 줄을 지휘가 못 보고 잃는다. 옛 하네스 판이 「꼴 다름」으로 적은 줄은 지금 판이 읽을 수도 있어 다시 본다.
# 오탐 방지: 값 전체가 정한 꼴과 같은 줄만 싣는다. 꼴이 다른 줄은 글 없이 수만 한 번 알린다. 꼴에 맞게 지어낸 줄은 못 막는다.
# 틀리는 방향: 덜 싣기 — 같은 줄을 두 번 싣지 않는다. 표시를 쓴 뒤 훅이 죽거나 다른 훅이 그 프롬프트를 막으면 그 줄은 안 실린 채 받은 것으로 남는다. 넘길 줄 파일에는 있다.
# 오류 처리: python3 없음 · 본체 예외 · 못 읽음 · 못 씀 · 잠금 못 잡음이면 싣지 않고 종료 0. 훅 기록에 nopython 이나 error 를 남긴다.
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit handoff-take
REPO_ROOT="$PWD"   # 기록의 레포 칸 — 지휘 자리 폴더 이름
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
# 첫 줄은 「결과 탭 상세」, 그 아래는 문맥 글(JSON 한 줄)이다. 실을 것이 없으면 첫 줄뿐이다
out="$(printf '%s' "$HOOK_INPUT" | python3 -I "$HERE/lib/handoff.py" 2>/dev/null)"; rc=$?
if [ "$rc" -ne 0 ]; then HOOK_RESULT=error HOOK_DETAIL="exit $rc"; exit 0; fi
first="${out%%$'\n'*}"
HOOK_RESULT="${first%%$'\t'*}" HOOK_DETAIL="${first#*$'\t'}"
[ "$out" = "$first" ] || printf '%s\n' "${out#*$'\n'}"
exit 0
