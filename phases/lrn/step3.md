# Step 3: skill-figure-rules

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- docs/lrn-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 「`SKILL.md` 학습용 절에서 바꾸는 줄」 · 「4. 고른 안과 버린 안」 figure-default · first-screen · 「8. 상황별 동작」
- plugins/claude-harness/skills/explain/SKILL.md 「학습용」 절 (이 step이 고친다)
- plugins/claude-harness/skills/explain/references/learn-look.md (step 1)
- plugins/claude-harness/skills/explain/assets/learn-template.html (step 2. 장 · 그림 카드 · 체크포인트 꼴)

## 의도

- 채우는 수용 조건: AC-8(그림 규칙 · 기본값이 「층마다 그림, 빼면 이유」) · AC-2(채우는 AI가 층마다 그림 카드를 둔다) — 틀만 바뀌고 글이 그대로면 채우는 AI가 옛 규칙대로 그림을 뺀다

## 작업

- 바꿀 파일: `plugins/claude-harness/skills/explain/SKILL.md` 「학습용」 절만. 대화 · 「문서로」 · 「노션으로」 · 학습 카드 재료 절은 그대로다
- 「틀과 층」에 더하거나 바꾼다
  - 2번 줄의 「문항 · 단계 요소 · 지도 행을 더하거나 빼는 일은 된다」에 장(`.slide`) · 그림 카드를 더한다
  - 장 나누기 한 줄: 칸 안에 장을 하나 이상 둔다. 한 장에 그림 카드 하나 또는 글 한 덩어리
  - 첫 장들 한 줄: 표지(제목 · 증상 그림 카드 · 약속 한 줄) → 전체 지도(지도 그림 · 지도 목록) → 빈 도착 표(「증상 → 더하는 것 → 새 대가」, 층마다 한 줄). 지도 목록 규칙은 그대로 `area-map.md`를 가리킨다
  - 모양 · 그림 부품 · 장 넘기기 한 줄: `${CLAUDE_PLUGIN_ROOT}/skills/explain/references/learn-look.md`를 읽고 따른다. 여기 다시 쓰지 않는다
- 「칸 채우기」
  - 설명 칸: 개념 층 고장 장면은 표지 증상 그림으로 올린다. 설명 칸에는 질문 · 쉬운 말 · 짧은 연결 글을 둔다. 기술 문장(한 문장 한 사실)은 그림 카드 단계 글과 카드 사이 글로 옮긴다
  - 그림 칸 줄(지금 「글로 감이 안 올 때만 넣는다 …」)을 바꾼다: 층마다 그림 카드 1개 이상이 기본이다. 빼려면 「그림 없음: <이유 한 줄>」을 둔다. 그림 제목은 「이름 · 하는 일」. 원리 층 기본 그림은 코드 패널과 그림이 한 카드에 있고 단계마다 자라는 카드다. 고장 단계는 그림에 빨간 X와 확대 창, 코드 패널은 취소선. 대상에 코드가 없으면 표 줄 · 흐름 상자로 그린다. 만져 보는 그림(드래그로 값이 바뀜)은 넣지 않는다. 펼치기 상자 · 글 단계 재생 말은 뺀다
  - 응용 층 본문: 끝의 장면 회수가 표지 증상 그림을 다시 가리킨다
  - 퀴즈 칸: 틀린 보기의 본문 위치는 칸 id 대신 그 내용을 그린 그림 카드 id를 가리킨다(그림 카드에 id를 단다)
  - 면접용 설명 칸 끝: 체크포인트 단추와 도착 표 한 줄(그 층의 증상 → 더하는 것 → 새 대가)
- 「기본값(불분명할 때)」: 「그림을 넣을지 애매하면 「그림 없음: 글로 충분」을 둔다」를 「그림을 넣을지 애매하면 넣는다」로 바꾼다. 원리 층에 셀 것이 없으면 단계 그림을 흐름 단계로 그리고 「이 대상에서는 셀 것이 없다」 한 줄. 고장 장면을 못 찾으면 증상 그림을 그리되 `[추정]`
- 말투: 이 파일의 지금 말투(한 문장 한 사실 · 조건 앞 · 번호 절차)를 따른다. 사람 이름 · 개인 경로를 쓰지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음(이 레포에 타입 검사 명령이 없다)
- `verify."$step".test` 통과 — 검증 세션이 `bash hooks/test.sh --since <이 step 기준 sha>`로 판정한다
- `grep -c '글로 충분' plugins/claude-harness/skills/explain/SKILL.md` 가 0
- `grep -c 'references/learn-look.md' plugins/claude-harness/skills/explain/SKILL.md` 가 1 이상
- `grep -c '애매하면 넣는다' plugins/claude-harness/skills/explain/SKILL.md` 가 1 이상
- tdd false 이유: 스킬 글만 바뀐다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(트랙 결정)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lrn-2026-12-06/ARCHITECTURE.md`(부품 · 속성 뜻은 learn-look.md를 가리키고 다시 쓰지 않는다).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lrn/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
