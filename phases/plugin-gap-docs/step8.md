# Step 8: hide-security-findings

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「상황별 동작」 · 「수용 조건」의 AC-4
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「상세 설계」
- plugins/claude-harness/skills/sdd/references/review.md: 97줄과 「회차 기록」 절

## 의도

- 채우는 수용 조건: AC-4. 규칙 감사에서 나온 빈틈을 고친다. 원래 있던 문제를 PR 본문에 남기라는 새 글에, 공개 레포의 보안 문제는 내용을 가린다는 조건이 없었다

## 작업

- 아래 글자를 그대로 바꾼다. 다른 줄은 고치지 않는다(R-4)
- 글자가 지금 파일과 안 맞거나 두 번 이상 나오면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/skills/sdd/references/review.md`

지금 글자:

```
혼자면 PR 본문 「리뷰 결과」). 할지, 한다면
```

새 글자:

```
혼자면 PR 본문 「리뷰 결과」). 공개 레포의 보안 문제면 PR 본문에는 내용 없이 개수만 쓰고, 원문은 「회차 기록」대로 원문 파일에 적는다. 할지, 한다면
```

- `tdd: false`. 사유: 이 레포는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh`가 종료 0이다. 검증 세션이 돌린다
- 새 글자가 한 번 있고 지금 글자는 0이다
- 이 step의 구현 커밋에서 `git show --numstat --format= HEAD`의 둘째 열(지운 줄)이 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 위 `grep` · `git show`는 돌려도 된다
2. ARCHITECTURE 「불변 규칙」과 바뀐 줄을 대조한다
3. 결과는 검증 세션이 `phases/plugin-gap-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `.claude/harness.json`도 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 사람 이름 · 홈 경로 · 세션을 여는 도구의 이름을 글과 커밋에 쓰지 않는다
