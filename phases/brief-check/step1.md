# Step 1: brief-template

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · AC-29
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-14 · 「코드 지도」 첫째 PR 표의 공통 글과 `templates/.claude/references/track-brief.md` 줄 · 「상세 설계」의 「지시문 검사」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-101 지시문은 세션을 열기 전에 검사한다
- plugins/claude-harness/templates/.claude/references/track-brief.md (통째로. 고칠 대상이다)

## 의도

- 채우는 수용 조건: AC-7 · AC-29 — 지시문 틀에서 안 읽히는 칸을 빼고 매번 같은 글을 공통 글로 옮긴다

## 작업

- 새 파일 `plugins/claude-harness/docs/track-common.md`(공통 글)를 만든다. 제목은 `# 트랙 공통 글`. 지금 틀의 아래 글을 글자 그대로 옮긴다. 절 제목도 그대로 쓴다(`## 완료 조건` · `## 보고할 곳` · `## 진행 방식` · `## 금지` · `## 끝나면 지휘에 보고`)
  - 표의 「완료 조건」 줄의 값 칸 글 전체 → `## 완료 조건` 아래 한 문단
  - 표의 「보고할 곳」 줄의 값 칸에서 `` `conductor` — `` 뒤의 글(`SendMessage`로 보낸다 … 검증 세션에 보고한다) → `## 보고할 곳` 아래 한 문단. 앞의 받는 쪽 이름은 틀에 남는다
  - `## 진행 방식` · `## 금지` · `## 끝나면 지휘에 보고` 세 절의 본문 전체
- 틀(`track-brief.md`)을 고친다
  - 표에서 「이번 phase」 · 「step 범위」 · 「계약 경로」 세 줄을 지운다. 「소유 경로」 줄 끝에 「계약 파일이 있는 트랙은 그 경로도 여기에 적는다(소비 트랙은 거기서 만든 생성 타입만 쓴다)」를 더한다
  - `## 의존` 절을 지우고, 그 안의 지시를 「열린 이슈」 표 바로 아래 한 줄로 옮긴다: `- 선행 이슈가 열려 있는 일은 시작하지 않는다`
  - 표의 「완료 조건」 줄을 지운다. `## 진행 방식` · `## 금지` · `## 끝나면 지휘에 보고` 세 절의 본문을 지운다. 그 자리에 가리킴 줄 넷을 둔다. 절 제목 넷(`## 완료 조건`을 새로 더해 넷)을 두고, 제목 아래 첫 줄은 모두 같은 꼴이다: `` - `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md` 「<절 이름>」을 따른다 ``
  - 가리킴 줄 넷 위에 한 줄을 둔다: 「가리킴 줄 아래에 이 트랙에만 걸리는 줄을 더 적을 수 있다」
  - 표의 「보고할 곳」 줄의 값은 `` `conductor` — 보내는 법은 공통 글 「보고할 곳」 ``으로 줄인다
  - 표의 「의도」 줄 값 끝에 더한다: 「이 칸 안에 `기준:`으로 시작하는 줄을 하나 둔다. 지휘가 뜻을 정돈해 쓰고 사용자가 동의한 할 일 한 줄이다. 사용자가 친 글을 그대로 옮기지 않는다. 모르면 `기준: 없음: <이유>`」
  - 표 위 머리 글에 한 줄을 더한다: 「칸을 지우지 않는다. 쓸 것이 없으면 「없음」이나 「해당 없음: <이유>」를 쓴다. 이유 없는 「해당 없음」은 검사가 막는다」
  - 「멈출 조건」 줄의 `「진행 방식」 · 「금지」의 공통 멈춤만 있으면`은 그대로 둔다
- 채울 칸은 14개가 된다: 표의 12줄(트랙 · 소유 경로 · 바꿀 파일 · 멈출 조건 · 사람이 볼 것(후보) · 세션 이름 · 세션 역할 · 의도 · 설계서 · effort · 보고할 곳 · 주 레포) + 「개인 기록 관련 사실」(표의 줄과 절을 하나로 센다) + 「열린 이슈」
- 옮긴 글은 한 글자도 바꾸지 않는다(R-14). 바꿔야 하는 줄이 있으면 고치지 말고 그 줄을 검증 세션에 알린다. 틀 안에서 서로 가리키던 말(「위 조건을」 · 「아래 「올릴 것」」 등)은 같은 공통 글 안에 같이 옮겨지므로 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- `grep -c 'step 범위\|^## 의존\|이번 phase\|계약 경로' plugins/claude-harness/templates/.claude/references/track-brief.md` 가 0
- `grep -c '선행 이슈가 열려 있는 일은 시작하지 않는다' plugins/claude-harness/templates/.claude/references/track-brief.md` 가 1
- 고치기 전 틀(`git show origin/main:plugins/claude-harness/templates/.claude/references/track-brief.md`)의 옮기는 글과 `plugins/claude-harness/docs/track-common.md`를 줄 단위로 견줘 다른 줄이 0줄(AC-29). 검증 세션이 견준다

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
- 이 step만의 멈춤 조건: 옮기는 글에 틀의 다른 칸을 이름으로 가리키는 줄이 있어 옮기면 뜻이 끊기면, 고치지 말고 그 줄을 보고한다
