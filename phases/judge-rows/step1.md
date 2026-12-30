# Step 1: judge-row-columns

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · AC-26
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-8 · 「상세 설계」의 「규칙 기록」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-137의 「D9 지킴의 자리」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/rule_log.py: 머리 글 · `Repo` · `stage_columns` · `track_column` · `base` · `place` · `read_report` · `judge`
- plugins/claude-harness/hooks/lib/stage_file.py의 `read` · plugins/claude-harness/hooks/lib/track_file.py의 `read`

## 의도

- 채우는 수용 조건: AC-9 · AC-26. 판정이 어느 작업의 어느 단계에서 나왔고 무엇을 보고 지켰다고 했는지를 판정 줄만 읽고 알게 한다

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`
  - 새 함수 `work_columns(folder)` → `{"stage": …, "stage_by": …, "track": …}`. `stage_file.read(folder)`와 `track_file.read(folder)`로 파일에서 읽는다. 단계를 못 읽으면 `stage`는 「모름」이고 `stage_by` 키를 뺀다. 이름을 못 읽으면 `track`은 「모름」이다. 어떤 예외가 나도 두 「모름」을 돌려준다(R-1 · R-8). 거절 줄의 `stage_columns` · `track_column`은 환경 변수를 읽는 다른 길이라 고치지도 부르지도 않는다
  - `judge`: 한 번 부른 것의 모든 줄에 위 칸을 더한다. 폴더는 `repo.root`다. `at`은 지금 그대로다
  - `read_report`: 지킴 줄의 셋째 칸을 쉼표로 갈라 파일마다 `place`로 레포 기준 경로를 얻고, 뒤의 줄 번호를 뗀다. `None`은 버리고 겹친 것은 하나로 합친다. 같은 id의 지킴 줄이 여럿이면 파일을 합친다. 셋째 칸이 있는 줄에 id가 여럿이면 id마다 같은 파일을 단다. 셋째 칸이 없는 옛 꼴도 지금처럼 읽는다. 다른 판정의 읽는 법과, 겹친 id에서 무엇을 쓸지(`STRENGTH`)는 바꾸지 않는다
  - `judge`: 결과가 지킴이고 남은 파일이 하나 이상일 때만 그 줄에 `files`(글자 목록)를 쓴다. 남은 파일이 없으면 키를 뺀다. `where`는 바꾸지 않는다
  - 머리 글의 「판정 줄의 칸」에 새 키 넷을 한 줄씩 적는다
- `plugins/claude-harness/records.json`: 맨 위 `version`을 4에서 5로 올리고, `rule-log`의 판정 종류에만 더한다. 있던 글은 지우지 않고 뒤에 잇는다
  - `at`의 뜻 뒤에: 「어긴 단계는 stage가 아니라 이 칸으로 센다. 구현 판정은 리뷰를 시작할 때 돌아서 stage가 「리뷰」다. null이면 「모름」으로 읽는다」
  - `stage`: 「판정이 끝난 때의 단계. 여섯 단계나 「모름」이다. 뜻은 훅 기록의 values에 있다. 있을 때만. 1.25.0부터 있다. 키가 없는 옛 줄은 「모름」으로 읽는다」
  - `stage_by`: 「단계를 어떻게 알았나. 훅 기록의 stage_by 칸과 같은 낱말이다. 「모름」이면 키가 없다. 있을 때만. 1.25.0부터 있다」. 거절 종류의 `values.stage_by`처럼 판정의 `values`에도 낱말 넷을 적는다
  - `track`: 「트랙 이름. 모르면 「모름」이다. 읽는 쪽은 이 줄의 repo와 짝으로 묶는다. 있을 때만. 1.25.0부터 있다. 키가 없는 옛 줄은 「모름」으로 읽는다」
  - `files`: 「지킴이라고 판정하며 본 파일의 목록. 레포 기준 경로이고 줄 번호는 없다. 레포 밖이거나 없는 파일과, 경로에 쉼표나 빈칸이 있는 파일은 빠진다. 그래서 본 파일 전부가 아닐 수 있다. 남은 것이 없으면 키가 없다. 「다시 실음」 줄의 files는 파일의 수라 이것과 다르다. 있을 때만. 1.25.0부터 있다」
- 장면은 검증 세션이 넘기기 전에 커밋한다: 단계가 리뷰일 때의 구현 판정 · 단계와 이름을 모를 때 · 지킴의 파일 둘과 레포 밖 경로 · 모두 레포 밖 · 옛 꼴 · 정본 검사(`ROW_FUNCS`)에 `work_columns` 더하기

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: `python3 scripts/hook-scenes.py`의 어긋남 0. 단계가 「리뷰」일 때 구현 판정 줄의 `at`은 「구현」, `stage`는 「리뷰」다(AC-26). 파일 둘과 레포 밖 경로 하나를 적은 지킴 줄의 `files`가 레포 기준 경로 둘의 목록이다(AC-9)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/judge-rows/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 주고 `CLAUDE_HARNESS_RULE_LOG`는 비운다.
- 거절 줄 · 실림 줄 · 다시 실음 줄 · 관측 줄의 키와 값을 바꾸지 않는다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
