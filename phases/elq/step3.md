# Step 3: template-quiz-flow

## 읽어야 할 파일

- CLAUDE.md, docs/elq-2026-12-10/{PRD,ARCHITECTURE,ADR}.md (특히 ADR-051 · DESIGN-DOC 「10. 상세 설계」)
- `plugins/claude-harness/skills/explain/assets/learn-template.html` 전체(본문 칸 · `<script>`의 `run('quiz', ...)` · `run('deck', ...)` · `lrn:slide` 이벤트)
- `plugins/claude-harness/skills/explain/references/learn-look.md` 「한 장씩 넘기기」 · 「지도 칸과 체크포인트」 · 끝의 「없으면 건너뛴다」 표

## 의도

- 채우는 수용 조건: AC-3(큰 그림 장 자리) · AC-6(문항 칸) · AC-7(사전 시험) · AC-8(떠올려 쓰기) · AC-9(복습 장 자리) · AC-10(끝 입력칸 · 결과 줄) · AC-12(tutorial 화면 그대로) — 세션이 채울 칸과 브라우저 동작을 틀에 둔다

## 작업

틀 본문(장 순서, 기존 칸 id는 그대로):

```text
#cover 표지 (그대로)
#big 큰 그림 (새)      .slide[data-title="큰 그림"]: p.analogy(채움: 장면 하나 비유 단락, 부분마다 괄호 실제 이름) · p.core-line(채움: 비유 없는 핵심 한 줄) · ol.core > li ×3(채움, 5개 이하, 항목마다 a href="#concept|#principle|#application")
#review 복습 (새)       .slide[data-title="복습"] 하나에 객관식 .q[data-layer="복습"][data-from=""] ×2(지난 학습 · 틀렸던 문항). 각 문항 위 p.src(채움: 원본 파일 이름). 대신 문항이면 p.stand-in 「틀린 기록 없음 — 지난 문항으로 대신」. 후보가 없을 때 쓰는 p.none 예를 주석으로
#map · 도착 표 (그대로)
층마다(#concept · #principle · #application):
  #<층>-pre (새, -explain 앞)        .slide: 객관식 .q[data-pre] 1. 문항 위 안내 「먼저 짐작해 보세요. 정답은 그림 뒤에 나와요」
  #<층>-explain (그대로)            p.kid 아래에 어려운 개념용 p.analogy 자리를 주석으로
  #<층>-figure (그대로)             figure 에 data-kind 를 단다(개념 flowchart · 원리 code · 응용 flowchart, 채움 주석으로 「figure-kinds.md에서 내용에 맞게 바꾼다」)
  #<층>-pre-answer (새, -figure 뒤) .slide: .pre-reveal[data-q="<그 층 사전 시험 번호>"]
  #<층>-quiz (id 그대로)            객관식 문항을 떠올려 쓰기 1문항으로 바꾼다
  #<층>-interview (그대로)
#final 종합 (새, #application 뒤 · #sources 앞)  .slide 문항마다 하나, 객관식 .q[data-layer="종합"] ×3
#sources (그대로)
#result (그대로 + 새 입력칸)       #result-line 위에 label + textarea#reflect 「다 읽고 나서 — 내 말로 설명하거나 아는 것과 이어 보기」
```

- 문항 번호 `data-n`은 문서 순서대로 1부터: 복습 1 · 2 → 개념 사전 시험 3 · 떠올려 쓰기 4 → 원리 5 · 6 → 응용 7 · 8 → 종합 9 · 10 · 11. `data-layer`는 「복습」 · 「개념」 · 「원리」 · 「응용」 · 「종합」
- 떠올려 쓰기 문항 꼴:

  ```text
  .q[data-n][data-layer][data-kind="recall"]
    p.q-text            문항 글
    textarea.recall-in  한 문장(placeholder 「먼저 한 문장으로 말해 보세요」)
    button.recall-open  「펼쳐서 대조」
    .model[hidden]      모범 답
    .grade[hidden] > button[data-grade="ok"] 「맞게 말했다」 · button[data-grade="miss"] 「놓쳤다」
  ```

- 새 칸 모양 CSS는 첫 `<style>`에 더한다. 색은 「색과 글꼴」 변수만. 클래스 이름은 tutorial 틀 클래스(`two` · `split` · `stack` · `vs` · `trace` · `queue` · `band` · `col` · `l` · `r` · `t` 등)와 겹치지 않게
- `<script>` `run('quiz', ...)` 블록 안(ADR-051 D2):
  1. `.q[data-pre]` 객관식을 고르면 답을 기록하고 보기를 끄고 고른 보기에 표시만 단다(`picked`). 판정(`.verdict`)과 `.feedback`은 숨긴 채 둔다
  2. `.pre-reveal[data-q=n]`가 든 장이 보이면(`lrn:slide`), 그 자리에 문항 n의 판정(풀었으면 ✓ 맞음 / ✗ 틀림 · 정답 k번, 안 풀었으면 「안 풀었음 · 정답 k번」)과 정답 · 고른 보기의 해설(지금 `.feedback` 꼴)을 보인다. 장 넘기기가 꺼진 보기(JS는 켜졌지만 `.slide`가 없음)에서도 정답 장 자리에 보이게 한다 [구현 선택]
  3. `.recall-open`을 누르면 `.model` · `.grade`가 보인다. `textarea` 글은 그대로 남는다. 빈 채로 눌러도 펼친다. `data-grade` 단추를 누르면 `ok`는 맞음, `miss`는 틀림으로 기록하고 두 단추를 끄고 판정 글(✓ 맞게 말함 / ✗ 놓침)을 단다
  4. 결과 줄은 모든 `.q[data-n]`을 센다(지금처럼). `#reflect`에 글이 있으면 끝에 ` · 후설명: <글>`을 붙인다. 줄바꿈 · 연속 공백은 공백 하나로 바꾸고 앞뒤 공백을 뗀다. 비면 꼬리가 없다. 입력(`input` 이벤트)마다 결과 줄을 다시 쓴다
  5. 새 요소가 없는 문서에서는 아무것도 바꾸지 않는다. 기존 객관식(`data-pre` 없음)은 지금처럼 바로 판정 · 해설을 보인다
- 장 넘기기 키: `textarea` 안에서 Space · 화살표가 장을 넘기지 않는다(지금 keydown이 TEXTAREA를 건너뛴다. 그대로 둔다)
- `learn-look.md`에 새 동작 절(사전 시험 · 떠올려 쓰기 · 끝 입력칸 · 결과 줄 꼬리)과 새 클래스 · data 속성(`data-pre` · `data-kind="recall"` · `.pre-reveal[data-q]` · `#reflect`)을 더하고, 끝 「없으면 건너뛴다」 표에 줄을 더한다. 기존 줄은 그대로

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다
- 글자 검사(검증 세션): 틀에 `id="big"` · `id="review"` · `id="final"` · `id="reflect"` 각 1 · `-pre"` 칸 3 · `-pre-answer"` 칸 3 · `data-pre` 3 · `data-kind="recall"` 3 · `.q` 문항 11 · 기존 칸 id(`concept-explain` … `application-interview` · `sources` · `result` · `result-line` · `result-copy` · `map`)가 다 있다 · 색 값 개수가 넘김 sha 때와 같다
- 브라우저 검사(검증 세션, 레포 밖 임시 폴더, 헤드리스 Chrome에 클릭 스크립트를 붙인 사본):
  - 사전 시험 보기를 누르면 `.verdict`가 없고 `.feedback`이 숨어 있다. 정답 장으로 가면 그 자리에 판정과 해설이 보인다
  - 떠올려 쓰기: 펼치면 `.model`이 보이고 `textarea` 글이 남는다. 「놓쳤다」를 누르면 결과 줄 틀림 목록에 그 번호(층 이름)가 든다
  - `#reflect`에 「가\n나」를 넣으면 결과 줄이 ` · 후설명: 가 나`로 끝난다. 비우면 꼬리가 없다
  - 결과 줄 분모가 11이다. 콘솔 오류 0
  - 저장 폴더의 기존 tutorial 결과 HTML 하나(사본)의 style 첫 블록 · script를 새 것으로 바꿔 열면 콘솔 오류 0, 장 넘기기 · 지도 칸이 돈다(AC-12)

`tdd: false` 이유: 바뀌는 것이 HTML 틀 · 브라우저 JS · 문서 글이다. 레포에 브라우저 테스트 장치가 없고, 「필요한 테스트」 (가)~(바)에 드는 동작이 아니다. 검증 세션의 브라우저 검사로 본다.

## 검증 절차

1. 검증 세션이 위 AC를 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다. 구현 세션은 브라우저로 직접 열어 보는 것은 해도 된다.
2. 아키텍처 체크리스트 대조 — ADR-051 결정 2 · 3, ARCHITECTURE 불변 규칙.
3. 결과는 검증 세션이 `phases/elq/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 기존 클래스 · id · data 속성 · `LRN` 함수 · `lrn:step` · `lrn:slide` 이름과 결과 줄 앞부분 꼴을 바꾸거나 지우지 않는다(ADR-051). 두 번째 `<script>`를 만들지 않는다. tutorial · request-map 파일은 고치지 않는다. 브라우저 저장소(localStorage 등)를 쓰지 않는다(PRD 결정 `wrong-source`).
- 외부 요청을 넣지 않는다.
