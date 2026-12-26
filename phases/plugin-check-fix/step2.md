# Step 2: guard-commit

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-check-fix-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-6 · AC-10 · AC-11 · 「상황별 동작」
- docs/plans/plugin-check-fix-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 전부 · 「상세 설계」의 「커밋 판정 순서」 · 「기록」 · 「거절 글」
- docs/hook-authoring.md: 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/lib/shared_commit.py
- plugins/claude-harness/hooks/lib/commit_sweep.py(`-a`를 알아보는 함수 · `toplevel`)
- plugins/claude-harness/hooks/lib/worktree_session.py(`pieces` · `resolve`)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-6, AC-10, AC-11. 셸로 쓴 코드는 파일 수정 도구를 거치지 않아 짝 테스트 검사가 한 번도 돌지 않는다. 커밋은 어느 길로 썼든 지나는 자리다
- `tdd: false` 이유: 플러그인에는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 확인은 장면 모음과 직접 돌린 출력으로 한다

## 작업

- 검증 세션이 넘기기 전에 AC마다 장면을 더해 커밋한다. 고치기 전 훅에서는 막는 장면이 실패한다
- `shared_commit.py`: `main`의 호출 나누기를 `split_calls(cmd, cwd) -> (calls, lost)`로 뽑고 `main`이 그것을 쓴다. `calls`는 지금과 같은 목록이다. `lost`는 폴더를 못 푼 `git commit`이 있거나 `pieces`가 못 나눴으면 참이다. 공유 파일 훅의 판정은 바꾸지 않는다
- `tdd_guard.py`에 `commit(payload)`를 더한다. `shared_commit`은 이 함수 안에서만 import한다
  - `git commit`마다 ARCHITECTURE 「커밋 판정 순서」를 따른다. 미리 보기와 경로를 파일에서 읽는 꼴은 `Unknown`으로 온다. 미리 보기는 지나가고 나머지는 `unknown`이다
  - 커밋에 들어갈 파일을 두 묶음으로 모은다. ① 색인에서 올 것: 경로 없는 커밋의 `git diff --cached --name-only --no-renames -z` ② 폴더에서 올 것: 앞선 `add`가 담을 것, `-a`면 추적하는 바뀐 파일(`git diff --name-only --no-renames -z`), 경로를 준 커밋이면 `going_in`의 결과. 둘 다 든 파일은 ②로 본다
  - 앞선 `add`는 `staged_before`에 `add` 호출만 넘겨 얻는다. 경로 없는 `-A` · `--all` · `-u` · `--update`는 폴더를 레포 최상위로, 경로를 `.`으로 바꿔 넘긴다
  - 앞선 `rm` · `mv`는 따로 `staged_before`에 넘긴다. 나온 것 가운데 지금 색인에 있는 파일은 이 커밋에서 없어질 파일이라 후보에서 뺀다
  - 지운 파일을 뺀다: ②인데 색인에 있고 폴더에 없거나, 색인과 폴더에 없고 `HEAD`에 있는 파일이다
  - 색인 · 폴더 · `HEAD` 어디에도 없는데 이름으로 담긴 파일은 `after=None`으로 판정한다
  - 이름만 바꾼 파일을 뺀다: 이 커밋에서 지우는 파일의 옛 해시(`git diff HEAD --raw --no-renames --no-abbrev -z`의 D 줄)와 후보의 해시가 같으면 뺀다. 후보의 해시는 ①이면 색인의 것, ②면 `git hash-object`다. `HEAD`가 없으면 지운 파일도 없다
  - 대상 · 면제에 안 걸리는 파일은 git을 더 부르기 전에 거른다
  - `coming`은 두 묶음에서 지운 파일을 뺀 것이다
  - 커밋이 여럿이면 첫 막음에서 멈춘다. 막음이 없으면 `error` · `badinput` · `unknown`, `pass`, `off` · `nocfg` 순서로 앞선 것을 기록한다. 짝 없는 파일이 없으면 결과는 `pass`다
  - `REVERT_HEAD` · `SQUASH_MSG`는 `shared_commit.RECEIVING`을 고치지 않고 이 파일의 상수로 더한다
- 거절 글의 「대신 할 일」 바로 아래에 이 줄을 글자 그대로 넣는다: `  들어갈 파일이 아니면: 빼는 명령과 커밋을 따로 부르거나, 안 바뀐 파일의 경로를 빼고 다시 부릅니다.`
- 거절 글은 머리에 `[tdd-guard]`를 달고, 막힌 파일마다 기대 경로를 적는다. 파일은 10개까지 보이고 나머지는 개수로 적는다. 여전히 되는 것: 테스트를 먼저 쓴 뒤 같은 커밋 · 대상 밖이나 면제 파일의 커밋 · 지우기만 한 커밋
- `tdd-guard.sh`: 입력을 먼저 받아 `tool_name`을 본다. `Bash`면 세션 폴더의 설정을 보지 않는다. `commit` 글자가 없으면 파이썬을 띄우지 않고 `pass`(상세 빈칸)로 끝난다. 그 밖의 도구는 지금 순서 그대로다. 커밋을 본 줄의 상세는 `commit`이다
- `tdd-guard.sh` 머리 주석을 docs/hook-authoring.md의 틀로 채운다. 배경 사고: 세션이 코드를 모두 셸로 써서 이 훅이 한 번도 돌지 않았다(2026-12-26). 틀리는 방향: 덜 막기. 더 막는 것 하나는 같은 명령에서 만들 파일이다. 놓치는 꼴은 적지 않는다
- `hooks.json`: `Bash` 묶음에서 `shared-commit.sh` 바로 뒤에 `tdd-guard.sh`를 더한다
- `docs/after-install.md`의 `.claude/harness.json`이 있는 레포 목록의 첫 줄에서 `tdd-guard`를 떼어 따로 한 줄로 만든다
  - 지금: ``- `tdd-guard` · `auto-format` · `cadence-reminder` · `prod-db-check` ``
  - 새 글자 첫 줄: ``- `auto-format` · `cadence-reminder` · `prod-db-check` ``
  - 새 글자 둘째 줄: ``- `tdd-guard`(`tdd.enabled`가 `true`일 때만 막는다. 파일 수정 도구와 셸의 `git commit`에서 돈다. 커밋은 그 커밋이 가는 레포의 설정으로 본다) ``

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 종료 0
- `python3 scripts/hook-scenes.py` 종료 0. 공유 파일 커밋 훅(`shc`) 장면과 기존 `tdd-*` 장면의 기대 값은 바뀌지 않는다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 `python3 scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. ARCHITECTURE의 「경계 · 의존 방향」과 「불변 규칙」에 대조한다.
3. 결과는 검증 세션이 `phases/plugin-check-fix/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
