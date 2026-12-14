# Step 3: weekly-check

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-058 결정 1 · 2 · 4가 이 step의 정본이다)
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` (step 1 뒤의 것. `check()` · `main()` · 종료 코드 · stderr 꼴)
- 테스트: `hooks/tests/explain-weekly.sh`(새 파일, 검증 세션이 쓴다) · `hooks/tests/explain-learn-check.sh`(학습용 견본 · 기존 갈래 테스트, 그대로 통과해야 한다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-6(주간 꼴 부분) · AC-8 · AC-9 · AC-12 — 받은 주제 목록을 하나도 빼지 않았는지, 주제마다 문항 2개 · 그림 0~1장 · 후 줄 원문이 있는지를 저장 직후 검사가 센다

## 작업

- `main()`이 `learn_check.py <HTML> [--topics <목록 파일>]`을 받는다(ADR-058 결정 2). 인자 꼴이 이 둘 밖이면 지금처럼 사용법 오류 종료 2
- 꼴 가르기: `<body data-form="weekly">`면 주간 꼴, 속성이 없으면 학습용 꼴
  - 주간 꼴인데 `--topics`가 없으면 종료 2, 학습용 꼴에 `--topics`를 주면 종료 2(ADR-058 결정 2). 두 경우 모두 stderr 한 줄에 `--topics` 글자를 넣는다(무엇이 틀렸는지 보이게)
  - 학습용 꼴: step 1 뒤의 갈래 그대로(바꾸지 않는다)
  - 주간 꼴: 갈래 `chars` · `title` · `topics` · `core` · `quiz` · `figs` · `order`만, 이 순서로(ADR-058 결정 4). `chars`의 셈은 학습용 것을 그대로 쓰되, 「sources · result 칸 · 문항 장은 세지 않는다」 규칙도 같다
- 목록 파일 읽기(ADR-058 결정 1 · 2): 없음 · 못 읽음 · JSON 아님 · 꼴이 다름(최상위가 객체가 아님 · `topics`가 배열이 아님 · 모르는 `area` · 빈 `name` · 공백을 줄인 이름이 겹침)이면 stderr 한 줄 `learn_check: <목록 파일 이름>: <이유>`, 종료 2. traceback 없음. 빠진 키는 빈 값
- 주간 갈래 줄 꼴: `<갈래>: <주제 이름> · <무엇>`(주제에 묶이지 않는 줄은 `<갈래>: <무엇>`). 무엇을 셀지는 ADR-058 결정 4 그대로다. 값을 이 파일에 옮기지 않는다
- 주제 이름 맞추기: 공백을 하나로 줄이고 앞뒤를 뗀 글자(ADR-058 결정 4 끝 줄). 속성 값의 HTML 엔티티는 파서가 푼 값으로 본다
- 가린 샘플(주간 꼴 최소 뼈대. 테스트 견본도 이 꼴이다):

  ```html
  <html><head><title>2026-W00 주간 복습</title></head>
  <body data-file="2026-01-01-weekly-review-2026-w00.html" data-area="복습" data-form="weekly">
  <main>
  <header><div class="slide" data-title="표지"><h1>2026-W00 주간 복습</h1></div></header>
  <section id="table"><div class="slide" data-title="이번 주 표"><table class="wk-table">
    <tr data-area="FE"><th>FE</th><td><a class="wk-t" data-topic="주제 가" href="#topic-1">주제 가</a></td></tr>
    <tr data-area="BE"><th>BE</th><td>이번 주 없음</td></tr>
  </table></div></section>
  <section class="wk-area" data-area="FE">
    <div class="slide" data-title="FE"><h2>FE</h2></div>
    <div class="slide wk-card" data-topic="주제 가" id="topic-1"><h2>주제 가</h2>
      <p class="wk-core">후 줄 원문 가.</p><p class="wk-confused">헷갈린 곳 한 줄.</p></div>
  </section>
  <section id="quiz">
    <div class="slide" data-title="퀴즈 1"><div class="q" data-n="1" data-layer="FE" data-topic="주제 가" data-answer="2">
      <p class="q-text">문항</p><div class="opts"><button data-opt="1">a</button><button data-opt="2">b</button><button data-opt="3">c</button><button data-opt="4">d</button></div></div></div>
    <!-- 같은 꼴로 data-n="2" 한 문항 더 -->
  </section>
  <section id="sources"><div class="slide" data-title="출처"><ul><li>…</li></ul></div></section>
  <section id="result"><div class="slide" data-title="결과 줄"><code id="result-line"></code></div></section>
  </main></body></html>
  ```

  목록: `{"week":"2026-W00","topics":[{"area":"FE","name":"주제 가","after":"후 줄 원문 가.","confused":"","wrong":["틀린 기록 가"]}]}`
- `TreeBuilder` · `Node`의 기존 동작은 바꾸지 않는다(`learn_shot.py`가 불러 쓴다)
- 이 파일은 어떤 파일도 쓰지 않는다. 목록 파일도 읽기만 한다

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_check_weekly_topic_missing_fails` · `learn_check_weekly_quiz_count_fails`
  - 비정상 입력: `learn_check_weekly_topics_bad_exit2` (목록 파일 없음 · JSON 깨짐 · 모르는 갈래) · `learn_check_weekly_args_exit2` (주간인데 `--topics` 없음 · 학습용에 `--topics`)
  - 실패 경로: `learn_check_weekly_after_missing_fails` · `learn_check_weekly_two_figs_fails` · `learn_check_weekly_order_fails` · `learn_check_weekly_title_placeholder_fails`
  - 상태 전이: `learn_check_weekly_fixture_ok` (정상 견본 종료 0) · 학습용 기존 테스트가 그대로 통과
  - 동시성: 해당 없음: 파일을 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/wrv-2026-12-14/ARCHITECTURE.md` 「경계 · 의존 방향」 · 「불변 규칙」 넷째 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wrv/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 학습용 꼴의 갈래 · 줄 글을 바꿔야 한다고 보면 멈추고 검증 세션에 보낸다(지시문 멈출 조건).
