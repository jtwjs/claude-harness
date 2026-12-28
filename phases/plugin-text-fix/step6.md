# Step 6: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-9
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · 「코드 지도」

## 의도

- 실제 환경 step이다. 검증 세션이 돌고 구현 세션에 넘기지 않는다
- `tdd: false` 사유: 측정 전용

## 작업

- 실제 지휘 설정과 실제 세션 목록으로 `brief_check.py`를 이 트랙의 지시문에 돌려 종료 0을 본다. 걸린 시간을 잰다
- 같은 지시문으로 `session_open.py render`를 맞는 이름과 틀린 이름으로 한 번씩 부른다. 명령을 실행하지는 않는다
- `git diff --stat`으로 「안 고침」 9개의 줄이 그대로인지 본다
- 새 맥락 에이전트가 고친 짝 19개를 나란히 읽는다
- `summary`에는 돌린 명령과 결과만 적고 실제 경로와 세션 이름은 적지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 검증 세션이 판정한다). 타입 검사와 빌드는 이 레포에 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트 명령과 판정 스크립트를 돌리지 않는다
2. 바뀐 줄이 「작업」의 글자와 같은지 `git diff`로 본다
3. 결과는 검증 세션이 `phases/plugin-text-fix/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽기만 한다
- 「작업」에 없는 줄은 고치지 않는다. 어긋난 줄을 더 찾으면 고치지 말고 끝 메시지에 적는다
