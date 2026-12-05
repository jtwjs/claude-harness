# Step 2: tutorial-template

## 시작 조건

- 셋이 다 맞아야 구현 세션에 넘긴다(ADR-040 결정 3)
  1. 학습용 틀 트랙(lrn) PR이 main에 머지됐다. 이 브랜치를 main 위로 다시 올렸고(rebase), `plugins/claude-harness/skills/explain/references/learn-look.md`가 있다
  2. 설계서 열린 질문 5(넘기기 꼴을 어디까지 들이나)의 답이 왔고, 설계서 「10. 상세 설계」 배치 · 이 파일 AC를 그 답으로 고쳤다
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

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-8 — 영역 지도 · 장 자리 · 아키텍처 지도 · 요청 추적 · 결정 카드 · 가리기 안내 자리가 있는 틀. 색 · 글꼴 · 그림 방식은 학습용 틀 트랙 결정과 같다

## 작업

- 이 칸도 설계서 열린 질문 5 답 뒤 「10. 상세 설계」 배치대로 다시 쓴다(시작 조건 2). 아래는 2판(긴 한 장) 기준이다

1. 새 파일 `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`: 설계서 「10. 상세 설계」의 배치대로 자리를 둔다. 자리마다 `<!-- 채움: ... -->` 주석
   - 머리(제목 · 대상 레포 · 시작 커밋 · 렌즈 · 날짜) · 가리기 안내 자리(포트폴리오용만 채운다는 주석)
   - `section#map`(area-map.md 「HTML 꼴」, 행 셋 + 3~5로 더하거나 뺀다는 주석)
   - 장 `section` 셋(id `ch-1` · `ch-2` · `ch-3`, 3~5로 더하거나 뺀다는 주석). 장 안 자리: 잇는 줄 · 문제 · 12살 단락(학습용만) · 중심 사례 · 안쪽 동작 · 결정 카드(포트폴리오용만, 결정 · 대안 · 근거 · 검증) · 출처 · `p.back` 돌아가기 줄
   - 아키텍처 지도 자리(What 장 안에 둔다는 주석): 띠 넷 · 연결 표(보내는 쪽 · 받는 쪽 · 동기/비동기 · 내부/공개 · 증거) · 끊기면 보이는 연결 줄
   - 요청 추적 자리(How 장 안에 둔다는 주석): 단계 목록(노드 · 파일:줄 · 기다림/큐) · 변형 · 실패 · 위조 질문
   - `section#unread`(안 읽은 곳) · `section#sources`(출처)
   - `<script>` 없음. 외부 요청 0개(외부 CSS · 글꼴 · 스크립트 링크 없음)
2. 색 · 글꼴 · 그림 방식은 「따를 디자인」 칸대로 한다

## Acceptance Criteria

- 이 칸은 설계서 열린 질문 5 답 뒤 고친다(시작 조건 2). 아래는 3판 기준이고, 「JS 없음」 줄은 답이 A · B면 「`<script>`는 학습용 틀에서 읽어 넣는 자리 하나뿐」으로 바뀐다

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- JS 없음: `grep -c '<script' plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`가 0
- 외부 요청 없음: `grep -cE '(src|href)="https?:' …tutorial-template.html`가 0
- 자리: `grep -c 'id="map"'` 1 · `grep -c 'id="ch-'` 3 이상 · `grep -c 'id="unread"'` 1 · `grep -c 'id="sources"'` 1
- explain 학습용 틀 그대로: `git diff --quiet <step 2 시작 sha> -- plugins/claude-harness/skills/explain` 종료 0
- tdd: false 이유: 정적 HTML · CSS 틀이고 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(tut-no-new-test). 동작은 step 3 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/tut-2026-12-06/ARCHITECTURE.md` 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/tut/index.json`의 step 2에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: explain 학습용 틀이나 학습용 틀 트랙의 파일을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
