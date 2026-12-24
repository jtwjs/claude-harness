# Step 2: worktree-scan

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-11 · AC-12 · AC-13(자료 쪽)
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-6 · R-7 · R-8 · R-9 · R-10 · 「상세 설계」의 `worktrees` 칸 꼴 · 「값을 얻는 곳」 표의 하는 일부터 지워도 됨까지 · 「새로 두는 것」 · 「간격과 제한」
- .claude/rules/dotfiles-non-obvious-patterns.md: 터미널 · 보안 줄과 터미널 화면 줄. 첫 파일을 쓰기 전에 읽는다
- 따를 기존 패턴(`dotfiles/herdr/seat/seat.py`에서 이름으로 찾는다): `gh_scan` · `cleanup_candidates` · `parse_worktrees` · `conductor_conf` · `_run` · `LedgerState` · `run_plugin_script` · 읽기만: `plugins/claude-harness/scripts/worktree_files.py`

## 의도

- 채우는 수용 조건: AC-11 · AC-12 · AC-13(자료 쪽) — 워크트리 탭이 그릴 값을 상태판이 모아 `board.json`에 싣는다. 화면은 step 5가 그린다

## 작업

- `dotfiles/herdr/seat/seat.py`에만 쓴다. `plugins/` 아래 파일은 읽기만 하고 고치지 않는다
- 입출력 없는 함수: `parse_env_check(출력 글) -> {"kind", "env"}` · `parse_listeners(lsof 글) -> [(pid, 포트)]`
- `parse_env_check`는 첫 줄이 `종류: `로 시작하지 않으면 종류와 환경 파일을 둘 다 `None`(모름)으로 낸다. 「견줄 것이 없다」는 두 문구는 `plugins/claude-harness/scripts/worktree_files.py`의 `check`가 내는 글자를 읽어 맞춘다. 그 밖의 줄 꼴은 모름이다
- 가린 샘플(`check` 출력): 첫 줄 `종류: 역할 · 원본: /tmp/shop`, 이어 `같음  .env.local` · `다름  .env` · `없음  .env.test`. 줄의 첫 낱말만 세고 파일 이름만 싣는다. 환경 파일을 직접 열지 않는다
- 플러그인 스크립트는 이미 있는 `run_plugin_script` · `conductor_script`와 같은 길로 설치된 것을 찾아 따로 띄운다. 못 찾으면 모름이다
- git은 모두 `--no-optional-locks`로 부르고 환경에 `GIT_OPTIONAL_LOCKS=0`을 넣는다. 원격에서 새로 받는 명령(`fetch` · `pull` · `remote update`)을 부르지 않는다
- 「하는 일」은 ARCHITECTURE 「값을 얻는 곳」의 그 줄대로다. 브랜치 이름의 규칙을 풀어 읽지 않는다. 브랜치 없는 워크트리가 원격 기준 브랜치에 들어 있는지는 `git merge-base --is-ancestor HEAD origin/HEAD`로 본다
- 「받은 때」는 ARCHITECTURE 「값을 얻는 곳」의 그 줄대로다. 워크트리마다 `git rev-parse --git-path FETCH_HEAD`로 파일을 찾는다. 검증 세션이 보는 것: 지어낸 레포에서 새 커밋 없이 받은 뒤 받은 때가 새로워진다
- 원격에 안 올린 커밋: 따라가는 원격 브랜치가 있으면 `@{upstream}..HEAD`, 없으면 `git rev-list --count HEAD --not --remotes`. 이미 있는 GitHub 조회 결과(`gh_scan`이 내는 머지된 브랜치와 머리 커밋)에서 지금 커밋과 같은 머리가 있으면 0이다
- 서버: `lsof -nP -iTCP -sTCP:LISTEN -Fpn` 한 번, 나온 pid를 모아 `lsof -a -d cwd -Fpn -p <pid,…>` 한 번이다. 작업 폴더의 실제 경로가 워크트리 안인 포트만 그 줄에 단다
- 가린 샘플(`lsof -F`): `p4242` · `n*:3000` 이 한 줄씩. 작업 폴더 쪽은 `p4242` · `fcwd` · `n/tmp/shop-web`
- `WorktreeState`: `LedgerState`와 같은 꼴, 60초마다. 레포 하나가 실패해도 다른 레포는 싣는다
- 본 클론 줄은 싣지 않는다. 역할만 있고 워크트리가 없는 줄도 싣지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`). 검증 세션이 판정한다
- `tdd: false`. 사유: 이 레포는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 검증 세션이 지어낸 폴더에서 손으로 돌린 출력이 증거다
- 바뀐 파일이 「작업」에 적힌 파일뿐이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 검증 세션이 「의도」의 수용 조건을 지어낸 폴더(환경 변수로 돌린 상태 폴더 · 메모리 폴더 · 레포)에서 돌려 보고, `docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md`의 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/board-tabs/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `plugins/` 아래 파일은 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 메모리 폴더)를 읽지도 쓰지도 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다. 돌려 볼 때는 환경 변수(`SEAT_CLAUDE_PROJECTS` · `SEAT_CLAUDE_JSON` · `SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF`)로 지어낸 폴더를 가리킨다.
- 실제 휴지통에 파일을 보내지 않는다. 떠 있는 상태판 칸을 닫거나 깔린 상태판 파일을 손으로 바꾸지 않는다.
- 코드 주석 · 시험 자료에 사람 이름 · 홈 경로 · 실제 프로젝트 이름 · 실제 노트의 제목과 내용을 쓰지 않는다(공개 레포).
