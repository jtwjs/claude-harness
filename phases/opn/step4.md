# Step 4: quote-aware-check

## 읽어야 할 파일

- CLAUDE.md, docs/opn-2026-12-06/ADR.md(ADR-043 결정 2)
- plugins/claude-harness/scripts/session_open.py — `_check`(지금은 자리 바로 앞뒤 한 글자만 본다)
- hooks/tests/session-open.sh — 이 step의 테스트(검증 세션이 커밋한다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-4 — 리뷰 1회차 🟡. 따옴표 안에 든 자리는 값의 셸 따옴표가 효력이 없어, `"run {prompt}"` 틀에서 값 속 `$( )`가 실행됐다(검증 세션 재현)

## 작업

`session_open.py`의 `_check`만 고친다. 다른 함수 · 종료 코드 · 출력 꼴은 그대로다.

- 틀을 앞에서부터 한 글자씩 읽으며 셸 따옴표 상태를 센다
  - 따옴표 밖: `\` 다음 한 글자는 건너뛴다. `'`를 만나면 작은따옴표 안, `"`를 만나면 큰따옴표 안
  - 작은따옴표 안: 다음 `'`까지 그대로(이스케이프 없음)
  - 큰따옴표 안: `\` 다음 한 글자는 건너뛴다. 다음 `"`에서 나온다
- 자리(`SLOT_RE`에 맞는 곳)의 시작 위치가 따옴표 안이면 틀린 틀이다. 이유 문구 예: 「자리가 따옴표 안에 있다: {prompt} — 값은 스크립트가 감싼다」
- 끝까지 읽었는데 따옴표가 닫히지 않았으면 틀린 틀이다
- 검사 순서는 지금처럼 모르는 자리 → 꼭 있을 자리 → 따옴표 순이다. 지금 바로 붙은 따옴표 검사는 이 검사가 덮으므로 바꿔 끼워도 된다
- 자리 밖의 따옴표 글(`--model 'm x'`)은 통과다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 빈 틀은 step 1 `render_empty_command_exit1`이 본다
  - 비정상 입력: `render_slot_in_long_double_quote_exit2` · `render_slot_half_quoted_exit2`
  - 실패 경로: 해당 없음: 종료 코드 · 출력 꼴은 그대로다
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 통과시킬 입력: `render_quoted_literal_elsewhere_ok`. 기존 `render_quoted_slot_exit2` · `render_prompt_no_injection` · `render_fills_all_slots`도 그대로 통과해야 한다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다
2. 결과는 검증 세션이 `phases/opn/index.json` step 4에 적는다

## 금지사항

- 테스트 파일 수정 금지. `_check` 밖 수정 금지
- `~/.claude` 아래를 읽지도 쓰지도 않는다
- 파일은 Write/Edit로 고친다. 셸 heredoc을 쓰지 않는다. 머지 명령 글자는 커밋 메시지 · 셸 입력에 쓰지 않는다
