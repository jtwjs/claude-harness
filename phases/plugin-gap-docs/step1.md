# Step 1: track-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-1, AC-2, AC-9, AC-10
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · 「상세 설계」
- plugins/claude-harness/templates/.claude/references/track-brief.md
- plugins/claude-harness/skills/sdd/references/implement.md
- plugins/claude-harness/docs/track-common.md

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-9, AC-10. 검증 세션이 구현 세션을 닫는 방법과, 끝난 작업 폴더를 어떻게 할지를 글에서 찾게 한다

## 작업

- 아래 글자를 그대로 넣는다. 다른 줄은 고치지 않는다(R-4)
- 글자가 지금 파일과 안 맞거나 두 번 이상 나오면 고치지 않고 검증 세션에 알린다

### 1. `plugins/claude-harness/templates/.claude/references/track-brief.md`

넣을 자리: 「effort」로 시작하는 표 줄 바로 아래

새 줄:

```
| 닫는 방법 | <세션 이름으로 구현 세션을 찾아 닫는 방법>. 지휘가 지휘 자리 문서에 적힌 방법을 옮긴다. 검증 세션은 닫을 때 자기가 연 구현 세션의 이름으로 대상을 찾고, 그 세션만 닫는다. 닫기 전에 안 올린 변경이 없는지 본다. 있으면 닫지 않고 구현 세션에 커밋하게 한다. 적힌 방법이 없으면 「없음」, 나눔 모드가 아니면 「해당 없음: 구현 세션을 열지 않는다」 |
```

### 2. `plugins/claude-harness/skills/sdd/references/implement.md`

지금 글자:

```
닫는 방법이 지시문에 없으면 닫지 않고
```

새 글자:

```
지시문 「닫는 방법」 칸이 「없음」이거나 그 칸이 없으면 닫지 않고
```

### 3. `plugins/claude-harness/docs/track-common.md`

넣을 자리: 「- 위 조건을 하나라도 못 채운 PR은」으로 시작하는 줄 바로 아래

새 줄:

```
- 작업이 끝나도 작업 폴더와 브랜치를 지우지 않고 그대로 둔다. 지휘가 치운다. 트랙 브랜치로 합친 phase 워크트리만 검증 세션이 지운다(`${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md` 「치우는 법」)
```


- `tdd: false`. 사유: 이 레포는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh`가 종료 0이다(`.claude/harness.json`의 `verify.test`. `verify.typecheck`는 비어 있다). 검증 세션이 돌린다
- `grep -c '^| 닫는 방법 |' plugins/claude-harness/templates/.claude/references/track-brief.md`의 출력이 `1`이다
- `grep -cF '칸이 「없음」이거나 그 칸이 없으면 닫지 않고' plugins/claude-harness/skills/sdd/references/implement.md`의 출력이 `1`이다
- `grep -cF '작업 폴더와 브랜치를 지우지 않고 그대로 둔다' plugins/claude-harness/docs/track-common.md`의 출력이 `1`이다
- 이 step의 구현 커밋에서 `git show --numstat --format= HEAD`의 둘째 열(지운 줄)이 `implement.md` 1, 나머지 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 위 `grep` · `git show`는 돌려도 된다
2. ARCHITECTURE 「불변 규칙」과 바뀐 줄을 대조한다
3. 결과는 검증 세션이 `phases/plugin-gap-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `.claude/harness.json`도 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 사람 이름 · 홈 경로 · 세션을 여는 도구의 이름을 글과 커밋에 쓰지 않는다
