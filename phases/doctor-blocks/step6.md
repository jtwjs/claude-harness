# Step 6: plan-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「상세 설계」의 「무변경 판정」
- plugins/claude-harness/skills/sdd/references/plan.md: 73번째 줄

## 의도

- 채우는 수용 조건: AC-2 — 무변경 판정에 걸릴 일을 계획에서 거른다
- `tdd: false` — 글만 바뀐다.

## 작업

글만 고친다. 아래 새 글자를 그대로 넣는다. `pr-write` 글은 이 step에서 고치지 않는다. 사용자의 답을 받은 뒤 따로 넘긴다.

- `plugins/claude-harness/skills/sdd/references/plan.md`: 「**TDD 판정**」 줄 바로 아래에 한 줄을 더한다.

  ```text
  - **구현 세션이 못 고치는 파일**: 승인을 받기 전에 step마다 「작업」이 고치라는 파일을 본다. 테스트 파일이나 `.claude/harness.json`(`harness.version` 값은 빼고)을 구현 세션에 맡긴 step이 있으면, 그 일을 검증 세션 몫으로 옮겨 적는다. 구현 세션이 고치면 무변경 판정(`tests_unchanged.py`)이 종료 1을 내서 일을 되돌린다.
  ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 새 줄이 위 글자와 똑같다
- `git diff --numstat`에서 이 파일이 더한 줄 1 · 지운 줄 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트와 `scripts/hook-scenes.py`를 돌리지 않는다. `bash scripts/syntax-check.sh`와, 고친 파일을 임시 폴더에서 한두 번 불러 보는 것은 해도 된다.
2. 검증 세션이 ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · `.claude/harness.json` 수정 금지. 버전 파일 셋은 검증 세션이 마지막에 올린다.
- 쌓기만 하는 기록(`docs/plans/` · ADR 본문 · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 가드를 비켜 가는 꼴을 찾으면 코드 주석 · 커밋 메시지에 쓰지 않는다. 검증 세션에 메시지로 보낸다.
