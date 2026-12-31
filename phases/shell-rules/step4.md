# Step 4: show-rules-after-shell

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-rule-load-2027-01-01/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-12 · AC-15 ~ AC-17 · AC-19 · AC-24 · AC-25
- docs/plans/plugin-rule-load-2027-01-01/ARCHITECTURE.md: 「불변 규칙」 전부 · 「요청 하나 따라가기」 · 「상세 설계」 전부 · 「상태 관리 규약」 · 「공통 관심사」
- docs/plans/plugin-rule-load-2027-01-01/ADR.md: 「규칙을 보이는 때」
- docs/hook-authoring.md: 통째로(훅을 고치는 step)
- .claude/rules/non-obvious-patterns.md: local-hook-literal-not-parsed · local-path-unknown-cwd · local-path-git-top · local-path-symlink-pair · local-git-no-private-lines
- plugins/claude-harness/hooks/lib/rule_log.py · hook_fail.py
- plugins/claude-harness/hooks/hooks.json
- plugins/claude-harness/scripts/rule_index.py: `read_head` · `hit`
- plugins/claude-harness/templates/.claude/harness.json: `hooks`
- plugins/claude-harness/docs/glossary.md: 「훅 기록」

## 의도

- 채우는 수용 조건: AC-1 ~ AC-12 · AC-15 ~ AC-17 · AC-19 · AC-24 · AC-25

## 작업

- `tdd: false`: 이 레포의 플러그인에는 테스트를 두지 않는다(ADR-072). 검증 세션이 `scripts/hook-scenes.py`의 장면을 먼저 써서 커밋한다. 구현 세션은 그 파일을 고치지 않는다
- `rule_log.py`에 하는 일 `shell-rules`를 더한다. 본체 함수 이름은 `shell_rules`다. 장면 모음이 이 이름으로 「실림」 줄을 쓰는 함수를 찾는다. 파일이 너무 커지면 본체를 `hooks/lib/` 아래 새 파일로 빼도 된다. 그때도 줄을 만드는 함수 `shell_rules`는 `rule_log.py`에 둔다
- `hooks.json`: `PostToolUse`와 `PostToolUseFailure`의 `Bash`에 건다. 시간 제한은 ARCHITECTURE의 코드 지도에 있다
- `cd -`나 `cd "$X"`처럼 풀 수 없는 `cd`는 그 폴더만 기준에서 뺀다. 지금 폴더와 레포 맨 위로는 그대로 푼다. 막는 훅이 아니라서, 틀려도 실제로 있는 파일의 규칙 하나가 더 보이는 데서 그친다
- 글자 하나에 처음 찾은 파일 하나다. 그 파일이 레포 밖이면 그 글자는 버리고, 다음 기준 폴더로 넘어가지 않는다
- 레포 안인지는 git 최상위 폴더로 가른다. 규칙 파일은 길 위의 폴더까지 링크가 하나라도 있으면 안 보인다(R-7)
- 훅 입력은 실물로 봤다. 가린 샘플:
  - 성공: `{"hook_event_name":"PostToolUse","session_id":"s-0001","cwd":"/repo","tool_name":"Bash","tool_input":{"command":"cat src/a.ts src/b.ts"},"tool_response":{"stdout":"글","stderr":"","interrupted":false}}`
  - 실패: `{"hook_event_name":"PostToolUseFailure","session_id":"s-0001","cwd":"/repo","tool_name":"Bash","tool_input":{"command":"ls src/a.ts src/none.ts"},"error":"Exit code 1\nls: src/none.ts: No such file or directory\nsrc/a.ts"}`
  - 서브에이전트 안이면 `agent_id`와 `agent_type`이 더 온다
- 템플릿 `harness.json`의 `hooks`에 `"shellRules": true`와 `$comment`의 설명을 더한다
- `glossary.md`의 「훅 기록」과 `hook_fail.py`의 머리 주석을 새 사실에 맞춘다
- 머리 주석은 훅 작성 기준의 틀대로 채운다. 틀리는 방향은 「덜 보이는 쪽」이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 모음의 이 step 장면이 모두 통과한다
- 훅이 어떤 입력에도 종료 0이다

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
