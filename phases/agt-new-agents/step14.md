# Step 14: fix-pre-pr-doc-test

## 읽어야 할 파일

- CLAUDE.md
- `plugins/claude-harness/skills/sdd/references/review.md` 「변경 종류」 · 「올리기 전 글 시험」 · 「새 세션 리뷰」 3번(`DECIDED`)

## 의도

- 이 PR 자신에 「올리기 전 글 시험」을 돌렸다. `test-reader`가 그 절만 받아 원격 없는 임시 레포에서 따라 했고, 아래 빈칸을 짚었다. 그 절이 정할 몫만 고친다(절 밖에 이미 정한 것은 가리키기만 한다)
  1. 바뀐 파일을 구하는 diff 범위가 없다
  2. 바뀐 절차 글이 여럿이면 한 번에 부르는지 파일마다 부르는지 없다
  3. 원격 없는 임시 레포에 무엇을 넣는지 없다
  4. 「지적」이 무엇이고 「같은 지적」을 무엇으로 가르는지, 멈추면 누구에게 보고하는지 없다
  5. 「연 파일」의 `TARGET` 밖 경로를 셀 때 늘 밖에 있는 `PROCEDURE`를 빼는지 없다
  6. 맞대기의 `DECIDED`가 무엇인지 없다

## 작업

- `review.md` 「올리기 전 글 시험」 절만 고친다. 더하기 위주로, 다른 절은 고치지 않는다
- 바뀐 파일: `git diff --name-only origin/<기준 브랜치>...HEAD`로 구한다. `<기준 브랜치>`는 「변경 종류」 절과 같다
- 절차 글이 여럿이면 파일마다 한 번 부른다
- 임시 레포에는 그 절차 글이 다루는 파일의 가장 작은 꼴을 넣는다(예: 규칙 글 하나 · 에이전트 글 하나와 바꾼 커밋)
- 지적: 표의 「막힘」 행과, 「글이 정했어야 할 것」이 그 절차 글이 정할 일인 「추측한 곳」 행이다. 같은 지적은 같은 단계의 같은 빈칸이다. 두 번째도 같으면 멈추고 지휘에 보고한다. 지휘가 없으면 사용자에게 보고한다
- `TARGET` 밖 경로를 셀 때 `PROCEDURE` 경로는 뺀다
- 맞대기의 `DECIDED`는 「새 세션 리뷰」 3번의 `DECIDED`와 같은 값이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `git diff --name-only <기준 sha> HEAD -- plugins/`가 `review.md` 하나다
- 「올리기 전 글 시험」 절에 `--name-only` · `파일마다` · `PROCEDURE` · `같은 단계` 글자가 있다
- 검증 세션이 같은 시험(같은 대상 · `test-reader` 1회)을 다시 돌려, 1~6이 「막힘」이나 이 절이 정할 「추측한 곳」으로 다시 나오지 않는다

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
