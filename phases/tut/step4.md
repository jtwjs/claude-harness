# Step 4: chapter-end-back-link (REVIEW 1회차 수정)

## 읽어야 할 파일

- plugins/claude-harness/skills/explain/references/area-map.md 「규칙」 7번 · 「HTML 꼴」 「답하는 자리 끝」
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 의 장 끝 화면 셋(`data-title="N장 · 끝"`)
- plugins/claude-harness/skills/tutorial/SKILL.md 「장 꼴」 8번
- 같은 꼴의 예(읽기만): plugins/claude-harness/skills/explain/assets/learn-template.html 의 층 끝 화면(체크포인트 단추와 「지도로 돌아가기」 줄이 같이 있다)

## 의도

- 채우는 수용 조건: AC-2 · AC-8. REVIEW 1회차 🟡: `area-map.md` 규칙 7(답하는 자리마다 끝에 `href="#map"` 「지도로 돌아가기」 링크)을 튜토리얼 틀이 어긴다. step 2 계획이 「지도로 돌아가기」를 장 끝 체크 화면으로 「바꾸라」고 써서 생긴 어긋남이다(검증 세션 계획 탓). 학습용 틀처럼 둘을 같이 둔다

## 작업

1. `tutorial-template.html`의 장 끝 화면 셋마다 `.checkpoint` 아래, `p.hint`(출처) 위에 `area-map.md` 「답하는 자리 끝」 꼴 한 줄을 둔다: `<p class="back"><a href="#map">지도로 돌아가기</a> · 이 장에서 답한 영역에 체크하세요</p>`
2. `SKILL.md` 「장 꼴」 8번을 「장 끝 화면: 이 장이 답한 지도 칸을 체크하는 단추와 「지도로 돌아가기」 링크」로 바꾼다
3. 다른 줄은 바꾸지 않는다

## Acceptance Criteria

- `grep -c 'class="back"><a href="#map">' plugins/claude-harness/skills/tutorial/assets/tutorial-template.html` = 3
- `grep -c '지도로 돌아가기' plugins/claude-harness/skills/tutorial/SKILL.md` ≥ 1
- step 2 AC 그대로: 주석 밖 `<script` 0 · `learn-template.html` ≥ 2 · 외부 링크 0 · `#` 색값 0 · explain diff 종료 0
- `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- tdd: false — 틀 · 스킬 글. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘과 위 AC를 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tut/index.json` step 4에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- `skills/tutorial/**` 밖(explain · `area-map.md` 포함)을 고쳐야 하면 고치지 않고 이유를 보내고 멈춘다.
