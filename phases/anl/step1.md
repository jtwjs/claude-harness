# Step 1: analogy-kid-limit-check

## 읽어야 할 파일

- CLAUDE.md, docs/anl-2026-12-12/{PRD,ARCHITECTURE,ADR}.md (ADR-057 결정 1 · 2 · 3 · 4)
- docs/anl-2026-12-12/DESIGN-DOC.md 「10. 상세 설계」 (단계 글 꼴 · 깨지는 곳 꼴 · CSS · 큰 그림 칸 첫 장 · 같은 칸 · 검사 줄 ①~④)
- plugins/claude-harness/skills/explain/scripts/learn_check.py (특히 `analogy` 갈래 254-288줄, `in_section` · `layer_of` · `Node.text`)
- plugins/claude-harness/skills/explain/assets/learn-template.html (큰 그림 칸 `#big` 「큰 그림 · 비유」 장 · 개념 · 원리 층 그림 칸 비유 그림 조각 · `.kid` CSS 49-55줄 · `.fg-bridge` CSS)
- hooks/tests/explain-learn-check.sh (견본 만드는 법 · `_lc_fail` · `learn_check_template_only_analogy`)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 — 검사가 깨지는 곳 줄과 쉬운 말 조각을 지키고, 틀이 그 자리를 준다. 검사와 틀은 「틀을 그대로 넘기면 analogy 줄만」 테스트로 묶여 있어 한 step이다

## 작업

- `learn_check.py` `analogy` 갈래: 콜백(`data-callback`)이 아닌 비유 그림(`figure[data-kind="analogy"]`)마다 그림 차례로 아래 줄을 더한다. 기존 줄(자리 · 옛 틀 · 사물 · 실제 이름 · 다리 · 뼈대 · 글 비유 단락)은 그대로 둔다
  - 같은 칸: 그림이 `#big` 안이면 `#big` 노드, 아니면 그림을 품은 `section.layer`(id가 concept · principle · application). 그 칸 아래 문서 차례로 첫 `p.kid`(조상에 `figure.fig`가 없는 것)
  - ① `p.fg-limit`(그림 안)이 없거나 모두 글이 비면(공백 정리 뒤 빈 글) `analogy: <id> · 깨지는 곳(p.fg-limit) 없음`
  - ② 그림 안 `ol.cap`의 `li` 중, 글이 빈 것이 아닌 `span.kid-echo`를 하나도 품지 않은 `li` 수 N이 1 이상이면 `analogy: <id> · 쉬운 말 조각(span.kid-echo) 없는 단계 N개`
  - ③ 같은 칸 `p.kid`가 없으면 `analogy: <id> · 같은 칸에 12살 단락(p.kid) 없음`
  - ④ ②의 N이 0이고 `p.kid`가 있을 때, `li` 차례로 각 `li`의 첫 `span.kid-echo` 글을 이은 것과 `p.kid` 글을 둘 다 모든 공백(`\s`)을 빼고 비교해 다르면 `analogy: <id> · 쉬운 말 조각을 이으면 12살 단락과 다름`
  - `<id>`는 기존 줄과 같이 `a.get("id") or "(id 없음)"`
  - 파일 맨 위 독스트링의 `analogy` 갈래 설명에 「깨지는 곳(p.fg-limit) · 단계마다 쉬운 말 조각(span.kid-echo)을 이으면 같은 칸 12살 단락(p.kid)」을 더하고, 정본 줄에 「ADR-057(0.70.0)」을 더한다
- `learn-template.html`
  - 첫 `<style>`에 `.kid-echo`(단계 글 아래 블록 · 작은 글 · `var(--muted)` 색 · 앞에 「쉬운 말」 표, 지금 `.kid::before`와 같은 표 꼴)와 `.fg-limit`(다리 아래 한 줄 · 앞에 「여기서 다르다」 표)을 더한다. 색 값을 새로 쓰지 않고 지금 변수만 쓴다. 기존 CSS 이름은 바꾸거나 지우지 않는다
  - `#big` 맨 앞(지금 「큰 그림 · 비유」 장 바로 앞)에 `<div class="slide narrow" data-title="큰 그림 · 쉬운 말"><p class="slide-k">큰 그림 · 쉬운 말</p><p class="kid"><!-- 채움: 주제 전체 12살 단락 — 무엇을 왜 하는지, 없거나 다르게 했으면 무슨 일이 생기는지. 실제 이름으로. 이 단락을 다음 장 비유 그림 단계 수만큼 조각낸다 --></p></div>`
  - 비유 그림 조각 셋(큰 그림 · 개념 층 · 원리 층)의 `.cap li`마다 `<!-- 채움: 비유 문장 한 문장 --><span class="kid-echo"><!-- 채움: 같은 칸 12살 단락 조각 k 원문 --></span>`. `ul.fg-bridge` 바로 뒤에 `<p class="fg-limit" data-on="3-"><!-- 채움: <비유 사물>은 …지만, <실제 이름>은 … 한 문장 --></p>`
  - JS는 바꾸지 않는다
- 이 step에서 SKILL.md · references는 바꾸지 않는다(step 3)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다(이 레포는 없음). `python3 -m py_compile plugins/claude-harness/skills/explain/scripts/learn_check.py`는 구현 세션도 돌려도 된다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_check_analogy_limit_missing_fails`(깨지는 곳 줄을 지운 그림 → 종료 1 · `fig-concept-analogy · 깨지는 곳`)
  - 비정상 입력: `learn_check_analogy_kid_order_fails`(조각 차례를 바꾼 그림 → 종료 1 · `fig-principle-analogy · 쉬운 말 조각을 이으면 12살 단락과 다름`)
  - 실패 경로: 해당 없음: 파일을 못 읽거나 검사 중 예외인 경로는 기존 `learn_check_parse_error_exit_2`가 지킨다
  - 상태 전이: 해당 없음: 상태 없음(파일 하나를 읽기만 한다)
  - 동시성: 해당 없음: 한 번 부르면 끝난다
- 바뀌는 기존 테스트(검증 세션이 테스트 커밋에서 고친다): `learn_check_fixture_ok`(견본에 조각 · 깨지는 곳 · 칸마다 12살 단락, AC-3) · `learn_check_template_only_analogy`(AC-4. 틀 출력이 모두 `analogy:`이고, `fig-analogy · 같은 칸에 12살 단락` 줄은 없다 — 큰 그림 쉬운 말 장이 있다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/anl-2026-12-12/ARCHITECTURE.md`의 불변 규칙(틀 JS 무변경 · 0.67.0 규칙 그대로 · 입력 HTML 무변경), 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/anl/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 저장 폴더(`~/.local/share/claude-harness/explain-learn/`)의 학습용 파일을 고치거나 지우지 않는다.
- 단계로 켜는 SVG `g`에 `transform`을 달지 않는다(`.claude/rules/non-obvious-patterns.md` 학습용 틀 애니메이션 줄).
