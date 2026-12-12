# Step 3: skill-text

## 읽어야 할 파일

- CLAUDE.md, docs/anl-2026-12-12/{PRD,ARCHITECTURE,ADR}.md (ADR-057 결정 1~6)
- docs/anl-2026-12-12/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」(렌더 뒤 점검 목록 · SKILL 「저장과 결과 줄」 줄)
- plugins/claude-harness/skills/explain/SKILL.md (「틀과 층」 5 · 「칸 채우기」 설명 칸 · 12살 비유 · 큰 그림 칸 · 「저장과 결과 줄」 6~7 · 범위 · 보고 형식 · 재시도 상한 · 기본값)
- plugins/claude-harness/skills/explain/references/figure-kinds.md 「비유 그림」 1~6과 조각 HTML
- plugins/claude-harness/skills/explain/references/learn-look.md 95줄(부품 표 비유 그림 줄)
- step 1 · 2에서 바뀐 `learn-template.html` · `learn_check.py` · `learn_shot.py`(이름 · 줄 글을 그대로 맞춘다)

## 의도

- 채우는 수용 조건: AC-7의 바탕 — 모델이 새 판을 만들 때 읽는 규칙 글에 조각 · 깨지는 곳 · 큰 그림 쉬운 말 장 · 렌더 점검 절차가 있다
- tdd: false — 글만 바뀐다. 이 글이 맞는지는 step 1 · 2 테스트(검사 · 렌더 계약)와 리뷰 대조, step 4 새 판이 받친다

## 작업

- `SKILL.md`
  - 「틀과 층」 5: 큰 그림을 「쉬운 말 · 비유 그림 · 핵심 · 배역과 장난감 입력 · 목적지 다섯 장」으로
  - 「칸 채우기」 설명 칸 줄: 12살 단락은 실제 이름 그대로(지금 문장 유지). 「이 단락은 다음 비유 그림이 단계마다 조각으로 다시 싣는다」 한 문장을 더한다
  - 「칸 채우기」 12살 비유 줄: 비유 그림은 같은 칸 12살 단락을 처음부터 끝까지 같은 차례로 그린다. 단계 글 = 비유 문장 + `span.kid-echo`(12살 단락 조각 원문). 조각을 이으면 단락 전체. 그림마다 깨지는 곳 한 줄 `p.fg-limit`. 큰 그림 칸 비유는 「큰 그림 · 쉬운 말」 장의 12살 단락을 따른다. 자세한 꼴은 `figure-kinds.md` 「비유 그림」을 가리킨다(여기 다시 쓰지 않는다)
  - 「칸 채우기」 큰 그림 칸 줄: 장 다섯 — 「큰 그림 · 쉬운 말」(주제 전체 12살 단락) → 「큰 그림 · 비유」 → 「큰 그림 · 핵심」 → 「배역과 장난감 입력」 → 「목적지」
  - 「저장과 결과 줄」: 6(검사) 뒤에 7 「렌더 점검」을 넣고 지금 7을 8로 민다. 7: 검사가 종료 0이면 `python3 "${CLAUDE_PLUGIN_ROOT}/skills/explain/scripts/learn_shot.py" <저장한 HTML 경로>`를 한 번 부른다. 종료 0: 출력 PNG를 하나씩 읽고 `figure-kinds.md` 「비유 그림」 6 렌더 뒤 점검 목록으로 본다. 걸리면 HTML을 한 번 고치고 검사 · 렌더를 한 번 더 돈다. 그래도 남으면 파일은 두고 결과 첫 줄에 「렌더 점검 남음: <건수>건」과 걸린 것. 종료 3: 결과 첫 줄에 그 줄과 「사람이 볼 것: 비유 그림 장을 열어 겹침 · 잘림을 본다」. 종료 2: 다시 부르지 않고 오류 한 줄을 결과 첫 줄에. 검사가 두 번 걸린 채 끝나면 렌더하지 않는다. 정본은 ADR-057 결정 5
  - 범위 줄: 「렌더 점검 PNG와 그 복사본 HTML은 `learn_shot.py`가 만든 임시 폴더에만 쓴다」를 더한다
  - 보고 형식 줄: 렌더 점검 남음 · 못 함 · 렌더 오류이면 그 줄이 `학습용: <경로>` 앞에 붙는다
  - 재시도 상한 줄: 「렌더 점검 고침은 1번(렌더 부르기 2번까지). 렌더 종료 2 · 3이면 다시 부르지 않는다」를 더한다
  - 기본값 줄: 「브라우저가 없으면 렌더 점검 없이 끝내고 결과 첫 줄에 적는다」를 더한다
- `figure-kinds.md` 「비유 그림」
  - 1. 장면 고르기: 맨 앞에 「같은 칸 12살 단락을 단계 수만큼 조각낸다. 조각마다 장면에서 바뀌는 것 하나를 정한다」. 핵심 동작 · 장소 · 사물 질문은 그대로
  - 4. 단계 · 다리 · 핵심 한 줄: 단계 글 꼴(비유 문장 한 문장 + `span.kid-echo` 조각 원문, 조각을 이으면 단락 전체) · 깨지는 곳 꼴(`ul.fg-bridge` 바로 뒤 `p.fg-limit` 한 문장 「<비유 사물>은 …지만, <실제 이름>은 …」, 마지막 단계에 켬, 머리표는 CSS가 붙임)
  - 6. 다 그린 뒤 점검: 지금 셋은 「그리고 나서 머릿속 점검」으로 두고, 「렌더 뒤 점검(PNG를 보고)」 다섯을 더한다: ① 글자가 선 · 다른 글자 · 사물과 겹치나 ② 사물 · 글자가 장면 밖으로 잘리나 ③ 글자를 가려도 어떤 장소인지 알아보나 ④ 같은 HTML의 다른 비유 장면과 비슷해 보이나 ⑤ 단계 k 장면이 쉬운 말 조각 k를 그리나
  - 조각 HTML: `.cap li`마다 `<span class="kid-echo">` 자리 · 다리 뒤 `<p class="fg-limit" data-on="3-">` 자리(틀 step 1과 같은 꼴). 단계 하나 줄에 「`p.fg-limit`의 `data-on`도 뺀다」
- `learn-look.md` 95줄 부품 표 비유 그림 줄: 「단계 글 안 쉬운 말 조각 `span.kid-echo` · 다리 아래 깨지는 곳 `p.fg-limit`」을 더한다
- 고치는 범위는 위 세 파일뿐이다. 0.67.0 규칙 글(장면 고르기 질문 · 배치 표 · 칠 클래스 · 하지 말 것)은 지우거나 바꾸지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다(문서 검사 묶음 `@docs`)
- tdd: false 사유: 글만 바뀐다. 검사 · 렌더 계약은 step 1 · 2 테스트가 지킨다
- 검증 세션 대조: `grep -n 'kid-echo\|fg-limit\|learn_shot' plugins/claude-harness/skills/explain/SKILL.md plugins/claude-harness/skills/explain/references/*.md`가 위 자리마다 나온다. 「큰 그림 · 쉬운 말」이 SKILL에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/anl-2026-12-12/ARCHITECTURE.md` 코드 지도의 SKILL · figure-kinds · learn-look 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/anl/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다(루트 CLAUDE.md 「구조」). ADR 번호를 처음 쓸 때 괄호로 무엇을 정했는지 한 줄 붙인다.
