# step 7: audit-fixes

규칙 감사가 짚은 것 가운데 이 PR의 글이 만든 것을 고친다. 아래 글자 그대로 넣는다. 자리가 글자와 안 맞으면 고치지 말고 알린다.

- `tdd: false` (사유: ADR-072)

## 고칠 것

**1. `plugins/claude-harness/templates/stacks/design/ledger/design.md`**

- 「정본과 범위」의 「규칙 따름」 줄: `스타일 정본에 「상태」 · 「움직임」 문장이 있으면 그 절` → `스타일 정본에 상태(States) · 움직임(Motion) 문장이 있으면 그 절`. 스타일 정본을 쓰는 글은 그 절을 영어 이름으로 쓴다
- 「화면을 넘는 동작」 주석의 알림 자리 예: `「전부 화면 위 띠」` → `「입력 칸에 붙일 수 없는 오류는 화면 위 띠」`. 옛 예대로 정하면 서버의 필드 오류를 그 칸에 붙이라는 폼 규칙(`form-server-error`)을 어긴다

**2. `plugins/claude-harness/skills/sdd/references/plan.md`** 39줄: ``(`design.md` Readiness 8)`` → ``(`references/design.md` Readiness 8)``. 같은 글에서 `design.md`가 디자인 장부도 가리키게 됐다

**3. `plugins/claude-harness/templates/stacks/ledger-lenses.md`** 「화면의 모양과 말」 행의 프론트 장부 묶음: `없음` → `` `frontend.md` 「화면 구조」 ``. 페이지마다 머리 · 옆 메뉴 · 여백을 같게 하는 레이아웃 칸이 그 묶음에 있다

## 수용 조건

- `git diff --name-only <기준 커밋>`이 위 세 파일뿐이다
- `bash scripts/syntax-check.sh` 종료 0
- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0
