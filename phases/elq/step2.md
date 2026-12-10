# Step 2: figure-kinds

## 읽어야 할 파일

- CLAUDE.md, docs/elq-2026-12-10/{PRD,ARCHITECTURE,ADR}.md (특히 ADR-051)
- `plugins/claude-harness/skills/explain/assets/learn-template.html` 첫 `<style>` 블록(색 변수 · 기존 부품 `.flow` · `.mapfig` · `.mdt` · `.code` 꼴)
- `plugins/claude-harness/skills/explain/references/learn-look.md` 「색과 글꼴」 · 「그림 카드」
- `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html` (클래스 이름이 겹치지 않는지만 본다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-5 — 그림 여덟 종류를 세션이 조각 복사로 고르게 그릴 수 있게 한다(ADR-051 D1)

## 작업

- 틀 첫 `<style>` 블록 끝(닫는 `</style>` 앞)에 그림 부품 CSS를 더한다. 클래스는 모두 `fg-`로 시작한다:
  - `.fg-dec` 플로차트 갈림(마름모 꼴 상자, `.flow` 안에서 쓴다)
  - `.fg-mind` 마인드맵(가운데 상자 + 가지 상자들, 가지는 격자로 둘러선다)
  - `.fg-lane` 스윔레인(줄마다 맡는 쪽 이름 칸 + 단계 칸들, 열은 격자)
  - `.fg-gantt` 간트 차트(줄마다 이름 + 막대. 막대 시작 · 끝은 CSS 변수 `--s` · `--e`(0~100)로)
  - `.fg-quad` 2x2 매트릭스(칸 넷 + 가로 · 세로 축 이름)
  - `.fg-fish` 피시본(결과 머리 + 가운데 뼈대 + 위 · 아래 원인 칸. 뼈대 선은 인라인 SVG 가능)
  - `.fg-tree` 트리(겹 `ul`과 잇는 선)
  - `.fg-sankey` 생키(인라인 SVG 띠. 띠 굵기가 양)
- 색은 「색과 글꼴」 표의 CSS 변수만 쓴다. 색 값(`#…` · `rgb(…)`)을 새로 쓰지 않는다
- 기존 단계 엔진 속성(`data-on` · `data-hl` · `data-bad` · `.grow`)이 새 부품 안 상자에도 그대로 먹게 한다(엔진 JS는 고치지 않는다)
- 폰 폭(860px 이하)에서 가로 넘침이 없게 한 단으로 서거나 줄어든다
- 새 파일 `plugins/claude-harness/skills/explain/references/figure-kinds.md`:
  - 머리: 이 파일의 범위(그림 종류 고르기와 조각) · 다른 스킬(튜토리얼)도 쓸 수 있다는 한 줄 · 모양 정본은 `learn-look.md`
  - 종류마다 한 절(여덟): 「언제 쓰나」 한두 줄 · 「쓰지 않을 때」 한 줄 · HTML 조각(`<figure class="fig" id="fig-…" data-kind="<종류>">` 로 시작, 그림 제목 「<b>이름</b> · 하는 일」, 단계를 쓰면 `data-steps` · `data-on` 예) 
  - `data-kind` 값 표: `flowchart` · `mindmap` · `swimlane` · `gantt` · `matrix` · `fishbone` · `tree` · `sankey` · (셈에 안 드는) `code` · `map`
  - 고르는 규칙: 층마다 여덟 종류 중 하나 이상, HTML 전체에서 서로 다른 종류 3개 이상. `code` · `map`은 셈에 들지 않는다
- `learn-look.md` 「그림 카드」 절: 부품 표에 `fg-` 부품 여덟 줄 · data 속성 표에 `data-kind` 한 줄 · 「조각은 `references/figure-kinds.md`」 한 줄. 이 파일의 범위 줄(색 · 글꼴 · 그림 카드 …)은 그대로 둔다

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다
- 글자 검사(검증 세션):
  - 틀 첫 `<style>` 안에 `.fg-dec` · `.fg-mind` · `.fg-lane` · `.fg-gantt` · `.fg-quad` · `.fg-fish` · `.fg-tree` · `.fg-sankey`가 각각 1개 이상
  - 틀 첫 `<style>`의 색 값(`#[0-9a-fA-F]{3,8}` · `rgba?\(`) 개수가 넘김 sha 때와 같다
  - `figure-kinds.md`에 `data-kind="flowchart|mindmap|swimlane|gantt|matrix|fishbone|tree|sankey"` 여덟 값이 각각 1개 이상
  - `learn-look.md`에 `data-kind`와 여덟 `fg-` 이름이 있다
  - 새 클래스 이름이 tutorial 틀 클래스와 겹치지 않는다
- 브라우저 검사(검증 세션, 레포 밖 임시 폴더): 틀 첫 `<style>` + `<script>`와 `figure-kinds.md` 여덟 조각을 한 장에 넣고 헤드리스 Chrome으로 연다. 콘솔 오류 0 · 390px 폭에서 `document.documentElement.scrollWidth`가 폭을 넘지 않는다 · 조각마다 상자가 보인다(높이 0이 아님)

`tdd: false` 이유: 바뀌는 것이 CSS와 문서 글이다. 레포에 브라우저 테스트 장치가 없고, 「필요한 테스트」 (가)~(바)에 드는 동작이 아니다. 검증 세션의 브라우저 검사로 본다.

## 검증 절차

1. 검증 세션이 위 AC를 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다. 구현 세션은 브라우저로 직접 열어 보는 것은 해도 된다.
2. 아키텍처 체크리스트 대조 — ADR-051 결정 3(기존 이름 그대로) · `fg-` 이름.
3. 결과는 검증 세션이 `phases/elq/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 틀의 기존 클래스 · id · data 속성 · JS를 바꾸거나 지우지 않는다(ADR-051). 틀 본문(장 · 칸)은 이 step에서 고치지 않는다(step 3 몫). tutorial · request-map 파일은 고치지 않는다.
- 외부 요청(글꼴 · 스크립트 · 이미지)을 넣지 않는다.
