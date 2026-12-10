# Step 5: text-gaps

## 읽어야 할 파일

- CLAUDE.md, `phases/efg/index.json` step 4 summary(실제 환경에서 찾은 빈칸)
- 고칠 파일: `plugins/claude-harness/skills/explain/SKILL.md` · `references/learn-look.md` · `references/figure-kinds.md` · `references/area-map.md` 중 아래 네 갈림이 걸린 줄만
- 틀 `plugins/claude-harness/skills/explain/assets/learn-template.html`은 읽기만 한다(회수 장 조각 꼴 확인)

## 의도

- 실제 환경(step 4)에서 새 맥락 에이전트가 이번 트랙 글끼리 부딪혀 따로 해석한 네 곳을 한 꼴로 닫는다. 지휘 판정(2026-12-10): 이 넷만 고치고 나머지 16개는 PR 알려진 한계로 둔다
- tdd: false — 바뀌는 것이 스킬 · 참고 글뿐이다. 레포 문서 검사 묶음(`@docs`)이 돌고, 글 내용은 검증 세션이 grep으로 본다

## 작업

1. 「2문장 이하」 범위: SKILL 「장 밀도」 줄에서 「주장 한 줄 제목 + 그림 하나 + 2문장 이하」는 그림 카드가 있는 장(그림 장)에만 든다고 쓴다. 글 장(들어가기 · 면접용 설명 · 예상 반론 · 단점 · 도착 표 안내)은 400자 상한만 따른다고 한 줄 더한다.
2. 회수 장 단계: SKILL 「목적지와 회수」에 회수 장은 그 층 배지 줄마다 단계 하나(`data-steps` = 그 층 줄 수)라고 쓴다. 그 층 줄이 하나면 「단계가 하나면」 규칙대로 `data-steps` · `li`의 `data-on` · `.fig-ctrl`을 뺀다고 쓴다(틀 조각에 남은 `data-on` · `.fig-ctrl`도 지운다). figure-kinds 「콜백」 절에 같은 말이 필요하면 한 줄로 가리킨다.
3. 「~같다」 꼴 하나로: 꼴은 `~같다: <비유 한 구절>` 하나다(예: 「~같다: 종업원마다 주문 하나」). learn-look 99줄 근처 표 칸 「비유 → 개념 한 구절」과 area-map 29줄 「(비유 → 개념) 한 구절」을 이 꼴로 바꾼다. 도착 표 넷째 칸도 같은 꼴(「~같다:」 머리는 빼도 된다고 쓰지 말고, 칸에는 비유 한 구절만 둔다고 쓴다)으로 SKILL 「~같다」 줄과 맞춘다.
4. 12살 단락 비유 경계: SKILL 「설명 칸」 또는 「12살 비유」 줄에 12살 단락(`p.kid`)은 실제 이름으로 쓴다고 한 줄 더한다. 비유 장면 · 비유 배역 이름은 비유 그림에만 둔다. 「잠근다」처럼 실제 동작을 가리키는 흔한 동사는 비유로 치지 않는다.

## Acceptance Criteria

- 네 갈림이 글마다 한 꼴로 읽힌다(grep): SKILL에 「그림 장」 범위 1 · 회수 장 `data-steps` 줄 수 규칙 1 · `p.kid` 실제 이름 줄 1, learn-look · area-map에 「비유 → 개념」 0
- 지운 줄은 고친 줄만이다(`git diff --numstat` 지움 열이 고친 줄 수와 비슷)
- 플러그인 글의 ADR 번호 앞에는 늘 「하네스 레포」

## 검증 절차

1. 구현 세션은 테스트를 돌리지 않는다. 끝 메시지에 파일마다 `git diff --numstat` 숫자를 쓴다.
2. 검증 세션이 판정 둘(`tests_unchanged.py <시작 sha>` · `tests_pass.py`)과 위 grep을 돌린다.

## 금지사항

- 위 네 곳 밖은 고치지 않는다. 남은 빈칸 16개는 고치지 않는다(알려진 한계).
- 틀 · 검사 스크립트 · tutorial · request-map은 고치지 않는다.
