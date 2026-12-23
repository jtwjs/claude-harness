# Step 2: relayed-decision-tag-fixes

## 읽어야 할 파일

- CLAUDE.md
- phases/p6-session-check/step1.md
- plugins/claude-harness/skills/conductor/references/decisions.md: 「트랙이 직접 묻는 허락」 줄과 「지휘는 이슈 번호로 회신한다」 줄
- plugins/claude-harness/skills/conductor/references/doorbell.md: step 1이 더한 세 줄
- plugins/claude-harness/docs/track-common.md: step 1이 더한 두 줄

## 의도

- step 1의 조건 하나를 거둔다. 「되돌릴 수 없는 일의 허락은 전한 말로 받지 않는다」가 같은 글의 「되돌릴 수 없는 일은 지휘를 거친다」와 만나 길이 막힌다(구현 세션이 짚음). 승인된 설계가 말한 것은 규칙 파일뿐이다
- 글 시험(새 맥락 에이전트가 글만 읽고 세 장면을 따라 함)이 추측한 곳 가운데 둘을 적는다
- 채우는 수용 조건: AC-16 · AC-17
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

1. `decisions.md`의 「지휘는 이슈 번호로 회신한다」 줄
   - 「규칙 파일을 고치는 허락(규칙 `rule-user-only`)과 되돌릴 수 없는 일의 허락은 꼬리표가 있어도 전한 말로 받지 않는다」를 고친다: 전한 말로 받지 않는 허락은 위 「트랙이 직접 묻는 허락」의 둘이다. 목록을 다시 적지 않고 그 절을 가리킨다. `rule-user-only`를 가리키는 말은 남긴다
   - 「되돌릴 수 없는 일」이라는 말은 이 줄에서 뺀다. 「트랙이 직접 묻는 허락」 줄은 고치지 않는다
2. `doorbell.md`의 꼬리표 꼴 줄: 「원본」에 쓸 수 있는 것을 넓혀 적는다. 설계서 칸 · 이슈 · 질문함의 질문 · 이 세션의 대화다. 사용자가 세션에서 말로 정한 결정은 「원본: 이 세션의 대화」처럼 쓴다
3. `track-common.md`의 새 지시 줄: 「진행하지 않는다」가 멈추는 것을 적는다. 어긋난 그 지시만 멈추고, 그 지시에 기대지 않는 일은 이어 간다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `git diff --name-only HEAD~1` 이 위 세 파일뿐이다
- `grep -c '되돌릴 수 없는 일의 허락' plugins/claude-harness/skills/conductor/references/decisions.md` 가 0이다
- `git diff HEAD~1 -- plugins/claude-harness/skills/conductor/references/decisions.md` 에서 바뀐 줄이 한 줄이다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 글 시험이 짚은 다른 곳을 같이 고치지 않는다. 이유: 설계에 없는 새 행동이라 지휘가 후보로 묶는다
- 「트랙이 직접 묻는 허락」 줄과 규칙 파일 · 버전 파일을 고치지 않는다. 이유: 이 PR의 범위 밖이다
