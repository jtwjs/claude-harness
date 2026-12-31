# Step 2: read-comma-paths

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-rule-load-2027-01-01/PRD.md: 「무엇을」 · 「수용 조건」의 AC-16의 앞부분(쉼표로 나눈 `paths:`)
- docs/plans/plugin-rule-load-2027-01-01/ARCHITECTURE.md: 「상세 설계」의 「못 읽는 `paths:` 꼴」 · 「코드 지도」의 `scripts/rule_index.py`
- docs/hook-authoring.md: 통째로(훅을 고치는 step)
- .claude/rules/non-obvious-patterns.md: local-hook-literal-not-parsed · local-path-unknown-cwd · local-path-git-top · local-path-symlink-pair · local-git-no-private-lines
- plugins/claude-harness/scripts/rule_index.py: `read_head` · `scalar` · `expand`

## 의도

- 채우는 수용 조건: AC-16의 앞부분(쉼표로 나눈 `paths:`)

## 작업

- `tdd: false`: 이 레포의 플러그인에는 테스트를 두지 않는다(ADR-072). 검증 세션이 `scripts/hook-scenes.py`의 장면을 먼저 써서 커밋한다. 구현 세션은 그 파일을 고치지 않는다
- `read_head`가 `paths: src/**, app/**`처럼 중괄호 밖의 쉼표로 나눈 한 줄 글을 목록으로 읽는다. 앞뒤 빈칸은 뗀다. 빈 조각이 있으면 지금처럼 `Bad`다
- 중괄호 안의 쉼표(`**/*.{ts,tsx}`)는 나누지 않는다
- `code` 칸의 쉼표는 지금처럼 나누지 않는다
- 「paths 여럿은 배열로 쓴다」를 말하는 글이 플러그인에 더 있으면 찾아서 검증 세션에 알린다. 글은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 쉼표 꼴과 배열 꼴이 같은 목록을 낸다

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
