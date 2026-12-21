# Step 13: add-doc-paths

## 읽어야 할 파일

- CLAUDE.md
- `.claude/harness.json` 의 `review.docPaths`

## 의도

- `review_call.py --kinds`가 새 판정 에이전트 넷과 `reflect.md`를 「기록」으로 갈라 글 리뷰를 안 받는다. docPaths가 판정 · 리뷰 에이전트를 이름으로 넣는 꼴을 따라 다섯을 더한다(지휘 결정 2026-12-21, 이 PR에 포함)
- 이 PR은 기준 브랜치 설정을 읽어서, 이 바꿈은 이 PR 뒤부터 걸린다

## 작업

- `.claude/harness.json` `review.docPaths` 목록에만 다섯 줄을 더한다. 다른 키(`version` 등)는 고치지 않는다
  - `plugins/claude-harness/agents/test-reader.md`
  - `plugins/claude-harness/agents/rule-auditor.md`
  - `plugins/claude-harness/agents/incident-judge.md`
  - `plugins/claude-harness/agents/web-fact-checker.md`
  - `plugins/claude-harness/skills/sdd/references/reflect.md`
- 에이전트 줄은 `plugins/claude-harness/agents/ledger-reviewer.md` 뒤에, reflect.md 줄은 `plugins/claude-harness/skills/sdd/references/design.md` 뒤에 둔다. glob(`agents/*.md`)은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `git diff --numstat <기준 sha> -- .claude/harness.json` 이 `5 0`
- `python3 -c "import json;print(len(json.load(open('.claude/harness.json'))['review']['docPaths']))"` 가 앞보다 5 크다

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
- 기존 에이전트 일곱(code-reviewer · rule-judge · ledger-reviewer · root-cause-debugger · comment-hunter · test-writer · feature-builder) · 훅 · 머지 가드 · 버전 파일(`plugin.json` · `marketplace.json` · `.claude/harness.json`의 `version` 줄)을 고치지 않는다(ARCHITECTURE R-5). 고쳐야 할 것 같으면 blocked로 멈춘다
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 세컨드브레인 내용을 쓰지 않는다. 이 레포는 공개 레포다
