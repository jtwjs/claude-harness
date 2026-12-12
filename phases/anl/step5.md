# Step 5: learn-shot-self-check

## 읽어야 할 파일

- CLAUDE.md, docs/anl-2026-12-12/{ARCHITECTURE,ADR}.md (ADR-057 결정 5 · 6)
- docs/anl-2026-12-12/DESIGN-DOC.md 「10. 상세 설계」의 learn_shot 줄(step 5에서 바뀐 「브라우저 두 번」 줄)
- plugins/claude-harness/skills/explain/scripts/learn_shot.py (전부)
- plugins/claude-harness/skills/explain/assets/learn-template.html 414줄(`.fg-scene`의 `max-height: 60vh`)
- hooks/tests/explain-learn-shot.sh (새 케이스 `learn_shot_long_figure_not_cut` · `learn_shot_over_height_cap_exit2`)

## 의도

- 수정 step(③ REVIEW 새 맥락 리뷰 🟡 두 건): learn_shot.py가 결과 PNG가 맞는지 스스로 확인한다. 잘린 PNG나 그림을 펼치지 못한 PNG를 종료 0으로 내지 않는다
  - 🟡 1: 창 높이를 `260 + 720 × 단계 수`로 정해, 마지막 단계(다리 · 깨지는 곳)가 잘린 PNG가 종료 0으로 나왔다
  - 🟡 2: 덧붙인 스크립트가 그림을 못 찾아도(복제 0개) PNG가 나오고 종료 0이었다
- AC-5 · AC-6은 그대로 지킨다

## 작업

- `learn_shot.py`만 고친다
  - 덧붙인 스타일에 `html.anl-shot .fg-scene { max-height: 540px !important; }`를 더한다. 틀의 `60vh`는 창 높이를 따라가서, 재는 실행과 찍는 실행의 창 높이가 다르면 장면 크기가 달라진다. 540px는 화면 높이 900px의 60%다
  - 덧붙인 스크립트: 복제마다 `LRN.setStep`을 부른 뒤, `document.documentElement`에 속성 셋을 적는다 — `data-anl-shot-bottom`(상자 `.anl-shot-box`의 문서 기준 아래 끝 px, `Math.ceil(getBoundingClientRect().bottom + window.scrollY)`) · `data-anl-shot-clones`(넣은 복제 수) · `data-anl-shot-steps`(`n`). 그림을 못 찾아 일찍 끝나면 아무 속성도 적지 않는다
  - 그림마다 브라우저를 두 번 부른다. 둘 다 지금과 같은 공통 인자(`--headless=new` · `--disable-gpu` · `--hide-scrollbars` · `--no-first-run` · `--no-default-browser-check` · 임시 프로필 · `--virtual-time-budget=3000`) · 60초 상한 · 같은 실패 처리다
    1. 재기: `--window-size=800,1000 --dump-dom <sheet URI>#anl-shot=<i>`. stdout(글)에서 세 속성을 정규식으로 읽는다
       - 속성이 없거나, 복제 수가 1보다 작거나 단계 수와 다르면 stderr `learn_shot: <파일 이름>: 렌더 실패 <그림 id> · 그림을 단계마다 펼치지 못함` · 종료 2
       - 높이 = 아래 끝 + 40. 16000을 넘으면 stderr `learn_shot: <파일 이름>: 렌더 실패 <그림 id> · 높이 <높이>px가 상한 16000px를 넘음` · 종료 2(잘라 찍지 않는다)
    2. 찍기: `--window-size=800,<높이> --screenshot=<png> <sheet URI>#anl-shot=<i>`. 나머지는 지금 그대로
  - `step_count` · 단계 수로 창 높이를 정하던 식은 지운다(쓰는 곳이 없어지면 함수도 지운다)
  - 독스트링의 종료 2 설명에 「그림을 펼치지 못함 · 높이 상한(16000px) 넘음」을 더하고, 「그림마다 브라우저를 두 번(재기 · 찍기) 띄운다」를 한 줄 적는다
- 스킬 글 · 틀 · learn_check.py는 바꾸지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다. `python3 -m py_compile plugins/claude-harness/skills/explain/scripts/learn_shot.py`는 구현 세션도 돌려도 된다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_shot_long_figure_not_cut`(큰 그림 비유의 깨지는 곳 줄을 길게 채운 틀 → 종료 0 · 첫 PNG 높이 3000px 이상)
  - 비정상 입력: 해당 없음: 인자 · 파일 오류 경로는 바뀌지 않는다
  - 실패 경로: `learn_shot_over_height_cap_exit2`(깨지는 곳 줄을 아주 길게 → 종료 2 · stderr 「높이」 · stdout 빈 값)
  - 상태 전이: 해당 없음: 기존 `learn_shot_renders_png_per_analogy`가 정상 흐름을 지킨다. 그림을 못 찾게 한 변이(덧붙인 스크립트의 그림 번호를 어긋나게)를 이 테스트가 잡는지는 검증 세션이 판정 때 한 번 돌려 본다
  - 동시성: 해당 없음: 그림마다 차례로 띄운다
- 검증 세션이 테스트 커밋에서 고친 것: `hooks/tests/explain-learn-shot.sh`(새 케이스 둘) · `hooks/test-map.tsv`(틀 줄에 렌더 테스트)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다. 스크립트를 손으로 한 번 돌려 보는 것도 된다.
2. 아키텍처 체크리스트 대조 — `docs/anl-2026-12-12/ARCHITECTURE.md` 「경계 · 의존 방향」(표준 파이썬 + `learn_check.py`만 · 임시 폴더 하나에만 쓰기 · 임시 프로필) · 렌더 두 번 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/anl/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 글에 하네스 ADR 번호를 쓰면 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 본다).
- 사용자 브라우저 프로필로 띄우지 않는다(`--user-data-dir` 늘 임시). 다른 브라우저 프로세스를 이름으로 죽이지 않는다(`pkill -f` 금지).
- 커밋은 `learn_shot.py` 한 파일만 경로를 지정해 올린다(`git commit -am` 금지). 작업 폴더의 `phases/` · `docs/` 변경은 검증 세션 몫이다.
