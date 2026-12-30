# Step 4: stage-writes-work-log

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md(훅 파일을 고칠 때)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-45 · AC-46 · AC-48 · AC-53 · AC-54 · AC-55 · AC-57 · AC-58
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-9 · 「상세 설계」의 「명령」 · 「작업 기록」 · 「성공 뒤 훅」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「할 일과 이유」
- plugins/claude-harness/hooks/lib/stage_file.py
- plugins/claude-harness/hooks/stage-follow.sh
- plugins/claude-harness/skills/sdd/scripts/stage.py

## 의도

- 채우는 수용 조건: AC-45 · AC-46 · AC-48 · AC-54 · AC-55 · AC-57 · AC-58

## 작업

- `plugins/claude-harness/hooks/lib/stage_file.py`의 `write(folder, stage, by, do=None, why=None, session=None) -> bool`: 단계 파일을 쓴 뒤 `work_log.stage_row`를 부른다. 돌려주는 값은 지금처럼 단계를 적었는지다. 작업 기록에 못 썼어도 True다
  - 줄을 남기는 때: 쓰기 전 파일의 브랜치나 단계가 새 값과 다르거나, `do`나 `why`에 빈칸 말고 글자가 있을 때다. 그 밖에는 `work_log`를 불러오지도 않는다
  - 본 클론 이름과 트랙 이름을 얻으려고 git을 더 부르지 않는다. 지금 부르는 `rev-parse` 한 번에 필요한 값을 같이 묻는다
  - 명령줄 `write <폴더> <단계> <어떻게>`는 그대로 받고, 끝에 세션 번호를 하나 더 받을 수 있다. `-I -S`로 불릴 때도 `work_log`를 찾게 한다
- `plugins/claude-harness/hooks/stage-follow.sh`: `HOOK_SID`를 끝 인자로 넘긴다. 시험으로 돈 줄의 값(`test`)도 그대로 넘긴다
- `plugins/claude-harness/skills/sdd/scripts/stage.py`: 첫 인자가 단계 이름이거나 `끝`이면 받는다. 이어서 `--do <글>` · `--why <글>`을 받는다
  - `--do`나 `--why` 뒤에 값이 없거나 다음 글이 아는 옵션이면 빈 것으로 본다. 같은 옵션이 두 번이면 뒤의 것을 쓴다
  - 모르는 옵션(`--`로 시작)은 바로 뒤의 값과 함께 버린다. 버린 것이 있으면 표준 오류에 한 줄을 낸다. `--이름=값`이면 `=` 앞만 쓰고, 이름 없는 인자는 있었다는 것만 쓴다. 바로 뒤의 글이 `--do`나 `--why`면 값이 아니라서 버리지 않는다. `--do=글`처럼 `=`로 붙인 꼴은 받지 않고 이름만 알린다. 버린 것이 여럿이어도 한 줄이다
  - 단계를 못 적었는데 할 일이나 이유를 넘겼으면 지금 오류 줄에 「할 일과 이유도 못 남겼다」를 이어 한 줄로 낸다. 넘긴 글은 싣지 않는다
  - `끝`에 붙은 옵션은 버리고 작업 기록에 남기지 않는다. 첫 인자가 모르는 이름이면 지금처럼 단계를 안 적는다. 그 줄에 받은 글을 싣지 않는다. 종료 코드는 늘 0이다
  - 머리 주석의 쓰는 법을 고친다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: AC-45 · 46 · 48 · 55 · 57 · 58의 Given마다 하나씩. 흐름의 스크립트와 성공 뒤 훅이 단계를 바꾼 때에도 줄이 하나 있고, 「어긋나 보임」만 붙은 때 · `끝` · 같은 단계를 다시 부른 때에는 줄이 없다
- 검증 세션의 장면: 작업 기록이 잠겨 있을 때와 쓸 수 없을 때 명령 · 스크립트 · 성공 뒤 훅의 출력과 종료 코드가 같다
- 검증 세션: 성공 뒤 훅에 고칠 것이 없는 입력과 고치는 입력을 200번씩 넣은 가운데값이 30ms와 100ms를 넘지 않는다(AC-54)
- 앞 PR의 단계 장면(`stg-` · `stage` 꼴)이 그대로 통과한다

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
