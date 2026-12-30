# Step 1: stage-file-and-command

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-12 · AC-22 · AC-27 · AC-28
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-6 · 「상세 설계」의 「단계 파일」 · 「명령」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: 단계를 적는 것
- plugins/claude-harness/hooks/lib/rule_log.py: `Repo`(git을 부르는 법 · `scene_path`의 링크 다루기) · `BRANCH`
- plugins/claude-harness/hooks/lib/hook_fail.py: 머리 주석과 `log`(실패를 삼키는 꼴)

## 의도

- 채우는 수용 조건: AC-5 · AC-27 · AC-28의 명령 쪽 · AC-12의 「쓸 수 없음」. 단계 파일의 꼴을 아는 곳을 파이썬 한 곳에 둔다

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/stage_file.py`. 표준 라이브러리만 쓴다. `rule_log.py`를 불러오지 않는다(다음 step에서 `rule_log.py`가 이 파일을 불러온다)
  - `STAGES = ("설계", "계획", "구현", "리뷰", "회고", "마무리")` · `BYS = ("script", "command", "moved", "conflict")` · `UNKNOWN = "모름"` · `OUTSIDE = "단계 밖"`
  - `read(folder) -> (단계, 어떻게) | None`: 파일이 없음 · 꼴이 다름 · 브랜치가 지금과 다름 · 파일이나 `claude-harness` 폴더가 링크 · 브랜치가 없는 상태이면 None. 예외를 내지 않는다
  - `write(folder, stage, by) -> bool`: 같은 폴더의 임시 파일에 쓰고 `os.replace`한다. 못 쓰면 False이고 임시 파일을 남기지 않는다. 예외를 내지 않는다
  - `clear(folder) -> bool`: 파일을 지운다. 없으면 True다. `claude-harness` 폴더가 링크이거나 git 레포 밖이면 손대지 않고 False다
  - `by_script(folder, stage) -> None`: 흐름의 스크립트가 부른다. 지금 단계가 회고 · 마무리면 아무것도 안 한다. 지금이 리뷰이고 받은 단계가 구현이면 안 한다. 지금 단계와 같으면 안 한다(「어긋나 보임」 표시가 남아야 한다, R-6). 그 밖이면 `script`로 적는다. 예외를 내지 않고, 글도 내지 않는다
  - 브랜치 이름은 `git symbolic-ref -q HEAD`의 출력에서 `refs/heads/`를 뗀 것이다. `--short`는 같은 이름의 태그가 있으면 앞에 `heads/`를 붙여, 파일만 읽는 셸 쪽과 달라진다
  - git 폴더는 `git rev-parse --absolute-git-dir`에 `claude-harness/stage`를 이어 붙인다. git 호출마다 상한(초)을 둔다
  - 명령줄로도 부를 수 있게 한다: `python3 stage_file.py write <폴더> <단계> <어떻게>`. 성공 뒤 훅이 쓴다. 적었으면 종료 0이고, 못 적었거나 모르는 이름 · 인자 수가 다르면 종료 1이다. 어느 때도 글은 없다
- 새 파일 `plugins/claude-harness/skills/sdd/scripts/stage.py`: `stage.py <단계>`는 `command`로 적고, `stage.py 끝`은 지운다. 이미 같은 단계여도 다시 적어 표시를 지운다. 성공하면 한 줄(`단계: <단계>` · `단계 파일을 지웠다`)을 표준 출력에 낸다. 모르는 이름 · 인자 없음 · 못 적음이면 표준 오류에 한 줄을 낸다. 종료 코드는 늘 0이다. `모름` · `단계 밖`도 모르는 이름이다. 인자가 둘 이상이면 적지 않는다
- 두 파일의 머리 주석에 무엇을 하는지 · 틀리면 어떻게 되는지(기록의 단계만 틀리고 일은 안 멈춘다)를 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: 여섯 단계를 차례로 적고 읽음 · 다시 적으면 표시가 지워짐 · 모르는 이름과 쓸 수 없는 폴더에서 종료 0과 오류 한 줄 · 링크인 폴더에 안 씀 · 브랜치가 없는 상태에서 안 씀 · 같은 이름의 태그가 있어도 브랜치 이름이 같음 · `by_script`의 여섯 × 넷 표

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/stage-columns/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 단계를 못 적거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
