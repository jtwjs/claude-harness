# Step 6: alias-may-be-missing

## 읽어야 할 파일

- plugins/claude-harness/scripts/rule_index.py (49~50줄 `MAY_BE_MISSING`과 그것을 쓰는 곳)

## 의도

- 글 리뷰 f4002b4-1(🟡). 세 규칙 글이 새로 `fixtures/index.ts`를 가리킨다. 이 파일은 `bdd.ts`처럼 레포에 따라 없는 별명 파일인데, 규칙 검사의 목록에 없다. Playwright가 없는 레포에서 고칠 것 없는 「깨짐」 알림이 검사마다 나온다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072). 가짜 레포에서 고치기 전과 후의 알림을 견준다.

## 작업

- `MAY_BE_MISSING`에 `"fixtures/index.ts"`를 더한다. 그 위 주석은 더한 것과 안 맞는 말이 있을 때만 고친다
- `e2e/fixtures/index.ts`는 더하지 않는다. 이 PR 전부터 있던 알림이고, E2E를 쓰는 레포에서는 별명 파일을 아직 안 만들었다는 신호다

## Acceptance Criteria

- 규칙 글 셋(`testing.md` · `testing-fe.md` · `e2e.md`)만 깐 가짜 레포에서 `rule_index.py check`의 `fixtures/index.ts` 알림이 3개에서 0개가 된다. `e2e/fixtures/index.ts` 알림 1개는 남는다
- `bash scripts/syntax-check.sh` 종료 0

## 금지사항

- 규칙 글과 테스트 파일은 고치지 않는다. 다른 파일을 고쳐야 하면 멈추고 검증 세션에 알린다.
