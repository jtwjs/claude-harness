# Step 2: tutorial-template

## 시작 조건

- 셋이 다 맞아야 구현 세션에 넘긴다(ADR-040 결정 3)
  1. 학습용 틀 트랙(lrn) PR이 main에 머지됐다. 이 브랜치를 main 위로 다시 올렸고(rebase), `plugins/claude-harness/skills/explain/references/learn-look.md`가 있다
  2. 설계서 열린 질문 5의 답: A(넘기기 꼴 전부, 그림 자라기는 아키텍처 지도 · 요청 추적만, 사용자 2026-12-06). 이 파일 작업 · AC는 그 답으로 썼다(충족)
  3. 검증 세션이 아래 「따를 디자인」을 머지된 `learn-look.md`와 대조했다

## 읽어야 할 파일

- CLAUDE.md, docs/tut-2026-12-06/PRD.md, docs/tut-2026-12-06/ARCHITECTURE.md, docs/tut-2026-12-06/ADR.md(ADR-040 결정 3), docs/tut-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 `tutorial-template.html` 항목
- plugins/claude-harness/skills/tutorial/SKILL.md · references/arch-map.md (step 1 결과. 틀 자리 이름을 이 글과 맞춘다)
- plugins/claude-harness/skills/explain/references/area-map.md 「HTML 꼴」
- 채움 주석 꼴을 따를 예(읽기만): plugins/claude-harness/skills/explain/assets/learn-template.html 의 `<!-- 채움: ... -->` 주석

## 따를 디자인

- 정본: `plugins/claude-harness/skills/explain/references/learn-look.md`(lrn이 새로 만든다). 절 넷: 색과 글꼴(CSS 변수 · 글꼴 묶음) · 그림 카드(부품 · data 속성) · 한 장씩 넘기기(장 나누기 · 다음/→ 키가 그림을 먼저 키움 · 전체 보기 토글: 모든 장을 한 줄기로 펼쳐 스크롤 · 찾기 · 인쇄 · 폰 폭) · 지도 칸 · 체크포인트
- 구현 위치: `plugins/claude-harness/skills/explain/assets/learn-template.html`의 `<style>` 첫 블록(변수)과 `<script>`. 둘이 다르면 `learn-look.md`가 맞다
- 복사하지 않고 가리킨다(설계서 열린 질문 4 C). 튜토리얼 틀에는 그 블록 · 스크립트의 사본을 두지 않는다. 튜토리얼을 만들 때 스킬이 학습용 틀에서 읽어 넣는 자리(채움 주석)만 둔다. 튜토리얼에만 있는 부품(띠 넷 · 연결 표 · 요청 추적 · 결정 카드)의 CSS는 `learn-look.md`의 CSS 변수만 쓴다
- 그대로인 것: 학습용 틀의 층 · 칸 id · 결과 줄 꼴 · `learn_path.py` 경로 · `area-map.md`(이 트랙 몫)
- 이 step은 튜토리얼 `SKILL.md` 「틀과 저장」에도 한 줄을 더한다: 학습용 틀의 `<style>` 첫 블록과 `<script>`를 읽어 채움 자리에 넣는다, 규칙은 `learn-look.md`
- 확인할 것(시작 조건 3): 학습용 틀 `<script>`가 퀴즈 · 결과 줄 요소가 없는 문서에서도 오류 없이 도는지. 오류가 나면 구현 전에 지휘에 알린다

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-8 · AC-9 — 왼쪽 상시 영역 지도 · 화면 단위 장 · 아키텍처 지도와 요청 추적의 그림 자라기 · 결정 카드 · 가리기 안내 자리가 있는 틀, 학습용 틀 트랙 정본을 사본 없이 따르기

## 작업

배치의 정본은 설계서 「10. 상세 설계」의 `tutorial-template.html` 항목(배치 · 화면)이다. 「화면」은 넘기기 한 번의 단위이고, 「장」(Why · What · How)은 화면 여럿으로 된다.

1. 새 파일 `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`
   - 뼈대 · 클래스 · data 속성은 `learn-look.md`의 「한 장씩 넘기기」 · 「그림 카드」 · 「지도 칸 · 체크포인트」 절을 따른다(학습용 틀에서 같은 부품이 쓰는 이름 그대로)
   - `<style>` 첫 블록 자리: `<!-- 채움: 학습용 틀 learn-template.html 의 <style> 첫 블록(변수)을 그대로 넣는다. 규칙은 learn-look.md -->` 한 줄. 사본을 두지 않는다
   - `<script>` 자리: `<!-- 채움: 학습용 틀 learn-template.html 의 <script> 를 그대로 넣는다 -->` 한 줄. 사본을 두지 않는다
   - 튜토리얼 부품 CSS(둘째 `<style>`): 띠 넷 · 노드 · 연결 표(「주장」 점선 표시) · 요청 추적 단계 · 결정 카드 · 가리기 안내. 색 · 글꼴은 `learn-look.md`의 CSS 변수만 쓴다(색 값 직접 쓰지 않음)
   - 왼쪽 띠: 영역 지도(장마다 번호 · 질문 · 체크). 행 셋 + 3~5로 더하거나 뺀다는 채움 주석. 꼴은 `area-map.md` 규칙 + `learn-look.md` 「지도 칸」
   - 화면 자리(채움 주석): 표지(레포 이름 · 시작 커밋 · 렌즈 · 날짜 · 「다 읽으면 답할 것」 · 포트폴리오용만 가리기 안내) → 전체 지도(Why → What → How 장 흐름 그림 · 영역 목록) → 장마다 들어가기(장 번호 · 제목 · 답하는 지도 칸 · 잇는 줄 · 문제 · 학습용만 12살 단락) → 중심 사례(코드 · 기록 한 곳, 줄 강조) → 안쪽 동작 → 포트폴리오용만 결정 카드(결정 · 대안 · 근거 · 검증) → 장 끝(지도 칸 체크 · 출처). 장 화면 묶음은 셋을 두고 3~5로 더하거나 뺀다는 주석
   - What 장 안 아키텍처 지도 화면: 그림 카드 한 장, 단계가 자란다. 1 띠 넷 → 띠마다 노드 → 연결이 하나씩(연결 표 행이 같이 는다, 「주장」은 점선) → 끊기면 보이는 연결 강조. 단계 수는 채울 때 정한다는 주석
   - How 장 안 요청 추적 화면: 그림 카드 한 장, 단계가 자란다. 단계마다 노드 하나와 `파일:줄` · 기다림/큐 표시가 붙고 코드 칸의 그 줄이 켜진다 → 변형 → 실패 · 위조 질문 강조
   - 끝 화면: 안 읽은 곳 · 출처
   - 퀴즈 · 결과 줄 화면은 두지 않는다. 외부 요청 0개(외부 CSS · 글꼴 · 스크립트 링크 없음)
2. `plugins/claude-harness/skills/tutorial/SKILL.md`(step 1 결과)를 넘기기 꼴에 맞춘다
   - 「장 꼴」 8번 「지도로 돌아가기」를 「장 끝 화면: 이 장이 답한 지도 칸을 체크한다」로
   - 「첫 화면과 끝 칸」 첫 줄을 「영역 지도는 왼쪽에 늘 보인다」로(규칙은 그대로 `area-map.md`를 가리킨다)
   - 「틀과 저장」 1번 뒤에 한 줄: 틀의 채움 자리 둘에 학습용 틀 `${CLAUDE_PLUGIN_ROOT}/skills/explain/assets/learn-template.html`의 `<style>` 첫 블록과 `<script>`를 그대로 읽어 넣는다. 규칙은 `${CLAUDE_PLUGIN_ROOT}/skills/explain/references/learn-look.md`. 그림 자라기는 아키텍처 지도 · 요청 추적 두 화면에만 쓴다
   - 다른 절은 바꾸지 않는다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 사본 없음: `grep -c '<script' plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`가 0이고 채움 주석에 `learn-template.html`이 2번 이상 나온다(`grep -c 'learn-template.html'` ≥ 2)
- 외부 요청 없음: `grep -cE '(src|href)="https?:' plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`가 0
- 색 값 직접 안 씀: 튜토리얼 부품 CSS에 `#` 색 값이 없다(`grep -cE '#[0-9a-fA-F]{3,6}\b' …tutorial-template.html`가 0)
- 가리키기: `grep -c 'learn-look.md' plugins/claude-harness/skills/tutorial/SKILL.md` ≥ 1
- explain 쪽 그대로: `git diff --quiet <step 2 시작 sha> -- plugins/claude-harness/skills/explain` 종료 0
- tdd: false 이유: 틀 · 스킬 글이고 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(tut-no-new-test). 넘기기 · 그림 자라기는 step 3 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/tut-2026-12-06/ARCHITECTURE.md` 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/tut/index.json`의 step 2에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `skills/tutorial/**` 밖(explain 학습용 틀 · `learn-look.md` · `area-map.md` 포함)을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
