# Step 1: hook-source-no-fork

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md(훅 파일을 고칠 때)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-34 · AC-36
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-7 · 「공통 관심사」의 비용
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 막기 전 훅의 시간
- plugins/claude-harness/hooks/stage-follow.sh: 이미 새 꼴로 부르는 줄(본보기)

## 의도

- 채우는 수용 조건: AC-34 · AC-36. 칸을 더하기 전에 막기 전 훅의 시간을 줄인다

## 작업

- `plugins/claude-harness/hooks/`의 막기 전 훅 열을 고친다: `block-dangerous-bash.sh` · `identifier-check.sh` · `worktree-guard.sh` · `commit-sweep.sh` · `worktree-read-first.sh` · `shared-commit.sh` · `whole-read.sh` · `stage-reread.sh` · `var-hangul.sh` · `tdd-guard.sh`
- 기록 함수를 불러오는 줄의 `$(dirname "${BASH_SOURCE[0]}")`를 `${BASH_SOURCE[0]%/*}`로 바꾼다. 그 뒤의 `2>/dev/null ||` 갈래는 글자 그대로 둔다
- 같은 파일에서 `lib/`의 파이썬 자리를 구하는 다른 `dirname`도 같은 꼴로 바꾼다. `whole-read.sh`의 `HERE`는 `$(cd … && pwd)` 대신 `${BASH_SOURCE[0]%/*}`다. 바꾸기 전에 그 줄 앞에서 훅이 지금 폴더를 옮기는지 본다. 옮기면 상대 경로가 틀어지니 그 줄은 두고 알린다
- 훅은 `hooks.json`에서 늘 폴더가 붙은 경로로 불린다. 폴더 없이 파일 이름만으로 부르는 때는 맞추지 않는다
- 판정 · 출력 글 · 기록 낱말은 한 글자도 바꾸지 않는다. 막기 전 훅이 아닌 훅의 `dirname`은 이번에 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c 'dirname' plugins/claude-harness/hooks/<훅 열>`이 모두 0이다(남긴 줄이 있으면 까닭이 끝 메시지에 있다)
- 검증 세션: `python3 scripts/hook-scenes.py`의 어긋남 0. 이 PR 앞의 훅(6b2f99cd)과 새 훅에 막을 입력과 지나갈 입력을 훅마다 넣어 출력 · 종료 코드가 같고 기록이 한 줄씩이다(AC-36)
- 검증 세션: 네 입력(`ls` · PR 만들기 · 제품 파일 고치기 · 회고에서 커밋)을 두 판에 번갈아 200번씩 넣어 가운데값이 모두 1.5ms 이상 짧다(AC-34)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/work-track/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 기록을 못 쓰거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1 · R-11). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
