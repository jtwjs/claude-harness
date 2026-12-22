# Step 2: hook-log-monthly

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · 「코드 지도」의 `hooks/lib/hook-log.sh` · 하네스 레포 `scripts/hook-usage.sh` · 「상세 설계」의 「훅 기록」
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D1 훅 기록 보관 기간」
- plugins/claude-harness/hooks/lib/hook-log.sh (고칠 파일)
- scripts/hook-usage.sh (고칠 파일)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 — 훅 기록이 크기로 잘리지 않고 달마다 파일로 남는다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/hooks/lib/hook-log.sh`
  - 쓰는 자리: 환경변수 `CLAUDE_HARNESS_HOOK_LOG`가 있으면 그 파일(지금과 같다). 없으면 `$HOME/.claude/harness-hook-log/<YYYY-MM>.tsv`. 폴더가 없으면 만든다(권한 700). 만들지 못해도 훅은 그대로 끝난다(R-3)
  - 지울 것: `HOOK_LOG_MAX` · 크기 재기 · 잠금 폴더 · `.1`로 옮기기. 관련 머리 주석도 새 동작에 맞춘다
  - 한 줄의 칸(시각 · 레포 · 훅 · 결과 · ms · 상세)과 `hook_log_on_exit` · `hook_log_deny`의 부르는 꼴은 바꾸지 않는다
  - 달 이름은 줄을 쓸 때의 날짜로 정한다. `date` 호출을 더 늘리지 않는다(이미 시각을 한 번 부른다. 프로세스 수를 지금보다 늘리지 않는다)
  - `$(...)` 안에서 `case`를 쓰지 않는다(macOS `/bin/bash` 3.2가 멈춘다)
- `scripts/hook-usage.sh`
  - 읽는 파일: 환경변수가 있으면 그 파일과 `.1`(지금과 같다). 없으면 옛 두 파일(`~/.claude/harness-hook-log.tsv.1` · `.tsv`)과 달 폴더의 `*.tsv`를 이름 차례로 읽는다
  - 기록이 하나도 없을 때의 알림 글은 새 자리를 말한다
- 옛 기록 파일은 옮기거나 지우지 않는다(R-2)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-1: `TMP=$(mktemp -d); HOME=$TMP bash -c '. plugins/claude-harness/hooks/lib/hook-log.sh; REPO_ROOT=/x/demo hook_log probe ok 3 d'` 뒤 `ls $TMP/.claude/harness-hook-log/`에 `$(date +%Y-%m).tsv` 하나가 있고 `wc -l`이 1이다
- 장면 AC-2: 같은 달 파일을 3MiB로 채운 뒤(`head -c 3145728 /dev/zero | tr '\0' 'x' >> <달 파일>; echo >> <달 파일>`) 한 번 더 부르면, 폴더의 파일 수는 그대로 1이고 `.1` 파일이 없고 줄 수가 1 늘었다
- 장면 R-3: `HOME=/nonexistent/x`로 불러도 종료 코드가 0이다
- `grep -c 'HOOK_LOG_MAX' plugins/claude-harness/hooks/lib/hook-log.sh` 가 0이다
- `CLAUDE_HARNESS_HOOK_LOG=$TMP/a.tsv bash scripts/hook-usage.sh 1` 이 그 파일의 줄을 센다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-log/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
