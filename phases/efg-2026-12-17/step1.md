# Step 1: shot-height-after-resize

## 읽어야 할 파일

- CLAUDE.md, docs/efg-2026-12-17/{PRD,ARCHITECTURE}.md · `docs/efg-2026-12-17/DESIGN-DOC.md` 「맥락」의 렌더 점검 줄 · 「10. 상세 설계」
- `plugins/claude-harness/skills/explain/scripts/learn_shot.py` — `ADD`(43-100줄) · `SHOT_JS`(103-133줄)
- 읽기만: `hooks/tests/explain-learn-shot.sh`의 `learn_shot_stacked_figure_not_cut` · `learn_shot_long_figure_not_cut` · `learn_shot_over_height_cap_exit2`

## 의도

- 채우는 수용 조건: AC-6 — 8단계 실물 단계 그림을 찍으면 마지막 단계까지 그림에 담긴다

## 작업

- 바꿀 파일: `plugins/claude-harness/skills/explain/scripts/learn_shot.py` 하나
- 원인: 펼친 상자의 아래 끝을 페이지를 열 때 한 번 잰다(`data-anl-shot-bottom`). 그때 탭 폭은 앱이 정한 값(실측 1440px)이라 `.fig-body.split`이 나란히 선다. 그 뒤 `SHOT_JS`가 폭을 800px로 줄이면 틀의 860px 이하 규칙이 걸려 위아래로 쌓이고 더 길어진다. 높이는 다시 재지 않는다
- 고침: `SHOT_JS`에서 폭을 800px로 맞추고 기다린 뒤, 같은 `page.evaluate` 안에서 `.anl-shot-box`의 아래 끝(`Math.ceil(getBoundingClientRect().bottom + window.scrollY)`)을 잰다. 상자가 없으면 지금처럼 `ANLFAIL <i> unfold`로 간다
- `ADD`가 다는 `data-anl-shot-bottom`은 쓰는 곳이 없어지면 지운다. `data-anl-shot-clones` · `data-anl-shot-steps` 대조는 그대로다
- 높이 상한 8000 · 여백 40 · 폭 800 · 기다리는 시간 · 종료 코드 · 출력 줄 꼴은 바꾸지 않는다
- 머리 docstring의 「펼친 상자 높이를 먼저 재고」 문장에 찍는 폭에서 잰다는 사실을 맞춘다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋의 부모>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_shot_stacked_figure_not_cut`
  - 비정상 입력: 해당 없음: 입력 읽기가 바뀌지 않는다
  - 실패 경로: 해당 없음: 높이 상한은 기존 `learn_shot_over_height_cap_exit2`가 본다
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. `docs/efg-2026-12-17/ARCHITECTURE.md` 「불변 규칙」 대조.
3. 결과는 검증 세션이 `phases/efg-2026-12-17/index.json`에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 상한 · 종료 코드 · 틀 CSS를 바꿔야 할 것 같으면 고치지 않고 검증 세션에 알린다.
