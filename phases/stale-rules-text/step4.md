# Step 4: stack-rule-lines

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「7. 스택 틀의 규칙」의 첫 표와 「겹침 넷」
- plugins/claude-harness/templates/.claude/rules/rule-writing.md

## 의도

- 깔리는 프로젝트의 세션이 부딪히는 줄이나 두 번 적힌 줄을 받지 않게 한다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- 첫 표의 여섯 줄을 새 글로 바꾼다
- `fsd.md`에서 `fsd-helper-same-file`을 지우고 머리에 `retired: ["fsd-helper-same-file"]`을 더한다. `react-folder-outside`의 괄호 뒤에 「늘 빼면 작은 파일이 쏟아진다.」를 더한다
- `testing-fe.md`의 `test-one-tool-per-place`는 까닭만 바꾼다
- `checked:` 날짜는 바꾸지 않는다. 한 줄만 고쳤다

## Acceptance Criteria

- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0
- `git grep -n 'fsd-helper-same-file' -- plugins kits`가 `retired:` 한 줄뿐이다
- `git grep -n '이벤트 핸들러에만' -- plugins/claude-harness/templates`가 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
