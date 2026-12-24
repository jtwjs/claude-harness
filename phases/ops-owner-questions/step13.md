# Step 13: init-frontend-ledger-head

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다. 글 시험 2회차가 짚은 빈칸 가운데 지휘가 이번에 고치기로 한 하나다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/harness-init/SKILL.md (고칠 파일. Read 도구로 통째로 읽는다)
- plugins/claude-harness/templates/stacks/ops/ledger/operations.md (머리 글과 「적는 법」을 본다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 — 화면 배포만 다루는 장부에도 틀의 머리 글(「「미정」 항목은 정하기 전에 묻는다」가 든 다섯 줄)과 「적는 법」이 남는다. 이 줄이 빠지면 물음이 장부에 있어도 아무도 묻지 않는다

## 작업

고칠 파일은 `plugins/claude-harness/skills/harness-init/SKILL.md` 하나, 한 줄이다. 「화면 배포만일 때 남기는 줄」 문단에서 문장 하나를 바꾼다. 그 줄의 나머지는 그대로 둔다.

- 지금: `표에 없는 행 · 묶음 · 「멈춤」 줄은 쓰지 않는다. 남는 행이 없는 묶음은 제목도 쓰지 않는다.`
- 새 글자: `표에 없는 행 · 묶음 · 「멈춤」 줄은 쓰지 않는다. 남는 행이 없는 묶음은 제목도 쓰지 않는다. 표는 묶음 안의 행과 「멈춤」 줄을 고르는 것이다. `paths:` · 제목 아래 머리 글 · 「적는 법」은 틀 그대로 둔다.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -cF '제목 아래 머리 글 · 「적는 법」은 틀 그대로 둔다' plugins/claude-harness/skills/harness-init/SKILL.md`가 1이다
- `git diff --numstat`의 이 파일 줄이 `1	1`이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 검증 세션이 화면 배포만 장부를 고친 글로 한 번 다시 깔아, 머리 글 다섯 줄과 「적는 법」 줄이 틀과 바이트까지 같은지 본다.
3. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 설치본의 글은 고치지 않는다.
- 이 한 줄 밖의 글은 고치지 않는다.
