# Step 1: split-sdd-docs

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-7
- plugins/claude-harness/skills/sdd/references/review.md · implement.md(통째로)

## 의도

- 채우는 수용 조건: AC-14. 읽는 때가 다른 절을 다른 파일로 옮기고, 가리키는 줄을 모두 새 자리로 돌린다

## 작업

문장은 바꾸지 않는다. 옮긴 절은 글자 그대로이고, 아래 「고침」에 적힌 글자만 바뀐다. 스크립트로 옮겨도 된다. 지금 글자가 그 파일에 없거나 두 번 나오면 고치지 않고 알린다. 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다.

### 1. 절 옮기기

폴더는 `plugins/claude-harness/skills/sdd/references/`다. 절은 `## ` 제목 줄부터 다음 `## ` 제목 앞까지다. 옛 파일에서는 지운다. 새 파일은 머리 글 뒤에 절을 적힌 차례로 두고, 절 사이는 빈 줄 하나, 파일 끝은 줄바꿈 하나다. 옛 파일의 끝도 줄바꿈 하나다.

**`rule-judgment.md`**: `review.md`에서 `## 규칙 판정` · `## 다시 판정`를 옮긴다. 머리 글:

````text
# 규칙 판정 · 다시 판정

`sdd`가 계획 승인 앞, 마지막 구현 step 뒤, 리뷰 단계의 마지막에 이 글대로 한다.
````

**`doc-trial.md`**: `review.md`에서 `## 올리기 전 글 시험`를 옮긴다. 머리 글:

````text
# 글 시험

언제 이 시험을 도는지는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 머리에 있다.
````

**`split-mode.md`**: `implement.md`에서 `## 나눔 모드 차례와 테스트 실행` · `## 병렬 갈래 (나눔 모드)` · `## 구현 세션 열기 (나눔 모드)`를 옮긴다. 머리 글:

````text
# 나눔 모드 — 차례 · 병렬 갈래 · 구현 세션 열기

나눔 모드의 검증 세션은 `sdd` ② IMPLEMENT에 들어갈 때, 구현 세션은 시작할 때 읽는다. step 순서는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md`에 있다.
````

### 2. 고침

옮긴 뒤의 파일에서 고친다. 앞뒤의 다른 글자는 바꾸지 않는다.

**고침 1: `plugins/claude-harness/skills/sdd/references/rule-judgment.md`**

지금 글자

````text
규칙에 없는 문제는 아래 리뷰가 본다
````

새 글자

````text
규칙에 없는 문제는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md`의 리뷰가 본다
````

**고침 2: `plugins/claude-harness/skills/sdd/references/rule-judgment.md`**

지금 글자

````text
꼴은 아래 「회차 기록」이고
````

새 글자

````text
꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」이고
````

**고침 3: `plugins/claude-harness/skills/sdd/references/rule-judgment.md`**

지금 글자

````text
번호가 없으면 「회차 기록」대로 매기고
````

새 글자

````text
번호가 없으면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」대로 매기고
````

**고침 4: `plugins/claude-harness/skills/sdd/references/doc-trial.md`**

지금 글자

````text
「변경 종류」 절과 같은 명령이다
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「변경 종류」 절과 같은 명령이다
````

**고침 5: `plugins/claude-harness/skills/sdd/references/doc-trial.md`**

지금 글자

````text
`DECIDED`는 「새 세션 리뷰」 3번의
````

새 글자

````text
`DECIDED`는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「새 세션 리뷰」 3번의
````

**고침 6: `plugins/claude-harness/skills/sdd/references/split-mode.md`**

지금 글자

````text
(이 파일 「② IMPLEMENT」의 넘김
````

새 글자

````text
(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」의 넘김
````

**고침 7: `plugins/claude-harness/skills/sdd/references/review.md`**

지금 글자

````text
「규칙 판정」은 계획 승인 앞에서도 읽는다.
````

새 글자

````text
「규칙 판정」과 「다시 판정」은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md`에 있고, 같이 읽는다. 기록(`docs/plans/` · `phases/`) 밖의 마크다운(`.md` · `.md.tmpl`)이 하나라도 바뀌었으면 PR을 올리기 전에 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md`를 읽고 글 시험을 돈다.
````

**고침 8: `plugins/claude-harness/skills/sdd/references/review.md`**

지금 글자

````text
통과 시 「다시 판정」을 보고
````

새 글자

````text
통과 시 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md` 「다시 판정」을 보고
````

**고침 9: `plugins/claude-harness/skills/sdd/references/review.md`**

지금 글자

````text
규칙 글(「올리기 전 글 시험」 「경로 묶음」의
````

새 글자

````text
규칙 글(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md` 「올리기 전 글 시험」 「경로 묶음」의
````

**고침 10: `plugins/claude-harness/skills/sdd/references/implement.md`**

지금 글자

````text
# ② IMPLEMENT — 나눔 모드 · 구현 세션 열기 · step 순서
````

새 글자

````text
# ② IMPLEMENT — step 순서
````

**고침 11: `plugins/claude-harness/skills/sdd/references/implement.md`**

지금 글자

````text
나눔 모드 구현 세션은 시작할 때 읽는다.
````

새 글자

````text
나눔 모드 구현 세션은 시작할 때 읽는다. 나눔 모드면 두 세션 모두 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md`도 같이 읽는다. 차례 · 테스트 실행 · 병렬 갈래 · 구현 세션 열고 닫기가 거기 있다.
````

**고침 12: `plugins/claude-harness/skills/sdd/references/implement.md`**

지금 글자

````text
(첫 step이면 「구현 세션 열기」 뒤)
````

새 글자

````text
(첫 step이면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md` 「구현 세션 열기」 뒤)
````

**고침 13: `plugins/claude-harness/skills/sdd/references/implement.md`**

지금 글자

````text
(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「규칙 판정」)
````

새 글자

````text
(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md` 「규칙 판정」)
````

**고침 14: `plugins/claude-harness/skills/sdd/references/implement.md`**

지금 글자

````text
어김을 고친 뒤의 다시 판정도 그 절을 따른다
````

새 글자

````text
어김을 고친 뒤의 다시 판정도 그 글을 따른다
````

**고침 15: `plugins/claude-harness/skills/sdd/references/plan.md`**

지금 글자

````text
규칙 글은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「올리기 전 글 시험」
````

새 글자

````text
규칙 글은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md` 「올리기 전 글 시험」
````

**고침 16: `plugins/claude-harness/skills/sdd/references/plan.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「규칙 판정」이 정본이다
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md` 「규칙 판정」이 정본이다
````

**고침 17: `plugins/claude-harness/skills/sdd/references/plan.md`**

지금 글자

````text
이해한 바 세 줄. 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」 3번이다.
````

새 글자

````text
이해한 바 세 줄: `이해한 것: …` · `범위 밖으로 본 것: …` · `확인할 점: … 또는 없음`. 「확인할 점」에는 추천을 같이 적는다.
````

**고침 18: `plugins/claude-harness/skills/sdd/references/interview.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「규칙 판정」의 구현 명령
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md` 「규칙 판정」의 구현 명령
````

**고침 19: `plugins/claude-harness/skills/sdd/references/interview.md`**

지금 글자

````text
이어서 같은 글의 「새 세션 리뷰」 절대로
````

새 글자

````text
이어서 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「새 세션 리뷰」 절대로
````

**고침 20: `plugins/claude-harness/skills/sdd/references/reflect.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「올리기 전 글 시험」과 같다
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md` 「올리기 전 글 시험」과 같다
````

**고침 21: `plugins/claude-harness/skills/sdd/SKILL.md`**

지금 글자

````text
구현 세션 열기는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md`에 있다
````

새 글자

````text
구현 세션 열기는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md`에 있다
````

**고침 22: `plugins/claude-harness/skills/sdd/SKILL.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md`를 읽고 그 순서대로 돈다(「구현 세션 열기」 · 「병렬 갈래」 · 「② IMPLEMENT」). 나눔 모드 구현 세션은 시작할 때 읽는다. 그 파일 「② IMPLEMENT」 절
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md`를 읽고, 나눔 모드면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md`(「구현 세션 열기」 · 「병렬 갈래」)도 읽는다. 나눔 모드 구현 세션은 시작할 때 둘 다 읽는다. 앞 파일의 「② IMPLEMENT」 절
````

**고침 23: `plugins/claude-harness/skills/sdd/SKILL.md`**

지금 글자

````text
그 순서대로 돈다: 규칙 판정(구현)(어김을
````

새 글자

````text
그 순서대로 돈다: 규칙 판정(구현)(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md`. 어김을
````

**고침 24: `plugins/claude-harness/skills/sdd/scripts/judge_call.py`**

지금 글자

````text
references/review.md 「규칙 판정」
````

새 글자

````text
references/rule-judgment.md 「규칙 판정」
````

**고침 25: `plugins/claude-harness/skills/conductor/references/decisions.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「올리기 전 글 시험」과 같다
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md` 「올리기 전 글 시험」과 같다
````

**고침 26: `plugins/claude-harness/skills/conductor/references/doorbell.md`**

지금 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「닫기」
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md` 「닫기」
````

**고침 27: `plugins/claude-harness/templates/.claude/references/track-brief.md`**

지금 글자

````text
`references/implement.md` 「닫기」
````

새 글자

````text
`references/split-mode.md` 「닫기」
````

**고침 28: `plugins/claude-harness/skills/conductor/references/dispatch.md`**

지금 글자

````text
검증 세션이 `sdd` 「구현 세션 열기」로 연다
````

새 글자

````text
검증 세션이 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md` 「구현 세션 열기」로 연다
````

**고침 29: `plugins/claude-harness/skills/conductor/references/dispatch.md`**

지금 글자

````text
`sdd` 나눔 모드 「병렬 갈래」
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md` 「병렬 갈래」
````

**고침 30: `plugins/claude-harness/skills/conductor/references/seat.md`**

지금 글자

````text
`sdd` 나눔 모드 「병렬 갈래」
````

새 글자

````text
`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md` 「병렬 갈래」
````

**고침 31: `plugins/claude-harness/templates/.claude/references/tracks.md`**

지금 글자

````text
`sdd` 나눔 모드 「병렬 갈래」
````

새 글자

````text
`sdd`의 `references/split-mode.md` 「병렬 갈래」
````

가리키는 줄은 「규칙 판정」 · 「다시 판정」 · 「글 시험」 · 「경로 묶음」 · 「병렬 갈래」 · 「구현 세션 열기」 · 「나눔 모드 차례」 · 「닫기」 · 「이해한 바」 · `review.md` · `implement.md`를 레포 전체에서 찾았다(설계 기록 · 흡수 기록 · ADR은 뺌). 파일 이름 없이 부르는 줄은 `sdd/SKILL.md`를 읽지 않은 세션이 닿는 네 곳(지휘 글 셋 · 트랙 표 틀)만 새 자리를 적는다. `docs/track-common.md` · `plan.md` · `ship.md` · `body-template.md`의 줄은 `sdd`를 연 세션이 읽어 그대로 둔다. 위에 없는데 옛 자리를 가리키는 줄이 보이면 고치지 않고 알린다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 바뀐 파일이 16개다(새 파일 셋 포함)
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 기준 브랜치의 옛 글에 위 옮기기와 고침을 적용한 결과를 따로 만들어, 바뀐 파일과 글자까지 견준다
2. 결과는 검증 세션이 `phases/pff-split/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md` · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**` · `CLAUDE.md.tmpl`)은 고치지 않는다
