# Step 10: ops-ledger-order-row

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다. step 9(실제 환경)보다 먼저 돈다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「상황별 동작」의 「업그레이드 · 「화면만」 · 전체 장부 있음」 행과 남기는 줄 표 · 「수용 조건」의 AC-1 · AC-9
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-4
- plugins/claude-harness/templates/stacks/ops/ledger/operations.md (고칠 파일)
- plugins/claude-harness/skills/harness-init/SKILL.md (고칠 파일. Read 도구로 통째로 읽는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-9 — 화면과 서버의 내보내는 순서 물음이 틀의 새 행이고, 화면만 맡는 사람의 장부에도 남는다

## 작업

고칠 파일은 둘이다. 있는 행의 항목 이름은 바꾸지 않는다(R-2).

1. `plugins/claude-harness/templates/stacks/ops/ledger/operations.md`의 「되돌리기」 표에서 `| 스키마 변경과 앱 배포 순서 | | | | |` 행 바로 아래에 새 행을 넣는다.

   - 더할 글자: `| 새 화면이 새 API를 부르면 화면과 서버 중 무엇을 먼저 내보내나 | | | | |`

2. 같은 파일의 주석 한 줄에서 낱말을 뺀다. 이 줄이 새 행의 까닭이다. 새 주석 줄은 쓰지 않는다. 바로 아래 `- 순서:` 줄은 그대로 둔다.

   - 지금: `- 순서(화면): 새 화면이 아직 없는 API · 컬럼을 불러 배포 사이에 오류가 난다`
   - 새 글자: `- 순서(화면): 새 화면이 아직 없는 API를 불러 배포 사이에 오류가 난다`

3. `plugins/claude-harness/skills/harness-init/SKILL.md` 「화면 배포만일 때 남기는 줄」 표의 「되돌리기」 행에 새 행을 맨 앞에 더한다.

   - 지금: `| 되돌리기 | 되돌리는 법 · 되돌리는 기준(숫자) · 되돌리기를 해 봤나 |`
   - 새 글자: `| 되돌리기 | 새 화면이 새 API를 부르면 화면과 서버 중 무엇을 먼저 내보내나 · 되돌리는 법 · 되돌리는 기준(숫자) · 되돌리기를 해 봤나 |`

4. 같은 파일 「운영 장부 올리기」 표의 `frontend` · 있음 행에서 첫 문장을 바꾼다. `other` · 있음 행은 그대로 둔다.

   - 지금: `틀에만 있는 행을 더하지 않는다. §4 「화면 배포만일 때 남기는 줄」에 없는 행 가운데`
   - 새 글자: `틀에만 있는 행은 §4 「화면 배포만일 때 남기는 줄」에 있는 것만 보여 주고 🙋 승인 뒤 더한다. 결정 칸은 「미정」이고, 배포 흔적(§4 「장부」 0번)이 없으면 「미정: 배포 전」이다. 그 표에 없는 틀의 행은 더하지 않는다. §4 「화면 배포만일 때 남기는 줄」에 없는 행 가운데`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -cF '새 화면이 새 API를 부르면 화면과 서버 중 무엇을 먼저 내보내나' plugins/claude-harness/templates/stacks/ops/ledger/operations.md plugins/claude-harness/skills/harness-init/SKILL.md`가 파일마다 1이다
- `grep -c 'API · 컬럼' plugins/claude-harness/templates/stacks/ops/ledger/operations.md`가 0이다
- `git diff --numstat`이 틀은 `2	1`, 스킬 글은 `2	2`다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 설치본의 글은 고치지 않는다.
- 있는 행의 항목 이름 · 채점 기준표 · 스크립트는 고치지 않는다.
