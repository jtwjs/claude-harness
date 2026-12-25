# Step 11: key-rows-by-group

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3
- 고칠 자리: `_track_rows` · `_shrink` · `Row` · `_now_steps`의 설명 (모두 `dotfiles/herdr/seat/seat.py`)

## 의도

- 채우는 것: 리뷰 1회차 지적 116a7ff-1과 체크리스트 지적 하나. R-2 「안 보이는 트랙이 있으면 그 수가 화면에 있다」가 이름이 같은 묶음 둘에서 깨진다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072)

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py`
- 칸의 트랙과 칸 없는 트랙의 이름이 같으면 `_shrink`가 한 묶음을 접을 때 다른 묶음의 줄까지 지운다. 줄을 이름이 아니라 묶음마다 다른 열쇠로 모은다. 예: `_track_rows`에서 묶음의 순번을 `Row.track`에 넣는다. `Row.track`은 같은지와 비었는지만 본다. 첫 묶음의 열쇠도 비어 있으면 안 된다
- `Row`의 설명에 `track`이 이름이 아니라 묶음의 열쇠라는 것을 적는다
- `_now_steps`의 설명에 화면에서 없어진 말 「바로 다음」이 있다. 지금 화면의 말 「다음: 」에 맞춘다
- 이름이 겹치지 않는 화면은 글자 하나도 바뀌면 안 된다. 사용자가 지금 화면을 승인했다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 이름이 같은 묶음이 있는 모형에서 높이마다 「보이는 트랙 줄 + 트랙 n개 더 + 급한 트랙 n개」가 전체 트랙 수와 같다. 급한 묶음과 칸 없는 묶음의 이름이 같은 때도 본다
- 승인된 화면 넷의 글자가 고치기 전과 같다

## 검증 절차

1. 검증 세션이 레포 밖 스크립트로 위를 돌린다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 · 새 테스트 파일 금지
- `seat.py`를 실제 상태 폴더로 돌리지 않는다. 떠 있는 상태판과 칸을 건드리지 않는다
- 접은 줄의 짧은 이름 꼴은 바꾸지 않는다
