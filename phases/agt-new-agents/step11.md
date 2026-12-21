# Step 11: shorten-descriptions

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/agt-2026-12-21/PRD.md: 「비기능」(늘 실리는 에이전트 설명 합)
- `plugins/claude-harness/agents/` 의 다섯 파일 frontmatter `description` 줄: test-reader · rule-auditor · incident-judge · web-fact-checker · design-reviewer

## 의도

- 늘 실리는 에이전트 설명 합이 1937 → 3010자로 늘었다. 사용자 결정 「상한으로 막지 않고, 보이면 고친다」에 따라, 이번 PR이 만들거나 바꾼 다섯의 설명을 줄인다(지휘 판정 2026-12-21)
- 흐름 글이 이 다섯을 이름으로 부르므로, 설명이 「언제 부르나」를 길게 실을 까닭이 없다

## 작업

- 다섯 파일의 frontmatter `description` 한 줄만 고친다. 본문 · 다른 frontmatter 칸 · 기존 일곱은 고치지 않는다
- 꼴: 영어, 「부르는 자리 한 마디 + 하는 일 한 줄」. 끝에 쓰기 여부(`Writes nothing.` 등)를 둔다
- 길이: test-reader · rule-auditor · incident-judge · web-fact-checker는 각 150자 안팎. design-reviewer는 네 쓰임(확정 전 · 세 장 뒤 · 글 리뷰 · 맞대기)을 자리 이름만 나열해 200자 안
- design-reviewer 설명에서 `sdd scripts/review_call.py`가 낸 글을 고치지 않고 넘긴다는 뜻은 남긴다(글 리뷰를 부르는 쪽이 읽는 줄이다)
- web-fact-checker 설명에 「sdd 회고 · 지휘의 한 달 감사 밖에서는 스스로 부르지 않는다」 뜻을 꼭 넣는다(웹으로 나가는 길이다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- 네 새 에이전트의 `description` 글자 수가 각 170자 이하, design-reviewer는 200자 이하
- `git diff --numstat b194610c -- plugins/claude-harness/agents/` 에 다섯 파일만 있고 각 `1 1`
- web-fact-checker 설명에 흐름 밖에서 부르지 않는다는 영어 구절이 있다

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
