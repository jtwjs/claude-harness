# Step 4: readme-section

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md
- `evals/README.md`(지금 절 구성 · 「예상 비용」 · 「돌린 뒤 정리」 말투)
- step 1 ~ 3이 만든 `scripts/mis-eval.py`의 하위 명령 · 옵션

## 의도

- 채우는 수용 조건: AC-9 — 다음 사람이 첫 로그인 · 격리 확인 · 실행 · 집계를 같은 순서로 다시 돌릴 수 있게 한다

## 작업

- `tdd: false` 이유: 글 한 절만 더한다. 실행할 동작이 없다
- `evals/README.md` 끝에 `## 지시 오해 eval (ADR-065)` 절을 더한다. 넣을 것:
  1. 무엇을 재나 한 줄과, `claude plugin eval`이 아니라 `scripts/mis-eval.py`로 도는 이유 한 줄(ADR-065 맥락 가리키기)
  2. 첫 로그인 명령: `CLAUDE_CONFIG_DIR="$HOME/.local/state/claude-harness-mis/config" claude` → `/login` → `/exit`. `MIS_CONFIG_DIR`로 바꾸면 그 폴더로
  3. 순서 명령: `check`(돈 안 씀) → `run --arm none` → `run --arm rule` → `tally`. 결과 파일은 레포 밖(`$(mktemp -d)/results.jsonl`)
  4. 비용: 상한 값은 옮겨 적지 않고 PRD 「결정」 misread-paid-run을 가리킨다. 상한에 닿으면 종료 4로 멈춘다
  5. 종료 코드 표: 0 끝 · 1 격리 ✗ · 2 준비 실패(claude 없음 · ASCII 아닌 경로) · 3 격리 위반 의심 · 4 비용 상한 · 5 이어받기 실패 2회
  6. 남는 것: 작업 자리 · 격리 설정 폴더 · 결과 파일은 레포 밖에 남는다. 지우는 것은 사람이 한다
- `evals/misread/` 폴더에 `prompt.md` · `case.yaml`을 두지 않는다는 한 줄(덜기 점검 case에 섞이지 않게)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since {since}` — 검증 세션이 판정한다(README는 표에 없으면 전체가 돌 수 있다. 그대로 둔다)
- `grep -c '지시 오해 eval' evals/README.md` ≥ 1
- README에 사람 이름 · 개인 경로가 없다: `grep -nE '/Users/|/home/' evals/README.md`의 새 줄 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다
2. 적은 명령 · 옵션 · 종료 코드가 `scripts/mis-eval.py`와 같은지 대조한다
3. 결과는 검증 세션이 `phases/mis/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `evals/README.md`의 다른 절은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외
