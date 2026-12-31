# Step 3: add-load-log-columns

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-rule-load-2027-01-01/PRD.md: 「무엇을」 · 「수용 조건」의 AC-22 · AC-23, 그리고 AC-3 · AC-4의 기록 쪽
- docs/plans/plugin-rule-load-2027-01-01/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-8 · 「상세 설계」의 「보인 것을 적는 곳 · 이름만 보인 규칙을 세는 법 · 실림 기록에 더하는 칸」
- docs/hook-authoring.md: 통째로(훅을 고치는 step)
- .claude/rules/non-obvious-patterns.md: local-hook-literal-not-parsed · local-path-unknown-cwd · local-path-git-top · local-path-symlink-pair · local-git-no-private-lines
- plugins/claude-harness/hooks/lib/rule_log.py: `loaded` · `after_compact` · `rule_body` · 머리 주석
- plugins/claude-harness/records.json: 「실림」 · 「다시 실음」

## 의도

- 채우는 수용 조건: AC-22 · AC-23, 그리고 AC-3 · AC-4의 기록 쪽

## 작업

- `tdd: false`: 이 레포의 플러그인에는 테스트를 두지 않는다(ADR-072). 검증 세션이 `scripts/hook-scenes.py`의 장면을 먼저 써서 커밋한다. 구현 세션은 그 파일을 고치지 않는다
- `loaded`: `chars`(규칙 파일의 글자 수, 머리까지)와 `agent_id`를 더한다. 글자 수를 못 재면 그 칸만 빼고 줄은 적는다
- `after_compact`: `RELOAD_REASONS`에 `shell` · `shell_name`을 더한다. 「다시 실음」 줄에 `bodies`(본문을 실은 규칙 파일의 레포 기준 경로 목록)를 더한다. 이름만 실은 것은 넣지 않는다. 없으면 빈 목록이다
- `records.json`: 새 칸 셋과, `reason`이 이제 하네스가 쓴 `shell` · `shell_name`일 수도 있다는 것을 적는다. `chars`의 뜻이 `reason`에 따라 다르다는 것도 적는다
- `rule_log.py` 머리 주석에 새 칸을 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 옛 줄(새 칸이 없는 줄)이 있는 기록에서도 `after-compact`가 지금과 같은 글을 낸다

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
