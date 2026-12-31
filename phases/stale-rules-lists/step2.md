# Step 2: off-device-mark

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「7. 스택 틀의 규칙」의 「안 켜진 린트 장치를 규칙 줄에 표시한다」만
- plugins/claude-harness/scripts/rule_index.py: `load_rule_file`의 장치 읽기
- plugins/claude-harness/scripts/rule_lay.py: `rewrite_devices` · `meaning` · `cmd_lift` · `as_text`

## 의도

- 꺼진 린트를 세션이 막아 준다고 잘못 믿지 않게 한다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

시작 조건: 새 규칙 글자의 승인. 검증 세션이 넘기기 전에 본다.

1. `rule_index.py`: 줄 끝의 `(안 켜진 장치: …)`를 `(장치: …)`와 같은 법으로 읽는다. 장치 목록과 본문 글이 표시와 상관없이 같다. 어느 꼴이었는지는 따로 둔다.
2. `rule_lay.py`의 `rewrite_devices`도 두 꼴을 읽는다.
3. `cmd_lift`: 설계서의 상태 표대로 표시를 바꾼다. 줄 사이에 코드 블록이나 주석이 낀 규칙(`broken_up`)과 링크인 파일은 바꾸지 않는다. 표시를 바꾼 글도 지금의 「다시 읽어 규칙이 같은지」 검사를 거친 뒤 쓴다. 바꾼 줄은 `표시` 줄로 내고, 끝 줄에 개수를 더한다.
4. 규칙의 글, 줄 끝 글자, 줄바꿈은 표시 말고 바꾸지 않는다. 두 번 돌리면 둘째에는 바뀌는 것이 없다.
5. `rule-writing.md`와 `harness-init`의 글은 검증 세션이 고친다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 plugins/claude-harness/scripts/rule_index.py --template check`가 오류 0
- 린트가 꺼진 임시 레포에 `lift`를 돌리면 꺼진 줄에만 표시가 붙는다. 다시 돌리면 파일이 그대로다. 장치를 켜고 돌리면 표시가 남지 않는다
- 린트 설정을 못 읽는 임시 레포(「모름」)에서는 파일이 그대로다
- 표시가 붙은 규칙과 새 초안을 `diff`로 견주면 「같음」이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-lists/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
