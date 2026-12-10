# Step 7: exit-code-fix

## 읽어야 할 파일

- CLAUDE.md, `docs/efg-2026-12-10/ADR.md`(ADR-054 결정 3: 종료 0 통과 · 1 걸린 줄 · 2 못 읽음)
- 고칠 파일: `plugins/claude-harness/skills/explain/scripts/learn_check.py`의 `main`
- 테스트: `hooks/tests/explain-learn-check.sh`의 `learn_check_parse_error_exit_2`

## 의도

- 새 맥락 리뷰 1회차 🟡(지휘 판정 2026-12-10, A): 파싱 · 검사 중 예외(깊은 중첩의 재귀 한도, 옛 Python의 파서 예외)가 traceback과 종료 1로 끝난다. 종료 1은 「걸린 줄 있음」이라, 줄 0개인 종료 1을 받은 스킬이 헛되게 고치기를 돈다.
- tdd: true

## 작업

1. `main`에서 파싱부터 검사까지를 감싸, 예외가 나면 stderr에 한 줄(파일 이름과 예외 종류 정도, 경로 전체 · traceback 없이)을 쓰고 종료 2로 끝낸다. 표준 출력에는 아무것도 쓰지 않는다.
2. 독스트링의 종료 코드 설명에 「검사 중 예외도 2」를 한 마디 더한다.

## Acceptance Criteria

- `learn_check_parse_error_exit_2` 통과, 기존 18개 그대로 통과

## 금지사항

- 테스트 파일 · `hooks/test-map.tsv`는 고치지 않는다. 다른 알려진 한계는 고치지 않는다. 재귀를 반복문으로 바꾸지 않는다(감싸기만).
