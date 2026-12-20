# Step 4: check-in-real-pane

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/fit-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ AC-10
- docs/plans/fit-2026-12-20/ARCHITECTURE.md: 「테스트 전략」 · 「불변 규칙」의 R-1 · R-6
- dotfiles/herdr/seat/HERDR-CHECK.md: 머리글(시험 세션과 임시 자리의 환경 변수)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-10을 실제 herdr 칸과 지어낸 자료로 확인한다. 검증 세션이 돈다

## 작업

바꿀 파일은 없다. 잰 것은 `summary`에 명령과 결과로 남긴다.

- 시험 herdr 세션과 임시 상태 폴더를 연다. 실제 지휘 자리는 건드리지 않는다
- 같은 자료로 고치기 전(`git show origin/main:dotfiles/herdr/seat/seat.py`)과 후의 상태판을 79칸 폭의 칸에 띄워 평소 화면의 줄 수를 센다
- 폭 79 · 45와 높이 20 · 12에서 칸의 화면을 읽어 줄이 접히지 않았는지, 승인 창 · 막힘 · 경고가 남았는지 본다
- 못 읽는 경우(AC-3 · AC-4 · AC-5 · AC-10)를 하나씩 만든다
- 보는 칸과 탭 줄을 고치기 전과 견준다(AC-8)
- 끝나면 시험 세션과 임시 폴더를 지운다

## Acceptance Criteria

- AC-1 ~ AC-10마다 명령과 본 글자를 적는다. 못 본 것은 미확인이라고 쓴다
- tdd: false 사유: 측정 step이고, ADR-072(이 레포는 지금 새 테스트를 쓰지 않는다)

## 검증 절차

1. 화면이 바뀌었는지는 고치기 전 화면에 없던 글을 찾아 판정한다
2. 실패를 찾으면 수정 step을 만든다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · ADR 본문 · `phases/*/` · `docs/plans/`)을 고치지 않는다
- `~/.claude` 아래와 실제 지휘 자리의 칸 · 파일 · 상태 폴더(`~/.local/state/herdr-seat`)를 읽거나 쓰지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포다. 사람 이름 · 실제 컴퓨터 경로 · 실제 장부 내용을 코드 · 주석 · 커밋에 쓰지 않는다
- 멈춤: 같은 검사가 2회 실패하거나 시험 herdr 칸을 열 수 없으면 다시 하지 않고 출력과 함께 지휘에 보고한다
