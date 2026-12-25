# Step 6: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-7, AC-8, AC-9, AC-10, AC-11, AC-12, AC-13
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-7, AC-8, AC-9, AC-10, AC-11, AC-12, AC-13. 글을 실제로 따라가 본다

## 작업

검증 세션이 돈다. 바꿀 파일은 없다. 원격 없는 임시 레포에 수용 조건의 Given을 만들고, 새 맥락 에이전트가 바뀐 글을 따라가게 한다. 추측한 곳을 적게 한다. 실제 화면 과제는 전체 확인에서 한다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 수용 조건마다 돌린 명령과 출력이 `summary`에 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-procedure/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
