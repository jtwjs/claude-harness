# Step 3: install-check-score

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- step 1의 템플릿
- `plugins/claude-harness/skills/{harness-init,harness-doctor}/SKILL.md` · `skills/harness-score/scripts/score.py` 310~360행 · `references/scoring-rubric.md`

## 의도

- 채우는 수용 조건: AC-1 · AC-5. 설치 글이 실제로 있는 파일을 가리켜야 한다

## 작업

경로는 `plugins/claude-harness/skills/` 아래다. 설계서 「설치 · 업그레이드 · 점검」이 정본이다.

- `harness-init/SKILL.md`: 새 프로젝트 네 줄을 §4 · §5에, 업그레이드 다섯 줄을 §0 표에 넣는다. 🔴 옛 날짜 폴더와 `docs/retro/`를 지우거나 옮기라는 말을 쓰지 않는다. 옛 `docs/glossary.md`가 있으면 새 틀을 깔지 않고 옮기는 명령 한 줄만 알린다. 이미 쓰는 ADR 관행이 있으면 지금처럼 그것을 따른다
- `harness-init`의 `docs.archive` 질문은 있는 검사 `seat_check.py hub`의 결과로 추천을 고른다. 검사 스크립트는 고치지 않는다
- `harness-doctor/SKILL.md`: 설계서 「점검」 일곱 줄. 보고만 한다. 3회 숫자는 승격 규칙에서 읽게 하고 글에서 뺀다
- `harness-score/scripts/score.py`: `adr_dirs` 목록에 `docs/system`을 더한다. `glossary.md`만 있으면 결정 기록으로 세지 않는다. 안내 글 두 곳(358 · 689행)도 맞춘다
- `harness-score/references/scoring-rubric.md` 70행대 · `assets/template.html` 1312행의 결정 기록 자리에 `docs/system/`을 더한다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `harness-init/SKILL.md`와 `harness-doctor/SKILL.md`에서 `docs/{feature`가 0줄이다
- 임시 폴더 셋(`docs/system/order.md` 있음 · `docs/system/glossary.md`만 있음 · 아무것도 없음)에 `score.py <폴더> --json`을 돌려, 첫째만 결정 기록 store 있음으로 나온다
- `harness-doctor/SKILL.md` 64~66행대에 「3회」가 0줄이다

## 검증 절차

1. 검증 세션이 위 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`와 찾기 명령만 돌린다.
2. `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션만 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · 새 테스트 파일 금지.
- 쌓기만 하는 기록(`docs/*-20*/` · `docs/retro/` · `docs/changes/` 지난 판 · `evals/results/` · `evals/baseline.json` · `observations.md`)은 고치지 않는다.
- `~/.claude` 아래와 볼트를 읽지 않는다. 공개 레포라 사람 이름 · 홈 절대 경로 · 이메일 · 회사 식별자를 쓰지 않는다. 사람은 「사용자」로 쓴다.
- 코드와 글에 남은 다른 ADR 번호는 이번에 고치지 않는다. 고치는 문장에 새로 ADR 번호를 달 때는 ADR-076만 쓴다.
- 설계서에 없는 것을 정해야 하면 고르지 않고 검증 세션에 묻고 멈춘다.
