# Step 4: real-run

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-68 ~ AC-71
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 `.claude/rules/` 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: D10

## 의도

- 수용 조건을 실제 레포와 임시 레포에서 한 번씩 본다. 검증 세션이 돌린다. 모델을 부르는 유료 실측은 하지 않는다.

## 작업

재서 `summary`에 남길 것. 기록 파일 환경 변수(`CLAUDE_HARNESS_HOOK_LOG`)는 임시 파일로 준다.

1. AC-68: `rule_index.py check`와, 플러그인 파일 · `dotfiles/` 파일을 준 `for`의 id 수
2. AC-70: `rule_index.py --template check`
3. AC-71: 기준 브랜치와 지금의 규칙 글 네 파일에서 줄 앞의 이름표(`**[…]**` · `(사람)`)를 떼고 견준 결과. 다른 줄은 step 1 · 2가 더하라고 한 줄과 「형식」 · 「쓰는 것」의 줄뿐이어야 한다
4. 옛 판이 깔린 프로젝트를 임시 레포로 만들어 `rule_lay.py draft` · `diff`를 돌린다. 함정 파일이 「파일마다」 한 줄로 나오고 `---` 아래의 옛 `[영역]` 줄이 레포 것으로 남는지 본다
5. 옛 줄과 새 줄이 섞인 임시 레포에서 `doctor.py`가 함정 줄 수를 맞게 세는지 본다

## Acceptance Criteria

- `python3 scripts/hook-scenes.py` 통과
- `tdd: false` · `kind: measure`

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `verify.test`(문법 검사)와 `rule_index.py`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/rule-ids/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정(`scripts/hook-scenes.py` 포함) 금지.
- 규칙 줄의 문장을 고치지 않는다. 띄어쓰기 · 낱말 · 날짜도 그대로다. 고치고 싶은 문장이 보이면 고치지 않고 검증 세션에 한 줄로 알린다.
- 쌓기만 하는 기록(`docs/plans/` · `docs/adr/` · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
