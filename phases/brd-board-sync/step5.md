# Step 5: real-check

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/brd-2026-12-20/PLAN.md: 「확인 방법」 표 전부

## 의도

- 지시문의 완료 조건 넷을 실제 화면으로 확인한다. 검증 세션이 돈다
- `tdd: false` 사유: ADR-072(이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다)

## 작업

시험 herdr 세션에서 「확인 방법」 표를 줄마다 돌리고, 명령 · 화면 출력 · 걸린 시간을 `index.json`의 `summary`에 남긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 표의 줄마다 화면 출력이 있다

## 검증 절차

1. 구현 세션은 문법 검사만 돌리고 커밋한다
2. 동작은 검증 세션이 step 5에서 시험 herdr 세션으로 본다. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 지휘 자리(seat 워크스페이스) · 실제 상태 폴더 · 지휘 설정 파일을 건드리지 않는다. herdr 명령을 부르지 않는다
- 사람 이름 · 홈 절대 경로 · 실제 할 일 노트 제목을 코드 · 커밋에 쓰지 않는다(공개 레포)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
