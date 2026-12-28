# Step 12: show-read-states

리뷰 4회차 지적 고치기. 볼 것은 `index.json` `reviews` 넷째 줄이다.

- 채우는 수용 조건: AC-3 · AC-15
- 작업: 겹친 두 꼴을 「모름」으로 내고, 읽은 상태를 찍고, 화면 대조 글 두 줄이 그 출력을 쓰게 한다
- 끝나는 조건(사용자): 다음 리뷰의 🟡는 고치지 않고 PR에 적는다. 🔴면 멈춘다
- `tdd: false` 사유: ADR-072
- 확인: 증거 검사 장면을 앞과 견주고 `bash scripts/syntax-check.sh`를 돌린다
- 금지: hook 우회 · 요청 범위 밖 수정
