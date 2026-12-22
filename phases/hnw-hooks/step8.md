# Step 8: fix-verify-review

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D3 결과물 게이트가 막는 조건」
- plugins/claude-harness/hooks/lib/stop_gate.py: `impl_session`(구현 세션인지 가르는 함수)과 검사를 띄우고 멈추는 자리

## 의도

- 채우는 수용 조건: AC-9 · 「나눔 모드 구현 세션에서는 테스트를 돌리지 않는다」 — 검증 리뷰의 🟡 [ba25de7-1]과 확인 필요 [ba25de7-2]를 고친다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

## 작업

- `plugins/claude-harness/hooks/lib/stop_gate.py` — [ba25de7-1]
  - 지금: 대화 기록의 비지 않은 첫 user 글 하나만 보고 끝낸다. 그 글이 CLI가 남긴 명령 줄(`<command-name>…` · `<local-command-…`)이면 뒤의 구현 역할 글을 못 본다
  - 고칠 것: 글에 구현 표식이 있으면 구현 세션이다. 없고 글이 `<command-` 또는 `<local-command-`로 시작하면 그 글을 건너뛰고 다음 user 글을 본다. 그 밖의 글이면 거기서 끝낸다(구현 세션 아님)
  - 건너뛰는 글 수에 상한(20)을 둔다. 읽는 양의 상한은 지금 그대로다
- 같은 파일 — [ba25de7-2]
  - 지금: 검사를 새 프로세스 묶음으로 띄운다. 훅이 밖에서 SIGTERM을 받으면 돌던 검사가 남는다
  - 고칠 것: SIGTERM · SIGINT · SIGHUP을 받으면 지금 돌던 검사의 프로세스 묶음을 죽이고 끝낸다. 종료 코드는 0이다(막지 않는다). 훅 기록은 `skip` · 상세 `error`가 아니라 지금 있는 낱말 가운데 맞는 것을 쓴다. 맞는 것이 없으면 `warn` · `timeout`으로 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 [ba25de7-1]: 대화 기록 첫 user 글이 `<command-name>/model</command-name>`이고 둘째가 구현 역할 글이면 테스트 명령이 실행되지 않는다
- 장면: 첫 user 글이 보통 글이고 둘째가 구현 역할 글이면 테스트 명령이 실행된다(지금과 같다)
- 장면: 명령 줄만 25개 있고 그 뒤에 구현 역할 글이면 테스트 명령이 실행된다(상한)
- 장면 [ba25de7-2]: 타입 검사가 `sleep 47`인 레포에서 훅을 띄우고 2초 뒤 훅에 SIGTERM을 보내면, 1초 안에 `sleep 47` 프로세스가 0개다
- 장면: phase 2 step 3 · 5 · 7의 결과물 게이트 장면이 그대로 통과한다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
