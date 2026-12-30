# Step 3: deny-row-stage

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-21
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · 「상세 설계」의 「규칙 기록」
- plugins/claude-harness/hooks/lib/hook-log.sh: `hook_log` · `hook_log_deny` · `hook_log_on_exit`의 `trap`
- plugins/claude-harness/hooks/lib/rule_log.py: 머리 주석 · `DENY_REPO_ENV`가 든 줄 · `Repo.branch` · `deny` · `origin_column`
- plugins/claude-harness/hooks/lib/stage_file.py
- plugins/claude-harness/records.json: 규칙 기록의 「거절」

## 의도

- 채우는 수용 조건: AC-2 · AC-21의 거절 줄 쪽. 같은 호출의 훅 기록 줄과 거절 줄이 같은 단계를 말한다

## 작업

- `hook_log_deny`가 `hook_log`에서 정한 단계와 어떻게를 환경 변수 둘(`CLAUDE_HARNESS_DENY_STAGE` · `CLAUDE_HARNESS_DENY_STAGE_BY`)로 넘긴다
- `rule_log.py`의 `deny`가 그 값을 `stage` · `stage_by` 키로 적는다. `stage_file.py`의 낱말 목록에 있는 값만 받는다. 없거나 다른 글자면 `stage`는 「모름」이고 `stage_by` 키는 없다. 단계를 다시 정하지 않는다. 이 칸에서 오류가 나도 거절 줄은 남는다
- `rule_log.py`의 `Repo.branch`가 `symbolic-ref`를 `--short` 없이 부르고 앞의 `refs/heads/`를 뗀다. 지금은 브랜치와 이름이 같은 태그가 있으면 `heads/feature/x`처럼 적혀, 훅 기록 줄의 브랜치와 글자가 다르다. 받는 이름의 꼴(`BRANCH`)은 그대로 둔다
- 판정 줄 · 「규칙 없음」 줄의 단계 칸은 이번에 더하지 않는다. 둘째 PR의 일이다
- `records.json`에서 `Repo.branch`가 적는 `branch` 키(거절 · 판정 · 받은 사실 기록)의 뜻에 한 줄을 더한다: 영문 · 숫자와 `.` `_` `/` `-`로만 된 200자까지의 이름만 적고, 한글이 든 이름이면 칸이 없다. 지금 동작을 적는 것이고 동작은 안 바꾼다
- 머리 주석의 「거절 줄의 칸」에 두 칸을 더한다
- `plugins/claude-harness/records.json`의 「거절」 `keys`에 `stage` · `stage_by`를 더하고 둘 다 「있을 때만」과 「1.22.0부터」를 적는다. `values`에도 `stage_by`의 네 낱말을 더한다. 뜻은 훅 기록의 같은 이름 칸을 가리킨다. `version`은 이 PR에서 한 번만 올린다. 이미 2면 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py --records` 통과
- 장면: 브랜치와 이름이 같은 태그가 있어도 두 줄의 브랜치가 같음 · 세션을 연 폴더와 지금 폴더가 다른 레포일 때 훅 기록 줄과 거절 줄의 본 클론 이름 · 브랜치 · 단계 · 어떻게가 글자까지 같음 · 회고의 커밋이 막히면 둘 다 「마무리 · moved」이고 단계 파일은 「회고」 · 정한 낱말이 아닌 환경 변수는 줄에 안 남음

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
