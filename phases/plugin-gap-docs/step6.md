# Step 6: fix-reading-gaps

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-4, AC-5, AC-6, AC-9
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · 「상세 설계」
- plugins/claude-harness/templates/.claude/references/track-brief.md
- plugins/claude-harness/skills/sdd/references/implement.md
- plugins/claude-harness/skills/sdd/references/review.md
- plugins/claude-harness/skills/harness-init/SKILL.md
- plugins/claude-harness/skills/harness-doctor/SKILL.md

## 의도

- 채우는 수용 조건: AC-4, AC-5, AC-6, AC-9. PR 전 글 시험과 맞대기에서 나온 다섯 빈칸을 메운다

## 작업

- 아래 글자를 그대로 바꾼다. 다른 줄은 고치지 않는다(R-4)
- 글자가 지금 파일과 안 맞거나 두 번 이상 나오면 고치지 않고 검증 세션에 알린다

### 1. `plugins/claude-harness/templates/.claude/references/track-brief.md`

지금 글자:

```
지휘가 지휘 자리 문서에 적힌 방법을 옮긴다. 검증 세션은 닫을 때 자기가 연 구현 세션의 이름으로 대상을 찾고, 그 세션만 닫는다. 닫기 전에 안 올린 변경이 없는지 본다. 있으면 닫지 않고 구현 세션에 커밋하게 한다. 적힌 방법이 없으면
```

새 글자:

```
지휘가 지휘 자리 문서에 적힌 방법을 옮긴다. 닫기 전에 볼 것과 닫는 때는 `sdd`의 `references/implement.md` 「닫기」 줄에 있다. 적힌 방법이 없으면
```

### 2. `plugins/claude-harness/skills/sdd/references/implement.md`

지금 글자:

```
지시문 「닫는 방법」 칸이 「없음」이거나 그 칸이 없으면 닫지 않고
```

새 글자:

```
닫을 때는 자기가 연 구현 세션을 이름으로 찾아 그 세션만 닫는다. 닫기 전에 그 세션의 작업 폴더에서 `git status --short`를 본다. 구현 세션이 커밋하지 않은 변경이 있으면 닫지 않고, 구현 세션에 커밋하게 한 뒤 닫는다. push하지 않은 커밋은 브랜치에 남으니 닫기를 막지 않는다. 그런 커밋이 있으면 지휘 보고에 같이 적는다. 지시문 「닫는 방법」 칸이 「없음」이거나 그 칸이 없으면 닫지 않고
```

### 3. `plugins/claude-harness/skills/sdd/references/review.md`

지금 글자:

```
언제 할지는 사람이 정한다
```

새 글자:

```
할지, 한다면 언제 할지는 사람이 정한다
```

### 4. `plugins/claude-harness/skills/sdd/references/review.md`

지금 글자:

```
남기는 자리는 「결과」의 「원래 있던 문제」 줄과 같다.
```

새 글자:

```
남긴 지적은 「회차 기록」대로 PR 본문 「리뷰 결과」에 적는다. 트랙이면 지휘 보고 판정 재료의 「리뷰에서 안 고치고 남긴 일」에도 적는다.
```

### 5. `plugins/claude-harness/skills/harness-init/SKILL.md`

지금 글자:

```
지금 줄과 ⑧의 줄을 나란히 보여 주고 🙋 승인 뒤 바꾼다. 레포가 그 줄에 더한 말은 남긴다. 거절하면 그대로 두고 적지 않는다.
```

새 글자:

```
지금 줄과 바꾼 뒤의 줄을 나란히 보여 주고 🙋 승인 뒤 바꾼다. 바꾼 뒤의 줄은 ⑧의 줄이고, 레포가 더한 말이 있으면 그 끝에 그대로 붙인다. 거절하면 그대로 두고 `.claude/harness.json`에 거절을 적지 않는다.
```

### 6. `plugins/claude-harness/skills/harness-doctor/SKILL.md`

지금 글자:

```
「구조」 절에 적힌 파일 가운데 다른 파일을 불러오는 줄(import · source 등)이 있는 첫 파일을 대신 읽고,
```

새 글자:

```
「구조」 절에 적힌 차례대로 이 레포의 다른 파일을 불러오는 줄(import · source)이 있는 첫 파일을 찾아 대신 읽고(글롭과 폴더는 안의 파일을 이름 차례로 본다. 표준 라이브러리 import와 `bash x.sh`처럼 실행하는 줄은 세지 않는다),
```

- `tdd: false`. 사유: 이 레포는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh`가 종료 0이다. 검증 세션이 돌린다
- 위 새 글자가 파일마다 한 번씩 있고, 지금 글자는 새 글자에 품긴 것을 빼고 없다
- 이 step의 구현 커밋에서 `git show --numstat --format= HEAD`의 둘째 열(지운 줄)이 `review.md` 2, 나머지 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 위 `grep` · `git show`는 돌려도 된다
2. ARCHITECTURE 「불변 규칙」과 바뀐 줄을 대조한다
3. 결과는 검증 세션이 `phases/plugin-gap-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `.claude/harness.json`도 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 사람 이름 · 홈 경로 · 세션을 여는 도구의 이름을 글과 커밋에 쓰지 않는다
