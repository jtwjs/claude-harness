# Step 2: rule-texts

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다).

이 step은 검증 세션이 한다. 규칙 파일을 고쳐도 된다는 사용자의 허락이 검증 세션에만 있다(2026-12-20).

## 읽어야 할 파일

- docs/plans/rul-2026-12-20/DESIGN-DOC.md: 2절 「부딪치는 것」 · 「겹치는 것」, 3절, 5절, 부록 A
- docs/plans/rul-2026-12-20/PRD.md: AC-6 · AC-8 · AC-17
- plugins/claude-harness/templates/.claude/rules/rule-writing.md
- 템플릿 규칙 파일 26개

## 의도

- 채우는 수용 조건: AC-8 · AC-17, AC-6의 「오류 0」과 가운데 값
- 가장 나쁜 실패는 규칙이 조용히 사라지는 것이다. 줄을 빼거나, 좁은 `paths:`로 옮기거나, 린트 목록에만 있던 규칙을 목록과 같이 지울 때 생긴다

## 작업

- 부록 A의 규칙마다 id를 붙이고, 이유 한 문장을 남기고, 기계가 잡는 것에는 장치를 적는다. 장치 이름과 찾을 글자는 kit의 설정에서 확인한 것만 쓴다
- 장치가 일부만 잡으면 규칙을 둘로 나눈다
- 「린트가 막는 것 · 못 막는 것」 절을 뺀다. 그 절에만 있던 규칙은 한 줄로 되살린다
- 부딪침 다섯과 겹침 다섯을 설계서 2절대로 푼다. 테스트 양은 PR 3의 몫이라 두고, 주석은 PR 1이 풀었다
- `secrets.md`를 새로 쓴다. `paths:`는 비밀값 줄이 예전에 실리던 파일을 모두 덮게 넓게 잡는다
- 이력(실측 날짜 · 하네스 레포의 문서와 경로)을 빼고 이유만 남긴다
- 설명은 공통이면 `templates/.claude/references/`로, 스택 것이면 `templates/stacks/**/references/`로 내린다. 낡기 쉬운 것(springdoc 버전 · Next 16의 이름)도 여기다
- `rule-writing.md`에 머리 칸 `enforced` · `checked` · `retired` · `code`와 `(사람)`, 장치를 적는 꼴을 더한다
- 파일마다 본문을 4,096바이트 안으로 맞춘다. `testing.md`는 PR 3에서 줄인다. `testing.md` · `testing-fe.md`의 뜻은 PR 3이 바꾸므로 여기서는 id · 겹침 · 이력 · 린트 목록만 손댄다
- 줄 지도를 `phases/rul-index/line-map.md`에 쓴다: 옛 줄 → 새 자리(파일과 id) · 뜻이 바뀌었나 · 옛 `paths:`와 새 `paths:` · 뺐으면 까닭

## Acceptance Criteria

- `rule_index.py --template check`가 오류 0
- 줄 지도에 옛 줄이 다 있다. 옛 파일의 줄과 지도를 스크립트로 견줘 빠진 줄 0
- 옮긴 규칙마다 새 `paths:`가 옛 `paths:`에 맞던 kit 파일을 다 덮는다(세 kit의 파일로 견줌)
- `grep -rnE '하네스 레포|실측' plugins/claude-harness/templates/.claude/rules plugins/claude-harness/templates/stacks/*/rules plugins/claude-harness/templates/stacks/*/*/rules` 0건. `nestjs.md`의 「실측 안 함」과 함정 규칙의 날짜는 예외다
- 겹친 줄 다섯이 정한 한 곳에만 있다(grep)

## 검증 절차

1. 위 명령을 돌린다
2. 규칙이 바뀐 PR이라 사용자가 머지한다. 뜻이 바뀐 줄의 diff는 보고에 그대로 싣고, 자리만 옮긴 줄은 줄 지도를 가리킨다

## 금지사항

- 장부 틀(`templates/**/ledger/`)과 이 레포의 `.claude/rules/` · `CLAUDE.md`를 고치지 않는다
- 부록 A에 없는 새 규칙을 만들지 않는다
- 강의의 문장을 옮기지 않는다
