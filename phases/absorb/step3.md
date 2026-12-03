# Step 3: material-scope-fix

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/absorb-2026-12-03/PRD.md` 「결정」 절 `absorb-scope`(대조 · 적용 범위가 정본이다)
- `docs/absorb-2026-12-03/FIELD-TEST.md` 「스킬 글에서 걸린 것」(이 step이 생긴 이유)
- `plugins/claude-harness/skills/absorb/SKILL.md` 14~31줄(고칠 줄과 자료를 읽는 2단계)

## 의도

- 채우는 수용 조건: AC-3(대조 · 적용 범위가 부른 폴더 안이다)을 지키면서, 사람이 넘긴 자료 파일은 읽게 한다.
- 이유: 「범위와 보고」 첫 줄 「읽고 고치는 곳은 부른 폴더 안 파일뿐이다」를 글자 그대로 따르면, 폴더 밖에 있는 자료 파일(예: 내려받은 스킬 · 다른 폴더의 강의 정리)도 열 수 없다. 그러면 `/absorb <폴더 밖 파일 경로>`가 2단계에서 멈춘다. 승인된 범위 결정(absorb-scope)은 자리 쪽 대조 · 적용 범위이고, 자료는 2단계에서 원문 전체를 읽는 입력이다.
- `tdd: false` 이유: 스킬 글 한 문장을 더한다. 새 테스트가 잡을 동작이 없다. 기존 `readme-index` · `plugin-paths` 검사가 틀을 본다.

## 작업

`plugins/claude-harness/skills/absorb/SKILL.md` 「범위와 보고」의 첫 항목(16줄) 끝에 문장 하나만 더한다.

- 지금 줄: `- 읽고 고치는 곳은 부른 폴더 안 파일뿐이다. 폴더 밖 파일(전역 CLAUDE.md · CLAUDE.md가 가져온 문서)과 폴더 밖을 가리키는 링크는 열지 않는다.`
- 더할 문장(그 줄 끝, 같은 항목 안): `사람이 넘긴 자료는 폴더 밖 파일이어도 읽는다. 자료는 고치지 않는다.`
- 같은 파일의 다른 줄은 고치지 않는다.

## Acceptance Criteria

- `grep -c '사람이 넘긴 자료는 폴더 밖 파일이어도 읽는다. 자료는 고치지 않는다.' plugins/claude-harness/skills/absorb/SKILL.md` → `1`
- `grep -c '^끝:' plugins/claude-harness/skills/absorb/SKILL.md` → `7`, `grep -o '\*\*[^*]*\*\*' plugins/claude-harness/skills/absorb/SKILL.md | sort -u` → `**원칙**` 하나
- `git diff --stat <넘겨받은 sha>` → `plugins/claude-harness/skills/absorb/SKILL.md` 한 파일, 1줄 바뀜
- `bash hooks/test.sh --since HEAD` 통과. 이 레포에는 typecheck · build가 없다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/absorb/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리나 세컨드브레인 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 추측하지 말고 멈추고 이유를 검증 세션에 보낸다.
