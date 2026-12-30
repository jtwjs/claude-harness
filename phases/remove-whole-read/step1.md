# Step 1: move-shared-helpers

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-62
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-13 · 「코드 지도」의 PR 3 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-139의 「같이 쓰던 함수의 자리」
- docs/hook-authoring.md(훅 파일을 고칠 때)
- `plugins/claude-harness/hooks/lib/whole_read.py`: 옮길 함수의 원문

## 의도

- 채우는 수용 조건: AC-62. 훅을 지우기 전에, 그 본체에 기대던 훅을 떼어 낸다

## 작업

- 아래 넷을 부르는 파일로 옮긴다. 함수의 글자와 설명 줄은 바꾸지 않는다. 부르는 자리의 `whole_read.` 앞말만 뗀다
  - `COMMAND_SUB` → `plugins/claude-harness/hooks/lib/worktree_read_first.py`(상수라 파일 위에 둔다)
  - `number` · `count_lines` → `plugins/claude-harness/hooks/lib/transcript_reads.py`
  - `pattern_re` · `matches` → `plugins/claude-harness/hooks/lib/shared_commit.py`
  - `git_top` → `plugins/claude-harness/hooks/lib/stage_reread.py`
- 네 파일에서 `import whole_read`와 그 옆 설명을 지운다. `stage_reread.py`의 것은 함수 안에 있다. 새로 필요한 표준 모듈(`re` 등)만 불러온다
- 새 공통 모듈을 만들지 않는다. `whole_read.py`는 이 step에서 고치지도 지우지도 않는다(다음 step이 지운다)
- 옮길 함수가 `whole_read.py`의 다른 이름에 기대면 멈추고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -n 'whole_read' -- plugins/claude-harness/hooks/lib/transcript_reads.py plugins/claude-harness/hooks/lib/worktree_read_first.py plugins/claude-harness/hooks/lib/shared_commit.py plugins/claude-harness/hooks/lib/stage_reread.py`가 0줄이다
- 검증 세션: `python3 scripts/hook-scenes.py`의 어긋남 0
- 검증 세션: 이 PR 앞(84253e45)의 훅과 새 훅의 `worktree-read-first` · `shared-commit` · `stage-reread` · `stop-gate`에 막을 입력과 지나갈 입력을 똑같이 넣어, 출력 · 종료 코드 · 기록의 결과와 상세가 같다(AC-62)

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
