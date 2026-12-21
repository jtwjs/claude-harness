# Step 15: fix-pre-pr-doc-test-2

## 읽어야 할 파일

- CLAUDE.md
- `plugins/claude-harness/skills/sdd/references/review.md` 「변경 종류」 · 「올리기 전 글 시험」 · 「새 세션 리뷰」 3번
- `phases/agt-new-agents/index.json` step 14의 `blocked_reason`

## 의도

- 「올리기 전 글 시험」 절을 review.md 전체로 다시 시험했고, 아래 넷이 남았다(지휘 결정 2026-12-21: 이 PR에서 고친다)
  1. 맞대기의 `DECIDED`: 지시문이 없을 때 「없음」을 이 절에 직접 적지 않았다
  2. 기준 브랜치: 이름을 정하는 법을 이 절이 정하지 않았다
  3. 「같은 지적」: 누가 맞추는지, 단계 이름이 바뀌면 무엇으로 맞추는지 없다
  4. 원격 없는 임시 레포와 `origin/<기준 브랜치>` 명령이 한 줄 안에서 부딪친다

## 작업

- `review.md` 「올리기 전 글 시험」 절만 고친다. 다른 절은 고치지 않는다
- 1: 「`DECIDED`는 「새 세션 리뷰」 3번과 같은 값이다. 지시문이 없거나 그 칸이 비었으면 「없음」이다」로 적는다
- 2: 기준 브랜치는 `bash "$(claude-harness root)/scripts/base-branch.sh"` 출력이다(exit 2면 사람에게 묻는다). 「변경 종류」 절과 같은 명령임을 적는다
- 3: 「같은 지적」은 이끄는 세션(나눔 모드면 검증 세션)이 앞 회와 이번 회의 표를 견줘 가른다. 단계 이름이 바뀌었으면 절차 글의 단계 번호로 맞춘다
- 4: 명령을 두 쪽으로 나눠 적는다
  - PR 레포 쪽(부르는 세션이 돌린다): 바뀐 파일 구하기 · 지운 줄 세기(`git diff --name-only` · `--numstat`, `origin/<기준 브랜치>...HEAD`)
  - 대상 쪽(test-reader가 따라 하는 곳): 원격 없는 임시 레포. 이 레포에서는 위 명령을 돌리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `git diff --name-only <기준 sha> HEAD -- plugins/`가 `review.md` 하나다
- 「올리기 전 글 시험」 절에 `base-branch.sh` · `단계 번호` · `「없음」` · `PR 레포 쪽` 글자가 있다
- 검증 세션의 마지막 시험 1회(review.md 전체 · 원격 있는 대상)에서 위 1~4가 다시 나오지 않는다. 새로 나오는 것은 통과 · 실패에 세지 않고 PR 「다음 후보」에 싣는다. 「명령을 안 돌려 diff를 못 봄」은 읽기 전용 결정(설계서 질문 5)의 대가라 세지 않는다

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
