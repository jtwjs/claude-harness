# Step 5: fix-lost-meaning

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-7
- 아래 「작업」의 세 파일

## 의도

- 채우는 수용 조건: AC-3 · AC-7. 옛 글과 새 글을 맞대어 찾은, 빠지거나 바뀐 뜻 다섯을 되살린다

## 작업

- 아래 다섯 줄만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 56줄

지금:

````text
규칙 따름: 서버 상태 도구와 키 규칙 · 바꾼 뒤 무효화는 `hooks.md` 「서버 상태 쓰기와 무효화」(nextjs는 `nextjs.md` 「데이터」) · 폼 검증은 `react-components.md` 「폼」
````

새 글자:

````text
규칙 따름: 서버 상태 도구와 키 규칙 · 바꾼 뒤 무효화는 `hooks.md` 「서버 상태 쓰기와 무효화」(nextjs는 `nextjs.md` 「데이터」) · 폼 검증은 `react-components.md` 「폼」. react-vite에서 `entities/<도메인>/api/`나 폼 스키마 파일을 고칠 때는 이 두 파일이 저절로 실리지 않으니 먼저 열어 읽는다
````

### `plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md` 125줄

지금:

````text
규칙 따름: 공통 `testing.md` · `db.md`(테스트 DB는 운영과 같은 엔진) · 스택 규칙(단위 · 통합 범위 · 띄우는 법)
````

새 글자:

````text
규칙 따름: 공통 `testing.md` · `db.md`(테스트 DB는 운영과 같은 엔진) · 스택 규칙(단위 · 통합 범위)
````

### `plugins/claude-harness/templates/stacks/ops/ledger/operations.md` 36줄

지금:

````text
- 설정을 코드로: 서버 설정이 손으로 누른 화면에만 남아, 무엇이 왜 그렇게 돼 있는지 모르고 똑같이 다시 만들지 못한다. 이 칸을 물을 때는 쓰는 업체가 코드 관리를 받는지 먼저 확인하고 추천한다. 작은 서비스는 업체 설정 파일 하나로 충분하다
````

새 글자:

````text
- 설정을 코드로: 서버 설정이 손으로 누른 화면에만 남아, 무엇이 왜 그렇게 돼 있는지 모르고 똑같이 다시 만들지 못한다. 이 칸을 물을 때는 쓰는 업체가 코드 관리를 받는지 먼저 확인하고 추천한다. 업체 설정 파일 하나로 되면 그것으로 충분하다
````

### `plugins/claude-harness/templates/stacks/ops/ledger/operations.md` 71줄

지금:

````text
- 로그 한도: 로그가 디스크를 채워 DB · 앱이 같이 멈춘다
````

새 글자:

````text
- 로그 한도: 로그가 디스크를 채워 DB · 앱이 같이 멈추거나, 오래 쌓여 비용이 는다
````

### `plugins/claude-harness/templates/stacks/ops/ledger/operations.md` 156줄

지금:

````text
- 런북: 장애 때 명령 · 접속 경로를 찾느라 시간을 쓰거나, 첫 단서 하나로 원인을 정하고 틀린 곳을 고친다
````

새 글자:

````text
- 런북: 장애 때 명령 · 접속 경로를 찾느라 시간을 쓰거나, 접속 경로만 있어 첫 단서 하나로 원인을 정하고 틀린 곳을 고친다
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
