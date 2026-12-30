# Step 4: measure-real-environment

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-9 · AC-26

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-26을 실제 스크립트와 실제 레포로 본다

## 작업

- 검증 세션이 돌린다. 기록은 임시 폴더로 보낸다
  1. 이 레포에서 새 `judge_call.py 구현 --base origin/main`을 돌린다. 이 레포는 규칙 id가 0개다. 「규칙 없음」 줄 하나와 그 줄의 `t` · `repo` · `session` · `branch` · `stage` · `track` · `at` · `why`를 본다
  2. 같은 레포에서 앞 판(9ab31e43)과 새 판의 출력과 종료 코드가 같은지 본다
  3. 유료(지휘의 허락이 있을 때만): 원격 없는 임시 레포에서 플러그인 폴더를 붙인 세션으로 판정 에이전트를 앞 글과 새 글로 부른다. 새 글의 판정 줄에 `files`가 실제로 있는지와, 줄의 `tokens`를 앞뒤로 견준다. 횟수와 비용을 `summary`에 적는다
- 유료 실행을 못 하면 `실제 에이전트의 답: 미확인` · `판정 한 번의 토큰: 미측정: <까닭>`을 `summary`와 PR에 적는다

## Acceptance Criteria

- `summary`에 돌린 명령과 결과가 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/judge-rows/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 주고 `CLAUDE_HARNESS_RULE_LOG`는 비운다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
