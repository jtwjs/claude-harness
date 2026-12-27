# Step 6: wake-setup-check

측정 전용이다. 검증 세션이 한다. 코드를 바꾸지 않는다.

## 읽어야 할 파일

- dotfiles/herdr/seat/HERDR-CHECK.md
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「수용 조건」의 AC-7

## 의도

- 채우는 수용 조건: AC-7. 실제 도구와 자료에서 깨지는 것을 리뷰 전에 찾는다

## 작업

- herdr 시험 세션에서 가짜 칸을 만들어 상태판이 깨우는 글을 넣는 것까지 돌린다. 시험용 상태 폴더를 쓴다. 내가 연 칸과 세션만 닫는다
- 통한 순서를 `summary`에 적는다: 가짜 칸을 만드는 명령의 차례 · 입력창으로 읽히는 화면의 꼴 · 한 번 깨운 뒤 다시 깨우게 하는 법
- 안 통하면 통한 데까지와 안 통한 것을 적는다. 추측을 적지 않는다

## Acceptance Criteria

- `summary`에 돌린 명령과 개수, 통과 여부가 있다. 실제 자료의 글은 옮기지 않는다
- `tdd: false`. 사유: 측정만 한다

## 검증 절차

1. 검증 세션이 돌리고 `phases/board-tabs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`dotfiles/tests/**`는 검증 세션이 고친다) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 깔린 `~/.config/herdr/seat/seat.py`를 고치지 않는다. 떠 있는 상태판을 끄거나 다시 띄우지 않는다. `~/.local/state/herdr-seat/`에 쓰지 않는다. `board.json`은 임시 폴더에 사본을 떠서 읽는다.
- 이 레포는 공개다. 실제 할 일 이름 · 노트 이름 · 세션 이름 · 사람 이름 · 홈 경로를 코드, 주석, 커밋 메시지에 넣지 않는다.
- `plugins/**`를 고치지 않는다.
