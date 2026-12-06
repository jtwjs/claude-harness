# Step 6: reflect-exit-pointer

## 읽어야 할 파일

- CLAUDE.md 「검증」, `.claude/rules/non-obvious-patterns.md`
- docs/slim-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 「옮길 줄 지도」
- plugins/claude-harness/skills/sdd/references/reflect.md 3줄과 끝 절 「④ REFLECT — 출구 조건」

## 의도

- 채우는 수용 조건: AC-3 — step 1이 출구 조건을 reflect.md 끝으로 옮겼는데, reflect.md 3줄이 아직 「SKILL.md ④ 「출구 조건」을 대조」라고 옛 자리를 가리킨다(sdd-review 1회차 🟡). 옮길 줄 지도에 없던 파일 사이 가리킴이다
- tdd: false — 가리킴 한 줄이라 「필요한 테스트」에 드는 동작이 없다

## 작업

- `plugins/claude-harness/skills/sdd/references/reflect.md` 3줄: 「끝나면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/SKILL.md` ④ 「출구 조건」을 대조하고」 → 「끝나면 이 파일 끝 「④ REFLECT — 출구 조건」을 대조하고」. 그 줄의 다른 글자는 그대로
- 다른 파일은 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다
- `grep -n 'SKILL.md` ④' plugins/claude-harness/skills/sdd/references/reflect.md` 출력 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/slim/index.json`의 step 6에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `~/.claude` 아래를 읽지 않는다.
