# Step 3: drop-false-warnings

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-check-fix-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/plugin-check-fix-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「점검」 · 「코드 지도」의 `doctor.py` · 프론트 두 파일
- plugins/claude-harness/skills/harness-doctor/scripts/doctor.py의 `line_counts`

## 의도

- 채우는 수용 조건: AC-9. 막 깐 레포에서 고칠 것이 없는 경고가 둘 나온다
- `tdd: false` 이유: 플러그인에는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 확인은 장면 모음과 직접 돌린 출력으로 한다

## 작업

- `doctor.py`: `RULES_MAX_LINES`를 지우고 `line_counts`가 `CLAUDE.md`만 세게 한다. 경고 글(`CLAUDE.md N줄(임계 80)`)과 고칠 방법 글은 그대로 둔다. 늘 실리는 규칙 검사는 고치지 않는다
- 규칙 줄 둘은 아래 글자만 바꾼다. 줄의 다른 글자는 그대로 둔다. 찾은 글자는 `entities/ui`이고 `plugins/`에서 두 곳이다
  - `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md`의 「스토리 대상 자리」 줄
  - `plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md`의 「재사용 컴포넌트」 줄
  - 지금: `` `entities/ui` `` / 새 글자: `` `src/entities/<이름>/ui` ``

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 종료 0
- `! grep -rn '`entities/ui`' plugins/` 종료 0
- `! grep -n 'RULES_MAX_LINES' plugins/claude-harness/skills/harness-doctor/scripts/doctor.py` 종료 0
- 검증 세션이 프론트 임시 레포에서 점검을 돌려 AC-9를 본다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 `python3 scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. ARCHITECTURE의 「경계 · 의존 방향」과 「불변 규칙」에 대조한다.
3. 결과는 검증 세션이 `phases/plugin-check-fix/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
