# Step 2: scene-anchor

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-29
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」 첫째 PR 표의 하네스 레포 `scripts/hook-scenes.py` 줄
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 해당 없음
- scripts/hook-scenes.py: `track-brief.md`가 든 줄과 그 줄을 쓰는 함수(`check_merge`)만
- .claude/rules/non-obvious-patterns.md: 「머지 조건을 바꾸면」 줄

## 의도

- 채우는 수용 조건: AC-29 — 머지 조건 문단이 공통 글로 옮겨져, 그 문단을 글자로 찾는 개발 쪽 검사가 찾을 파일을 맞춘다

## 작업

- `scripts/hook-scenes.py`에서 머지 조건 글의 닻 목록에 있는 `plugins/claude-harness/templates/.claude/references/track-brief.md` 한 줄의 경로를 `plugins/claude-harness/docs/track-common.md`로 바꾼다. 닻 글자(「- 위 조건을 하나라도 못 채운 PR은 트랙이 머지하지 않는다」)는 그대로다
- 같은 파일의 머리 설명에 그 파일 이름을 적은 곳이 있으면 같이 맞춘다
- `plugins/claude-harness/hooks/block-dangerous-bash.sh`의 주석과 `plugins/claude-harness/skills/conductor` 아래 글에서 「지시문 틀의 머지 조건」처럼 틀을 머지 조건 글의 자리로 가리키는 줄을 `grep -rn 'track-brief' plugins/claude-harness scripts`로 찾아, 머지 조건을 가리키는 줄만 공통 글로 고친다. 틀 자체를 가리키는 줄은 그대로 둔다
- step 1 판정에서 나온 틀의 두 곳을 같이 고친다(`plugins/claude-harness/templates/.claude/references/track-brief.md`)
  - 가리킴 줄 넷의 꼴을 `` - `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`의 「<절 이름>」 절을 따른다 ``로 바꾼다. 받침에 따라 조사가 어긋나지 않게 하려는 것이다
  - 「개인 기록 관련 사실」 절 주석의 「나머지 네 칸은 지운다」를 「이 절 안의 나머지 작은 칸 넷은 지운다」로 바꾼다. 틀 머리의 「칸을 지우지 않는다」는 표의 줄과 `##` 절을 말한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- `python3 scripts/hook-scenes.py` 종료 0이고 출력에 `✗`가 0줄
- `grep -c '」 절을 따른다' plugins/claude-harness/templates/.claude/references/track-brief.md` 가 4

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
