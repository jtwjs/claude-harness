# Step 10: fix-last-blocks

`R/`은 `plugins/claude-harness/skills/sdd/references/`다.

## 읽어야 할 파일

- `R/review.md` 「회차 기록」 · 「새 세션 리뷰」의 「다시 부르는 때」 · 「회차」 · `R/ship.md` 18줄 둘레 · `plugins/claude-harness/skills/pr-write/SKILL.md` 97줄

## 의도

- 마지막 글 시험에서 남은 막힘 가운데, 이 PR이 만든 둘을 고친다. 채우는 수용 조건: AC-1

## 작업

글만 고친다. 있는 줄에 잇고 새 절을 만들지 않는다.

1. `R/review.md` 103 · 173줄: 세지 않는 실행의 횟수를 적는 때를 정한다. 전에는 PR 본문에 적어 커밋이 안 생겼는데, 지금은 회고 초안에 적으라 해서 적을 때마다 커밋이 생기고 리뷰를 다시 부른다. 횟수만 적으려고 커밋을 만들지 않는다. 회고 단계에서 초안을 채울 때 한 번에 적고, 그 뒤에 생긴 것은 보고의 회고에 잇는다. 한 줄에만 풀어 쓰고 다른 줄은 그 줄을 가리킨다
2. `R/ship.md` 18줄: `reviews`가 없을 때 멈추지 않는 경우에, 체크리스트를 돌았고 마지막 새 세션 리뷰만 PR을 만든 뒤에 부르는 때를 더한다(`pr-write/SKILL.md` 97줄과 같은 말). 이때 체크리스트의 지적은 새 세션 리뷰를 기다리지 않고 `phases/`를 지우기 전에 `reviews`에 적는다. `review.md` 102줄의 「쓰는 때」에도 이 예외를 잇는다

## Acceptance Criteria

- 세지 않는 실행을 한 번 돌린 뒤 글자대로 따라가면 새 커밋 없이 끝난다. 따라간 줄을 끝 메시지에 적는다
- `ship.md` 18 · `pr-write/SKILL.md` 97 · `review.md` 102가 같은 경우에 같은 답을 낸다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- 이 두 가지 밖의 글을 고치지 않는다. 머지 기준과 리뷰를 부르는 조건을 바꾸지 않는다
