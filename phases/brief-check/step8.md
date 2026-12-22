# Step 8: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-5 · AC-8 · AC-30 · AC-39
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「요청 하나 따라가기」 · 「테스트 전략」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: ADR-101 지시문은 세션을 열기 전에 검사한다
- (없음. 검증 세션이 돈다)

## 의도

- 채우는 수용 조건: AC-1 · AC-5 · AC-8 · AC-30 · AC-39 — 리뷰 앞에, 설치본과 같은 경로의 스크립트를 실제 꼴의 입력으로 돌려 본다

## 작업

- `kind: "measure"`. 바꿀 파일이 없다. 검증 세션이 돌리고 명령과 출력을 `summary`에 남긴다
- 플러그인 폴더를 임시 폴더에 통째로 복사해, 그 사본의 `scripts/session_open.py`를 사본 경로로 부른다(설치본과 같이 개발 쪽 파일이 없는 자리). 임시 설정 파일을 `CLAUDE_SESSION_OPEN_CONFIG`로 준다
- 새 틀을 채운 지시문 하나와, 「멈출 조건」 줄을 지운 지시문 하나로 `render`를 부른다. 앞은 종료 0 · 명령 한 줄 · 첫 입력에 공통 글의 절대 경로가 있고 그 파일이 있다. 뒤는 표준 출력이 비고 종료 3이다
- 지시문 검사가 걸린 시간을 한 번 잰다(비기능 수치 「1초 안」의 확인)
- 이 작업의 설계서로 `baseline_check.py`와 `gate.py`를 돌린다
- 나온 명령으로 세션을 실제로 여는 것은 하지 않는다(모델 호출). 첫째 PR 뒤 처음 여는 구현 세션에서 본다고 「못 본 것」에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0. 이 레포는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072). `verify.test`는 돌리지 않는다
- 위 명령들의 종료 코드와 출력이 `summary`에 있다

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
