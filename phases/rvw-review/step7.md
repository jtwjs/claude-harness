# Step 7: settings-ledger-design

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-4, AC-18, AC-23
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「상세 설계」의 설정 `review` · 「코드 지도」
- docs/plans/rvw-2026-12-20/ADR.md: `doc-paths` · `rule-design-review` · `ledger-scope`
- docs/plans/rvw-2026-12-20/line-map.md: `agents/code-reviewer.md` 54 · 60-62 · 78 줄
- docs/plans/rvw-2026-12-20/PRD.md: 「결정」의 `this-repo`
- plugins/claude-harness/templates/.claude/harness.json
- plugins/claude-harness/templates/stacks/fe/ledger/frontend.md
- plugins/claude-harness/templates/stacks/fe/ledger/checkpoints.md
- plugins/claude-harness/templates/stacks/ledger-lenses.md
- plugins/claude-harness/skills/sdd/references/design.md: 「새 눈 검토」

## 의도

- 채우는 수용 조건: AC-4, AC-18, AC-23 — 설정 틀과 프론트 장부와 설계 단계의 조건을 맞춘다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 틀 `harness.json`의 `review`: `$comment`를 키 넷(`gatePaths` · `requireReviewCheck` · `docPaths` · `verify`)의 뜻과 없을 때의 동작으로 고친다. `docPaths`와 `verify`는 선택이라 틀에 값을 넣지 않는다. `gatePaths`는 빈 목록 그대로 둔다
- 틀의 설명에 경로 꼴을 한 줄로 적는다: `*.sql`은 레포 맨 위만 맞고, 어느 깊이에서나 보려면 `**/*.sql`로 쓴다
- 레포 `.claude/harness.json`: `requireReviewCheck`를 지우고 `docPaths`를 더한다. `gatePaths`는 그대로다. 목록은 아래와 같고, 까닭은 설계서에 있다
  `.claude/rules/**` · `CLAUDE.md` · `**/CLAUDE.md.tmpl` · `plugins/claude-harness/templates/.claude/rules/**` · `plugins/claude-harness/templates/stacks/**/rules/**` · `plugins/claude-harness/templates/stacks/**/ledger/**` · `plugins/claude-harness/templates/stacks/ledger-lenses.md` · `plugins/claude-harness/skills/sdd/references/review.md` · `plugins/claude-harness/skills/sdd/references/review-criteria.md` · `plugins/claude-harness/skills/sdd/references/design.md` · `docs/hook-authoring.md` · `plugins/claude-harness/agents/code-reviewer.md` · `plugins/claude-harness/agents/design-reviewer.md` · `plugins/claude-harness/agents/rule-judge.md` · `plugins/claude-harness/agents/ledger-reviewer.md` · `plugins/claude-harness/skills/conductor/references/decisions.md` · `plugins/claude-harness/skills/pr-write/references/risk-score.md` · `plugins/claude-harness/docs/principles/**`
- 프론트 장부 틀: 규칙 팩에 없는 리뷰 항목을 「성능 · 캐시 · 배포」에 더한다. 큰 목록 처리 · 요청을 차례로 기다리지 않기 · 이미지 치수와 먼저 부를 것(지금 있는 「이미지」 행을 넓힌다). 「안 정하면」 주석과 `checkpoints.md`의 짝 줄도 맞춘다. 접근성은 이미 규칙에 있으면 더하지 않는다
- 더하기 전에 스택 팩의 규칙(`templates/stacks/*/rules/`)에 같은 항목이 있는지 grep으로 본다. 있으면 더하지 않고 끝 메시지에 적는다. 줄 지도 54의 의존성 배열 규칙도 이때 본다
- `ledger-lenses.md`는 장부 리뷰어가 읽는다. 새 행에 걸리는 것이 없으면 고치지 않는다
- 장부 틀의 「코드 리뷰는 이 절에 걸린 변경을 🔴로 낸다」는 그대로 둔다. 표와 다른 코드는 🟡라는 한 줄을 프론트 · 백엔드 · 운영 틀의 머리 글에 더한다
- `design.md` 「새 눈 검토」: 여섯째 조건으로 「규칙이나 기준(`.claude/rules/` · `CLAUDE.md` · 리뷰와 판정의 기준 글)을 새로 만들거나 바꾼다」를 더한다. 「다섯」이라고 적은 곳을 모두 여섯으로 맞춘다(`grep -n 다섯`). 장부 조건 5와 겹치면 5를 남긴다
- 채운 장부의 크기가 커지는 것을 막으려고 행은 셋까지만 더한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `python3 -m json.tool .claude/harness.json`과 틀 `harness.json`이 읽힌다
- `review_kind.py`로 AC-23의 두 변경을 가른 출력이 글 · 기록이다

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
