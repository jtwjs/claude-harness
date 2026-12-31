# Step 5: copies-check

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 R-4
- docs/plans/plugin-test-dci-2026-12-31/ADR.md: ADR-141
- `scripts/front-kits-check.py` · `scripts/hook-scenes.py`의 `front.check_front`를 부르는 자리 · `.github/workflows/kits.yml`
- `.claude/rules/non-obvious-patterns.md`: `local-record-after-start`. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-13 — 사본 넷이 갈리면 kit마다 다른 규칙이 돈다

## 작업

- `scripts/front-kits-check.py`: 틀 `test-layers.mjs`와 kit 사본 셋의 글자가 같은지 `check_front(overrides, notes)` 안에서 본다. `overrides`를 거치는 `read_text`로 읽는다. 어긋나면 어느 사본의 몇째 줄인지 말한다. 사본이 없어도 어긋남이다
- 머리 글(docstring)에 보는 것이 하나 늘었다고 적는다
- `.github/workflows/kits.yml`의 `paths`에 `plugins/claude-harness/templates/eslint-rules/**`를 더한다. 이 파일에 PR 이벤트를 더하지 않는다
- `scripts/hook-scenes.py`는 고치지 않는다. 이미 `check_front`를 부른다
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `python3 scripts/front-kits-check.py` 종료 0
- 사본 하나의 한 글자를 바꾼 채 `python3 scripts/hook-scenes.py`가 실패하고 그 파일을 말한다. 되돌리면 통과한다. 검증 세션이 본다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
