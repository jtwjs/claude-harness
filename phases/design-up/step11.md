# Step 11: strict-table-reading

리뷰 3회차와 검증 1회차 지적 고치기. 볼 것은 `index.json` `reviews` 셋째 줄이다.

- 채우는 수용 조건: AC-3 · AC-15
- 작업: 줄마다 조건을 더하지 않고 읽는 규칙을 바꾼다. 못 읽은 것은 모두 「모름」이다
- `tdd: false` 사유: ADR-072
- 확인: 증거 검사 장면을 앞과 견주고 `bash scripts/syntax-check.sh`를 돌린다
- 금지: hook 우회 · 요청 범위 밖 수정
