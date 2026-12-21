# Step 12: fix-monthly-audit-inputs

## 읽어야 할 파일

- CLAUDE.md
- `plugins/claude-harness/skills/conductor/references/decisions.md` 「규칙 전체 감사」 항목
- `plugins/claude-harness/skills/sdd/references/reflect.md` 「규칙 감사」 줄(맞출 본)
- `plugins/claude-harness/skills/sdd/references/review.md` 「올리기 전 글 시험」의 경로 묶음
- `plugins/claude-harness/agents/rule-auditor.md` 「입력」 · `plugins/claude-harness/agents/web-fact-checker.md` 「입력」

## 의도

- 글 리뷰 1회차(ee98e56) 🟡 둘을 고친다
  - ee98e56-1: 한 달 감사가 `rule-auditor`에 넘길 `ROOT` · `RULES`를 정하지 않았다. 값이 빠지면 에이전트가 멈추고, 달마다 범위가 달라진다
  - ee98e56-2: 한 달 감사 줄에 「기술 문장으로 바꿔 넘긴다」와 「세 줄을 넘는 줄을 둘 곳」이 없다. 회고 쪽 글에는 있다. 한 달 감사에는 PR이 없어 넘치는 줄이 버려진다

## 작업

- `decisions.md` 「규칙 전체 감사」 항목만 고친다. 다른 파일은 고치지 않는다
- 부르는 줄에 값을 적는다: `ROOT`는 대상 레포 최상위, `RULES`는 규칙 글의 경로 묶음(`review.md` 「올리기 전 글 시험」과 같다, 경로를 여기 다시 적지 않는다), `CHANGED`는 「없음」
- 「기술 사실」 줄은 세 줄까지 기술 문장으로 바꿔 `web-fact-checker`에 넘긴다. 지울 것은 그 에이전트 글 「입력」 절이 정본이다(지금 줄을 고친다)
- 넘치는 줄은 다음 달 감사로 미루지 말고, 사용자에게 줄마다 묻는 목록에 「웹 확인 안 함」으로 같이 싣는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `decisions.md` 「규칙 전체 감사」 항목에 `ROOT` · `RULES` · `기술 문장` · `웹 확인 안 함`이 있다
- `git diff --name-only <기준 sha> HEAD -- plugins/`가 `decisions.md` 하나다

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
