# Step 4: herdr-check-items

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/brd-2026-12-20/PLAN.md: 「확인 방법」

## 의도

- herdr를 올릴 때 새 동작도 손으로 확인할 수 있게 한다
- `tdd: false` 사유: ADR-072(이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다)

## 작업

파일: `dotfiles/herdr/seat/HERDR-CHECK.md` 하나

- 지금 꼴(번호 제목 · 하는 법 · 통과)로 항목을 더한다: 다시 연 지휘 찾기 · 지휘 후보가 둘 · 할 일 노트를 따르는 진행 줄 · 새 코드로 다시 뜨기
- 「5. 지휘 깨우기」에 쓰다 둔 글 세 경우(한 줄 · 여러 줄 · 오른쪽 그림 자리까지 닿는 긴 줄)를 더한다
- 시험에 쓰는 환경 변수(`SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF` · `SEAT_INBOX_DIR` · `SEAT_NOTIFY_LOG`)를 머리 글에 한 줄로 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 지어낸 이름만 쓴다

## 검증 절차

1. 구현 세션은 문법 검사만 돌리고 커밋한다
2. 동작은 검증 세션이 step 5에서 시험 herdr 세션으로 본다. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 지휘 자리(seat 워크스페이스) · 실제 상태 폴더 · 지휘 설정 파일을 건드리지 않는다. herdr 명령을 부르지 않는다
- 사람 이름 · 홈 절대 경로 · 실제 할 일 노트 제목을 코드 · 커밋에 쓰지 않는다(공개 레포)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
