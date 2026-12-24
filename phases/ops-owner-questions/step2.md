# Step 2: backend-ops-ledger-row

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6
- plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md (고칠 파일. 통째로 읽는다)

## 의도

- 채우는 수용 조건: AC-2(백엔드 운영 장부 몫 한 행) — 시작하지 못한 일을 묻는 행이 백엔드 팩을 따라 깔린다
- 같이 하는 것: 「운영」 묶음의 「규칙 따름」 줄에 지난 PR에서 더한 로그 규칙 둘을 잇는다(지휘 승인, 2026-12-24)

## 작업

고칠 파일은 `plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md` 하나다. 바꾸는 곳은 셋뿐이다.

1. 「조용한 장애」 표에서 `| 안 돈 작업을 아는 법(시작 · 끝 기록) | | | | |` 행 바로 아래에 한 행을 더한다.

   `| 적어만 두고 시작하지 못한 일을 어떻게 알고 다시 집나 | | | | |`

2. 「조용한 장애」의 `<!-- 안 정하면: … -->` 주석에서 `- 안 돈 것: …` 줄 아래에 한 줄을 더한다.

   `- 시작 못 한 일: 할 일로 적힌 채 아무도 집지 않아, 실패 기록도 없이 멈춰 있다`

3. 「운영」 묶음의 「규칙 따름」 줄을 바꾼다.

   - 지금: ``규칙 따름: `service.md`(로그 레벨 · 요청 ID · 비밀값 안 찍기). 기능마다 잴 것은 프론트 장부 「제품 계측」``
   - 새 글자: ``규칙 따름: `service.md`(로그 레벨 · 요청 ID · 비밀값 안 찍기 · 바깥 호출 실패 때 남길 것 · 로그 문장은 같게 쓰고 값은 필드로). 기능마다 잴 것은 프론트 장부 「제품 계측」``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -cF '| 적어만 두고 시작하지 못한 일을 어떻게 알고 다시 집나 |' plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md`가 1이다
- `grep -cF '바깥 호출 실패 때 남길 것 · 로그 문장은 같게 쓰고 값은 필드로' plugins/claude-harness/templates/stacks/be/ledger/backend-ops.md`가 1이다
- `git diff --numstat` 의 이 파일 줄이 `3	1`이다(더한 줄 3 · 지운 줄 1). 기준은 step을 넘겨받은 커밋이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 다른 행 · 다른 「규칙 따름」 줄이 그대로인지 diff로 본다.
3. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `operations.md`를 가리키는 「규칙 따름」 줄 셋은 고치지 않는다.
