# Step 5: design-doc-nonblocking-mark

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-10 · 「코드 지도」의 `skills/sdd/references/design.md` · 「ADR 문턱을 못 넘은 기술 결정」의 「막지 않는 빈칸 표시」
- docs/plans/rec-review-record-2026-12-23/ADR.md: (기대는 ADR 결정 없음)
- plugins/claude-harness/skills/sdd/references/design.md: 「Readiness 체크」 표 · 「설계문서 3장」의 PRD 표
- plugins/claude-harness/skills/sdd/scripts/gate.py: `_prd_open`

## 의도

- 채우는 수용 조건: AC-11 — 설계 글이 「막지 않는 빈칸」을 관문이 읽는 꼴로 말한다

## 작업

- 규칙 · 기준 글을 고치는 step이다. 바꿀 파일은 `design.md` 하나이고 두 줄만 고친다. 관문 코드는 고치지 않는다(R-10)
- 판정 낱말: 「막지 않는 빈칸」은 PRD 「남은 ⚠️」의 첫 단 항목 가운데 글에 `막지 않음:`이 든 줄이다. 관문(`gate.py`)이 이 글자로만 가른다
- Readiness 6번. 지금: `| 6 | 구현을 막는 \`⚠️\`·\`⚠️ 미결정\`이 0개 (막지 않는 건 이유와 함께 남아도 된다) | 데이터 모델 미결정 |` → 새로: `| 6 | 구현을 막는 \`⚠️\`·\`⚠️ 미결정\`이 0개 (막지 않는 건 줄에 \`막지 않음: <이유>\`를 적으면 남아도 된다. 이 글자가 없는 줄은 구현 시작 관문이 열린 것으로 센다) | 데이터 모델 미결정 |`
- PRD 표의 「남은 ⚠️」 줄. 지금: `| 남은 ⚠️ | 열린 빈칸. 없으면 「없음」 | 쓴다 |` → 새로: `| 남은 ⚠️ | 열린 빈칸. 없으면 「없음」. 구현을 막지 않는 빈칸은 \`막지 않음: <이유>\`로, 닫힌 것은 \`→ 결정: <값>\`으로 적는다. 구현 시작 관문은 이 둘과 「없음」만 뺀다 | 쓴다 |`
- 다른 줄은 건드리지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- 임시 PRD(「남은 ⚠️」에 `- 막지 않음: 값은 운영에서 잰다` 한 줄과 `- 캐시 크기 미정` 한 줄)에 `gate.py`를 돌리면 둘째 줄만 열린 것으로 나온다
- `git diff --numstat`에서 `design.md`의 더한 줄 2 · 지운 줄 2

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-record-fields/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
