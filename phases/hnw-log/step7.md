# Step 7: fix-cmd-assign-value

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1
- plugins/claude-harness/hooks/lib/rule_log.py: 명령에서 프로그램 이름을 뽑는 함수(`command_name`)
- plugins/claude-harness/hooks/lib/identifier_check.py: `strip_prefix` · `ENV_ASSIGN`(읽기만. 고치지 않는다. 식별자 검사가 같이 쓴다)

## 의도

- 채우는 수용 조건: AC-4 · R-1 — 새 맥락 코드 리뷰 2회차에서 열린 채 남은 🟡 [23b9772-1]의 나머지를 고친다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`의 `command_name`만 고친다
- 지금: `strip_prefix`가 앞쪽 대입 낱말(`이름=값`)을 떼면 다음 낱말을 프로그램으로 읽는다. 대입 값에 빈칸이 있으면(배열 `KEYS=(one two)` · 백틱 · `${X:- 값}`) 값의 둘째 낱말이 프로그램 이름으로 남는다
- 고칠 것: 셸을 풀어 읽어 맞히지 않는다. 덜 남기는 쪽으로 막는다
  - 앞말을 떼기 전에, 조각의 맨 앞에서 이어지는 대입 낱말(`ENV_ASSIGN`에 맞는 낱말)을 차례로 본다. 그 낱말의 값에 `(` · `)` · 백틱 · `$` · `{` · `}` 가운데 하나라도 있으면 `cmd`를 쓰지 않는다(None)
  - `sudo` · `env`를 뗀 뒤 다시 앞말을 떼는 자리에도 같은 검사를 건다. 검사는 함수 하나로 두고 두 자리에서 부른다
  - 따옴표 안 글자는 이미 가려져 있어(`Q`) 이 검사에 걸리지 않는다. `FOO="a b" git status`는 지금처럼 `git status`가 남아야 한다
- 그 밖의 뽑는 법 · 칸은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면: 아래 명령의 거절 줄에 `cmd` 칸이 없다 — `KEYS=( ab/s3cret-tail )` · `KEYS=(one s3cret-tail two); ls` · ``V=`cat s3cret-tail other` `` · `V=${X:- s3cret-tail }` · `V=$(cat s3cret-tail other)` · `sudo KEYS=(one s3cret-tail) ls` · `env A=(x s3cret-tail) ls`
- 장면: 아래는 그대로 남는다 — `FOO="a b" git status` → `git status` · `KEY=secretvalue curl -H x https://example.invalid` → `curl` · `A=1 B=2 ls` → `ls` · `/usr/bin/git status` → `git status`
- 장면: step 3의 장면 22개와 step 6의 장면 12개가 그대로 통과한다

## 검증 절차

1. 검증 세션이 위 장면을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 결과는 검증 세션이 `phases/hnw-log/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. `identifier_check.py`를 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
