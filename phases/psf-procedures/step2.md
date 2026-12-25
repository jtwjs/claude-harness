# Step 2: sdd-and-principle-docs

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/sdd/references/design.md
- plugins/claude-harness/skills/sdd/references/reflect.md
- plugins/claude-harness/docs/principles/explain-the-number.md
- plugins/claude-harness/skills/harness-gaps/SKILL.md
- docs/hook-authoring.md

## 의도

- 설계 · 계획 · 회고 · 원칙 글에 빠진 절차를 더하고, 없는 표를 가리키는 줄을 고친다

## 작업

- 아래 자리마다 적힌 새 글자를 줄째로 그대로 넣는다. `>` 는 인용 표시라 파일에 옮기지 않는다. 경로 앞의 `plugins/claude-harness/`는 줄였다(`docs/hook-authoring.md`만 레포의 `docs/`다)
- 「지금」 줄이 파일의 글자와 다르면 고치지 않고 검증 세션에 알린다
- 「까닭」 · 「같은 뜻의 줄」은 설명이다. 파일에 옮기지 않는다

### 9. 이름 · 경로를 바꾸기 전에 세기 (고침)
자리: `skills/sdd/references/plan.md:83`
지금: - **칸 이름을 바꾸면 그 이름을 적은 글도 한 step에**: 승인 칸 · 표 칸의 이름을 바꾸는 step은 그 이름을 따로 적은 글을 레포 전체에서 찾아 같은 step에 넣는다. 정본만 바꾸면 다른 글이 없는 칸을 가리킨다.
새로: - **이름이나 경로를 바꾸기 전에 쓰이는 곳부터 센다**: 칸(승인 칸 · 표 칸) · 파일 · 폴더 · 함수 · 설정 키의 이름이나 경로를 바꾸는 step은, 옛 글자가 쓰이는 곳을 레포 전체에서 grep으로 먼저 센다(쌓기만 하는 기록은 뺀다). 찾은 글자와 곳 수를 step에 적고, 쓰이는 곳을 같은 step에 넣는다. 정본만 바꾸면 다른 글과 코드가 없는 이름을 가리킨다. 곳이 많아 나눠야 하면 아래 「넓은 리팩터」를 따른다.

### 10. 새 이름은 사용자가 정한다 (더함)
자리: `skills/sdd/references/design.md` 「설계서 틀」, 「주제 이름은 ADR의 결정 제목과」 줄 바로 앞.
같은 뜻의 줄: 없음(찾은 글자: 「이름은 사용자」 · 「이름은 사람」 · 「이름을 사용자」 · 「이름을 사람」).
새 글자:
> - 새로 만드는 스킬 · 용어와 레포에 남는 새 폴더의 이름은 사용자가 정한다. 후보 둘이나 셋과 추천을 「9. 열린 질문」 표에 올린다. 작업 폴더 · 워크트리처럼 이름 규칙이 있는 것은 묻지 않는다

### 11. 세는 일을 맡길 때 (더함 둘)
자리 2: `docs/principles/explain-the-number.md:7`
지금 끝: 튜닝 안 된 쪽 · 잡음 · 너무 작아서 상관없는 부분.
새 끝: 튜닝 안 된 쪽 · 잡음 · 분류에서 빠진 것 · 너무 작아서 상관없는 부분.

### 12. 장치가 못 잡는 것 (고침 둘)
자리 1: `skills/harness-gaps/SKILL.md:64`, 「장치는 근거(커밋 · PR)의 실수에 돌려 실제로 실패하는 것만 친다.」 바로 뒤. 표의 열은 늘리지 않는다.
> `막는 장치` 칸에는 그 장치가 못 잡는 것도 한 구절로 적는다. 공개 레포에서 막는 훅 · 가드의 못 잡는 것은 꼴을 쓰지 않고 개수만 적는다.

자리 2: `skills/sdd/references/reflect.md:46`, 「갈래 판정은 그 절에만 있다.」 바로 뒤.
> 장치를 제안하면 그 장치가 못 잡는 것을 한 구절로 같이 적는다(공개 레포의 막는 훅 · 가드는 개수만).

「개수만」은 이 트랙의 금지와 `docs/hook-authoring.md:48`에 맞춘 것이다. 지시문 12번에는 없던 조건이고 넣기로 했다(정함: 지휘 · 2026-12-25). PR 본문에 지시문에 없던 것이라고 적는다.

### A. 없는 표를 가리키는 줄 (고침)
자리: `docs/hook-authoring.md:44`. 대조 표는 #241에서 생기고 #266에서 지워진 것으로 보인다(`git log -S'대조 표'`의 커밋 목록). `docs/`와 `plugins/claude-harness/`에 그 낱말은 이 줄뿐이다.
지금: - 지금 훅은 이 기준 전에 만들었다. 어긋난 칸은 대조 표에 있다
새로: - 이 기준 전에 만든 훅에는 기준과 어긋난 곳이 있을 수 있다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 새 글자가 자리마다 grep으로 1줄씩 나온다. `칸 이름을 바꾸면 그 이름을 적은 글도 한 step에`와 `어긋난 칸은 대조 표에 있다`는 0줄이다
- 바뀐 파일이 위 목록뿐이다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 다른 줄 다듬기 금지
- `.claude/rules/` · `CLAUDE.md` · 스택 규칙 · 장부 틀은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
