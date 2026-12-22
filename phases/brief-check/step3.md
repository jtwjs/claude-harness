# Step 3: brief-check-script

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4 · AC-6 · AC-7 · AC-31 · AC-40 · AC-41
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · 「코드 지도」의 `scripts/brief_check.py` · 「상세 설계」의 「지시문 검사」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-101 지시문은 세션을 열기 전에 검사한다
- plugins/claude-harness/skills/sdd/scripts/design_doc_check.py (틀에서 칸 이름을 읽어 검사하는 본보기. 종료 코드와 출력 꼴을 따른다)
- plugins/claude-harness/templates/.claude/references/track-brief.md (step 1이 고친 틀)
- docs/hook-authoring.md는 읽지 않는다(훅이 아니다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-6 · AC-7 · AC-31 · AC-40 · AC-41 — 칸을 뺀 지시문을 종료 코드로 가르는 검사를 만든다

## 작업

- 새 파일 `plugins/claude-harness/scripts/brief_check.py`. 표준 라이브러리만 쓴다. 파일을 고치지 않는다
- 부르는 꼴: `brief_check.py <지시문.md> [--template <틀.md>]` · `brief_check.py --count [--template <틀.md>]`(틀의 채울 칸 수만 낸다). 틀의 기본값은 이 파일 기준 `../templates/.claude/references/track-brief.md`
- 칸 이름은 틀에서 읽는다(R-1). 코드에 칸 이름 목록을 적지 않는다
  - 표의 칸: 틀의 첫 표(머리 `| 항목 | 값 |`)의 첫 열
  - 절: 틀의 `## ` 제목. 제목에서 ` (` 뒤는 떼고 견준다(「열린 이슈」)
  - 가리킴 절: 제목 아래 첫 목록 줄이 `track-common.md`를 품은 절. 지시문에 그 제목과 그 줄이 있는지만 본다. 그 아래 더 적은 줄은 보지 않는다
  - 채울 칸 수: 표의 칸 수 + 가리킴 절이 아닌 `##` 절 수 − 표의 칸과 이름이 같은 절 수
- 지시문에서 보는 것
  - 표의 칸마다: 줄이 없다 · 값이 비었다 · 값이 「해당 없음」뿐이다(「해당 없음: <이유>」와 「없음」은 통과) · 틀의 값에 `<…>` 자리표시가 있는데 지시문의 값이 틀의 값과 글자까지 같다. 틀의 값에 자리표시가 없는 칸은 글자가 같아도 통과다
  - 절마다: 제목이 없다
  - 「의도」 칸의 값에 `기준:`으로 시작하는 구절이 없다(표 한 줄 안이므로 줄 처음이 아니라 값 안의 `기준:` 글자를 찾는다). 「기준: 없음: <이유>」는 통과
- 출력과 종료 코드: 통과면 표준 출력 「통과: N칸」 · 종료 0. 빠진 것이 있으면 한 줄에 하나씩 `빠진 칸: <이름> — <까닭>` · 종료 1. 지시문이나 틀을 못 읽거나 틀에서 칸을 하나도 못 찾으면 이유를 표준 오류로 · 종료 2(R-3)
- 가린 샘플(지시문의 표 두 줄): `| 트랙 | \`abc\` (라벨 \`track:abc\`) |` · `| 바꿀 파일 | 해당 없음: 설계 전 |`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- `python3 plugins/claude-harness/scripts/brief_check.py --count` 출력이 14 (AC-7)
- 검증 세션이 임시 폴더에 지시문을 만들어 AC-1 · 2 · 3 · 4 · 6 · 31 · 40 · 41을 돌린다. AC-6은 틀 사본의 표에 줄 하나를 더해 `--template`으로 넘긴다

## 검증 절차

1. 검증 세션이 위 명령과 「의도」의 수용 조건을 임시 폴더에서 돌린다. 구현 세션은 문법 검사만 돌려도 된다
2. `docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md`의 「경계 · 의존 방향」과 적힌 불변 규칙에 대조한다
3. 결과는 검증 세션이 `phases/brief-check/index.json`의 이 step에 적는다(`completed` + `summary` · `error` + `error_message` · `blocked` + `blocked_reason`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- `.claude/rules/` · `CLAUDE.md` · `plugins/claude-harness/templates/.claude/rules/`는 고치지 않는다
- 이 레포는 공개다. 사람 이름 · 홈 경로 · 지시문의 글을 코드 · 글 · 커밋에 쓰지 않는다
