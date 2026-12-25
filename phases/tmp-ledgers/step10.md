# Step 10: fix-e2e-rule

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- 아래 「작업」의 세 파일

## 의도

- 채우는 수용 조건: AC-3. E2E의 방식을 정하는 곳을 `e2e.md` 하나로 모아, 장부와 규칙이 다른 방식을 말하지 않게 한다
- 규칙 파일 두 장의 네 줄은 사용자가 글자를 보고 허락했다(2026-12-25). 다른 줄은 고치지 않는다

## 작업

- 아래 글자만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/templates/stacks/fe/rules/e2e.md` 8줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
없거나 미정이면 「피처 테스트」다.
````

새 글자:

````text
없거나 미정이면 「피처 테스트」다. 장부 「풀 E2E를 CI가 어디에 붙여 돌리나」가 「서버를 직접 띄움」이면, 스테이징이 없어도 「핵심 사용자 흐름」의 E2E는 「풀 E2E」다.
````

### `plugins/claude-harness/templates/stacks/fe/rules/e2e.md` 21줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
## 풀 E2E (스테이징 있음)
````

새 글자:

````text
## 풀 E2E
````

### `plugins/claude-harness/templates/stacks/fe/rules/e2e.md` 26줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
## 피처 테스트 (스테이징 없음)
````

새 글자:

````text
## 피처 테스트
````

### `plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md` 17줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
방식은 장부 「스테이징」 값(`e2e.md`)
````

새 글자:

````text
방식은 `e2e.md`
````

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 134줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
규칙 따름: 레이어별 테스트 도구 `testing-fe.md` · 화면별 E2E의 방식 `e2e.md`(스테이징이 있으면 풀 E2E, 없거나 미정이면 피처 테스트). 「핵심 사용자 흐름」의 E2E는 스테이징이 없어도 풀 E2E로 쓴다. 이때는 CI가 서버를 직접 띄운다
````

새 글자:

````text
규칙 따름: 레이어별 테스트 도구 `testing-fe.md` · E2E의 방식 `e2e.md`
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`verify.test`)
- `git diff --name-only`에 위 세 파일만 나온다

## 검증 절차

1. 구현 세션은 `scripts/syntax-check.sh`를 돌리지 않고 커밋한다. 검증 세션이 판정한다
2. 결과는 검증 세션이 `phases/tmp-ledgers/index.json`에 적는다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
