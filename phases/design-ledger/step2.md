# Step 2: recognize-ledger-name

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-6 · R-7 · 「테스트 전략」
- docs/plans/plugin-tmp-design-led-2026-12-25/ADR.md: 디자인 장부의 자리와 이름

## 의도

- 채우는 수용 조건: AC-6. 코드 리뷰와 규칙 예외가 디자인 장부를 알아야 한다

## 작업

장부 이름을 적은 곳에 디자인 장부를 더한다. 그 밖의 글은 고치지 않는다. 찾은 글자: `operations.md` · `operations\.md` · `프론트 · 백엔드`.

- `plugins/claude-harness/scripts/rule_index.py`의 `LEDGER`: `r"(?:(?:frontend|backend)[\w-]*|operations)\.md\Z"` → `r"(?:(?:frontend|backend)[\w-]*|operations|design)\.md\Z"`
- `plugins/claude-harness/skills/harness-doctor/scripts/doctor.py`
  - `ledgers`의 층 목록 끝에 `("fe", "디자인", ("design.md",))`를 더한다
  - `ledger_size`의 `"operations.md"` 앞에 `"design.md"`를 더한다
- 이름 목록 `` `frontend*.md` · `backend*.md` · `operations.md` ``를 `` `frontend*.md` · `backend*.md` · `design.md` · `operations.md` ``로 바꾼다(앞에 `.claude/rules/`가 붙은 줄은 그대로 두고 이름만 더한다)
  - `plugins/claude-harness/skills/harness-doctor/SKILL.md`
  - `plugins/claude-harness/agents/rule-judge.md`
  - `plugins/claude-harness/skills/sdd/references/reflect.md`
  - `plugins/claude-harness/templates/.claude/rules/every-change.md`: 사용자가 2026-12-25에 이 줄의 이 글자만 허락했다. 다른 글자는 고치지 않는다
- `plugins/claude-harness/agents/code-reviewer.md`의 「멈춤」 예외 줄
  - 「(프론트 · 백엔드 · 운영)」 → 「(프론트 · 백엔드 · 디자인 · 운영)」
  - 「이름 앞부분(`frontend*` · `backend*` · `operations*`)이 같은 파일이다.」 → 「이름 앞부분(`frontend*` · `backend*` · `operations*`)이 같은 파일이다. 디자인 층은 `design.md` 하나다.」

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)
- 줄 번호를 믿지 말고 글자로 찾는다. 지금 글자가 여기 적힌 것과 다르면 고치지 말고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 임시 레포에서 `review_call.py`의 장부 고르기가 `design.md`를 내고 `design-tokens.md`는 내지 않는다
- `grep -rnE 'operations(\*)?\.md' plugins/claude-harness`의 이름 목록 줄마다 `design.md`가 있거나, 없는 까닭이 step 요약에 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
