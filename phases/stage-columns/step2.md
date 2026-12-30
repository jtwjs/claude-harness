# Step 2: hook-log-columns

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-3 · AC-4 · AC-10 · AC-11 · AC-12 · AC-13 · AC-14 · AC-15 · AC-19 · AC-20 · AC-21 · AC-24 · AC-27 · AC-28 · AC-29
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-5 · R-7 · R-8 · 「상세 설계」의 「단계 파일」 · 「이 호출의 단계」 · 「폴더와 이름」 · 「훅 기록의 칸」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: 기록에 남길 작업과 단계 · 훅 기록의 본 클론 이름 · 단계를 고치고 표시하는 때
- docs/hook-authoring.md (통째로)
- .claude/rules/non-obvious-patterns.md (통째로)
- plugins/claude-harness/hooks/lib/hook-log.sh (통째로)
- plugins/claude-harness/hooks/lib/stage_file.py (앞 step이 만든 것)
- plugins/claude-harness/hooks/lib/hook_fail.py: `log`(입력을 앞 4,000자와 끝 1,000자로 줄여 넘기는 곳)
- plugins/claude-harness/records.json: `notes` · `records.hook-log`

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-4 · AC-10 · AC-13 · AC-14 · AC-15 · AC-19 · AC-20 · AC-21 · AC-27 · AC-28 · AC-29의 훅 기록 쪽 · AC-11 · AC-12. 모든 훅과 게이트가 같은 함수로 줄을 써서, 한 곳만 고치면 줄마다 단계가 남는다
- AC-24는 지금 동작이 그대로인지 보는 장면이다. `stage-reread`는 고치지 않는다

## 작업

- `plugins/claude-harness/hooks/lib/hook-log.sh`의 줄 끝에 칸 넷을 더한다. 차례는 10 `branch` · 11 `stage` · 12 `stage_by` · 13 `main_repo`다. 머리 주석의 「한 줄 =」에 ` \t 브랜치 \t 단계 \t 단계를 안 법 \t 본 클론`을 더하고, 네 칸의 뜻을 주석에 적는다. 장면 모음이 머리 글의 칸 차례와 `printf`의 칸 수를 견준다
- 새 함수 `hook_place`: 폴더 하나를 받아 `HOOK_BRANCH` · `HOOK_STAGE` · `HOOK_STAGE_BY` · `HOOK_MAIN`을 정한다. 프로세스를 띄우지 않는다(R-7)
  - 폴더는 `HOOK_INPUT`의 `cwd`다. 못 찾았거나, 역슬래시가 들었거나, 없는 폴더면 `$PWD`다
  - 위로 올라가며 `.git`을 찾는다. 파일이면 `gitdir:` 줄을 따라간다(상대 경로도 받는다). `commondir`을 읽어 공통 git 폴더를 구한다. 그 이름이 `.git`이면 그 위 폴더의 이름, 아니면 작업 폴더의 이름이 `main_repo`다. `rule_log.py`의 `Repo`와 답이 같아야 한다
  - `HEAD`의 `ref: refs/heads/` 뒤가 브랜치다. 아니면 빈 칸이다
  - git 폴더를 못 찾았거나 작업 폴더의 맨 위에 `.claude/harness.json`이 없으면 단계는 「단계 밖」이다. git 폴더를 못 찾았으면 브랜치와 `main_repo`는 빈 칸이다
  - 단계 파일은 `stage_file.py`의 `read`와 같은 까닭으로 「모름」이 된다: 없음 · 칸이 셋보다 적음 · 줄 끝(`\n`)이 없음 · 둘째 줄이 있음 · 단계나 어떻게가 정한 낱말이 아님 · 브랜치가 다름 · 파일이나 폴더가 링크. 「모름」과 「단계 밖」이면 `stage_by`는 빈 칸이다
  - 칸에 넣는 글의 탭 · 줄바꿈은 공백으로 바꾼다
  - 칸이 셋보다 많으면 앞 세 칸만 본다. `stage_file.py`의 `read`도 같은 뜻으로 고친다(지금은 셋이 아니면 None이다). 나중에 칸을 더해도 옛 판으로 열린 세션이 읽게 하려는 것이다
  - `HEAD`가 `ref: refs/heads/.invalid`이면 브랜치는 빈 칸이다. 참조를 표로 두는 git 폴더(reftable)는 이 파일에 진짜 브랜치를 안 적는다
- 새 함수 `hook_stage_now`: ARCHITECTURE 「이 호출의 단계」의 표대로, 파일에서 읽은 단계를 이 호출의 단계로 고친다. 고치기 전의 값은 `HOOK_STAGE_FILE` · `HOOK_STAGE_FILE_BY`에 남긴다. 성공 뒤 훅이 둘을 견준다
  - 「모름」 · 「단계 밖」이면 보지 않는다. 표에 맞는 줄이 없으면 파일의 값 그대로다. 파일의 어떻게가 `conflict`이고 단계가 안 바뀌면 `conflict`로 남는다
  - 도구 이름은 `Write` · `Edit` · `Bash`만 본다. 파일 자리는 `file_path`이고, 작업 폴더 아래의 것만 본다
  - 셸 명령은 `command` 값 안의 글자만 본다. `description`이나 다른 값에 든 글자로 고치지 않는다. 값은 이스케이프한 따옴표(`\"`)에서 끊기지 않게 읽는다. `git`과 `commit` 사이에는 옵션(`-C <폴더>` · `-c <값>` · `--no-pager` 등)만 올 수 있다. `git log --grep commit` · `git commit-tree`는 커밋이 아니다. 줄바꿈은 JSON에서 `\n` 두 글자라, 둘째 줄의 `git commit`은 `\ngit commit`으로 보인다. 긴 명령의 끝에 있는 커밋도 찾는다. `hook_field`는 앞 4,000자만 본다
  - 볼 단계가 아니면 명령을 뜯지 않는다. 회고가 아니면 커밋을 안 찾고, 마무리면 `gh pr create`를 안 찾는다. 대부분의 호출에서 값을 안 치르려는 것이다
- `hook_log`가 줄을 쓰기 앞에 두 함수를 부른다. 어느 쪽이 실패해도 줄은 남고, 훅의 종료 코드와 출력은 같다. `set -u` · `set -e`를 켠 훅에서도 그렇다. macOS의 `/bin/bash` 3.2에서 돌아야 한다. `$(...)` 안에 `case`를 쓰지 않는다
- 같은 step에서 `plugins/claude-harness/records.json`을 고친다(칸과 정본이 한 커밋에 있어야 장면 모음이 통과한다)
  - `version`을 2로 올린다
  - `records.hook-log.columns` 끝에 넷을 더한다. 뜻에 꼭 적을 것
    - `branch`: 훅 입력이 말하는 지금 폴더의 브랜치. 입력에 폴더가 없으면 훅이 도는 폴더, 게이트면 게이트가 도는 폴더에서 읽는다. 브랜치가 없는 상태이거나 git 레포 밖이면 빈 칸이다. 병렬 갈래의 브랜치는 `<트랙 브랜치>--<phase>`다. 첫 `--` 앞이 트랙 브랜치이고, 읽는 쪽은 같은 `main_repo`에 그 이름의 브랜치가 있을 때 한 작업으로 묶는다. `-` 하나로 이은 이름은 다른 브랜치다
    - `stage`: 여섯 단계나 「모름」이나 「단계 밖」이다. 칸이 없는 옛 줄은 「모름」으로 읽는다
    - `stage_by`: 단계를 어떻게 알았나. 뜻은 `values`에 있다. 「모름」 · 「단계 밖」이면 빈 칸이다
    - `main_repo`: 본 클론의 이름. 규칙 기록의 `repo`와 같은 법이고, 이 기록의 `repo`(폴더 이름)와 다르다. 링크로 들어간 폴더에서는 두 이름이 다를 수 있다. git 레포 밖이면 빈 칸이다
    - 넷 모두 「1.22.0부터 있다. 옛 줄에는 칸이 없다」를 적는다
  - `values`에 `stage`(여덟 낱말)와 `stage_by`(넷)를 더한다. `moved`는 게이트가 막은 까닭의 `moved`와 다르다. 여기서는 하는 일을 보고 단계를 고쳤다는 뜻이다. `conflict`의 뜻에 「읽는 쪽은 이 줄의 단계를 「모름」으로 다룬다」를 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 `LOG_COLUMNS`에 네 이름을 더하고 장면을 쓴다. `python3 scripts/hook-scenes.py --records` 통과
- 장면: 위 수용 조건마다 하나 이상 · 「이 호출의 단계」 표의 줄마다 맞는 단계와 안 맞는 단계 · 셸의 `hook_place`와 파이썬의 `stage_file.read` · `Repo`의 답이 같음(본 클론 · 워크트리 · bare · 서브모듈 · 깨진 파일 · 링크) · `description`에만 커밋 글자가 든 입력 · 커밋 메시지 안의 `gh pr create`
- AC-11: 고치기 앞의 커밋과 뒤의 훅에 같은 입력을 번갈아 200번씩 넣어 가운데값의 차이가 1ms 이하다. 검증 세션이 잰다. 넘으면 이 step은 끝난 것이 아니다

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
