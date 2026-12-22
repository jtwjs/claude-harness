# Step 4: clean-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-7
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 「쓴 원칙」 아홉 파일 · 지시문 낱말 세 파일
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 — 「쓴 원칙」 줄과 지시문 할 것 10이 고른 낱말을 뺀다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 「쓴 원칙」 줄을 지운다. 줄 전체가 그 문장이면 줄을 지우고, 다른 말과 섞였으면 그 문장만 지운다:
  - `plugins/claude-harness/skills/absorb/SKILL.md:97` · `plugins/claude-harness/skills/commit/SKILL.md:47`(「, 끝에 `쓴 원칙: …` 한 줄을 단다」 부분만) · `plugins/claude-harness/skills/conductor/references/session-end.md:68`(목록 6번, 뒤 번호를 당긴다) · `plugins/claude-harness/skills/how/SKILL.md:40`(「끝」 절의 그 문장만) · `plugins/claude-harness/skills/notion-writing/SKILL.md:97` · `plugins/claude-harness/skills/pr-write/SKILL.md:116`(문장만) · `plugins/claude-harness/skills/sdd/references/ship.md:25` · `plugins/claude-harness/skills/slack-writing/SKILL.md:191` · `plugins/claude-harness/skills/why/SKILL.md:66`
  - how 30행은 step 3이 이미 고쳤다. 남아 있으면 「`쓴 원칙:` 줄(…)」 부분을 지운다
  - sdd SKILL.md의 「**원칙**: 판단 전에 … INDEX.md를 보고, 쓰는 원칙은 원문을 읽는다」는 「쓴 원칙」 줄이 아니라 그대로 둔다
- 지시문 할 것 10이 고른 낱말(아래 AC 검색식이 찾는 낱말)을 빼고 작업 내용만 남긴다. 낱말은 이 파일에 글자로 적지 않는다. 자리와 새 글자:
  - `plugins/claude-harness/skills/absorb/SKILL.md:3` 설명 첫 괄호 → 새 글자 「(스킬 · 글 · 레포 · 정리본)」
  - `plugins/claude-harness/skills/absorb/SKILL.md:31` 「자료가 커서 한 번에 못 읽으면」 뒤 괄호 → 새 글자 「(레포 · 긴 글)」
  - `docs/absorb-log.md:12` 둘째 칸 → 새 글자 「외부 개념(후보 8개)」
  - `docs/absorb-log.md:11 · 12`: 두 행에 든 `docs/` 아래 폴더 경로(그 낱말의 영어가 든 경로, 레포에 없는 폴더)를 지운다. 경로를 감싼 괄호 · 「근거:」 말이 비면 그것도 지운다. 행의 다른 칸은 그대로
  - `plugins/claude-harness/skills/conductor/references/dispatch.md:48` 마지막 칸 → 새 글자 「글 · 정리본에서 사용자가 가져가기로 고른 것만」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `grep -rn '쓴 원칙' plugins/` 0줄
- `git grep -niP '\x{AC15}\x{C758}|\x{AC15}\x{C0AC}|l[e]cture' -- ':!docs/plans' ':!phases'` 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조 — docs/plans/wf-2026-12-22/ARCHITECTURE.md 「불변 규칙」.
3. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/plans/wf-2026-12-22/` · `evals/results/` · `docs/absorb-log.md`의 옛 이름)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 스크립트(`*.py` · `*.sh`) · 에이전트 글(`plugins/claude-harness/agents/*.md`) · 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 고치지 않는다(R-1 · R-2). 예외는 step 8의 `evals/trigger/run_trigger.py` 하나다. 고쳐야 하면 blocked로 멈춘다.
- 커밋에 사람 이름 · 개인 컴퓨터 실제 경로를 쓰지 않는다. 지시문이 고른 두 낱말(step 4가 빼는 낱말과 그 짝)도 쓰지 않는다(R-5).
