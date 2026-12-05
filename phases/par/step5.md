# Step 5: bundle-na

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md, DESIGN-DOC.md 「목표」의 나-1 · 나-3 · 나-4
- `plugins/claude-harness/skills/sdd/references/reflect.md` — 「흘린 것」(:41) · 「사고」(:45)
- `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md` — 「규칙」 절(:14-20)
- `plugins/claude-harness/skills/commit/SKILL.md` — 「사전 준비」(:9-11)
- `docs/design-notes.md` — §3 표(:28-38)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 · AC-8 — 사용자 결정이 끝난 글 정리 세 가지

## 작업

- `non-obvious-patterns.md` 「규칙」 절: 갈래가 사고뿐 아니라 「흘린 것」(세션에서 말로 설명하고 지나간 규칙)에도 걸린다고 적는다. 갈래 셋은 그대로(조건 한 줄 · 장치 작음 → 그 PR에서 장치 / 장치 큼 → 여기 한 줄 임시 + 장치 이슈 / 조건 모호 → 여기 한 줄 + `harness-gaps`). 작은 장치 예에 린트 규칙 하나 · 테스트 하나 추가를 더한다(지금 예: deny 한 줄 · 훅 패턴 하나)
- `reflect.md` 「흘린 것」: 사고와 같은 갈래로 판정한다고 적고, 갈래 정본은 `non-obvious-patterns.md` 「규칙」 절이라고 가리킨다(갈래를 다시 적지 않는다)
- `commit/SKILL.md` 「사전 준비」: 한 줄 더한다 — 나눔 모드 구현 세션은 `verify`의 test를 돌리지 않는다(타입 검사 · 린트 · 빌드만, 하네스 레포 ADR-037). 다른 줄은 고치지 않는다
- `docs/design-notes.md` §3 표 마지막에 `| 0.57.0 | 25 + 5 | 4,301 | 143.4 |`

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- `tdd: false` 이유: 글 줄만 바뀐다. 판정은 사람이 읽기

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `commit/SKILL.md`는 한 줄만 더한다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
