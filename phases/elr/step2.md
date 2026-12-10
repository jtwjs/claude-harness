# step 2 — 결과 저장 버튼 · 생각 거리 질문 · 갈래 값 · 스킬 글 (tdd: false)

## 수용 조건

1. 틀 `#result` 결과 줄 옆, 「복사」 버튼 옆에 「결과 저장」 버튼(`id="result-save"`). 복사 버튼은 그대로 둔다.
   - 누르면 결과 줄 글(`#result-line` 글 그대로 + 줄바꿈 하나)을 `text/plain;charset=utf-8` Blob으로 만들어 `<a download>`로 내려받는다.
   - 파일 이름: 결과 줄의 파일 이름(`fileName()`, `data-file` 우선)에서 끝 `.html`을 뺀 뒤 `.result.txt`를 붙인다. 예 `2026-12-10-x.html` → `2026-12-10-x.result.txt`. `.html`로 끝나지 않으면 그 이름 뒤에 `.result.txt`.
   - 상태 글(`#result-status`)에 「저장했습니다: <파일 이름>」.
2. 틀 `#result`의 「후」 입력칸(`#reflect` label) 위에 생각 거리 목록 `<ul class="think">` 와 `<li><!-- 채움: ... --></li>` 세 칸(2~3개로 줄일 수 있음). 머리 글 한 줄(예 「생각 거리」).
3. 틀 `<body data-file="">` 에 `data-area=""` 를 더한다(채움 주석: FE · BE · infra · 제품 · UX · 기타 중 하나).
4. 틀 복습 장 채움 주석: 둘째 문항(틀렸던 문항)은 `review <갈래>`의 `wrong` 줄에서만. 없으면 둘째 문항 칸을 지우고 `<p class="none">같은 갈래 틀린 기록 없음</p>` 한 줄. 「틀린 기록 없음 — 지난 문항으로 대신」(`p.stand-in`) 안내는 지운다.
5. `SKILL.md`:
   - 「저장과 결과 줄」: `<body data-area>`에 갈래를 넣는다. 갈래는 대상의 분야 하나(FE · BE · infra · 제품 · UX). 하네스 스크립트 설명 · 튜토리얼 · 그 밖은 `기타`.
   - 「복습 장」: `learn_path.py review <그 HTML의 갈래>`로 부른다. `wrong` 줄이 없거나 짝 HTML에서 문항을 못 찾으면 둘째 문항 칸을 빼고 `p.none` 「같은 갈래 틀린 기록 없음」. 지난 문항으로 대신하지 않는다.
   - 「끝 입력칸」: `#reflect`는 그대로 두고, 위 `ul.think`에 그 학습용 주제에 맞춘 질문 2~3개를 쓴다. 고정 문구를 복사하지 않는다. 예시 결: 내가 겪은 장애 · 화면과 닿는 곳, 동료에게 한 문장, 아직 헷갈리는 한 곳.
   - 결과 줄 절: 「결과 저장」이 `<HTML 이름에서 .html을 뺀 것>.result.txt`로 브라우저 다운로드 폴더에 내려받는다는 한 줄.
6. `references/learn-look.md`에 문항 칸 · 결과 칸 꼴을 적은 곳이 있으면 `ul.think` · `#result-save` 한 줄씩(없으면 건너뜀). CSS는 기존 `#result-copy`와 같은 모양으로 `#result-save`만 더하고, `ul.think`는 기존 변수만 쓴다.

## 확인 (검증 세션, 헤드리스 Chrome)

`learn_check.py`가 틀을 통과(기존 `learn_check_template_ok`). 바뀐 틀로 만든 장 하나에서 저장 버튼 → 다운로드 파일 이름 꼴 · 내용, 생각 거리 목록이 보이는지.

## 바꿀 파일

`plugins/claude-harness/skills/explain/assets/learn-template.html` · `plugins/claude-harness/skills/explain/SKILL.md` · (있으면) `plugins/claude-harness/skills/explain/references/learn-look.md`
