# Step 2: worktree-guard-hint

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p7-decision-material-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-9
- docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「코드 지도」의 `plugins/claude-harness/hooks/lib/worktree_guard.py` · 「상세 설계」
- docs/plans/p7-decision-material-2026-12-23/ADR.md: 없음(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」의 거절문 줄)
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step만)

## 의도

- 채우는 수용 조건: AC-8 · AC-9

## 작업

- `plugins/claude-harness/hooks/lib/worktree_guard.py` 한 파일만 고친다. `worktree_session.py`는 읽기만 한다(소유 경로 밖)
- `block`이 고쳐 쓸 꼴 한 줄을 선택으로 받게 한다. `check_bash`가 막을 때, 조각 가운데 `git … worktree add`의 첫 경로 인자를 그 조각의 기준 폴더로 풀어 막힌 대상이 그 경로와 같거나 아래면 그 줄을 넘긴다. 읽는 법은 ARCHITECTURE 「상세 설계」의 「고쳐 쓸 꼴」이다
- 막을지를 정하는 줄 · stdout 첫 줄(걸린 종류) · 종료 코드는 고치지 않는다
- 더하는 글자: 「같은 호출에서 `git worktree add`로 만드는 폴더에 쓰려 했다. 만들기와 쓰기를 호출 둘로 나눠 다시 부른다.」

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `python3 scripts/hook-scenes.py` 종료 0(훅이나 장면을 고친 step)
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(ADR-072)

## 검증 절차

1. 이 세션이 위 AC 명령을 실행한다.
2. `docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md`의 경계 규칙과 불변 규칙을 대조한다.
3. 결과를 `phases/p7-decision-material/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 맥의 실제 리뷰 장부와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 소유 경로 밖을 고쳐야 하면 멈추고 지휘에 보고한다.
