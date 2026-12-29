# Step 2: deny-row-keys

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (훅을 고치기 전에 통째로 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1, AC-16
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-9 · R-13 · 「코드 지도」의 `rule_log.py` · `hook-log.sh` 행(PR 1) · 「상세 설계」의 「규칙 기록의 새 키」 줄
- docs/plans/plugin-observe-2026-12-29/ADR.md: D5 「빠진 칸과 줄을 싣는 자리」 · D2 「판정 기록의 자리와 꼴」의 「그 구분은 첫 PR에서 거절 줄에 적는다」
- plugins/claude-harness/hooks/lib/rule_log.py (통째로. `base()` · `Repo.branch()` · `deny()` · `deny_extra()`)
- plugins/claude-harness/hooks/lib/hook-log.sh (통째로. `hook_log()`의 레포 칸을 구하는 줄 · `hook_log_on_exit()` · `hook_log_deny()`)
- scripts/hook-scenes.py: `rlh()` · `hlr()` · `logged()` · `setup_rules()` · `setup_plain()`과, `SCENES` 안에서 `rule_log.py`의 `deny`를 부르는 장면

## 의도

- 채우는 수용 조건: AC-1(거절 줄에 브랜치 칸과 폴더 이름 칸) · AC-16 가운데 거절 줄의 출처 키(프로젝트 훅이면 `project`, 하네스 훅이면 키 없음). AC-16의 훅 기록 출처 칸은 이 phase가 아니다(셋째 PR)
- 관측 스크립트(step 3)가 「이 일의 거절 줄」을 브랜치 칸으로 고르고, 기록 훅(step 5)이 `rule_ver`를 출처로 가른다

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`
  - `base()`가 내는 줄에 `dir` 키를 더한다. 값은 훅 기록의 레포 칸과 같은 법의 폴더 이름이다(`hook-log.sh`의 `hook_log()`가 구하는 법: 훅이 정한 레포 → 세션을 연 폴더 → 지금 폴더의 마지막 마디, 홈 폴더는 `~`, 비면 `?`). `base()`를 쓰는 줄(판정 · 실림 · 다시 실음 · 거절) 모두에 붙는다. `signal()`의 줄은 `base()`를 안 쓴다. 그 줄에도 같은 값을 더한다
  - 거절 줄에 `branch` 키를 더한다. `Repo.branch()`를 쓴다. 못 구하면 키를 뺀다. 거절 한 번에 git이 쓰는 시간의 합은 지금 상한(`DENY_GIT_BUDGET`) 그대로다. 상한을 올리지 않는다(R-9)
  - 거절 줄에 `origin` 키를 더한다. 프로젝트 훅의 거절이면 값 `project`, 하네스 훅의 거절이면 키를 뺀다. 가르는 재료는 `hook-log.sh`가 넘긴다(아래). 재료가 없거나 자리를 모르면 `project`다
  - 이미 있는 키(`t` · `repo` · `session` · `at` · `commit` · `dirty` · `source` · `harness` · `rule` · `result` · `tool` · `cmd` · `detail` · `call`)의 이름과 뜻을 바꾸지 않는다(R-1). `source`는 그대로 `hook`이다
  - 새 키를 못 구해도 거절 줄은 지금 칸으로 남긴다. `deny()`의 지금 예외 처리와 같은 방향이다
  - 머리 주석의 「모든 줄의 칸」 · 「거절 줄」 설명에 새 키를 더한다
- `plugins/claude-harness/hooks/lib/hook-log.sh`
  - `hook_log_deny()`가 `rule_log.py deny`를 부를 때 두 값을 환경 변수로 넘긴다: 레포 칸의 폴더 이름을 구할 재료(`hook_log()`가 쓰는 그 값)와, 기록 함수를 부른 훅 파일이 플러그인 폴더 안인지
  - 「플러그인 폴더 안」은 `hook-log.sh`를 불러온 훅 파일의 자리(`BASH_SOURCE`)가 `HOOK_LIB_DIR`의 위 폴더(`hooks/`)를 품은 플러그인 폴더 아래인지로 본다. 링크는 풀어서 견준다. 못 구하면 프로젝트 훅으로 본다
  - `hook_log()`의 한 줄 꼴(칸 일곱)은 이 step에서 바꾸지 않는다. 훅 기록의 여덟째 · 아홉째 칸은 셋째 PR이다
  - 프로세스를 늘리지 않는다. `hook_log()`는 모든 Bash 호출마다 돈다. 새 계산은 막았을 때(`hook_log_deny()`)에만 한다
- 하네스 레포 `scripts/hook-scenes.py`에 장면을 더한다
  - AC-1: 워크트리의 작업 브랜치에서 하네스 훅(예: `block-dangerous-bash.sh`)이 호출 하나를 막는다. 거절 줄에 `branch`가 그 브랜치 이름으로, `dir`가 그 워크트리 폴더의 이름으로 있고, 전부터 있던 키가 그대로 있다
  - AC-16(거절 줄): 플러그인 폴더 밖에 둔 훅 파일이 `hook-log.sh`를 불러와 호출 하나를 막는다. 거절 줄에 `origin`이 `project`다. 하네스 훅이 막은 거절 줄에는 `origin` 키가 없다
  - 브랜치가 없는 상태(detached HEAD)에서 막으면 `branch` 키가 없고 줄은 남는다
  - 판정 줄 · 실림 줄에도 `dir`가 있다(이미 있는 `rlh` 장면에 단언을 더하거나 장면을 하나 더한다)
- 구현 세션은 `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌려도 된다. 이 레포의 테스트 명령은 문법 검사이고, 장면 모음은 테스트 파일이 아니다. 장면 모음은 시간 제한 10분으로 부른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0이고, 위 장면 넷이 출력에 통과로 나온다
- 위 장면에서 `origin` · `branch` · `dir`를 더하는 줄을 지운 사본은 그 장면이 실패한다(검증 세션이 `python3 scripts/undo-check.py`나 손으로 본다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 장면마다 단언이 수용 조건의 Then 문장을 그대로 보는지 읽는다. `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 경계 규칙(R-1 · R-9)과 대조한다.
3. 결과는 검증 세션이 `phases/observe-judge/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 거절 줄에 명령 글 · 경로 · 까닭 글을 더하지 않는다. `dir`는 폴더의 마지막 마디뿐이다.
- 이 step만의 멈춤 조건: 출처를 가를 재료(`BASH_SOURCE`)가 EXIT trap 안에서 훅 파일을 가리키지 않으면 `blocked`로 알린다. 다른 재료를 지어내지 않는다.
