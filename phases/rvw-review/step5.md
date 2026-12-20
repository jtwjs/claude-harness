# Step 5: criteria-and-agents

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-5, AC-9, AC-11, AC-15, AC-18, AC-25
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-5, R-7, R-8, R-9 · 「경계와 의존 방향」
- docs/plans/rvw-2026-12-20/ADR.md: `criteria-home` · `doc-reviewer` · `second-review` · `ledger-scope`
- docs/plans/rvw-2026-12-20/line-map.md: `agents/code-reviewer.md`와 `agents/design-reviewer.md` 표
- plugins/claude-harness/agents/code-reviewer.md
- plugins/claude-harness/agents/design-reviewer.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- plugins/claude-harness/skills/sdd/scripts/review_call.py(step 4): 부르는 글의 값 이름
- plugins/claude-harness/hooks/lib/review_status.py(step 2): 읽는 줄의 꼴

## 의도

- 채우는 수용 조건: AC-5, AC-9, AC-11, AC-15, AC-18, AC-25 — 리뷰어가 기준 파일을 읽고, 검증과 글 리뷰를 할 수 있게 한다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 만들 파일: `plugins/claude-harness/skills/sdd/references/review-criteria.md`. 절: 증명 규칙 · 정확성과 보안 · 구조와 성능 · 테스트의 뜻 · 등급 · 글 리뷰. 앞의 다섯은 줄 지도대로 옮기고 글을 바꾸지 않는다
- 「글 리뷰」 기준: 옛 글에 있던 조건 · 예외가 새 글에서 빠짐 · 같은 일을 두 글이 다르게 말함 · 글이 말하는 이름 · 경로 · 명령 · 동작이 지금 코드와 다름 · 읽는 쪽이 지켰는지 가를 수 없는 문장 · 레포의 작성 기준을 어김. 취향은 내지 않는다
- `code-reviewer.md`: 줄 지도대로 고친다. 첫 걸음은 `CRITERIA`를 읽는 것이다. 못 읽으면 멈추고 무엇이 없는지 보고한다. 이때도 결과 줄은 쓰지 않는다
- `LEDGERS`의 파일을 처음부터 끝까지 읽는다. 정한 것과 다른 코드는 🟡까지만 내고 「코드를 고치거나 장부를 고치라」로 쓴다. 「미정」 칸은 지적하지 않는다. 「멈춤」 절에 걸린 것은 🔴다
- `ADR`을 읽는다. 주체가 사용자인 결정(추천 수용 포함)은 다시 따지지 않는다. 만든 쪽이 정한 것은 지적할 수 있다. 보안과 데이터 손실은 늘 낸다
- 대안 칸: 조건과 개수와 꼴은 PRD 「상황별 동작」의 대안 두 줄을 따른다
- 「안 읽은 것」 칸: 범위 안에서 읽지 않은 파일과 까닭을 쓴다. 없으면 「없음」
- 검증 역할 절: PRD와 설계서의 차례 다섯을 번호로 쓴다. 자기 지적을 보고 초안에 먼저 적은 뒤에만 `FIRST REPORT`와 `OPEN`을 연다. 첫 역할은 시작할 때 `OPEN`을 읽고, 검증은 그러지 않는다. 🔴를 반박하면 첫 리뷰의 글과 반박 근거를 둘 다 쓴다
- 앞 번호는 두 역할 모두 본문에서 대괄호 없이 쓴다. 끝 훅이 대괄호 번호를 이번 지적으로 읽는다
- 보고에 `ROLE: 첫 리뷰` 또는 `ROLE: 검증` 줄을 쓴다
- `design-reviewer.md`: `MODE`에 「글 리뷰」를 더하고, 입력 표에 그때 받는 값을 더한다. 절 하나를 새로 쓴다. 출력은 `code-reviewer`와 같은 등급 · 번호 · 결과 줄이다. 지적이 0개면 「없음」과 결과 줄이다. 「공통」의 「없음 한 줄만」은 설계 단계의 두 모드에만 걸리게 고친다. 그 두 모드의 글은 바꾸지 않는다
- 두 설명(`description`)을 새 역할에 맞춘다. 영어로 쓰고 짧게 쓴다. 바꾸기 전과 후와 이유를 끝 메시지에 적는다(AC-12의 재료)
- `root-cause-debugger.md` 70은 「축 3」을 부른다. 기준 파일의 절 이름으로 고친다
- 두 에이전트의 `tools`와 `model`은 바꾸지 않는다
- 강조 대신 평범한 문장으로 쓴다. 스킬 · 에이전트 글에는 범위 · 보고 · 재시도 상한 · 기본값이 있어야 한다
- 줄 지도와 다르게 옮겼으면 끝 메시지에 줄 번호와 이유를 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `grep -n "REVIEW-RESULT" plugins/claude-harness/agents/code-reviewer.md plugins/claude-harness/agents/design-reviewer.md`가 두 파일에서 한 줄 이상 나온다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 자기가 만든 스크립트를 임시 폴더에서 손으로 돌려 보는 것은 된다.
2. ARCHITECTURE 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/rvw-review/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 추가 금지.
- 루트 `CLAUDE.md`와 `.claude/rules/`는 고치지 않는다. `CLAUDE.md`는 사용자가 검증 세션에 직접 말한 뒤 검증 세션이 고친다.
- 다른 트랙의 파일(`hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py`)과 버전 파일은 고치지 않는다.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `.claude/observations.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 공개 레포다. 사람 이름 · 회사 식별자 · 실제 컴퓨터 경로를 쓰지 않는다.
- 훅에 거절당하면 거절문에 있는 꼴로 한 번만 다시 부르고, 또 거절당하면 멈추고 검증 세션에 알린다.
