# Step 4: doc-trial-fixes-2

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/dispatch.md
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/sdd/references/reflect.md

## 의도

- 글 시험 2회차에서 다시 나온 빈틈 셋과 뜻이 갈리는 문장 하나를 고친다(정함: 지휘(트랙 추천 수용) · 2026-12-25 · 범위: 아래 네 자리)

## 작업

- 자리마다 「지금」 글자를 「새로」 글자로 바꾼다. 줄의 나머지는 그대로 둔다. 경로 앞의 `plugins/claude-harness/`는 줄였다
- 「지금」 글자가 파일에 정확히 1번 나오지 않으면 고치지 않고 검증 세션에 알린다
- 「까닭」은 설명이다. 파일에 옮기지 않는다

### 1. 보낼 말
자리: `skills/conductor/references/dispatch.md` 「도는 트랙을 멈추고 다시 열기」
지금: 끝내고 커밋한 뒤, 멈춘 자리와 다음 할 일을
새로: 끝내고 커밋한 뒤(판정이 실패하면 고치지 말고 그 step의 error_message에 한 줄을 적고 커밋한 뒤), 멈춘 자리와 다음 할 일을
까닭: 실패 때 할 일이 지휘만 읽는 줄에 있었다. 적는 자리는 `skills/sdd/references/implement.md` 「② IMPLEMENT」 5번에 이미 있는 것이다. 보낼 말이 백틱 안이라 칸 이름에 백틱을 붙이지 않는다.

### 2. 적는 곳
자리: 같은 절
지금:  급한 것으로 보인다. 상태판이 대기 표시를 받으면 같이 적는다
새로:  급한 것으로 보인다
까닭: 확인하는 법과 적는 법이 없다. 트랙 수 상한 PR에서 정하고 이 줄을 채운다.

### 3. 쓰이는 곳을 같은 step에
자리: `skills/sdd/references/plan.md:83`
지금: 찾은 글자와 곳 수를 step에 적고, 쓰이는 곳을 같은 step에 넣는다.
새로: 찾은 글자와 곳 수를 step에 적고, 쓰이는 곳을 같은 step에 넣는다(층이 달라도 나누지 않는다. 위 「범위 최소화」의 예외다).
까닭: 68줄의 「한 step은 한 레이어만」과 부딪쳤다.

### 4. 규칙 후보 줄
자리: `skills/sdd/references/reflect.md:46`
지금: 규칙 후보 줄에는 넣지 않는다.
새로: 못 잡는 것은 규칙 후보 줄에 넣지 않는다.
까닭: 규칙 후보를 아예 쓰지 말라는 말로도 읽혔다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 「새로」 글자가 자리마다 1번씩 나오고, `상태판이 대기 표시를`은 `plugins/`에서 0줄이다
- 바뀐 파일이 위 셋뿐이다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 다른 줄 다듬기 금지
- `.claude/rules/` · `CLAUDE.md` · 스택 규칙 · 장부 틀은 고치지 않는다
