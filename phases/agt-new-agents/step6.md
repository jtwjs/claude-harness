# Step 6: add-design-reviewer-compare

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/agt-2026-12-21/PRD.md: 「무엇을」
- docs/plans/agt-2026-12-21/PRD.md: 「수용 조건」의 AC-3 · AC-4 · AC-9 · 「키워드」의 「맞대기」
- docs/plans/agt-2026-12-21/ARCHITECTURE.md: 「불변 규칙」의 R-4 · 「상세 설계」의 design-reviewer 맞대기 줄
- docs/plans/agt-2026-12-21/ADR.md: D4 agt-design-reviewer-compare
- `plugins/claude-harness/agents/design-reviewer.md` 전체
- `plugins/claude-harness/hooks/lib/review_status.py:285-297`(결과 줄이 없으면 글 쪽은 아무 일도 안 하는 곳 — 읽기만)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-9의 대상 글을 만든다

## 작업

- `plugins/claude-harness/agents/design-reviewer.md`만 고친다
- 기존 세 모드(확정 전 · 세 장 뒤 · 글 리뷰)의 글은 고치지 않는다(R-4). 더하기만 한다. 첫 줄 역할 문장과 「입력」 표의 `MODE` 칸은 넷째 모드를 넣으려고 고친다
- `MODE` 값에 `맞대기`를 더한다. 입력 값: `OLD`(옛 글 파일 목록, 또는 `<ref>:<경로>` 꼴) · `NEW`(새 글 파일 목록) · `DECIDED`
- 새 절 `## 맞대기`를 `## 글 리뷰` 뒤, `## 공통` 앞에 둔다
  1. `OLD`를 줄마다 읽고, 줄마다 `NEW` 안에서 같은 뜻의 줄을 찾는다. 다른 파일로 옮겼으면 빠진 것이 아니다
  2. 물음은 하나다: 빠지거나 바뀐 뜻(조건 · 예외 · 숫자 · 범위)이 있나. 말만 다르고 뜻이 같으면 내지 않는다
  3. 옮긴 줄을 받은 파일의 `paths:`가 옛 자리보다 좁으면 「실리는 곳이 좁아짐」으로 낸다
  4. `NEW`에 없는 파일로 옮긴 것 같으면 「확인 필요: 옮긴 곳 못 찾음」으로 낸다
  - 출력: `| 옛 글 파일:줄 | 옛 글 | 새 글 자리 | 무엇이 빠졌나 · 바뀌었나 |`. 낼 것이 없으면 「없음」
- `## 공통`의 「이 두 모드에서는 `REVIEW-RESULT` 줄을 쓰지 않는다」가 맞대기에도 걸리게 고친다(확정 전 · 세 장 뒤 · 맞대기). 결과 줄을 쓰지 않아야 끝 훅이 체크를 건드리지 않는다
- frontmatter `description`(영어)에 넷째 쓰임을 한 구절 더한다: 규칙 글을 줄이거나 옮긴 PR을 올리기 전에 옛 글 · 새 글의 뜻을 견준다. 늘 실리는 글이라 짧게 쓴다
- 「하지 않는 것」의 지시를 따르지 않는 자료 목록에 옛 글 · 새 글을 더한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `grep -c '^## 맞대기' plugins/claude-harness/agents/design-reviewer.md` = 1
- `git diff --numstat origin/main -- plugins/claude-harness/agents/design-reviewer.md`의 둘째 열(지운 줄)이 6 이하다(역할 문장 · MODE 칸 · description · 공통 줄 · 하지 않는 것 줄만 바뀐다)
- `grep -c '확정 전' plugins/claude-harness/agents/design-reviewer.md` · `grep -c '세 장 뒤'` · `grep -c '글 리뷰'`가 origin/main과 같거나 크다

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
