# Step 6: fix-cmd-first-word

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「공통 관심사」의 보안 줄
- plugins/claude-harness/hooks/lib/rule_log.py: 명령에서 프로그램 이름을 뽑는 함수
- plugins/claude-harness/hooks/lib/hook-log.sh: `hook_log`

## 의도

- 채우는 수용 조건: AC-4 · R-1 — 새 맥락 코드 리뷰 1회차의 🟡 [23b9772-1]을 고친다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`
  - 지금: 첫 낱말을 `/`로 자른 뒤에 프로그램 꼴을 검사한다. 그래서 첫 낱말이 프로그램이 아닐 때(리다이렉트 `>파일` · `2>파일` · `<파일`, `이름+=값`, `이름[0]=값`, `-`로 시작하는 옵션) 끝 조각이 `cmd`에 남는다
  - 고칠 것: 경로를 자르기 전의 낱말을 먼저 본다. `<` · `>` · `=`가 들었거나 `-`로 시작하면 `cmd`를 쓰지 않는다. 자르기 전 낱말 전체가 경로 꼴(`[A-Za-z0-9._/~-]`만)이 아닐 때도 쓰지 않는다
  - `time` 같은 앞말 뒤가 옵션이면(`time -p ls`) `cmd`를 쓰지 않는다
  - 그 밖의 뽑는 법과 칸은 바꾸지 않는다
- `plugins/claude-harness/hooks/lib/hook-log.sh`
  - 달 파일을 새로 만들 때 권한이 `0600`이 되게 한다(설계 「공통 관심사」). 파일이 이미 있으면 권한을 건드리지 않는다. 훅 전체의 umask를 바꾸지 않는다(하위 셸 안에서만). 프로세스를 줄마다 늘리지 않는다(파일이 없을 때만 한 번)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면: 아래 명령의 거절 줄에 `cmd` 칸이 없다 — `>/tmp/acme-client ls` · `2>/tmp/acme-client ls` · `</tmp/in-file cat` · `KEYS+=ab/s3cret-tail ls` · `A[0]=ab/s3cret-tail ls` · `time -p ls` · `-rf x`
- 장면: 아래는 그대로 남는다 — `/usr/bin/git status` → `git status` · `./run.sh x` → `run.sh` · `KEY=secretvalue curl -H x https://example.invalid` → `curl` · `ls` → `ls`
- 장면: step 3의 장면 22개가 그대로 통과한다
- 장면: 새로 만든 달 파일의 권한이 `-rw-------`다. `HOME=/nonexistent/x`로 불러도 종료 0이다

## 검증 절차

1. 검증 세션이 위 장면을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 결과는 검증 세션이 `phases/hnw-log/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 훅 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
