# Step 4: stage-follow-hook

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13 · AC-14 · AC-15 · AC-21 · AC-22 · AC-31 · AC-32 · AC-33
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-5 · R-6 · 「상세 설계」의 「성공 뒤 훅」 · 「요청 하나 따라가기」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: 단계 파일을 고치는 훅
- docs/hook-authoring.md (통째로)
- .claude/rules/non-obvious-patterns.md (통째로)
- plugins/claude-harness/hooks/auto-format.sh (같은 이벤트의 훅)
- plugins/claude-harness/hooks/lib/hook-log.sh · plugins/claude-harness/hooks/lib/stage_file.py · plugins/claude-harness/hooks/hooks.json

## 의도

- 채우는 수용 조건: AC-13 · AC-14 · AC-15 · AC-21 · AC-22 · AC-31 · AC-32 · AC-33의 단계 파일 쪽. 고친 단계는 호출이 성공한 뒤에만 파일에 남는다

## 작업

- 새 파일 `plugins/claude-harness/hooks/stage-follow.sh`. 머리 주석은 `docs/hook-authoring.md`의 틀을 따른다. 배경은 「막힌 줄 50건 가운데 19건의 단계가 틀렸다」이고, 틀리는 방향은 「덜 고친다」다
  - 다른 훅처럼 `hook-log.sh`를 읽고 `hook_log_on_exit stage-follow`를 부른다. 입력을 `HOOK_INPUT`에 둔다. 읽을 때 `cat` 대신 `read`를 쓴다
  - 단계는 `hook-log.sh`의 함수로 정한다. 새로 짜지 않는다. `hook_place`를 직접 부르면 표준 오류를 스스로 가린다. 이 함수는 못 읽는 파일의 오류 글을 안 가린다. 그 뒤 `hook_log`가 줄을 쓸 때도 고친 단계가 그대로 나와야 한다. 고친 파일을 다시 읽어도 답이 같다
  - 이 호출의 단계가 파일의 값과 다르면 `stage_file.py write`로 적는다. 같으면 파이썬을 안 띄운다
  - 결과 낱말: 적었으면 `pass`이고 상세는 `moved`나 `conflict`다. 고칠 것이 없으면 `clean`이다. 못 적었으면 `error`이고 상세는 `write`다
  - 늘 종료 0이고, 표준 출력과 표준 오류에 글을 안 낸다. `hook-log.sh`를 못 읽어도 같다
- `hooks.json`의 `PostToolUse`에 등록한다: `Write|Edit` 묶음에 하나, 새 `Bash` 묶음에 `"if": "Bash(git *)"`인 것과 `"if": "Bash(gh *)"`인 것 하나씩. 저마다 `timeout` 10을 둔다
- `plugins/claude-harness/records.json`의 결과 낱말 `pass`의 뜻에 「단계 파일을 고친 훅(stage-follow)도 고친 뒤에 이 낱말을 적는다」를 더한다. 낱말의 묶음은 안 바꾼다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면: 회고의 커밋이 성공하면 파일이 「마무리 · moved」 · 설계에서 제품 파일을 고치면 「설계 · conflict」 · 마무리에서 step 글을 쓰면 「계획 · moved」 · 구현의 커밋과 읽기 명령은 파일이 그대로 · 파일을 못 쓰거나 훅의 짝 파일이 없어도 종료 0이고 글이 없음 · 등록이 셋이고 `if` 글자가 위와 같음
- AC-32: 실패한 명령에 이 훅이 안 도는 것은 Claude Code의 일이라 장면으로 못 본다. 마지막 step에서 실제 세션으로 보고, 못 봤으면 「못 봄」으로 적는다
- 검증 세션이 기록까지 쓰는 꼴의 시간을 200번 잰다. 가운데값이 30ms를 넘으면 멈추고 지휘에 알린다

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
