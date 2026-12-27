# Step 7: still-after-move

## 읽어야 할 파일

- dotfiles/CLAUDE.md
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다
- dotfiles/herdr/seat/seat.py: `_ListView`와 `_ManyView`의 `_step` · `_lay` · `_fold` · `_show`

## 의도

- 채우는 수용 조건: AC-2. 줄을 옮긴 뒤 키를 안 눌러도 화면이 저절로 바뀌는 것을 없앤다(리뷰 지적 658f5f8-1)

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py · dotfiles/herdr/seat/HERDR-CHECK.md
- 원인: `_fold`는 고른 트랙에 자리를 먼저 주는데, `_ManyView._step`은 고른 줄만 바꾸고 배치를 다시 하지 않는다. 그래서 다음 그리기에서 배치가 바뀐다
- 고른 줄이 바뀌면 그 키 안에서 배치를 다시 한다. 다시 한 배치에서도 고른 줄이 화면에 있어야 한다
- HERDR-CHECK의 트랙 탭 항목에 한 줄을 더한다: 트랙 둘을 펴고 ↑ · ↓를 누른 뒤 손을 떼도 화면이 그대로인지 본다

## Acceptance Criteria

- 키를 하나 누르고 키 없이 두 번 그리면 두 그림이 같다. 무작위 키 24000번에서 다른 것이 0건이다(고치기 전 215건, 모두 ↑ · ↓)
- 무작위 키에서 폭과 높이 넘침 0건, 고른 줄이 화면에 없는 것 0건이다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false`. 사유: ADR-072(화면 모양은 시험하지 않는다)

## 검증 절차

1. 검증 세션이 무작위 키 스크립트와 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다

## 금지사항

- 나머지 탭 넷의 모양을 바꾸지 않는다. 다음 PR의 일이다
