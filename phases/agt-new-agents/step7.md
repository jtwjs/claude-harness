# Step 7: add-call-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/agt-2026-12-21/PRD.md: 「무엇을」
- docs/plans/agt-2026-12-21/PRD.md: 「수용 조건」의 AC-8 · 「사용자 시나리오와 흐름」
- docs/plans/agt-2026-12-21/ARCHITECTURE.md: 「코드 지도」의 review.md · reflect.md · decisions.md · 「요청 하나 따라가기」 · 「경계 · 의존 방향」
- docs/plans/agt-2026-12-21/ADR.md: D2 agt-global-context · D3 agt-call-sites
- `plugins/claude-harness/skills/sdd/references/review.md` 「새 세션 리뷰」(부르는 꼴의 본)
- `plugins/claude-harness/skills/sdd/references/reflect.md` 「2. 하네스 되돌림 ≥1」
- `plugins/claude-harness/skills/conductor/references/decisions.md` 「규칙 후보 모으기」 · `plugins/claude-harness/skills/conductor/references/ledger.md` 「언제 무엇을 부르나」의 약속 줄
- `.claude/rules/non-obvious-patterns.md`의 「규칙 글을 줄이거나 옮기면」 · 「에이전트가 읽고 가르는 절차 글은」 줄

## 의도

- 채우는 수용 조건: AC-8 — 다섯 부르는 자리를 흐름 글 안에 넣는다

## 작업

- 세 파일만 고친다. 에이전트 글은 이 step에서 고치지 않는다
- 부를 조건의 경로 묶음(ADR-084 D3): 규칙 글 = 기준 브랜치의 `.claude/harness.json` `review.docPaths`(없으면 `.claude/rules/**` · `CLAUDE.md`). 절차 글 = `**/agents/*.md` · `**/skills/**/SKILL.md` · `**/skills/**/references/*.md`. 바뀐 파일은 기준 브랜치 diff로 가른다
- `plugins/claude-harness/skills/sdd/references/review.md`: 「새 세션 리뷰」 앞에 새 절 `## 올리기 전 글 시험`을 둔다
  - 절차 글이 바뀌었으면 `test-reader`를 부른다. 값: `PROCEDURE` · `TARGET`. 대상은 부르는 세션이 고른다(절차 글이 예로 드는 대상, 없으면 원격 없는 임시 레포). 절차 글과 대상만 임시 폴더에 복사해 넘긴다
  - 규칙 글에서 지운 줄이 있으면(`git diff --numstat`의 둘째 열이 0보다 크면) `design-reviewer`를 `MODE` 「맞대기」로 부른다. 값: `OLD`(기준 브랜치의 그 파일) · `NEW`(바뀐 규칙 글 파일) · `DECIDED`
  - 지적이 나오면 쓴 세션이 고치고 한 번 다시 부른다. 두 번째도 같은 지적이면 멈추고 보고한다. 결과는 PR 본문 「리뷰 결과」에 적는다. 체크와 머지 가드는 이 결과를 보지 않는다
  - 실측과 같은 꼴로 부를 때 test-reader 「연 파일」에 `TARGET` 밖 경로가 있으면 PR 본문에 적는다
- `plugins/claude-harness/skills/sdd/references/reflect.md` 「2. 하네스 되돌림 ≥1」:
  - 「사고」 줄 앞에: 사고가 있으면 먼저 `incident-judge`를 부른다(값: `INCIDENT` · `TRANSCRIPT` · `RULES`). 그 갈래가 원인 칸이고, 장치로 막을지 한 줄로 둘지는 지금처럼 「규칙」 절로 정한다
  - 새 줄: 이번 PR이 규칙 글을 바꿨으면 `rule-auditor`를 부른다(값: `ROOT` · `RULES` · `CHANGED`). 「기술 사실」 줄은 세 줄까지 기술 문장으로 바꿔 `web-fact-checker`에 넘긴다. 지울 것은 `web-fact-checker` 에이전트 글 「입력」 절이 정본이다(여기 다시 적지 않는다). 넘치는 줄은 PR 본문에 남긴다
  - 새 줄: 근거 층이 「전역 지침 · 메모리」인 지적은 「규칙」 절 갈래 판정을 건너뛰고 PR 본문 「레포 밖 고칠 것」에 싣는다. 지휘가 받는다. 지휘가 없으면 마무리 보고의 사용자 차례에 적는다. 그 지적을 규칙 파일로 옮길 때는 지금 레포 규칙대로 사람 이름 · 실제 경로 · 세컨드브레인 내용을 뺀다
- `plugins/claude-harness/skills/conductor/references/decisions.md` 「규칙 후보 모으기」 바로 뒤에 새 항목 **규칙 전체 감사**(ADR-084 D3):
  - 한 달에 한 번. 지휘 장부의 날짜 약속(`add 약속 --date`, 30일 뒤)이 지나면 지휘가 대상 레포마다 `rule-auditor`를 부른다(`CHANGED` 「없음」)
  - 결과는 규칙 후보 모으기처럼 사용자에게 줄마다 묻는다. 「기술 사실」 줄은 세 줄까지 `web-fact-checker`에 넘긴다. 지울 것은 그 에이전트 글 「입력」 절이 정본이다
  - 부른 뒤 약속을 닫고 다음 약속(30일 뒤)을 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `grep -c 'test-reader' plugins/claude-harness/skills/sdd/references/review.md` ≥ 1
- `grep -c '맞대기' plugins/claude-harness/skills/sdd/references/review.md` ≥ 1
- `grep -c 'incident-judge' plugins/claude-harness/skills/sdd/references/reflect.md` ≥ 1
- `grep -c 'rule-auditor' plugins/claude-harness/skills/sdd/references/reflect.md` ≥ 1
- `grep -c 'web-fact-checker' plugins/claude-harness/skills/sdd/references/reflect.md` ≥ 1
- `grep -c 'rule-auditor' plugins/claude-harness/skills/conductor/references/decisions.md` ≥ 1
- `grep -c 'web-fact-checker' plugins/claude-harness/skills/conductor/references/decisions.md` ≥ 1

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/agt-2026-12-21/ARCHITECTURE.md`의 불변 규칙, 바뀐 파일이 이 step의 파일뿐인지.
3. 결과는 검증 세션이 판정 뒤 `phases/agt-new-agents/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 기존 에이전트 일곱(code-reviewer · rule-judge · ledger-reviewer · root-cause-debugger · comment-hunter · test-writer · feature-builder) · 훅 · 머지 가드 · 버전 파일(`plugin.json` · `marketplace.json` · `.claude/harness.json`)을 고치지 않는다(ARCHITECTURE R-5). 고쳐야 할 것 같으면 blocked로 멈춘다
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 세컨드브레인 내용을 쓰지 않는다. 이 레포는 공개 레포다
