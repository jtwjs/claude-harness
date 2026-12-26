# Step 2: load-smells-by-path

이 step은 규칙 틀을 고친다. 사용자가 자리 1의 한 줄을 허락했다(2026-12-26, AI 추천 수용).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ADR.md: 냄새 목록을 싣는 때
- plugins/claude-harness/templates/.claude/rules/code-smells.md
- plugins/claude-harness/skills/harness-init/SKILL.md

## 의도

- 채우는 수용 조건: AC-15 · AC-16. 글만 고치는 세션에는 냄새 목록을 싣지 않는다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: `plugins/claude-harness/templates/.claude/rules/code-smells.md` 머리

`checked:` 줄 바로 앞에 한 줄을 더한다. 목록의 글과 `checked`의 날짜는 고치지 않는다.

```text
paths: ["**/*.kt", "**/*.kts", "**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.py"]
```

### 자리 2: `plugins/claude-harness/skills/harness-init/SKILL.md` 「기본 13」의 규칙 여덟

- 지금: `` `code-smells.md`(구조 냄새 목록. 늘 실린다) ``
- 바꾼 뒤: `` `code-smells.md`(구조 냄새 목록. 코드 파일을 열 때 실린다) ``

### 자리 3: 같은 파일, 「`rules/`는 `paths:` frontmatter를 반드시 단다」 줄

- 지금: `` (`non-obvious-patterns.md` · `every-change.md` · `code-smells.md`만 예외 — 상시) ``
- 바꾼 뒤: `` (`non-obvious-patterns.md` · `every-change.md`만 예외 — 상시) ``

「늘 실」 · 「상시」 · `code-smells`로 레포 전체에서 찾은 결과, 이 목록이 늘 실린다고 말하는 줄은 위 둘뿐이다. `rule_lay.py`의 `ALWAYS`는 늘 까는 파일이라는 뜻이라 두고, `doctor.py`의 예외는 업그레이드 전 레포에 필요해서 둔다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 세 자리의 새 글자가 그대로 있다
- 냄새 목록의 본문이 앞과 같다

## 검증 절차

1. 검증 세션이 새 글자를 견주고, 임시 레포에 규칙을 깔아 `paths:`가 코드 파일에만 걸리는지 본다
2. 결과를 `phases/expected-smells/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- 훅 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
