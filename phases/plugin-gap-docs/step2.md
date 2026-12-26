# Step 2: review-leftovers

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-4, AC-7, AC-8
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · 「상세 설계」
- plugins/claude-harness/skills/sdd/references/review.md
- SECURITY.md

## 의도

- 채우는 수용 조건: AC-4, AC-7, AC-8. 리뷰에서 남은 일을 이슈로 만들지 않고, 위협 모델에 다시 볼 조건을 더한다

## 작업

- 아래 글자를 그대로 넣는다. 다른 줄은 고치지 않는다(R-4)
- 글자가 지금 파일과 안 맞거나 두 번 이상 나오면 고치지 않고 검증 세션에 알린다

### 1. `plugins/claude-harness/skills/sdd/references/review.md`

지금 글자:

```
수정 step을 만들지 않고, 후속 이슈로 할지는 사람이 정한다.
```

새 글자:

```
수정 step을 만들지 않고 한 줄씩 남긴다(트랙이면 지휘 보고 판정 재료의 「리뷰에서 안 고치고 남긴 일」, 혼자면 PR 본문 「리뷰 결과」). 언제 할지는 사람이 정한다.
```

### 2. `plugins/claude-harness/skills/sdd/references/review.md`

지금 글자:

```
/ 남은 지적은 후속 이슈로).
```

새 글자:

```
/ 남은 지적은 안 고치고 남긴다). 남기는 자리는 「결과」의 「원래 있던 문제」 줄과 같다.
```

### 3. `SECURITY.md`

지금 글자:

```
이름 검사는 새 길을 찾아도 고치지 않는다.
```

새 글자:

```
이름 검사는 새 길을 찾아도 고치지 않는다. 금지 목록의 낱말이 실제로 나간 일이 있으면 그때 다시 본다.
```

### 4. `.claude/harness.json` (검증 세션이 넘기기 전에 커밋한다)

- `review.docPaths`의 `"docs/hook-authoring.md",` 바로 아래에 `"SECURITY.md",`를 더한다. 사용자가 2026-12-26에 허락했다. 구현 세션은 고치지 않는다


- `tdd: false`. 사유: 이 레포는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh`가 종료 0이다(`.claude/harness.json`의 `verify.test`. `verify.typecheck`는 비어 있다). 검증 세션이 돌린다
- `grep -cF '후속 이슈' plugins/claude-harness/skills/sdd/references/review.md || true`의 출력이 `0`이다
- `grep -cF '리뷰에서 안 고치고 남긴 일' plugins/claude-harness/skills/sdd/references/review.md`의 출력이 `1`이다
- `grep -cF '고치지 않는다. 금지 목록의 낱말이 실제로 나간 일이 있으면 그때 다시 본다.' SECURITY.md`의 출력이 `1`이다
- `python3 -c "import json;print(json.load(open('.claude/harness.json'))['review']['docPaths'].count('SECURITY.md'))"`의 출력이 `1`이다
- 이 step의 구현 커밋에서 `git show --numstat --format= HEAD`의 둘째 열(지운 줄)이 `review.md` 2, `SECURITY.md` 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 위 `grep` · `git show`는 돌려도 된다
2. ARCHITECTURE 「불변 규칙」과 바뀐 줄을 대조한다
3. 결과는 검증 세션이 `phases/plugin-gap-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `.claude/harness.json`도 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 사람 이름 · 홈 경로 · 세션을 여는 도구의 이름을 글과 커밋에 쓰지 않는다
