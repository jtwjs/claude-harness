# Step 3: reflect-drop-line

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「나. 규칙의 승인과 감사」
- docs/plans/p6-structure-rules-2026-12-23/ADR.md: ADR-108 지울 규칙을 누가 찾나
- plugins/claude-harness/skills/sdd/references/reflect.md: `더하기만 금지` 를 grep으로 찾아 그 줄과 앞뒤 세 줄

## 의도

- 채우는 수용 조건: AC-9 — 지울 규칙은 감사의 새 세션만 찾는다. 더한 세션이 지울 후보를 내던 줄을 없앤다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

1. `plugins/claude-harness/skills/sdd/references/reflect.md`에서 아래 한 줄을 통째로 지운다. 다른 줄은 바꾸지 않는다.

   지금: `- **더하기만 금지** — 하나 넣었으면 안 쓰는 규칙·스킬·가드레일 하나를 지울 후보로 한 줄 낸다(없으면 "없음"). 개선은 다듬기다.`

   새 글: (없음. 줄을 지운다)

2. `grep -rn '더하기만 금지' plugins/ .claude/ CLAUDE.md` 로 이 줄을 이름으로 가리키는 글을 찾는다. 있으면 그 가리킴만 지우고 끝 메시지에 파일과 줄을 적는다. 없으면 「없음」이라고 적는다.
3. `plugins/claude-harness/skills/harness-gaps/SKILL.md`의 「빼는 것」 줄에 있는 낱말 `지울 후보`는 그대로 둔다. 옛 PR 본문에 남은 줄을 거르는 말이다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -rn '더하기만 금지' plugins/ | wc -l` 이 0이다
- `git diff --numstat -- plugins/claude-harness/skills/sdd/references/reflect.md` 가 `0 1` 로 시작한다(더한 줄 0 · 지운 줄 1)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. `docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md`의 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 「작업」에 없는 줄을 다듬지 않는다. 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/` 아래 규칙과 `CLAUDE.md.tmpl`)은 건드리지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
