# Step 3: point-sdd-to-doc

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pr-shot-2026-12-28/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-1 · AC-4 · AC-6 · AC-12
- docs/plans/pr-shot-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 `skills/sdd/references/` 넷
- plugins/claude-harness/skills/pr-write/references/screenshots.md(step 1)

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-6 · AC-12 — 「전」과 「후」를 찍는 때를 이미 있는 단계에 넣는다

## 작업

모든 경로는 `plugins/claude-harness/` 아래다. 글자는 아래에 적힌 그대로 넣는다. 글이 틀렸다고 보면 고치지 않고 검증 세션에 알린다.

### `skills/sdd/references/implement.md`

「② IMPLEMENT」의 「step마다 이 순서로 돈다.」 문단과 번호 1 사이에 한 문단

더하는 글:

~~~~
화면이 바뀌는 작업이면 첫 step을 시작하기 전에 검증 세션(하나 모드면 그 세션)이 고치기 전 화면을 `${CLAUDE_PLUGIN_ROOT}/skills/pr-write/references/screenshots.md` 「2. 찍는다」대로 찍어 둔다. 구현한 뒤에는 찍을 수 없다. 새 화면만 만들면 찍지 않는다.
~~~~

### `skills/sdd/references/interview.md`

「작은 일의 길」 2의 3에서 「요청이나 지시문이 말한 사실 가운데」로 시작하는 문장 앞에

더하는 글:

~~~~
화면이 바뀌면 고치기 전에 지금 화면을 `${CLAUDE_PLUGIN_ROOT}/skills/pr-write/references/screenshots.md` 「2. 찍는다」대로 찍어 둔다. 
~~~~

### `skills/sdd/references/review.md`

「체크리스트」 표의 「실제 동작」 줄에서 「바뀐 경로를 **한 번 실제로** 지나가 본다.」 바로 뒤에

더하는 글:

~~~~
 화면이 바뀌었으면 `${CLAUDE_PLUGIN_ROOT}/skills/pr-write/references/screenshots.md`대로 수용 조건을 하나씩 눌러 보고, 바뀐 상태를 찍고, 그림을 열어 본다.
~~~~

### `skills/sdd/references/design-reconcile.md`

「증거」 문단의 끝 문장

지금:

~~~~
캡처는 커밋하거나 PR에 올리지 않는다.
~~~~

바꾼 뒤:

~~~~
캡처는 커밋하지 않는다. PR에 붙일 그림은 여기서 찍은 것을 `${CLAUDE_PLUGIN_ROOT}/skills/pr-write/references/screenshots.md`대로 다시 쓴다.
~~~~

「증거」 목록 첫 줄의 한 문장

지금:

~~~~
정한 도구가 없으면 Playwright로 뜬다.
~~~~

바꾼 뒤:

~~~~
그 도구가 안 깔렸거나 안 되면 멈추고 알린다. 정하지 않았으면 레포에 깔린 Playwright로 뜬다.
~~~~

## Acceptance Criteria

- `tdd: false`. 이 레포의 플러그인에는 테스트가 없다(ADR-072)
- `bash scripts/syntax-check.sh` 종료 0(`verify.test`. 검증 세션이 돌린다)
- `grep -rln 'pr-write/references/screenshots.md' plugins/claude-harness/skills/sdd/references`에 네 파일이 나온다
- `grep -rn 'PR에 올리지 않는다' plugins/claude-harness/skills/sdd/references/design-reconcile.md`가 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행하고, 바뀐 글이 「작업」의 글자와 같은지 본다. 구현 세션은 테스트를 돌리지 않는다.
2. ARCHITECTURE.md 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/pr-shot/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 특정 브라우저 도구의 이름(Playwright는 뺀다)을 쓰지 않는다. 이 레포는 공개돼 있다.
