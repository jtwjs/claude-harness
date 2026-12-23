# Step 5: guard-docs-version

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「코드 지도」의 머지 조건을 따로 적은 글 · 버전 파일 셋 · 「코드 지도」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기
- plugins/claude-harness/skills/conductor/SKILL.md · plugins/claude-harness/skills/conductor/references/decisions.md · plugins/claude-harness/docs/track-common.md · plugins/claude-harness/skills/pr-write/SKILL.md: 머지 가드를 말하는 줄만(`grep -n '머지 가드\|pr_merge_ok\|자동 머지 조건'`)

## 의도

- 채우는 수용 조건: AC-1 — 가드가 조건을 모두 말한다는 사실을 따로 적은 글과 버전을 맞춘다

## 작업

- `grep -rnE '규칙 파일 변경 0|규칙 diff 없음|CI 통과|조건 미충족|첫 조건' plugins/`로 찾아, 「가드는 못 채운 조건 하나를 말한다」는 뜻으로 읽히는 줄이 있을 때만 고친다. 조건 이름 · 개수를 적은 줄은 그대로다. 찾은 글자와 「못 찾음」을 step `summary`와 PR 본문에 적는다
- 규칙 · 기준 글(`.claude/harness.json` `review.docPaths`)에 드는 파일(`decisions.md`)을 고치게 되면 고칠 줄의 지금 글자와 새 글자를 나란히 `summary`에 적는다. 고칠 줄이 없으면 그 파일을 건드리지 않는다
- 버전 파일 셋을 0.136.0으로 올린다: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`
- 소유 경로 밖 파일을 고쳐야 하면 멈추고 지휘에 보고한다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0(사본 짝 검사 포함)
- 버전 파일 셋의 버전이 모두 0.136.0이다

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-guard-reasons/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
