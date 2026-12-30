# Step 2: track-file-and-column

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md(훅 파일을 고칠 때)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-37 · AC-44 · AC-50
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-7 · R-8 · R-12 · 「상세 설계」의 「트랙 파일」 · 「훅 기록의 칸」 · 「규칙 기록」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「작업 번호」 · 「트랙 이름의 자리와 때」
- plugins/claude-harness/hooks/lib/stage_file.py: 자리 · 링크 다루기 · 임시 파일에 쓰고 이름 바꾸기(본보기)
- plugins/claude-harness/hooks/lib/hook-log.sh: `hook_place` · `hook_log` · `hook_log_deny`와 파일 끝의 설명
- plugins/claude-harness/hooks/lib/rule_log.py: `Repo` · `stage_columns` · `deny`
- plugins/claude-harness/records.json: `hook-log`의 `columns`와 `rule-log`의 거절 키

## 의도

- 채우는 수용 조건: AC-44, AC-37의 읽는 쪽, AC-50의 앞을 떼는 쪽

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/track_file.py`. 표준 라이브러리만 쓴다. 트랙 파일의 꼴을 아는 파이썬은 여기 한 곳이다. 예외를 내지 않는다
  - `UNKNOWN = "모름"` · 이름의 꼴 `[a-z0-9][a-z0-9-]*`
  - `read(folder) -> str`: 이름이나 「모름」. 「모름」인 때는 ARCHITECTURE 「트랙 파일」의 읽기 줄이 정본이다
  - `name_of(folder, full) -> str | None`: `<레포>-<트랙>`에서 앞을 뗀 이름. 앞은 본 클론의 폴더 이름과 `origin` 주소의 레포 이름(`.git`을 뗀 끝 조각) 둘이다. 둘 다 맞으면 긴 쪽을 뗀다. 안 맞거나 뗀 글의 꼴이 다르면 None이다
  - `write(folder, track) -> bool` · `clear(folder) -> bool`: `stage_file.py`의 `write` · `clear`와 같은 법이다. git 폴더가 있으면 되고 브랜치는 보지 않는다
- `plugins/claude-harness/hooks/lib/hook-log.sh`: `hook_place`가 단계 파일 옆의 `track`을 읽어 `HOOK_TRACK`에 둔다. 새 프로세스를 띄우지 않는다. 처음 값은 「모름」이다. 하네스가 없는 레포에서 일찍 끝나는 줄보다 앞에서 읽는다. 답은 `track_file.read`와 같아야 하고, 그 사실을 함수 머리 주석에 적는다. bash 3.2에서 로캘과 상관없이 같은 답이 나오게 글자를 견준다
- `hook_log`의 줄 끝에 열넷째 칸으로 더한다. `hook_log_deny`는 `CLAUDE_HARNESS_DENY_TRACK`으로 같은 값을 넘긴다. 파일 끝의 「한 줄 = …」 설명에 ` \t 트랙`을 더하고, 1.23.0부터 있다고 적는다. 「끝의 네 칸」이라 쓴 두 줄도 맞게 고친다
- `plugins/claude-harness/hooks/lib/rule_log.py`: 거절 줄에 `track`을 더한다. 환경 변수로 받은 값의 꼴이 이름이 아니면 「모름」이다. 판정 줄에는 이번에 더하지 않는다(다음 PR)
- `plugins/claude-harness/records.json`: `hook-log` 칸의 끝에 `track`, 거절 키에 `track`을 더하고 `version`을 3으로 올린다. 뜻에는 이름의 출처(지휘가 연 트랙) · 「모름」인 때 · 읽는 쪽은 `main_repo`(거절 줄은 `repo`)와 짝으로 묶는다는 것 · 1.23.0부터 있고 옛 줄은 「모름」으로 읽는다는 것을 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: 트랙 파일이 있음 · 없음 · 깨짐(꼴 · 줄 끝 없음 · 둘째 줄) · 링크(파일 · 폴더) · 브랜치 없는 상태 · 하네스 없는 레포 · git 밖에서 훅 기록의 열넷째 칸, 거절 줄의 `track`, `track_file.read`의 답이 셋 다 같다
- 검증 세션의 장면: 훅이 그대로 막고, 앞 열세 칸은 이 PR 앞과 같다 · 앞이 폴더 이름 · 원격 이름 · 둘 다 아님일 때의 `name_of` · 브랜치를 바꾸고 단계를 지워도 이름이 남는다
- `python3 scripts/hook-scenes.py`의 「기록 칸의 정본」 어긋남 0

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
