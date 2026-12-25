# Step 5: browser-sizes

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 없음(보강의 화면 크기 확인)
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-6
- plugins/claude-harness/templates/stacks/fe/rules/browser-check.md

## 의도

- 채우는 수용 조건: 없음(보강의 화면 크기 확인). 적어 둔 화면 크기를 실제로 열어 본다

## 작업

`plugins/claude-harness/templates/stacks/fe/rules/browser-check.md` 목록 끝에 한 줄을 더한다. 사용자가 허락한 글자 그대로 쓴다.

> - **[browser-sizes]** (사람) 디자인 장부(`design.md`)에 적힌 화면 크기마다 열어 가로로 넘치거나 잘린 곳이 없는지 본다. 장부가 없거나 그 칸이 「미정」이면 폰 폭과 노트북 폭 둘에서 본다. 한 크기만 보면 다른 크기에서 깨진 것을 모른다

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)
- 허락: 사용자가 2026-12-25에 「둘 다 넣기」를 골랐다. 범위는 아래 글자의 `[browser-sizes]` 한 줄과 `every-change.md` 장부 목록의 `design.md`(phase design-ledger step 2) 둘이다. 이 글자 밖은 다시 묻는다
- 차례: 검증 세션이 넘기기 전에는 시작하지 않는다. 줄 번호를 믿지 말고 글자로 찾는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-procedure/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
