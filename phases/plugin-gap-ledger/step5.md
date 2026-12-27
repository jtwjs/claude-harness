# Step 5: release-same-version

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-10, AC-11
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-4, R-5 · 「상세 설계」
- scripts/release.sh

## 의도

- 채우는 수용 조건: AC-10, AC-11 — 같은 버전이면 깔린 것이 안 바뀐다

## 작업

- 사전 확인의 버전 불일치 검사 바로 뒤에 깔린 버전을 읽어 견준다. 같으면 die, 못 읽으면 die. 연습 실행도 같다
- 멈춘 글에는 깔린 것을 확인하는 명령과, 내용이 다르면 버전을 올리라는 말이 있다
- 임시 폴더에서 가짜 gh · claude · git push로 넷을 돌린다: 같음 · 다름(끝까지) · 못 읽음 · 연습 실행에서 같음. 진짜 push는 하지 않는다
- `tdd: false` 사유: ADR-072. 이 레포에는 새 테스트 파일을 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 고친 줄이 「작업」의 글과 뜻이 같다

## 검증 절차

1. 위 명령을 돌린다
2. ARCHITECTURE.md의 불변 규칙과 견준다
3. 결과를 `phases/plugin-gap-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 실제 원장의 글 · 사람 이름 · 실제 경로를 쓰지 않는다. 시험 자료는 지어서 쓴다
