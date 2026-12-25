# Step 3: reconcile-raises

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-11
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-4
- plugins/claude-harness/skills/sdd/references/design-reconcile.md

## 의도

- 채우는 수용 조건: AC-11. 한 번 정한 것이 다음 화면에 닿는다

## 작업

`plugins/claude-harness/skills/sdd/references/design-reconcile.md`를 고친다.

- §1의 「**상태 화면**(로딩·빈·에러·권한 없음)」 → 「**상태 화면**(전이표의 행. 전이표가 없는 화면은 로딩·빈·에러·권한 없음)」
- §3 「그 밖에」의 첫 줄로 더한다: 「이 화면 밖에서도 같아야 하는 결정을 브리프 결정 로그에서 골라 디자인 장부(`.claude/rules/design.md`)의 맞는 칸에 올린다(결정 · 이유 · 주체). 칸이 「미정」이면 바로 적는다. 이미 정한 칸과 다르면 덮지 않고 묻는다. 맞는 칸이 없으면 칸을 늘리지 않고 결정 로그에 둔 채 보고에 적는다. 색 · 치수 값은 장부가 아니라 스타일 정본에 올린다. 장부를 고친 PR은 저절로 머지되지 않고 사람이 머지한다」
- §0 입력의 첫 줄 아래에 두 줄을 더한다:

> - `.claude/design/brief.md`(또는 `DESIGN-BRIEF.md`)의 상태 전이표와 결정 로그
> - 이미 있으면 `.claude/rules/design.md`(디자인 장부)

- §4 첫 문장을 바꾼다: 「비주얼 대조표 · 방향별 목록(동기화 후보 / 후속 step / 토큰) · 갱신한 파일 · 장부에 올린 결정.」 뒤 두 문장(「코드는 고치지 않는다. …」)은 둔다. 그 문단 아래에 세 줄을 더한다:

> - 장부에 올렸으면 결정마다 `올린 것: <장부 칸> · <결정>`
> - 올릴 결정이 없으면 `올릴 것: 없음`
> - 레포에 디자인 장부가 없으면 장부를 만들지 않고 `올릴 것: 장부 없음 · <후보>`

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 새 맥락 에이전트가 글을 따라간 결과가 AC-11과 같다(step 6)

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
