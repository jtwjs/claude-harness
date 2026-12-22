# 사례가 기준을 대신하는 곳

같은 폴더 `examples-list.md`의 바꿀 예시 382곳을 원본 글과 맞대 다시 갈랐다(2026-12-23).
가르는 법: 예시를 지웠을 때 무엇을 판단 못 하는지 한 줄로 쓸 수 있으면 추린다. 32줄이고, 같은 글이 되풀이된 것을 묶으면 28곳이다.
경로는 `plugins/claude-harness/` 아래다. [틀]은 규칙 틀 파일이라 글자마다 사용자의 허락이 필요하다. 줄 번호는 조사 때의 것이다.

## 글에 근거가 있어 기준을 쓸 수 있는 곳 (17)

| 자리 | 지금 | 대신 쓸 기준 |
|---|---|---|
| skills/sdd/references/plan.md:173 | 사람이 꼭 정할 것: 실행 · 배포 방식, 커밋 단위 … 같은 갈림길 | 팀장이 왜냐고 물으면 사용자가 답해야 할 결정 |
| skills/sdd/references/design-reconcile.md:28 | 코드에 새 컴포넌트, 시안엔 없음 | 구현이 시안과 다르고 구현 쪽을 남길 것이면 코드 → 디자인 |
| skills/sdd/references/design-reconcile.md:29 | 시안이 바뀌었는데 코드 미반영 | 시안에 정해진 것을 구현이 안 따랐으면 디자인 → 코드 |
| skills/ledger-audit/SKILL.md:61 | 배포 흔적이 이미지 올리기에서 끝남 | 앞부분을 하는 파일은 있는데 이어받는 부분이 없으면 그 파일이 단서 경로 |
| skills/no-comments/SKILL.md:25 | 사소한 것: 죽은 길 지우기 · 매개변수 빼기 … | 이름 · 타입 · 구조를 새로 정하지 않고 끝나는 수정 |
| skills/no-comments/SKILL.md:25 | 모양(이름 바꾸기 · 뽑아내기 · 타입 · 구조) | 이름 · 시그니처 · 나뉜 자리 가운데 하나를 새로 정해야 하는 수정 |
| skills/notion-writing/SKILL.md:68 | 부가 열(누가 · ID · 확신도) | 독자가 결정할 때 쓰지 않는 열 |
| skills/slack-writing/SKILL.md:97 | 추정 기한은 (아마 내일..) | 추정 기한은 괄호에 넣고 추정임을 나타내는 말을 붙인다 |
| skills/statechart/SKILL.md:55 | a detail … such as a call in flight | 있든 없든 다음에 일어나는 일이 같으면 뺀다 |
| skills/statechart/SKILL.md:55 | steps … such as a reset | 숨겨도 독자가 잃는 정보가 없는 단계만 숨긴다 |
| skills/tutorial/SKILL.md:121 | 애매하면(라우트 설정이 한 곳에 없다) | 페이지 폴더가 없고 라우트 설정으로도 목록을 다 셀 수 없으면 |
| docs/principles/ask-questions.md:20 | "알아서" · "보통으로"면 | 답을 듣고도 선택지 하나로 안 정해지면 |
| templates/.claude/rules/non-obvious-patterns.md:16 [틀] | 장치가 간단하면(deny 한 줄 …) | 이미 있는 장치에 항목 하나를 더해 막히면 |
| templates/.claude/rules/non-obvious-patterns.md:17 [틀] | 장치가 크면(새 훅 · 여러 파일) | 새 장치를 만들거나 여러 파일을 고쳐야 하면 |
| templates/stacks/be/ledger/backend.md:16 · backend-data.md:16 · backend-ops.md:16 · fe/ledger/frontend.md:17 | 「상황에 따라」는 쓰지 않는다 | 정하지 않은 채 두는 말은 쓰지 않는다 |
| templates/stacks/be/ledger/checkpoints.md:11 | 중복 금지 같은 업무 규칙 | 앱 검사만 두면 동시에 온 두 요청이 함께 통과하는 규칙 |
| templates/stacks/fe/react-vite/rules/bundle.md:8 [틀] | 무거운 라이브러리(차트 · 에디터 …) | 정적으로 넣고 빌드했을 때 청크 크기 경고가 새로 뜨면 |

## 글에 근거가 없는 곳 (11). 오른쪽의 추천 기준을 쓴다 (사용자, AI 추천 수용, 2026-12-23)

| 자리 | 지금 | 추천 기준 |
|---|---|---|
| skills/sdd/references/plan.md:175 | AI가 정하고 알릴 것: 런타임 버전 · 저장소 · 스키마 … | 저장소 · 스키마는 사람이 정할 것으로 옮긴다. 나머지는 PR 하나로 되돌릴 수 있는 것 |
| skills/sdd/SKILL.md:13 | 파일 위치 · 읽을 글 · 보이는 방식 같은 절차 | 결과물도 사용자가 할 일도 안 바뀌는 절차 |
| skills/sdd/references/nielsen-heuristics.md:15 | 100건을 한 건씩 처리 | 같은 동작을 여러 건에 되풀이하는 화면 |
| skills/explain/SKILL.md:42 | UI 변경이면 단순한 UI … | 바뀐 것이 화면이면 화면, 값의 이동이면 값이 지나는 길, 둘 다 아니면 바뀐 구조 |
| skills/explain/SKILL.md:83 · references/figure-kinds.md:8 | 정석 그림(이벤트 루프 …) | 공식 문서나 교재에 실린 그림. 뜻은 한쪽에만 둔다 |
| skills/harness-score/SKILL.md:133 | 장식 금지: 양피지 · 이모지 … | 점수를 읽고 결정하는 데 안 쓰이는 요소. 뜻은 글자로 쓰고 이모지는 안 쓴다 |
| skills/harness-score/references/scoring-rubric.md:114 | 독립 review(CODEOWNERS / … / agent critic) | 만든 세션이 아닌 사람이나 새 에이전트가 검토한 기록이 있어야 한다 |
| skills/slack-writing/SKILL.md:53 | 클릭 30회 도달 시 공유 | 재기 전에 정해 둔 최소 표본 수에 못 미치면 보류한다. 정해 둔 수가 없으면 표본 수를 같이 쓴다 |
| templates/.claude/references/track-brief.md:15 | 멈춤(검사 2회 실패 · 권한 확인창 …) | 다시 시도해도 결과가 같거나 사람만 풀 수 있는 상태 |
| templates/.claude/rules/code-smells.md:40 [틀] | DB · 프레임워크 · UI 같은 세부 구현 | 바꿔도 업무 규칙은 그대로여야 하는 것 |
| templates/.claude/rules/typescript.md:12 [틀] | a?.b?.c 가 길게 이어지면 | `?.`가 두 번 이상 이어지면 |
