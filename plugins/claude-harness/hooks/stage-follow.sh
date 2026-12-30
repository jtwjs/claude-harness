#!/usr/bin/env bash
# PostToolUse(Write|Edit · Bash 의 git, gh) — [stage-follow] 성공한 호출이 단계를 바꾸는 일이면 단계 파일을 고친다. 막지 않는다 (하네스 레포 ADR-137)
# 배경 사고: 단계를 알리는 명령을 빠뜨린 채 다음 일로 넘어가, 막힌 줄 50건 가운데 19건의 단계가 틀렸다
# 경계: 하네스가 깔린 레포에서 단계가 적혀 있는 작업 폴더 / 단계를 모르거나 하네스가 없는 폴더 · 입력의 cwd 를 못 읽는 호출은 고치지 않는다
# 판정: hook-log.sh 가 정한 이 호출의 단계가 파일의 값과 다르면 고친다. 여기서 따로 정하지 않는다
#   단계가 바뀌면 stage_file.py 가 작업 기록에도 한 줄 남긴다(ADR-138). 세션 번호는 훅 기록의 세션 칸과 같은 값을 넘긴다
# 예외(이유): 실패한 호출에는 이 훅이 돌지 않는다. 막히거나 실패한 커밋은 단계를 바꾼 것이 아니다
# 오탐 방지: 따로 없다. 정해진 글자만 봐서 따옴표 · heredoc 안의 git commit 도 걸린다(lib/hook-stage.sh). 틀려도 기록의 단계만 틀린다
# 틀리는 방향: 덜 고치기 — 안 고친 단계는 다음 명령이 바로잡지만, 잘못 고친 단계는 그 뒤의 줄을 모두 틀리게 한다
# 오류 처리: hook-log.sh 없음 · 입력 못 읽음 · python3 없음 · 파일을 못 씀이면 그대로 둔다. 어떤 경우에도 종료 0 이고 글을 내지 않는다
# 훅 기록의 결과: pass(고침. 상세는 moved · conflict) · clean(고칠 것 없음) · error(못 고침. 상세는 write)
set -u
. "${BASH_SOURCE[0]%/*}/lib/hook-log.sh" 2>/dev/null || exit 0
hook_log_on_exit stage-follow

IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # cat 대신 read 인 까닭은 lib/hook-log.sh 에 있다
HOOK_RESULT=clean
head="${HOOK_INPUT:0:4000}"
hook_read "$head" 2>/dev/null
[ "$HOOK_STAGE $HOOK_STAGE_BY" != "$HOOK_STAGE_FILE $HOOK_STAGE_FILE_BY" ] || exit 0
# 기록은 cwd 를 못 읽으면 지금 폴더를 쓴다. 고칠 때는 다른 폴더일 수 있어 쓰지 않는다
hook_field "$head" cwd
case "$HOOK_FIELD" in *\\*) exit 0 ;; /*) [ -d "$HOOK_FIELD" ] || exit 0 ;; *) exit 0 ;; esac

if python3 -I -S -X utf8 "$HOOK_LIB_DIR/stage_file.py" write "$HOOK_TOP" "$HOOK_STAGE" "$HOOK_STAGE_BY" "$HOOK_SID" </dev/null >/dev/null 2>&1; then
  HOOK_RESULT=pass; HOOK_DETAIL="$HOOK_STAGE_BY"
else
  HOOK_RESULT=error; HOOK_DETAIL=write
fi
exit 0   # 기록의 단계는 hook_log 가 다시 정한다. 고친 파일에서 읽어도, 못 고친 파일에서 정해도 답이 같다
