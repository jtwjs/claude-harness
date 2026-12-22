# Step 4: session-open-brief

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-30 · AC-39 · AC-43 · AC-44
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「코드 지도」의 `scripts/session_open.py` · 「요청 하나 따라가기」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-101 지시문은 세션을 열기 전에 검사한다
- plugins/claude-harness/scripts/session_open.py (통째로)
- plugins/claude-harness/scripts/brief_check.py (step 3)

## 의도

- 채우는 수용 조건: AC-5 · AC-30 · AC-39 · AC-43 · AC-44 — 칸을 뺀 지시문으로는 세션 여는 명령이 나오지 않게 한다

## 작업

- `session_open.py render`에 꼭 있어야 하는 인자 `--brief <지시문 파일 경로|없음>`을 더한다. 명령 틀의 자리(`SLOTS`)에는 넣지 않는다. 틀 검사(`_check`)는 그대로다
- `--brief`가 없으면 지금의 사용법 오류(종료 2)다. 사용법 글(`USAGE`)과 머리 설명에 인자와 종료 3을 더한다
- 차례: 인자 → 설정의 틀(지금의 종료 1 · 2) → 지시문 검사 → 출력
- `--brief 없음`이면 검사를 건너뛰고 지금과 같은 한 줄을 낸다
- 그 밖에는 같은 폴더의 `brief_check.py`를 부른다(같은 파이썬으로 하위 프로세스, 또는 함수 불러오기. 어느 쪽이든 검사의 종료 코드와 출력이 그대로여야 한다). 검사가 0이 아니면 표준 출력에 아무것도 내지 않고, 검사가 낸 줄을 표준 오류로 옮기고, 종료 3이다(R-2). 검사 1과 2를 모두 3으로 낸다
- 검사가 0이면 `prompt` 값 끝에 한 문장을 붙인 뒤 지금처럼 틀을 채운다: ` 먼저 <공통 글의 절대 경로>도 통째로 읽는다`. 공통 글의 경로는 이 파일 기준 `../docs/track-common.md`를 절대 경로로 푼 값이다. 그 파일이 없으면 종료 3이고 까닭을 표준 오류로 낸다
- 이 스크립트는 지금처럼 명령을 실행하지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- 검증 세션이 임시 설정(`CLAUDE_SESSION_OPEN_CONFIG`)과 임시 지시문으로 AC-5 · 30 · 39 · 43 · 44를 돌린다
- `--brief` 없이 부르면 종료 2

## 검증 절차

1. 검증 세션이 위 명령과 「의도」의 수용 조건을 임시 폴더에서 돌린다. 구현 세션은 문법 검사만 돌려도 된다
2. `docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md`의 「경계 · 의존 방향」과 적힌 불변 규칙에 대조한다
3. 결과는 검증 세션이 `phases/brief-check/index.json`의 이 step에 적는다(`completed` + `summary` · `error` + `error_message` · `blocked` + `blocked_reason`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- `.claude/rules/` · `CLAUDE.md` · `plugins/claude-harness/templates/.claude/rules/`는 고치지 않는다
- 이 레포는 공개다. 사람 이름 · 홈 경로 · 지시문의 글을 코드 · 글 · 커밋에 쓰지 않는다
