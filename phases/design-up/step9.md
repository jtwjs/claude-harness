# Step 9: review-fix-1

리뷰 1회차 지적 고치기

## 읽어야 할 파일

- phases/design-up/index.json 의 `reviews` 첫 줄

## 의도

- 채우는 수용 조건: AC-3 · AC-15. 못 읽은 🔴와 상태를 버리지 않고 「모름」으로 낸다(ARCHITECTURE 「불변 규칙」)

## 작업

- 증거 검사: 머리 없는 표 줄 · 칸 수가 다른 행 · 0행 판정 표 · 방향 열이 없는 표의 🔴를 종료 2로 낸다
- 글: 캔버스 반영 조건 · 접근성 기준 파일이 없을 때 · 브리프가 없을 때 · 사람의 코멘트 · 휴리스틱 글 머리
- `tdd: false` 사유: ADR-072

## Acceptance Criteria

- 어긋난 표 장면이 종료 0이 아니고, 앞 장면의 종료 코드가 그대로다
- `bash scripts/syntax-check.sh` 통과

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지
