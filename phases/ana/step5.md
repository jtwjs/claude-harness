# Step 5: reflect-ask (범위 추가)

## 읽어야 할 파일

- CLAUDE.md, docs/ana-2026-12-14/ADR.md 결정 9 · DESIGN-DOC.md 「4. 고른 안과 버린 안」 reflect-ask 줄 · 「10. 상세 설계」 `reflect:` 줄 · PRD.md AC-15 · AC-16
- `plugins/claude-harness/skills/explain/scripts/learn_check.py`(갈래 표 `BRANCHES` · `like` 갈래 바로 뒤)
- `plugins/claude-harness/skills/explain/assets/learn-template.html` 끝 `#result` 칸 · `references/learn-look.md` 「끝 입력칸」 · `SKILL.md` 「끝 입력칸」 · 「저장과 결과 줄」 6

## 의도

- 채우는 수용 조건: AC-15 · AC-16
- 끝 입력칸 세 칸(개념 · 원리 · 응용)마다 칸 안내 아래에 그 주제에 붙인 질문 2~3개를 둔다. 각 층을 내 말로 쓰기 쉽게 하려는 것이다(사용자 범위 추가)

## 작업

- `learn_check.py`: 새 갈래 `reflect`를 `like` 뒤 `terms` 앞에 둔다(학습용 꼴만, 주간 꼴은 해당 없음). `textarea.reflect-in[data-layer]`마다 같은 `data-layer` 값의 `ul.reflect-ask`를 찾아 아래 줄을 낸다(`<층>`은 `data-layer` 값). 끝 입력칸이 없는 문서는 이 갈래가 조용하다
  - 묶음이 없으면 `reflect: <층> 칸에 주제 질문(ul.reflect-ask) 없음`
  - 글이 있는 `li`(주석을 뺀 글이 비지 않은 것) 수가 2~3이 아니면 `reflect: <층> 칸 주제 질문 N개(2~3개)`
  - `li` 글에 「채움」이 들어 있으면 `reflect: <층> 칸 주제 질문에 채움 글이 남음`
  - 모듈 docstring 갈래 목록에 `reflect` 한 줄 · 정본 줄(하네스 레포 ADR-059 결정 9)
- 학습용 틀: 세 칸마다 `label.reflect-q` 바로 뒤 · `textarea` 앞에 `<ul class="reflect-ask" data-layer="<층>">`과 `<li><!-- 채움: 질문 --></li>` 세 개(또는 둘)를 둔다. 채움 주석: 실제 이름으로 · 답을 품지 않음 · 그 층 본문이 가르친 것만. 칸 안내 글(「무엇이고 왜?」 · 「어떻게 도나?」 · 「이 조건이면 무엇을 고르나?」) · `textarea` · `<script>`는 그대로다. `.reflect-ask` CSS(칸 안내 아래 작은 목록)를 학습용 틀에만 더한다. 주간 틀은 바꾸지 않는다
- `learn-look.md` 「끝 입력칸」: 칸마다 `ul.reflect-ask` 질문 2~3개 줄을 더한다(JS는 읽지 않는다 · 결과 줄 꼬리 그대로)
- `SKILL.md` 칸 채우기 「끝 입력칸」 줄: 칸마다 주제 질문 2~3개를 채운다는 줄과 기준 셋(실제 이름 · 답을 품지 않음 · 그 층 본문이 가르친 것만). 「저장과 결과 줄」 6에 `reflect` 갈래 정본(하네스 레포 ADR-059 결정 9) 한 구절. 뜻 점검(답을 품었나 · 본문 밖을 묻나)은 저장 전 자기 점검으로 적는다
- `docs/changes/0.72.0.md`에 한 줄(버전은 0.72.0 그대로)
- ADR 번호 앞에는 「하네스 레포」를 붙인다

## 엣지

- reflect_ask_missing_fails · reflect_ask_one_fails · reflect_ask_four_fails · reflect_ask_fill_left_fails · reflect_ask_empty_item_fails · reflect_ask_three_ok
- learn_check_template_only_trace(틀 그대로 → trace · reflect · title 줄만) · learn_template_reflect_three_layers(칸 안내 그대로 · 묶음 자리)
- 주간 꼴: 기존 주간 테스트 그대로

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <테스트 sha>` · `tests_pass.py`를 돌린다.
2. 결과는 `phases/ana/index.json`의 step 5에 적는다.

## 금지사항

- 테스트 파일을 고치지 않는다. 테스트를 돌리지 않는다
- 결과 줄 꼬리 · `<script>` · 칸 안내 글을 바꾸지 않는다
