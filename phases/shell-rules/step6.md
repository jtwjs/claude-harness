# Step 6: real-session-check

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-rule-load-2027-01-01/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13 · AC-18
- docs/plans/plugin-rule-load-2027-01-01/ARCHITECTURE.md: 「테스트 전략」
- docs/hook-authoring.md: 통째로(훅을 고치는 step)
- .claude/rules/non-obvious-patterns.md: local-hook-literal-not-parsed · local-path-unknown-cwd · local-path-git-top · local-path-symlink-pair · local-git-no-private-lines
- plugins/claude-harness/hooks/hooks.json

## 의도

- 채우는 수용 조건: AC-13 · AC-18

## 작업

- `tdd: false`: 이 레포의 플러그인에는 테스트를 두지 않는다(ADR-072). 검증 세션이 `scripts/hook-scenes.py`의 장면을 먼저 써서 커밋한다. 구현 세션은 그 파일을 고치지 않는다
- 검증 세션이 돈다. 바꿀 파일은 없다
- AC-18: 진짜 훅을 규칙이 있는 레포와 없는 레포에서 20번씩 돌려 가운데 값을 적는다. 0.2초를 넘으면 멈추고 알린다
- AC-13: 유료 실행 한 번. 원격 없는 임시 레포에서 플러그인 폴더를 붙여 셸로 파일을 열고, 대화 기록에 규칙 본문이 있는지 본다. 앞의 유료 실행은 이미 한 번 썼다. 이것이 마지막이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 돌린 명령과 결과를 `summary`에 적는다

## 검증 절차

1. 검증 세션이 `python3 scripts/hook-scenes.py`를 돌린다. 구현 세션은 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE의 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/shell-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지
- 쌓기만 하는 기록(지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 커밋에 사람 이름 · 로컬 경로 · 실제 기록의 글을 넣지 않는다. 부하를 일부러 만들지 않는다
- 유료 실행(모델을 부르는 실행)을 하지 않는다
