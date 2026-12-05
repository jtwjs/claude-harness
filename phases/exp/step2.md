# Step 2: flow-and-cells

## 읽어야 할 파일

- CLAUDE.md, docs/exp-2026-12-06/PRD.md, docs/exp-2026-12-06/ARCHITECTURE.md, docs/exp-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 · 「8. 상황별 동작」
- plugins/claude-harness/skills/explain/SKILL.md 「칸 채우기」 · 「저장과 결과 줄」의 기본값 줄
- plugins/claude-harness/skills/explain/assets/learn-template.html (step 1이 지도 칸을 더한 뒤의 파일)

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 — 설명 흐름(장면 · 깨짐 · 되감기 · 고르는 표 · 장면 회수)과 칸 넷(끌리는 이유 · 반론과 답 · 작게 센 뒤 키우기 · 단점 한 문장). 틀 JS는 그대로

## 작업

1. `SKILL.md` 「칸 채우기」의 기존 칸 규칙 안에 넣는다. 새 칸을 만들지 않는다(사용자 결정 「틀은 그대로, 칸 채우기 줄로」).
   - 설명 칸 첫 줄: 개념 층은 대상을 묻고, 바로 다음에 고장 장면(그게 없으면 무엇이 깨지나)을 숫자로 쓴다. 원리 · 응용 층 첫 줄은 앞 층 면접 칸 끝 단점에서 이어지는 질문이다. 지금의 「원리 층은 「그럼 어떻게 도는데?」, 응용 층은 「그럼 이럴 땐?」 꼴」 문장을 이 규칙으로 바꾼다. 12살 단락 규칙은 그대로 둔다
   - 원리 층 본문: 그럴듯한 첫 해법을 보이고, 그것이 깨지는 입력을 보이고, 고친 방법으로 간다. 작은 수(셋 안팎)로 센 뒤 큰 수로 키운다
   - 응용 층 본문: 개념 층 장면의 같은 입력을 되감아 두 방법으로 돌려 비교한다. 「언제 무엇을 고르나」 표(이럴 때 · 고른다 · 이유)로 닫고, 처음 장면을 회수한다(장면이 어떻게 풀렸는지 한두 문장)
   - 숫자 먼저, 용어 나중: 새 용어는 그 용어가 가리키는 수 · 장면이 나온 뒤에 이름을 붙인다
   - 퀴즈 칸: 「틀린 보기마다 해설과 본문 위치(칸 id)를 단다」를 「틀린 보기마다 왜 끌리는지 한 문장 · 틀린 이유 한 문장 · 본문 위치(칸 id)를 단다」로 바꾼다
   - 면접용 설명 칸: 3~5문장 규칙 뒤에 「다음에 예상 반론 하나와 답을 쓴다. 끝에 그 층의 단점 한 문장을 쓴다. 이 단점이 다음 층 첫 질문이 된다(응용 층 단점은 끝맺음)」를 더한다
   - 「기본값(불분명할 때)」 줄에 더한다: 장면을 실제 코드 · 기록에서 못 찾으면 장면을 쓰되 `[추정]`을 단다. 비교할 두 방법이 없으면 「안 했을 때」와 「했을 때」를 두 방법으로 비교한다. 원리 층에 셀 것이 없으면 그 줄을 빼고 「이 대상에서는 셀 것이 없다」 한 줄을 쓴다
2. `assets/learn-template.html`에 채움 자리를 넣는다(새 칸 id는 없다):
   - 개념 층 설명 칸(`#concept-explain`): `p.lead-q` 바로 다음에 `<p class="scene"><!-- 채움: 고장 장면 — 이게 없으면 무엇이 깨지나, 숫자로 --></p>`. `lead-q` 채움 주석은 「대상 자체를 묻는 질문 한 줄」 그대로
   - 원리 · 응용 층 `p.lead-q` 채움 주석을 「앞 층 단점에서 이어지는 질문 한 줄」로 바꾼다
   - 원리 층 본문 채움 주석: 「그럴듯한 첫 해법 → 깨지는 입력 → 고친 방법. 작은 수로 센 뒤 키운다」
   - 응용 층 설명 칸 끝: 본문 채움 주석 「개념 층 장면의 같은 입력을 되감아 두 방법으로 돌린다」, 그 뒤 `<table class="choose">`(머리 「이럴 때 · 고른다 · 이유」, 채움 행 하나, 행은 더하거나 뺄 수 있다는 주석), 그 뒤 `<p class="recall"><!-- 채움: 처음 장면 회수 --></p>`
   - 면접 칸 셋마다 `p.interview` 뒤에 `<p class="objection">예상 반론: <!-- 채움 --></p>` · `<p class="answer">답: <!-- 채움 --></p>` · `<p class="weak">단점: <!-- 채움: 한 문장. 다음 층 첫 질문이 된다 --></p>` (응용 층 단점 주석은 「한 문장」만)
   - 오답 해설 `p[data-for="2|3|4"]`의 채움 주석을 모두 「왜 끌리는지 한 문장 · 틀린 이유 한 문장」으로 바꾼다. 정답 해설 주석과 `<a>` 본문 위치 링크는 그대로
   - `<style>`에 `.scene` · `.choose`(표 테두리 · 칸 여백 · 좁은 화면에서 가로 넘침 없음) · `.recall` · `.objection` · `.answer` · `.weak` 모양을 더한다
- 지키는 규칙: 틀 `<script>`부터 `</script>`까지는 한 글자도 바꾸지 않는다. 층 · 칸의 순서와 id, step 1이 넣은 지도 칸과 돌아가기 줄은 그대로 둔다. 학습용이 아닌 절은 고치지 않는다. 비유 대신 실제 이름 규칙은 그대로다
- HTML 그림 장치(지금 줄만 켜기 · 자라는 그림 · 빨간 X)는 넣지 않는다(PRD 하지 않을 것)

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 틀 JS 그대로: `diff <(git show c3d4fd7:plugins/claude-harness/skills/explain/assets/learn-template.html | sed -n '/<script>/,/<\/script>/p') <(sed -n '/<script>/,/<\/script>/p' plugins/claude-harness/skills/explain/assets/learn-template.html)` 출력이 비고 종료 0
- 채움 자리: `grep -c -E 'class="(scene|choose|recall|objection|answer|weak)"' plugins/claude-harness/skills/explain/assets/learn-template.html`가 12 이상(scene 1 · choose 1 · recall 1 · 면접 칸 셋 × 3)
- tdd: false 이유: 바뀌는 것은 스킬 글과 틀의 정적 HTML · CSS이고, 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(설계서 트랙 결정 no-new-test). 동작은 step 3 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/exp-2026-12-06/ARCHITECTURE.md` 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/exp/index.json`의 step 2에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `plugins/claude-harness/skills/explain/**` 밖을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
