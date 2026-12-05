# Step 3: conductor-refs-and-adr019

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 2 · 8, 「대체 · 갱신」)
- `plugins/claude-harness/skills/conductor/references/dispatch.md` — 「트랙 세션 열기」 범위(:41-45) · 구현 세션 여는 법(:67)
- `plugins/claude-harness/skills/conductor/references/seat.md` — 「세션 종류」 표 구현 행 · 표 아래 「두 세션은 같은 worktree에서 차례로」 문장
- `plugins/claude-harness/skills/conductor/references/session-end.md` — 5번(:11) `<레포>-<트랙>-impl` 이름 찾기
- `docs/verify-flow-2026-11-25/ADR.md` — ADR-019 머리 「갱신:」 줄들(:7-11)

## 의도

- 채우는 수용 조건: AC-2 — 지휘 글과 ADR-019가 병렬 갈래와 어긋나지 않게

## 작업

- `dispatch.md` · `seat.md`: 「두 세션은 같은 worktree · 같은 브랜치」 문장에 「동시에 도는 phase가 둘 이상이면 검증 세션이 phase마다 worktree를 따로 만든다(`sdd` 나눔 모드, 하네스 레포 ADR-038)」를 덧붙인다. 지휘는 여전히 검증 세션하고만 연락한다
- `seat.md` 세션 종류 표 구현 행 이름 칸: `<레포>-<트랙>-impl`(동시에 더 열면 `-impl2`)
- `session-end.md` 5번: `<레포>-<트랙>-impl` 이름 하나 대신 그 이름으로 시작하는 세션을 모두 찾는다. 남은 phase worktree(`feature/<트랙>-<phase>` 브랜치)도 4번 worktree 정리 대상이라고 한 줄
- ADR-019 머리에 갱신 줄 하나: 「갱신: ADR-038(서로 기대지 않는 phase는 구현 세션 여럿이 phase마다 worktree를 따로 두고 동시에, 2026-12-06)이 E12를 좁힌다. 동시에 도는 phase가 둘 이상일 때만 phase마다 worktree · 브랜치를 두고, 그 밖은 E12 그대로다. 근거 `docs/par-2026-12-06/ADR.md`」. ADR-019 본문 표는 고치지 않는다
- 고친 뒤 이 grep 출력을 끝 메시지에 붙인다: `grep -rn "같은 worktree" plugins/claude-harness/skills/conductor plugins/claude-harness/skills/sdd/SKILL.md`

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- `tdd: false` 이유: 지휘 참조 글과 ADR 머리 줄만 바뀐다. 판정은 grep 출력

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. ADR-019는 머리 갱신 줄 하나만 더한다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
