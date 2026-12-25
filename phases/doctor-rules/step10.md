# Step 10: fix-review-round-1

글 새 세션 리뷰 1회차의 지적 하나를 고친다: 머지 판정의 셋을 `pr-write` 4.6단계 밖의 글이 다시 풀어 적었다.

## 읽어야 할 파일

- plugins/claude-harness/skills/pr-write/references/risk-score.md
- plugins/claude-harness/skills/pr-write/SKILL.md 4.6단계

## 의도

- 채우는 수용 조건: AC-14
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

risk-score.md 3행에서 아래 글자만 바꾼다. 앞의 두 문장은 그대로 둔다.

- 지금: 「자동 머지 판정은 이 점수(0~30)와 리뷰 심각도(🟢 제안만 또는 없음), 「사람이 볼 것」에 남은 항목 없음을 **모두** 본다 — `SKILL.md` 4.6단계(누가 머지하나도 거기).」
- 새: 「자동 머지 판정과 누가 머지하나는 `SKILL.md` 4.6단계에 있다.」

## 수용 조건 확인

- `bash scripts/syntax-check.sh` 종료 0
- `grep -rn '남은 항목 없음' plugins/claude-harness --include='*.md'`에 risk-score.md가 안 나온다

## 금지사항

- 다른 줄을 고치지 않는다. `scripts/`와 `phases/`를 건드리지 않는다
