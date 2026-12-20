# Step 3: seat-sync-stalled

## 읽어야 할 파일

- dotfiles/herdr/seat/seat.py: `gh_scan` · `_gh_failed` · `count_first_parent` · `render_panel`(「볼트와 릴리스」) · `conductor_script` · `_utc_epoch`
- plugins/claude-harness/hooks/lib/paths.py: `machine <키>`
- dotfiles/README.md: 「자동 받기」와 그 위의 흐름 그림

## 의도

- 설정을 오래(1시간) 못 받으면 상태판에 보인다. 지금 있는 줄은 합치기 전 레포 이름 `claude-dotfiles`를 찾고 있어 나오지 않는다

## 작업

`seat.py`

- `gh_scan`의 `elif name == "claude-dotfiles"` 갈래를 빼고, 레포를 다 돈 뒤 받는 폴더를 한 번 본다
  - 받는 폴더: 설치된 하네스의 `hooks/lib/paths.py machine syncCheckout` 출력. 플러그인 자리는 `harness_plugin()`의 `installPath`로 안다. 비었거나 못 읽으면 이 칸은 빈 값이고 줄이 안 나온다
  - 원격 커밋 목록은 지금 하네스 갈래처럼 `_commit_rows(["api", "repos/{owner}/{repo}/commits?per_page=100"], <받는 폴더>)`로 읽는다. 로컬 `origin/main`은 받기가 멈추면 같이 낡을 수 있어 쓰지 않는다
  - 받는 폴더의 `HEAD`에서 첫 부모를 따라 새 커밋 수와, 그중 가장 오래된 것(`HEAD` 바로 다음)의 `commit.committer.date`를 얻는다. 머지 커밋이 데려온 옛 커밋의 날짜를 쓰지 않는다
  - 담는 꼴: `{"behind": <수 또는 None>, "since": <초 또는 None>, "lost": <목록은 읽었는데 HEAD가 없으면 참>}`
- `render_panel`: 「dotfiles sync 필요」 줄을 바꾼다
  - 새 커밋이 1개 이상이고 `since`에서 1시간이 지났으면: `설정 자동 받기 멈춤 · <n>시간째 · 새 커밋 <m>`. 1시간이 안 됐으면 줄이 없다
  - `lost`면: `설정 자동 받기 모름 · 받는 폴더의 커밋이 최근 100개에 없음`
  - 1시간은 이름 있는 상수로 둔다
- gh가 실패한 바퀴는 지난 값을 그대로 쓴다. 지난 값이 옛 꼴이거나 없어도 죽지 않는다
- 화면 자료 꼴을 적은 설명이 있으면 같이 고친다. `claude-dotfiles`를 찾는 다른 코드가 없는지 grep으로 본다

`dotfiles/README.md`

- 「자동 받기」 흐름과 그 위의 `./sync.sh` 흐름: 안 올린 변경이 원격 main과 모두 똑같으면 되돌리고 이어서 받는다. 하나라도 다르면 멈추고 그대로 둔다. 견준 커밋을 그대로 받는다
- 멈춘 것은 상태판에 1시간 뒤부터 보인다. 맥이 자다 깨면 다음 받기(15분 안)까지 잠깐 보일 수 있다
- 손으로 `./sync.sh`를 돌릴 때도 같다고 적는다. 지금은 안 올린 변경이 있으면 늘 멈춘다고 적혀 있다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0. `seat.py`는 파이썬 3.9 문법이다
- 바꾼 파일은 `dotfiles/herdr/seat/seat.py` · `dotfiles/README.md` 둘이다
- 검증 세션이 가짜 `gh`와 임시 받는 폴더로 본다: 새 커밋 없음 · 59분 · 61분 · `HEAD`가 목록에 없음 · 설정 없음 · gh 실패

## 금지사항

- step 1과 같다. 실제 상태판에 깔거나 다시 띄우지 않는다. 새 상태 파일을 만들지 않는다
