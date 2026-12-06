# Step 6: dollar-slot-check

## 읽어야 할 파일

- CLAUDE.md, docs/opn-2026-12-06/ADR.md(ADR-043 결정 2 · 7)
- plugins/claude-harness/scripts/session_open.py — `_check`(step 4가 따옴표 상태를 세게 고쳤다)
- hooks/tests/session-open.sh — 이 step의 테스트(검증 세션이 커밋한다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4 — 리뷰 2회차. 틀이 `${prompt}`처럼 자리 바로 앞에 따옴표 밖 `$`를 두면 `shlex.quote` 값이 `$'…'`(ANSI-C 따옴표)가 되어 값 속 `$( )`가 실행됐다(검증 세션 재현). 안전한 글자 값이면 `$hello`처럼 변수로 풀린다

## 작업

`session_open.py`의 `_check`만 고친다.

- 자리 시작 바로 앞 글자가 따옴표 밖의 `$`(바로 그 `$`가 `\`로 이스케이프되지 않은 것)면 틀린 틀이다. 이유 문구 예: 「자리 바로 앞에 $ 가 있다: ${prompt} — 값이 $'…' 로 바뀐다」
- 지금 따옴표 밖 `\` 바로 뒤 자리 거부(step 4에서 더함)는 그대로 둔다. `render_backslash_slot_exit2`가 그 분기를 지킨다(지금도 통과하는 지킴 테스트)
- 종료 코드 · 출력 꼴 · 다른 검사는 그대로다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음
  - 비정상 입력: `render_dollar_slot_exit2` · `render_backslash_slot_exit2`
  - 실패 경로: 해당 없음
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 기존 테스트(특히 `render_quoted_literal_elsewhere_ok` · `render_fills_all_slots`)는 그대로 통과

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다
2. 결과는 검증 세션이 `phases/opn/index.json` step 6에 적는다

## 금지사항

- 테스트 파일 수정 금지. `_check` 밖 수정 금지
- `~/.claude` 아래를 읽지도 쓰지도 않는다
- 파일은 Write/Edit로 고친다. 셸 heredoc을 쓰지 않는다. 머지 명령 글자는 커밋 메시지 · 셸 입력에 쓰지 않는다
