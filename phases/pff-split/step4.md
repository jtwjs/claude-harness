# Step 4: rule-judgment-base-branch

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-15
- plugins/claude-harness/skills/sdd/references/rule-judgment.md

## 의도

- 채우는 수용 조건: AC-15의 「새 맥락이 옮긴 글을 찾아간다」. 글 리뷰 지적 e631ec3-1을 고친다. 절을 옮기면서 `<기준 브랜치>`의 뜻풀이가 `review.md`에만 남았다

## 작업

`plugins/claude-harness/skills/sdd/references/rule-judgment.md` 「규칙 판정」 2번의 명령 블록을 닫는 줄(앞에 빈칸 셋이 있는 ```` ``` ````)과 「3. 판정은 작업을 막지 않는다」 사이는 지금 빈 줄 하나다. 그 자리를 아래 세 줄(빈 줄 · 글 · 빈 줄)로 바꾼다. 글은 `review.md` 「변경 종류」의 뜻풀이와 같은 글자다. 다른 글자는 바꾸지 않는다.

````text

   `<기준 브랜치>`는 `bash "$(claude-harness root)/scripts/base-branch.sh"` 출력이다(exit 2면 사람에게 묻는다).

````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`이 그 파일 하나에 2줄 더함 · 0줄 지움
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 더한 글자가 위와 같은지 견준다
2. 결과는 검증 세션이 `phases/pff-split/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md` · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**` · `CLAUDE.md.tmpl`)은 고치지 않는다
