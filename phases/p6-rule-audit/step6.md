# Step 6: fix-empty-audit

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3 (제목을 grep으로 찾아 그 줄만 연다)
- plugins/claude-harness/agents/rule-auditor.md: 「입력」의 첫 문장과 「출력」 2(낼 것이 없으면 「없음」 한 줄)
- plugins/claude-harness/skills/harness-gaps/SKILL.md: 「8. 규칙 후보 모으기」의 「때.」 문단
- plugins/claude-harness/skills/conductor/references/decisions.md: 「규칙 전체 감사」 묶음

## 의도

- 채우는 수용 조건: AC-9 — 감사가 낼 것이 없어 「없음」으로 끝난 것과 감사를 못 한 것을 가른다(R-3). 다시 시험에서 나온 막힘 하나다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

바꿀 곳은 셋이다. 적힌 글자만 바꾸고 그 줄의 다른 글자는 그대로 둔다. 지금 글자가 파일과 다르면 고치지 않고 다른 곳을 끝 메시지에 적고 멈춘다.

1. `plugins/claude-harness/skills/harness-gaps/SKILL.md` 「때.」 문단
   - 지금: `감사가 표 없이 끝나면 「감사 못 함: <이유>」 한 줄을 내고 후보만 묻는다.`
   - 새 글: `감사가 「없음」 한 줄로 끝나면 낼 것이 없다는 결과다. 「감사: 없음」이라고 알리고 표 아래 줄이 있으면 같이 보인다. 감사가 표도 「없음」도 없이 끝나면(빈 출력 · 오류 · 값이 빠져 멈춤) 「감사 못 함: <감사가 낸 글이나 오류의 첫 줄>」 한 줄을 내고 후보만 묻는다.`
2. `plugins/claude-harness/skills/conductor/references/decisions.md` 「규칙 전체 감사」 묶음
   - 지금: `감사가 표 없이 끝나면 다시 부르지 않고 「감사 못 함: <이유>」 한 줄을 알린다.`
   - 새 글: `감사가 「없음」 한 줄로 끝나면 낼 것이 없다는 결과다. 「감사: 없음」이라고 알리고 표 아래 줄이 있으면 같이 보인다. 감사가 표도 「없음」도 없이 끝나면(빈 출력 · 오류 · 값이 빠져 멈춤) 다시 부르지 않고 「감사 못 함: <감사가 낸 글이나 오류의 첫 줄>」 한 줄을 알린다.`
3. 같은 묶음의 `REPO` 줄
   - 지금: ``그 밖의 꼴(공통 폴더 이름이 `.git`이 아님)이면 「없음」으로 넘긴다``
   - 새 글: ``그 밖의 꼴이면 「없음」으로 넘긴다. 가르는 법: `git -C <대상 레포> rev-parse --path-format=absolute --git-common-dir`의 출력이 `/.git`으로 끝나지 않으면 그 밖의 꼴이다``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -rn '표 없이 끝나면' plugins/ | wc -l` 이 0이다
- `grep -c '감사: 없음' plugins/claude-harness/skills/harness-gaps/SKILL.md` 와 `grep -c '감사: 없음' plugins/claude-harness/skills/conductor/references/decisions.md` 가 각각 1이다
- `git diff --numstat` 이 두 파일에서 더한 줄과 지운 줄이 같다(줄만 바꾼다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 세 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
