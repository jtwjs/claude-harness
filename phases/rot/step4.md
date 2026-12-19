# Step 4: metric-candidates

> 바뀜(2026-12-19, 사용자): harness-studio에 두려던 것을 이 레포로 바꿨다. 상태판 수정은 이 트랙에서 뺐다.

## 읽어야 할 파일

- CLAUDE.md, docs/rot-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-074), DESIGN-DOC.md 「10. 상세 설계」
- `git show 17758c53:BACKLOG.md` · `git show 17758c53:.claude/observations.md` — 옮길 행의 원문
- harness-studio-rot 작업 폴더의 `docs/metric-candidates.md`(커밋 안 됨) — 읽기만 한다. 이미 만든 9행의 초안이다

## 의도

- 채우는 수용 조건: AC-8 — 가르는 동안 빠지는 행이 없다

## 작업

- `docs/metric-candidates.md`를 새로 쓴다. 초안의 9행을 옮기고, 이 레포 문서에 맞춘다: 머리 글은 「재는 일이 본체라 아직 만들지 않고 세기만 하는 후보다」와 어디서 옮겼는지(ADR-074), 「옮겨 온 곳」 칸과 행 안의 「하네스 레포」 말은 뺀다. 횟수 · 날짜 · 조건은 그대로 둔다
- `docs/BACKLOG.md` 22줄: `harness-studio`를 빼고 같은 폴더의 `metric-candidates.md`를 링크로 가리킨다
- `docs/changes/0.89.0.md` 「개발 쪽」 줄에 지표 후보를 `docs/metric-candidates.md`로 갈랐다는 말을 더한다
- 커밋 하나. 이 레포 밖에는 쓰지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 step 5에서 검증 세션이 실제로 돌린다
- 지표 문서의 표가 9행이다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 판정 스크립트와 `verify.test`를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/rot/index.json`에 적는다

## 금지사항

- `phases/rot/` · `.claude/` · `CLAUDE.md` · `docs/rot-2026-12-19/`를 고치지 않는다. 커밋은 경로를 지정한다(`git commit -am` 금지)
- 진짜 데이터 폴더(`~/.claude/harness-data/`)를 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_HARNESS_DATA`를 임시 폴더로 준다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. push하지 않는다
- 레포에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
