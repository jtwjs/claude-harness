# Step 1: criteria-skills

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/pmt-handoff-2026-12-23/examples-narrowed.md (통째로. 바꿀 자리의 정본이다. 줄 번호는 조사 때의 것이라 글자로 찾는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「수용 조건」의 AC-38 · 「결정」의 「예시 대신 판단 기준」
- 아래 「바꿀 곳」 표의 파일마다 바꿀 줄의 앞뒤 문단
- .claude/rules/non-obvious-patterns.md 의 「정본 글이 내는 개수 · 꼴을 바꾸면」 · 「규칙 글을 줄이거나 옮기면」 줄

## 의도

- 채우는 수용 조건: AC-38 가운데 허락이 필요 없는 21곳. 예시가 기준을 대신하던 글을, 예시를 지워도 판단할 수 있는 기준 문장으로 바꾼다
- 새 프로젝트에 깔리는 규칙 파일 5곳과 장부 파일 2곳(여섯 파일)은 이 step에서 건드리지 않는다. 사용자의 허락을 따로 받는 중이다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 아래 표의 「지금」 글자를 그 파일에서 찾아 「바꿀 글」로 바꾼다. 경로는 `plugins/claude-harness/` 아래다
- 표에 적은 구절만 바꾼다. 같은 줄의 앞뒤 글, 같은 표의 다른 행, 표에 없는 예시는 건드리지 않는다. 「지금」 글자가 파일에 없거나 두 번 넘게 나오면 고치지 않고 멈추고 알린다
- 바꾼 뒤 문장이 앞뒤와 이어지는지 읽는다. 조사 하나 · 마침표 하나를 맞추는 것은 된다. 그 밖에 손댄 것은 끝 메시지에 줄마다 적는다

| # | 파일 | 지금 | 바꿀 글 |
|---|---|---|---|
| 1 | skills/sdd/references/plan.md | `① 사람이 꼭 정할 것: 실행 · 배포 방식, 커밋 단위, 외부 요청 막기, 설계에 없던 기능 같은 갈림길. 추천과 함께 묻는다` | `① 사람이 꼭 정할 것: 팀장이 왜냐고 물으면 사용자가 답해야 할 결정. 저장소와 스키마를 고르는 것도 여기다. 추천과 함께 묻는다` |
| 2 | skills/sdd/references/plan.md | `③ 스스로 정하고 알리는 기술 선택: 런타임 버전 · 저장소 · 스키마 · 테스트 도구 같은 것. 묻지 않고 정한 값을 한 줄씩 알린다.` | `③ 스스로 정하고 알리는 기술 선택: PR 하나로 되돌릴 수 있는 기술 선택. 묻지 않고 정한 값을 한 줄씩 알린다.` |
| 3 | skills/sdd/references/design-reconcile.md | 표 행 「코드 → 디자인」의 둘째 칸 `코드에 새 variant·컴포넌트, 시안엔 없음` | `구현이 시안과 다르고 구현 쪽을 남길 것이다` |
| 4 | skills/sdd/references/design-reconcile.md | 표 행 「디자인 → 코드」의 둘째 칸 `시안이 바뀌었는데 코드 미반영` | `시안에 정해진 것을 구현이 안 따랐다` |
| 5 | skills/sdd/references/design-reconcile.md | 같은 표의 머리 칸 `예` | `이럴 때` |
| 6 | skills/ledger-audit/SKILL.md | `예: 배포 흔적이 이미지 만들기 · 올리기에서 끝나고 그 뒤가 레포에 없다.` | `앞부분을 하는 파일은 레포에 있는데 이어받는 부분이 레포에 없으면, 그 파일이 단서 경로다.` |
| 7 | skills/no-comments/SKILL.md | `받아들인 표시 중 사소한 것은 바로 고친다: 죽은 길 지우기 · 매개변수 빼기 · 진짜 API 쓰기.` | `받아들인 표시 중 이름 · 타입 · 구조를 새로 정하지 않고 끝나는 수정은 바로 고친다.` |
| 8 | skills/no-comments/SKILL.md | `모양(이름 바꾸기 · 뽑아내기 · 타입 · 구조)이 필요한 수정이 있으면` | `이름 · 시그니처 · 나뉜 자리 가운데 하나를 새로 정해야 하는 수정이 있으면` |
| 9 | skills/notion-writing/SKILL.md | 표 칸 `표의 부가 열(누가·ID·확신도)` | `독자가 결정할 때 쓰지 않는 표의 열` |
| 10 | skills/slack-writing/SKILL.md | ``추정 기한은 `(아마 내일..)` `` | `추정 기한은 괄호에 넣고 추정임을 나타내는 말을 붙인다` |
| 11 | skills/slack-writing/SKILL.md | ``표본이 기준에 못 미치면 숫자 대신 `클릭 30회 도달 시 공유`처럼 보류를 적는다`` | `표본이 재기 전에 정해 둔 최소 수에 못 미치면 숫자 대신 보류를 적는다. 정해 둔 수가 없으면 숫자와 표본 수를 같이 쓴다` |
| 12 | skills/statechart/SKILL.md | `and leave out a detail that the reader does not need, such as a call in flight whose return changes nothing.` | `and leave out a detail when the steps that follow are the same with it and without it.` |
| 13 | skills/statechart/SKILL.md | ``return `null` from `step()` for the steps that the reader does not need, such as a reset that every state has, or a step whose arrow repeats what other arrows show.`` | ``return `null` from `step()` only for the steps that you can hide with no loss of information for the reader.`` |
| 14 | skills/tutorial/SKILL.md | `앱 화면이 있는지 애매하면(라우트 설정이 한 곳에 없다)` | `페이지 폴더가 없고 라우트 설정으로도 화면 목록을 다 셀 수 없으면` |
| 15 | docs/principles/ask-questions.md | `"알아서"·"보통으로"·"상황 봐서"면 구체 선택지 2~3개로 한 번 더.` | `답을 듣고도 선택지 하나로 안 정해지면 구체 선택지 2~3개로 한 번 더.` |
| 16 | skills/sdd/SKILL.md | `파일 위치 · 읽을 글 · 보이는 방식 같은 절차는 AI가 정하고, 했다고만 말한다.` | `결과물도 사용자가 할 일도 안 바뀌는 절차는 AI가 정하고, 했다고만 말한다.` |
| 17 | skills/sdd/references/nielsen-heuristics.md | H7 행의 마지막 칸 `100건을 한 건씩 처리` | `같은 동작을 여러 건에 되풀이하는 화면` |
| 18 | skills/explain/SKILL.md | `(UI 변경이면 아주 단순한 UI, 데이터 흐름이면 예시 데이터가 흐르는 시스템 그림)` | `(바뀐 것이 화면이면 화면, 값의 이동이면 값이 지나는 길, 둘 다 아니면 바뀐 구조)` |
| 19 | skills/explain/SKILL.md | `분야에 정석 그림이 있으면(이벤트 루프 · TCP 핸드셰이크 · React 렌더 단계 등) 큰 그림 실물 장을 그 배치로 그린다.` | `분야에 정석 그림이 있으면 큰 그림 실물 장을 그 배치로 그린다.` |
| 20 | skills/explain/references/figure-kinds.md | `분야에 정석 그림이 있으면(이벤트 루프 · TCP 핸드셰이크 · React 렌더 단계 등) 큰 그림 실물 장을 그 배치로 그린다.` | `분야에 정석 그림(공식 문서나 교재에 실린 그림)이 있으면 큰 그림 실물 장을 그 배치로 그린다.` |
| 21 | skills/harness-score/SKILL.md | `- **장식 금지**: 컴퍼스 로즈, 양피지, 필기체, 이모지, 스탬프 — 전부 없이.` | `- **장식 금지**: 점수를 읽고 결정하는 데 안 쓰이는 요소는 넣지 않는다. 뜻은 글자로 쓰고 이모지는 쓰지 않는다.` |
| 22 | skills/harness-score/references/scoring-rubric.md | `최소 2-3 round 독립 review 또는 checklist (CODEOWNERS / review template / agent critic)` | `최소 2-3 round 독립 review 또는 checklist. 만든 세션이 아닌 사람이나 새 에이전트가 검토한 기록이 있어야 한다` |
| 23 | templates/.claude/references/track-brief.md | `이 작업에만 걸리는 멈춤(예: 같은 검사 2회 실패 · 사람이 못 보는 권한 확인창 · 검사 스크립트 ✗).` | `이 작업에만 걸리는 멈춤(다시 시도해도 결과가 같거나 사람만 풀 수 있는 상태).` |

- 표의 줄 수가 23인 까닭: 좁힌 표의 21곳 가운데 한 줄에 구절이 둘인 곳과 같은 글이 두 파일에 있는 곳을 줄마다 나눴고(#7 · 8, #12 · 13, #19 · 20), #5는 좁힌 표에 없는 머리 칸이다. #5는 #3 · 4로 그 칸이 예가 아니라 조건이 돼서 같이 바꾼다
- #1 · 2는 뜻이 바뀐다: 저장소와 스키마를 고르는 일이 「스스로 정하고 알림」에서 「사람이 꼭 정할 것」으로 옮겨 간다(사용자, AI 추천 수용, 2026-12-23. 좁힌 표의 둘째 묶음 첫 줄)
- #19 · 20: 「정석 그림」의 뜻은 `figure-kinds.md` 한쪽에만 둔다. `SKILL.md`의 그 문단은 이미 그 글을 가리킨다
- 사본 찾기: 바꾼 「지금」 글자마다 `grep -rnF '<글자의 앞 열 글자쯤>' plugins/ docs/ scripts/ evals/ .claude/`로 같은 글이 다른 파일(사본 · 장면 · 평가 자료 · 틀)에 있는지 본다. 있으면 고치지 않고 파일과 줄을 끝 메시지에 싣는다. 검증 세션이 같이 바꿀지 정한다
- 고치지 않는 것: 규칙 파일(`.claude/rules/**` · `CLAUDE.md`) · `templates/.claude/rules/**` · `templates/stacks/**` · 표에 없는 예시 · 버전 파일(뒤 step에서 올린다)
- 레포는 공개다. 사람 이름 · 홈 경로 · 지식 저장소의 내용을 커밋에 넣지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat`의 파일이 위 표의 16개 파일뿐이다. 더한 줄 수와 지운 줄 수를 싣는다
- 표의 줄마다: 「지금」 글자가 그 파일에 0번, 「바꿀 글」이 1번 나온다(`grep -cF`). 23줄의 결과를 표로 싣는다
- 허락을 기다리는 여섯 파일의 변경이 0줄이다: `git diff --stat -- plugins/claude-harness/templates/.claude/rules plugins/claude-harness/templates/stacks`의 출력이 비었다
- 사본 찾기의 결과(찾은 파일과 줄, 없으면 「없음」)를 싣는다
- 장면 검사가 있으면 돌려 결과를 싣는다(`bash scripts/local-verify.sh`는 push 뒤 검증 세션이 돌린다. 여기서는 돌리지 않는다)
