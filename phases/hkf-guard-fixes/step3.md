# Step 3: bash-hook-word-rule

`tdd: false`(사유: 이 레포는 테스트를 두지 않는다, ADR-072. 동작은 step 4의 장면으로 잠근다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-4
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-9 · R-10 · 「코드 지도」의 `block-dangerous-bash.sh` · 「상세 설계」의 「훅 기록의 까닭 코드」 · 「위험 명령 훅에서 빼는 것과 남기는 것」
- docs/hook-authoring.md
- .claude/rules/non-obvious-patterns.md: 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다」 줄 · 「머지 조건을 바꾸면 조건을 따로 적은 글도 같은 PR에서 고친다」 줄
- plugins/claude-harness/hooks/block-dangerous-bash.sh (고칠 파일. 「리뷰 체크 직접 올리기」 주석부터 머지 절 끝까지 읽는다)
- plugins/claude-harness/hooks/lib/rule_log.py (읽기만. 훅 기록 상세 칸에 쓸 수 있는 글자)

## 의도

- 채우는 수용 조건: AC-1(낱말 조건이 없다) · AC-2(스크립트 조건은 그대로) · AC-4의 뒤 문장(훅 기록의 상세가 리뷰 기록 까닭 코드)

## 작업

- 바꿀 파일은 `plugins/claude-harness/hooks/block-dangerous-bash.sh` 하나다
- 낱말 조건을 뺀다: 「리뷰 체크 직접 올리기」 절의 `if`에서 `{ … }` 묶음(gh 낱말 · 상태 주소 낱말 · 리뷰 체크 이름 세 줄)과 그 뒤 `||`를 지운다. 남는 조건은 스크립트 조건 하나다
- 스크립트 조건의 정규식은 글자를 바꾸지 않는다(R-2). 까닭 코드 `review-status-direct`도 그대로 둔다
- 절 머리 주석을 지금 뜻에 맞춘다: 이 절이 막는 것은 리뷰 상태 스크립트를 직접 부르는 명령이다. 리뷰 체크를 손으로 올린 것은 머지 가드가 리뷰 기록으로 거른다(하네스 레포 ADR-112)
- 막힘 글을 바꾼다. 세 가지가 들어가야 한다: 리뷰 상태 스크립트는 리뷰가 끝날 때 훅이 부르고 직접 부르지 않는다 · 리뷰 결과가 필요하면 PR 머리 커밋에서 새 맥락 리뷰어를 부른다(코드는 code-reviewer, 글은 design-reviewer) · 이 파일을 읽으려던 것이면 Read 도구로 읽는다
- 머지 절의 긴 주석(「# PR 머지 — 훅이 그 PR 을 한 번 읽어」로 시작하는 줄)의 조건 목록에 리뷰 기록 조건을 더한다. 그 줄에 「리뷰 기록」 낱말이 있어야 한다(장면 검사가 그 문단에서 조건마다 낱말을 찾는다). 지금 있는 조건 낱말(「규칙 파일 변경 0」 · 「Risk」 · 「사람이 볼 것」 · 「CI 체크 전부 통과」 · 「리뷰 체크」)은 지우지 않는다
- 까닭 코드: 판정기의 이유(`$why`)에 「리뷰 기록」이 있으면 까닭 코드 끝에 `-record`를 붙인다. 트랙 쪽 차단은 `pr-merge-report-record`, 확인 창은 `pr-merge-record`다. 없으면 지금 값 그대로다. 가르는 줄은 `$(...)` 밖에 둔다
- 머지 절의 갈래(통과 · text · fix · report · 확인 창)와 막힘 글은 바꾸지 않는다(R-9)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --name-only <넘김 sha>`가 `plugins/claude-harness/hooks/block-dangerous-bash.sh` 하나다
- `git diff --numstat <넘김 sha> -- plugins/claude-harness/hooks/block-dangerous-bash.sh`의 지운 줄 수가 12 이하다
- `verify.test`는 문법 검사뿐이다. 수용 조건의 동작은 step 4의 장면으로 검증 세션이 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조: R-2 · R-9 · R-10. 스크립트 조건의 정규식 줄이 넘김 sha와 글자까지 같은지 본다.
3. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. 이 파일의 다른 절(운영 DB · 검사 상한 · push · 그 밖의 막는 조건)은 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅이 이 step의 시험 명령을 막으면 다른 명령으로 돌려 하지 않는다. 시험 입력은 파일 안에서 만든다. 그래도 막히면 검증 세션에 알리고 멈춘다.
