# Step 9: fix-e2e-mode

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- 아래 「작업」의 파일

## 의도

- 채우는 수용 조건: AC-3. 스테이징이 없는 레포에서 새 칸과 E2E 규칙이 다른 방식을 말하지 않게 한다. 칸 글자와 규칙 파일은 바꾸지 않는다

## 작업

- 아래 글자만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 134줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
규칙 따름: 레이어별 테스트 도구 `testing-fe.md`
````

새 글자:

````text
규칙 따름: 레이어별 테스트 도구 `testing-fe.md` · 화면별 E2E의 방식 `e2e.md`(스테이징이 있으면 풀 E2E, 없거나 미정이면 피처 테스트). 「핵심 사용자 흐름」의 E2E는 스테이징이 없어도 풀 E2E로 쓴다. 이때는 CI가 서버를 직접 띄운다
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`verify.test`)
- `git diff --name-only`에 위 파일만 나온다

## 검증 절차

1. 구현 세션은 `scripts/syntax-check.sh`를 돌리지 않고 커밋한다. 검증 세션이 판정한다
2. 결과는 검증 세션이 `phases/tmp-ledgers/index.json`에 적는다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
