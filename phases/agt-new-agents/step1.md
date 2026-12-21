# Step 1: add-rule-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/agt-2026-12-21/PRD.md: 「무엇을」
- docs/plans/agt-2026-12-21/ARCHITECTURE.md: 「코드 지도」의 `.claude/rules/non-obvious-patterns.md`
- docs/plans/agt-2026-12-21/PRD.md: 「수용 조건」의 AC-11
- `.claude/rules/non-obvious-patterns.md` 전체(줄 꼴: `- **<한 문장 규칙>.** <까닭>. (<출처>)`)

## 의도

- 채우는 수용 조건: AC-11 — 지휘가 넘긴 규칙 후보 넷(사용자 Inbox 결정, AI 추천 수용, 2026-12-21)을 규칙 파일에 넣는다

## 작업

- `.claude/rules/non-obvious-patterns.md`에만 쓴다. 다른 규칙 파일은 고치지 않는다
- 새 줄 셋을 파일 끝에 더한다. 글의 꼴은 그 파일의 다른 줄(굵은 한 문장 → 까닭 → 괄호 출처)에 맞춰 다듬어도 되고, 뜻은 바꾸지 않는다
  1. 확장자로 글 · 코드를 가를 때는 이중 확장자(`.md.tmpl` 대 `.yaml.tmpl`)를 본다. 마지막 확장자만 보면 코드 틀이 기록으로 분류돼 리뷰 없이 머지된다. (#295 리뷰 1회차 🟡)
  2. 리뷰어 정의를 바꾸는 PR은 세션이 부르는 설치본 리뷰어로 리뷰된다. 새 정의로 리뷰하려면 플러그인 폴더를 붙여 따로 돌린다. (#295)
  3. 리뷰 설정을 기준 브랜치에서 읽는 레포에서, 리뷰를 켜는 PR 자신은 리뷰가 불리지 않는다. (#295)
- 있는 줄 「**개발 쪽 파일을 옮기거나 지우면 플러그인 글에서도 옛 경로를 찾는다.**」의 끝(출처 괄호 앞)에 한 문장을 붙인다: 옛 낱말을 찾을 때는 영어 설명(frontmatter `description`)도 같이 찾는다. 출처 괄호에 `#295 리뷰 2회차`를 더한다
- 이 넷 밖의 규칙 줄은 더하거나 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `grep -c 'md.tmpl' .claude/rules/non-obvious-patterns.md` ≥ 1
- `grep -c '설치본 리뷰어' .claude/rules/non-obvious-patterns.md` ≥ 1
- `grep -c '리뷰를 켜는 PR' .claude/rules/non-obvious-patterns.md` ≥ 1
- `grep -n '개발 쪽 파일을 옮기거나 지우면' .claude/rules/non-obvious-patterns.md`의 그 줄에 `description` 글자가 있다
- `git diff --numstat origin/main -- .claude/rules/non-obvious-patterns.md`의 지운 줄 수(둘째 열)가 1 이하다(붙인 줄 하나만 바뀐다)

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
