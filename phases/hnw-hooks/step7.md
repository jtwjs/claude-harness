# Step 7: fix-review-round2

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D3 결과물 게이트가 막는 조건」
- plugins/claude-harness/hooks/lib/stop_gate.py: 타입 검사 결과를 실패 · 못 돌림 · 시간 넘김으로 가르는 자리와 알림 글
- plugins/claude-harness/hooks/stop-gate.sh: 머리 주석

## 의도

- 채우는 수용 조건: AC-9 — 새 맥락 코드 리뷰 2회차의 🟡 [cee42d9-1]과 🟢 둘을 고친다
- 결정(트랙): 감싼 실행 도구(`pnpm run` 등)는 안쪽 명령이 없어도 종료 1을 낸다. 종료 코드가 126 · 127이 아니어도, 출력에 셸의 「명령 없음」 줄이 있으면 못 돌린 것으로 본다. 틀리는 방향은 덜 막기다(훅 머리글과 같다)
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

## 작업

- `plugins/claude-harness/hooks/lib/stop_gate.py` — [cee42d9-1]
  - 타입 검사가 0이 아닌 코드로 끝났고, 출력(stdout · stderr)에 줄 끝이 `: command not found`(bash · zsh)이거나 `: not found`(sh · dash)인 줄이 있으면 실패가 아니라 못 돌림(`not_run`)에 넣는다
  - 판별은 줄 끝 글자만 본다. 명령 글을 풀어 읽지 않는다
  - 테스트 명령에는 적용하지 않는다(지금처럼 알림)
- 같은 파일 — 🟢: 실패한 앱과 시간을 넘긴 앱이 같이 있으면 막는 알림에 시간을 넘긴 것도 한 줄로 적는다. 그 줄에는 「막지 않는다」를 쓰지 않는다
- `plugins/claude-harness/hooks/stop-gate.sh` — 🟢: 머리 주석에 한 구절을 더한다. 검사를 못 돌린 것(종료 126 · 127이거나 출력에 셸의 명령 없음 줄)은 막지 않고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 [cee42d9-1]: 타입 검사 명령이 `sh: tsc-nope: command not found`를 stderr에 내고 종료 1이면 `decision`이 없고 기록이 `warn` · `not-run`이다
- 장면: 출력에 `error TS2322: …`만 있고 종료 1이면 지금처럼 막는다(`blocked` · `typecheck`)
- 장면: 출력에 「command not found here is text」처럼 줄 끝이 아닌 자리에 그 글자가 있으면 막는다
- 장면: 앱 셋(시간 넘김 · 종료 127 · 종료 1)이면 막고, 알림에 세 명령이 모두 있다
- 장면: phase 2 step 3 · 5의 결과물 게이트 장면이 그대로 통과한다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
