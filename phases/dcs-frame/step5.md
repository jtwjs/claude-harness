# Step 5: move-facts

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- 옮길 원문: `docs/outcome-eval-2026-11-26/RUNS.md` · `docs/wrv-2026-12-14/ADR.md`(결정 1 · 4 · 8) · `docs/desk-hypothesis-gate-2026-11-12/SDD-SIDE.md` · `docs/observer-global-ledger-2026-11-23/ARCHITECTURE.md` · `docs/harness-restructure-2026-11-24/trigger-eval/`
- 받는 파일: 아래 작업에 적은 것

## 의도

- 채우는 수용 조건: AC-9. PR 2가 옛 폴더를 지워도 살아 있는 글과 코드가 깨지지 않아야 한다

## 작업

원문은 고치거나 지우지 않는다. 받는 쪽에 지금도 쓰는 사실만 쓴다.

- `evals/README.md`: RUNS.md의 명령 틀 · 허가 옵션 · 환경 확인 결과(마지막 결론만) · 상한에 넘기는 값 · 잰 본문 기록 · 덜기 문턱을 옮긴다. 승인 · 비용 기록 표와 끝난 실행의 세는 스크립트는 옮기지 않는다. 3 · 5 · 54 · 55 · 56 · 132 · 165행처럼 날짜 폴더를 부르는 줄을 이 파일 안이나 ADR 번호로 바꾼다. 165행은 `scripts/mis-eval.py`의 기본값을 가리킨다
- `scripts/eval-tally.py:15` 주석: 판정 식 정본을 `evals/README.md`로
- `evals/trigger/`: `trigger-eval/`의 README.md · evals.json · make_target_repo.sh · rescore.py · run_trigger.py를 복사한다. `before-0.40.0.json`은 옮기지 않고 README에서 그 파일 언급을 고친다. `evals/` 아래에 `prompt.md` · `case.yaml`을 만들지 않는다
- `plugins/claude-harness/skills/explain/SKILL.md` 「주간 복습」 1 · 9 · 10번과 머리: ADR-058 결정 1의 목록 파일 꼴과 빈 값 규칙을 스킬 안에 적고, 정본은 이 절과 `learn_check.py`라고 쓴다. `learn_check.py` 주석(9 · 30 · 488 · 531행)도 새 자리를 가리킨다. 주석만 고친다
- `plugins/claude-harness/hooks/lib/ledger.py` 머리 주석: SDD-SIDE의 줄 세 종류와 칸 뜻 · `skip` 기준. `hooks/hypothesis-gate.sh:6`은 이 주석을 가리킨다
- `plugins/claude-harness/skills/harness-gaps/scripts/gaps.py` 머리 주석: 원장 열한 칸, 원장 형식의 주인이 레포 밖에 있다는 것. `weekly.sh:3`은 이 주석을 가리킨다
- `evals/rescore-2026-12-06/rescore.py:2` · `evals/probe-judge-bias/scaffold.sh:2` 주석에서 지울 폴더 경로를 뺀다
- 훅 셸과 파이썬은 주석만 바꾼다. 실행되는 줄은 한 글자도 바꾸지 않는다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `git grep -nE 'docs/[a-z0-9-]+-20[0-9]{2}-[0-9]{2}-[0-9]{2}' -- plugins scripts evals ':!evals/results' ':!evals/baseline.json' ':!evals/sdd-fire-review'` 출력 0줄
- 바꾼 파이썬 파일의 주석 · docstring을 뺀 AST가 앞 커밋과 같고, 셸은 주석 줄만 바뀌었다
- `python3 -m py_compile`로 `evals/trigger/*.py`가 읽힌다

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
