# Step 1: smell-rule-file

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/smell-2026-12-21/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/smell-2026-12-21/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」의 `code-smells.md` · `rule-writing.md` · 「상세 설계」의 「code-smells.md」 · 「rule-writing.md 예외 줄」
- docs/plans/smell-2026-12-21/ADR.md: ADR-085 냄새 목록 자리 · ADR-086 스택판 잇기
- `phases/smell-code-smells/smell-body.md`(냄새 본문 원본. 이 파일은 고치지 않는다)
- `plugins/claude-harness/templates/.claude/rules/rule-writing.md`(전체)
- 따를 꼴: `plugins/claude-harness/templates/.claude/rules/functional-programming.md` 머리 1~4줄

## 의도

- 채우는 수용 조건: AC-1 — 냄새 목록이 확정본 글자 그대로 템플릿에 생긴다. AC-7의 표시 꼴을 규칙 작성 규범에 먼저 둔다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072, CLAUDE.md 「검증」). AC는 grep · 명령으로 검증 세션이 본다
- 새 파일 `plugins/claude-harness/templates/.claude/rules/code-smells.md`: 머리 네 줄 + 빈 줄 + `phases/smell-code-smells/smell-body.md` 내용 그대로(바이트까지 같게, 복사 명령으로).
  ```
  ---
  paths: ["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.kt", "**/*.py"]
  checked: 2026-12-21
  ---
  ```
- `rule-writing.md` 「쓰는 것」 목록 끝에 한 줄을 더한다(ARCHITECTURE 「rule-writing.md 예외 줄」의 뜻 그대로, 이 파일의 문체로). 들어갈 뜻: `code-smells.md`는 냄새 목록이다 · 줄 꼴 `- id | 이름: 정의`를 지킨다 · `[id]` 꼴 · 이유 문장 · `enforced:` 옮기기 · 4KB를 걸지 않는다 · 다른 규칙이 냄새의 스택판이면 `(냄새 \`<id>\`)`, 냄새와 부딪히지만 그 규칙이 먼저면 `(냄새 예외 \`<id>\`)`를 단다 · 장치 칸이 있으면 그 앞, 없으면 줄 끝.
- 냄새 줄을 `- **[id]**` 꼴로 바꾸지 않는다(R-2).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `diff <(tail -n +6 plugins/claude-harness/templates/.claude/rules/code-smells.md) phases/smell-code-smells/smell-body.md` 출력 없음(AC-1)
- `grep -c '냄새 예외' plugins/claude-harness/templates/.claude/rules/rule-writing.md` ≥ 1

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `bash scripts/syntax-check.sh`는 문법 검사라 구현 세션도 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/smell-2026-12-21/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/smell-code-smells/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 머지 가드 · 버전 파일 · sdd 계획 글 · CI 설정 · kit 린트 설정은 고치지 않는다(R-5). 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록 글을 쓰지 않는다.
