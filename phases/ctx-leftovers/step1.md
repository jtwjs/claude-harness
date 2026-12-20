# Step 1: checklist-unknown

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/scripts/merge_checks.py: `checklist_checks`

## 의도

- 완료 조건 6의 앞부분: 스레드가 없는 트랙에 `done`을 부르면 체크리스트 줄이 「모름」(❔)이다. 지금은 하나도 못 찾아도 ✅ 「머지 뒤 안 고친 것 없음」이 나온다

## 작업

- `checklist_checks`: 이름이 `<트랙> · `로 시작하는 스레드(보관한 것 포함)가 모든 프로젝트에서 0개면 `[(None, "체크리스트: 이 트랙의 스레드를 못 찾음")]`을 돌려준다
- 못 읽은 때(「다 못 읽음」)의 갈래는 그대로 먼저 본다. 스레드가 하나라도 있으면 지금과 같다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 파일은 하나다
- 검증 세션이 임시 자료로 본다: 스레드 0개 → ❔, 보관한 스레드만 있음 → ✅, 안 고친 줄이 있음 → ⬜, 못 읽음 → ❔ 「다 못 읽음」

## 금지사항

- 새 테스트 파일을 만들지 않는다(ADR-072). `index.json`과 `docs/plans`는 고치지 않는다
- 실제 지휘 자리 · 실제 볼트 · 실제 받기 폴더를 쓰지 않는다
