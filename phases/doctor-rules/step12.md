# Step 12: fix-review-round-3

글 리뷰 3회차에 남은 지적 하나를 고친다. 상한 뒤 한 번 더 고치는 것은 사용자가 정했다(AI 추천 수용 · 2026-12-25). 허락은 아래 한 문장까지다.

## 읽어야 할 파일

- plugins/claude-harness/skills/pr-write/references/body-template.md 「리뷰 결과」 주석

## 의도

- PR 본문 틀이 sdd/references/review.md 「회차 기록」의 마지막 줄과 같은 말을 하게 한다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

`plugins/claude-harness/skills/pr-write/references/body-template.md`에서 아래 글자대로만 바꾼다.

- 지금: 「`phases/`를 지운 뒤에 생겼거나 회차 기록이 없는 작업의 지적은 고친 것도 한 줄씩 쓴다. 원문이 없어서다.」
- 새: 「`phases/`를 지운 뒤에 생겼거나 회차 기록이 없는 작업의 지적은 고친 것도 한 줄씩 쓴다. 원문이 없어서다. 공개 레포의 고친 보안 지적은 `보안 지적 <번호> 고침`만 쓴다.」

## 수용 조건 확인

- `bash scripts/syntax-check.sh` 종료 0

## 금지사항

- 다른 글자를 고치지 않는다. 둘레와 부딪혀도 고치지 말고 알린다
