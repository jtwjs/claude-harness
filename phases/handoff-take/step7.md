# Step 7: prompt-only

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「훅은 프롬프트에만 건다」 줄
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「수용 조건」의 AC-51
- plugins/claude-harness/hooks/hooks.json · plugins/claude-harness/hooks/handoff-take.sh · plugins/claude-harness/hooks/lib/handoff.py · docs/after-install.md

## 의도

- 채우는 수용 조건: AC-51. 세션을 열고 차례 없이 닫으면 실린 줄을 지휘가 못 보고 잃는다. 실제 세션 step에서 찾았다

## 작업

- `hooks.json`: `SessionStart`에서 `handoff-take.sh` 등록을 뺀다. `UserPromptSubmit`의 등록은 그대로 둔다
- `handoff.py`: 받는 이벤트를 `UserPromptSubmit` 하나로 줄인다. 그 밖의 이벤트는 지금처럼 `skip` · `event`다. 하나뿐인 이벤트를 목록으로 두지 않아도 되면 더 단순하게 쓴다
- `handoff-take.sh`: 머리 주석의 이벤트를 맞추고, 「틀리는 방향」 줄에 다른 훅이 그 프롬프트를 막은 때도 줄을 잃는다고 더한다
- `docs/after-install.md`: 훅이 세션 시작에 돈다고 읽히는 글이 있으면 맞춘다. 없으면 그대로 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- id가 `hnd-`로 시작하는 장면이 모두 맞는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.
