# Step 3: update-herdr-check

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/fit-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ AC-7
- docs/plans/fit-2026-12-20/ARCHITECTURE.md: 「코드 지도」
- dotfiles/herdr/seat/HERDR-CHECK.md 전체
- dotfiles/herdr/seat/seat.py: `render_board`와 그 아래 그리기 함수(앞 step에서 바뀐 지금 화면)

## 의도

- 채우는 수용 조건: 없음. 바뀐 화면과 어긋난 확인 목록을 맞춘다. 다음에 herdr를 올릴 때 이 목록으로 본다

## 작업

`dotfiles/herdr/seat/HERDR-CHECK.md`만 고친다. 번호와 제목은 바꾸지 않는다.

- 3 · 7 · 8 · 9 · 12 · 14 · 15번에서 새 화면과 어긋난 글자를 고친다. 다른 번호도 읽고 어긋난 것이 있으면 고친다
- 7번의 「출력」 수는 화면에 없다. `board.json`의 `output_today`로 본다고 적는다
- 9번: 순서 파일을 지우면 줄이 없고, 표를 깨면 「순서 모름」이 보인다. ✅가 된 단계는 줄에서 빠진다
- 14번: 사용량은 주간만 보인다. 파일이 없으면 「주간 모름」이다. 79칸과 45칸 두 폭에서 칸마다 CPU와 메모리가 보이는지 본다
- 15번: 칸을 낮추면 빠지는 차례와 「높이 모자라 숨김」 줄을 적는다. 막힌 것의 첫 줄과 승인 창은 남는다
- 없음과 모름을 가르는 확인이 없으면 맞는 번호에 한 줄씩 더한다: 첫 조회 전의 「지울 폴더 모름」 · herdr 연결이 끊겼을 때의 「지휘 모름」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (이 레포의 `verify.test`다. `verify.typecheck` · `verify.build`는 비어 있다)
- tdd: false 사유: ADR-072(이 레포는 지금 새 테스트를 쓰지 않는다)
- `grep -nE '헛깨움|5시간|머문 시간|도는 트랙」 줄|정리 지울' dotfiles/herdr/seat/HERDR-CHECK.md`로 나온 줄이 새 화면과 맞다

## 검증 절차

1. 검증 세션이 위 명령과 아래를 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌려도 된다
2. 검증 세션이 번호마다 새 화면의 글자와 견준다
3. 결과는 검증 세션이 `phases/fit-board/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · ADR 본문 · `phases/*/` · `docs/plans/`)을 고치지 않는다
- `~/.claude` 아래와 실제 지휘 자리의 칸 · 파일 · 상태 폴더(`~/.local/state/herdr-seat`)를 읽거나 쓰지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포다. 사람 이름 · 실제 컴퓨터 경로 · 실제 장부 내용을 코드 · 주석 · 커밋에 쓰지 않는다
