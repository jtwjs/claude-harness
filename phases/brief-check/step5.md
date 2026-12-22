# Step 5: open-callers

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-7
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」 첫째 PR 표의 `dispatch.md` · `doorbell.md` · `implement.md` · `tracks.md` · 점검 스킬 줄 · 「배포와 롤백」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-101 지시문은 세션을 열기 전에 검사한다
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/sdd/references/implement.md (통째로)
- plugins/claude-harness/skills/conductor/references/doorbell.md (통째로)
- plugins/claude-harness/templates/.claude/references/tracks.md: 「새 세션은 이 대화를 모른다」 문단
- plugins/claude-harness/skills/harness-doctor/SKILL.md: 참조 글과 틀 사본을 보는 점검 항목
- plugins/claude-harness/docs/principles/write-for-agents.md: 파일 이름만 확인한다
- plugins/claude-harness/skills/conductor/SKILL.md · plugins/claude-harness/skills/conductor/references/decisions.md: 「끝나면 지휘에 보고」가 든 줄만

## 의도

- 채우는 수용 조건: AC-5 · AC-7 — 세션 여는 명령의 새 인자와 뺀 칸을, 그것을 부르거나 읽는 글에 맞춘다

## 작업

- `dispatch.md`
  - 세션 여는 명령 줄에 `--brief '<지시문 파일 절대 경로>'`를 더한다
  - 종료 코드를 읽는 두 줄 아래에 한 줄을 더한다: 「스크립트가 종료 3(지시문 검사 실패)이면 열지 않는다. 표준 오류에 나온 빠진 칸을 지시문에 채우고 다시 부른다」
  - 「보내기 전에 겹침을 본다」 문단의 「이번 step 범위의 step 파일」을 「이번에 넘기는 step 파일」로 고친다(「step 범위」 칸이 없어졌다)
  - 지시문을 채워 넘기는 문단에 두 줄을 더한다: 「이미 떠 있는 세션에는 지시문 본문이 아니라 지시문 파일의 경로를 메시지로 보낸다. 보내기 전에 `python3 "$(claude-harness root)/scripts/brief_check.py" <지시문 파일>`을 돌리고, 종료 0일 때만 보낸다」 · 「지시문의 글은 `${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-agents.md`를 따라 쓴다」
  - 의도 카드의 「범위 밖」과 새 규칙 트랙의 한 줄을 지시문 「금지」에 적으라는 줄이 있으면 「가리킴 줄 아래에 적는다」로 고친다. `grep -n '범위 밖\|금지' dispatch.md`로 찾는다
- 지시문 틀(`plugins/claude-harness/templates/.claude/references/track-brief.md`)의 「의도」 줄 값에서 「사용자가 친 글을 그대로 옮기지 않는다.」 바로 뒤에 한 문장을 더한다: 「사용자가 말하지 않은 것은 채우지 않고 질문으로 남긴다.」
- `implement.md`: 구현 세션 여는 명령에 `--brief '<지시문 파일 절대 경로>'`를 더하고, 「종료 1 … 이나 2 … 면」 문장에 「3(지시문 검사 실패)」을 더한다. 3이면 실패 출력을 지휘에 보낸다
- `doorbell.md`: 「트랙 지시문을 넘긴다」 줄의 내용을 「채운 `track-brief.md`의 파일 경로(§5). 본문을 붙이지 않는다」로 고친다
- `tracks.md`: 지시문에 넣으라는 「최소한:」 목록에서 계약 경로와 완료 조건을 말하는 항목을 새 틀에 맞춘다(계약 경로는 「소유 경로」 칸에 같이, 완료 조건은 공통 글)
- `harness-doctor/SKILL.md`: 점검 항목에 한 줄을 더한다. 레포에 `.claude/references/track-brief.md` 사본이 있고 그 안에 `step 범위`나 `## 의존`이 있으면 「옛 지시문 틀 사본이 있다. 지시문은 플러그인 틀로 쓴다」를 알린다. 이 스킬의 다른 줄은 고치지 않는다
- 틀에서 본문이 공통 글로 옮겨진 절을 옛 자리로 부르는 글을 맞춘다. `track-brief 「끝나면 지휘에 보고」`를 `공통 글(\`${CLAUDE_PLUGIN_ROOT}/docs/track-common.md\`) 「끝나면 지휘에 보고」`로 고친다: `skills/conductor/SKILL.md` · `skills/conductor/references/decisions.md` · `skills/conductor/references/doorbell.md`. 그 줄의 다른 글자는 고치지 않는다
- `dispatch.md`에서 새 규칙 한 줄을 지시문 「진행 방식」에 넣으라는 줄과 틀의 「금지」를 부르는 줄은 「지시문의 그 절 가리킴 줄 아래에 적는다」로 맞춘다
- 고친 뒤 `grep -rn 'track-brief 「' plugins/claude-harness`로 남은 줄을 보고, 틀에 남아 있는 칸(표의 줄 · 「개인 기록 관련 사실」 · 「열린 이슈」)을 부르는 줄만 남았는지 본다
- 고친 뒤 `grep -rn 'session_open.py" render' plugins/claude-harness`의 모든 줄에 `--brief`가 있는지 본다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- `grep -rn 'session_open.py" render' plugins/claude-harness | grep -vc -- '--brief'` 가 0
- `grep -rn 'step 범위' plugins/claude-harness | grep -v 'harness-doctor'` 가 0줄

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
- 이 step만의 멈춤 조건: `tracks.md`의 그 목록이 규칙 파일(`templates/.claude/rules/`)을 같이 고쳐야 맞으면 멈추고 보고한다
