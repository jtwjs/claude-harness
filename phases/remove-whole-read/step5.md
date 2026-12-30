# Step 5: comment-hunter-tool-directives

`tdd: false`(사유: 하네스 레포 ADR-072. 규칙 글만 고친다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-67
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 PR 3 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-139의 「주석에 허락하는 것」
- `plugins/claude-harness/templates/.claude/rules/rule-writing.md`: 규칙의 꼴

## 의도

- 채우는 수용 조건: AC-67. 규칙은 도구가 읽는 지시를 모두 허락하는데 comment-hunter는 일부만 살린다. 글 리뷰 지적 6b21569-1을 고친다. 글자는 사용자가 확인했다(질문함, 2026-12-31)

## 작업

따로 된 커밋이다. `plugins/claude-harness/agents/comment-hunter.md`의 「살려 주는 예외」에서 아래 한 줄만 바꾼다.

- 지금: `- \`// prettier-ignore\`. 린트 억제는 그 규칙이 잘못됐거나 지나치게 깐깐하거나 스타일 전용일 때만 산다.`
- 바꾼 뒤: `- 도구가 읽는 지시(예: \`// prettier-ignore\`). 린트 · 타입 억제는 그 규칙이 잘못됐거나 지나치게 깐깐하거나 스타일 전용일 때만 산다.`
- 위 두 줄의 `\`는 이 글에서 백틱을 보이려고 붙인 것이다. 파일에는 넣지 않는다
- 「판정 전에」 절과 규칙 틀은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 이 커밋의 `git diff --numstat`이 `comment-hunter.md` 1 · 1이고 다른 파일이 없다
- 검증 세션: 바뀐 줄을 위 글자와 견주고, 그 줄만 다시 맞대기한다(AC-67)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/remove-whole-read/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 없앤 훅을 대신할 규칙이나 훅을 만들지 않는다. `stage-reread`의 판정과 글을 바꾸지 않는다. 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
