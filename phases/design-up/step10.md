# Step 10: review-fix-2

리뷰 2회차 지적 고치기. 볼 것은 `index.json` `reviews` 둘째 줄이다.

- 채우는 수용 조건: AC-3 · AC-15 · AC-18
- `tdd: false` 사유: ADR-072
- 확인: 증거 검사 장면을 앞과 견주고 `bash scripts/syntax-check.sh`를 돌린다
- 금지: hook 우회 · 요청 범위 밖 수정
