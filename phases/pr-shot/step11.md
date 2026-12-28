# Step 11: browser-rule-local-address

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/pr-write/references/screenshots.md: 「1. 써 본다」 2번(같은 말을 하는 줄)

## 의도

- 채우는 수용 조건: AC-1: 장부가 없는 레포에서도 규칙 안에서 로컬 화면을 열어 찍을 수 있게 한다. 사용자가 이 한 문장을 허락했다(2026-12-28)

## 작업

경로는 `plugins/claude-harness/` 아래다. 허락받은 글자라 한 글자도 바꾸지 않는다. 글이 틀렸다고 보면 고치지 않고 검증 세션에 알린다.

### `templates/stacks/fe/rules/browser-check.md`

`browser-no-prod` 줄

지금:

~~~~
장부(`frontend.md`)에 적힌 로컬 · 스테이징 주소만 연다. 운영 주소는 열지 않는다
~~~~

바꾼 뒤:

~~~~
장부(`frontend.md`)에 적힌 로컬 · 스테이징 주소만 연다. 장부가 없거나 그 칸이 「미정」이면 README나 실행 설정에 적힌 로컬 주소만 연다. 운영 주소는 열지 않는다
~~~~

## Acceptance Criteria

- `tdd: false`. 이 레포의 플러그인에는 테스트가 없다(ADR-072)
- `bash scripts/syntax-check.sh` 종료 0(`verify.test`. 검증 세션이 돌린다)
- `git diff --numstat`에 위 파일만 `1 1`로 나온다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행하고, 바뀐 글이 「작업」의 글자와 같은지 본다. 구현 세션은 테스트를 돌리지 않는다.
2. ARCHITECTURE.md 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/pr-shot/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 특정 브라우저 도구의 이름(Playwright는 뺀다)을 쓰지 않는다. 이 레포는 공개돼 있다.
