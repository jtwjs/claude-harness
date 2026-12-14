# Step 2: shot-trace

## 읽어야 할 파일

- CLAUDE.md, docs/ana-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-059 결정 6이 이 step의 정본이다)
- `plugins/claude-harness/skills/explain/scripts/learn_shot.py` (docstring · REPL JS의 `querySelectorAll` · `analogy_figures()` · `main()`의 「찍을 비유 그림 없음」 · 그림 id 기본값)
- 테스트: `hooks/tests/explain-learn-shot.sh` (검증 세션이 이 step 테스트 커밋에서 고친다)

## 의도

- 채우는 수용 조건: AC-12 — 렌더 점검이 실물 그림(콜백 제외)과 비유 그림(콜백 제외)을 문서 차례로 한 장씩 찍고, 둘 다 없으면 「찍을 그림 없음」

## 작업

- 찍는 대상: `figure.fig`이고 `data-kind`가 `trace` 또는 `analogy`이며 `data-callback`이 없는 것, 문서 차례. 파이썬 쪽 고르기(`analogy_figures()`, 이름도 뜻에 맞게 바꾼다)와 REPL JS 셀렉터(`figure.fig[data-kind="trace"]:not([data-callback]), figure.fig[data-kind="analogy"]:not([data-callback])`)가 같은 그림을 같은 차례로 고른다. `querySelectorAll`은 셀렉터 목록을 문서 차례로 돌려준다
- 없을 때: stdout 「찍을 그림 없음」 한 줄, 종료 0
- 그림 id가 없을 때 기본 이름은 `figure`로 바꾼다(지금 `analogy`)
- 그대로: 종료 코드 뜻 · Aside 찾는 차례 · 임시 폴더 · 127.0.0.1 서버 · 높이 상한 · 깨진 그림 판정 · 입력 HTML 안 고침(ADR-057 결정 5 · 6)
- docstring을 새 대상으로(정본 줄에 하네스 레포 ADR-059 결정 6)

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_shot_no_figures_line` (실물 · 비유 그림이 없으면 「찍을 그림 없음」 · 종료 0)
  - 비정상 입력: 해당 없음: 인자 · 파일 오류 처리는 바꾸지 않는다(기존 동작)
  - 실패 경로: `learn_shot_no_aside_exit3` · `learn_shot_aside_fails_exit3` · `learn_shot_broken_image_exit3` (기존, 입력만 새 견본)
  - 상태 전이: `learn_shot_renders_trace_and_analogy` (실물 3 · 비유 1 · 콜백 실물 1 → 그림 넷, Aside가 되는 컴퓨터에서만) · `learn_shot_long_figure_not_cut` · `learn_shot_over_height_cap_exit2`
  - 동시성: 해당 없음: 한 번에 한 파일

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/ana-2026-12-14/ARCHITECTURE.md` 「불변 규칙」 셋째 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ana/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step은 `learn_shot.py`만 고친다.
