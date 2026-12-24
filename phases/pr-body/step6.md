# Step 6: fill-gaps-found-by-doc-test

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/pr-body-2026-12-25/PRD.md: 「수용 조건」의 AC-3, AC-6, AC-14
- plugins/claude-harness/skills/pr-write/SKILL.md 5단계의 첫 문단(「레포에 `.github/PULL_REQUEST_TEMPLATE.md`가 있으면」으로 시작하는 줄)
- plugins/claude-harness/skills/pr-write/references/body-template.md 의 「사람이 볼 것」 둘째 주석과 「변경 사항」의 「그 바뀐 줄은 코드 블록」 줄

## 의도

- 올리기 전 글 시험(새 맥락 에이전트가 글만 보고 따라 함)에서, 이 작업이 새로 쓴 줄이 정하지 않아 추측한 곳 셋을 메운다. 원래 있던 빈칸은 고치지 않는다(PR 글에 다음 후보로 적는다)

## 작업

고칠 파일은 둘이다. 아래 세 곳 말고는 한 글자도 고치지 않는다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

### 1. `plugins/claude-harness/skills/pr-write/SKILL.md` 5단계 첫 문단

틀의 「사람이 볼 것」이 이미 첫 섹션 바로 아래에 있을 때, 더하는 칸이 그 앞인지 뒤인지가 없다. 한 문장을 끼운다.

- 지금: `틀에 없는 것을 첫 섹션 아래에 이 순서로 추가한다 — 사람이 만든 PR과 모양이 같아야`
- 새: `틀에 없는 것을 첫 섹션 아래에 이 순서로 추가한다. 틀의 「사람이 볼 것」이 첫 섹션 바로 아래에 있으면 그 절 아래에 추가한다 — 사람이 만든 PR과 모양이 같아야`

### 2. `plugins/claude-harness/skills/pr-write/references/body-template.md` 「사람이 볼 것」 둘째 주석

`<번호>`가 무엇의 번호인지가 없다. 그 주석의 마지막 줄 앞머리만 바꾼다.

- 지금: `지적의 자세한 글은 아래 접힌 「리뷰 결과」에 있다.`
- 새: `<번호>는 아래 접힌 「리뷰 결과」 표의 번호다. 지적의 자세한 글도 거기에 있다.`

### 3. 같은 파일 「변경 사항」의 「그 바뀐 줄은 코드 블록」 줄

바뀐 줄을 어떻게 뽑는지가 없다. 그 줄의 첫 문장만 바꾼다. 뒤의 두 문장(「코드 블록 없이 넣으면 …」 · 「싣지 않는 PR에는 …」)은 그대로 둔다.

- 지금: ``- 그 바뀐 줄은 코드 블록(```` ```diff ````)에 넣는다.``
- 새: ``- 그 바뀐 줄은 둘레 줄 없이 뽑아(`git diff -U0`) 코드 블록(```` ```diff ````)에 넣는다. 블록 안의 줄은 모두 `+` · `-` · `@@`로 시작한다.``

새 글에 「규칙 후보」 네 글자를 쓰지 않는다(step 1과 같은 까닭).

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다
- `git diff --numstat <step 시작 sha>`가 `pr-write/SKILL.md` 더한 줄 1 · 지운 줄 1, `body-template.md` 더한 줄 2 · 지운 줄 2다
- 세 곳의 새 글자가 위와 같다
- 채우지 않은 틀을 가드 함수에 넣은 결과가 step 1 판정 때와 같다(남은 항목 1 · Risk 머리 줄 못 찾음 · 규칙 후보 0줄) — 검증 세션이 판정한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pr-body-2026-12-25/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pr-body/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 금지: 머지 가드와 머지 뒤 점검 스크립트(`plugins/claude-harness/hooks/` · `plugins/claude-harness/skills/conductor/scripts/`)를 고치지 않는다. 깔아 주는 PR 틀 · `harness-init` · `reflect.md`를 고치지 않는다
