# Step 2: hook-log-call-origin

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 부른 번호 · 출처가 든 행 · 「수용 조건」의 AC-15 · AC-16 · AC-33
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「상세 설계」의 훅 기록의 새 칸
- docs/plans/plugin-observe-2026-12-29/ADR.md: 빠진 칸과 줄을 싣는 자리
- docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/hook-log.sh (통째로)
- plugins/claude-harness/hooks/lib/hook_fail.py (통째로)
- plugins/claude-harness/hooks/lib/rule_log.py: `origin_column()` · `CALL_ID`
- scripts/hook-usage.sh (칸이 아홉이어도 읽히는지 본다. 앞 칸만 읽으면 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-15 · AC-16의 훅 기록 쪽 · AC-33. 도구가 훅 기록의 줄을 호출과 잇고, 하네스 훅과 프로젝트 훅을 가른다

## 작업

- `hook-log.sh`: 줄 끝에 여덟째 `call`, 아홉째 `origin`을 더한다. 앞의 일곱 칸은 그대로다. 머리 주석의 「한 줄 = 시각 …」 줄도 아홉 칸으로 고친다. 꼴은 `한 줄 = 시각 \t 레포 \t 훅 \t 결과 \t ms \t 상세 \t 세션 \t 부른 번호 \t 출처. `이다. 정본 검사가 그 줄의 차례와 `printf`의 `%s` 수를 읽는다
- 부른 번호
  - 앞 4,000자에서 `hook_field`로 찾고, 없으면 입력의 끝 1,000자에서 **마지막** `tool_use_id`를 찾는다. 본문에 같은 글자가 들어도 진짜 번호는 뒤에 온다
  - 값이 `CALL_ID`와 같은 꼴(영문 · 숫자 · `_` · `-` 1 ~ 80자)일 때만 적고, 아니면 비운다. 글자 범위는 `hook_sid`처럼 다 적는다. 틀린 번호는 빈 칸보다 나쁘다
  - 앞 4,000자에서 찾은 값도 도구 입력 안의 글일 수 있다. JSON에서 문자열 안의 따옴표는 `\"`로 적혀 안 걸리지만, 도구 입력의 **키**가 `tool_use_id`이면 걸린다. 짧은 입력에서도 마지막 것을 쓰게 한다
  - 새 프로세스를 띄우지 않는다. macOS의 `/bin/bash` 3.2에서 돈다. `$(...)` 안에 `case`를 쓰지 않는다
  - 긴 입력에서 부분 글자열을 뜨는 값이 크다. 바이트로 세는 길(`LC_ALL=C`)을 먼저 본다. 바이트로 끊어 앞 글자가 깨져도 번호는 ASCII라 괜찮다. 바꾼 로캘이 훅의 나머지에 새지 않게 한다
- 출처
  - 하네스 훅이면 빈 값, 플러그인 밖의 훅과 자리를 모르는 때는 `project`, 게이트는 `gate`다. 답은 `rule_log.py`의 `origin_column()`과 같아야 한다. 훅 파일이 링크인 때도 같다
  - 훅이 도중에 폴더를 옮길 수 있으니 자리는 `hook_log_on_exit`에서 정한다
  - `hook_log`의 다섯째 인자(선택)로 부르는 쪽이 출처를 직접 밝힐 수 있다: `harness` · `gate`. 그 밖의 글자는 `project`로 본다. 환경 변수로 받지 않는다. 자식 프로세스로 샌다
  - `hook_log_on_exit`을 거치지 않고 `hook_log`를 바로 부르면서 밝히지 않으면 `project`다
- `hook_fail.py`: 하네스 훅이라고 직접 밝힌다(`harness`). `log()`에 출처와 걸린 시간을 넘길 선택 인자를 더한다(다음 step의 게이트가 쓴다. 기본값이면 지금 부르는 곳 넷의 동작이 그대로다). 입력을 앞 4,000자로 자르기 때문에 긴 입력이면 끝 1,000자도 이어 붙여 넘긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 장면이 통과한다: 짧은 입력의 번호 · 4,000자 뒤의 번호 · 본문에 가짜 번호가 든 긴 입력과 짧은 입력 · 어디에도 없음 · 꼴이 다른 번호 · 한글이 든 긴 입력 · 세션 시작 입력 · 앞부분만 읽고 끝나는 길 · 하네스 훅 · 플러그인 밖의 훅 · 플러그인 파일을 가리키는 링크 · `hook_fail`이 쓴 줄. 있던 장면의 어긋남 0
- `python3 scripts/hook-scenes.py --records`의 어긋남에서 `call` · `origin`이 사라진다
- 검증 세션이 시간을 잰다: Write 한 번에 도는 훅 넷(`tdd-guard` · `worktree-guard` · `stage-reread` · `auto-format`)의 합을 고치기 전후로, 흔한 길이와 가장 긴 길이에서 섞어 돌린다. 길이는 지난 기록에서 센 값을 쓰고, 숫자는 `summary`에 적는다. 늘어난 합이 흔한 길이에서 50ms나 가장 긴 길이에서 300ms를 넘으면 멈추고 지휘에 알린다(두 선은 트랙이 정한 추정이다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
