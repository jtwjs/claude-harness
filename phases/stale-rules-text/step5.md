# Step 5: session-renewal

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「8. 긴 트랙의 검증 세션을 새로 연다」만
- .claude/rules/non-obvious-patterns.md: `local-docs-report-frame-same-pr` · `local-docs-try-on-real-target` · `local-docs-compare-old-new`

## 의도

- 긴 트랙에서 요약이 쌓여 정한 것과 버린 방법이 흐려지기 전에 검증 세션을 바꾼다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

시작 조건: 새 규칙 글자의 승인.

설계서 8절의 새 절을 `sdd/SKILL.md`의 「재개」 앞에 넣고, 「같이 맞추는 글」 표의 줄을 고친다. 때와 넘길 것은 새 절에만 적는다.

## Acceptance Criteria

- `git grep -n '검증 세션은 남긴다' -- plugins`가 0줄(지금 1줄)
- `git grep -c '세션을 새로 여는 때' -- plugins`에 표의 파일이 모두(`split-mode.md`는 뺀다) 나온다
- `compact_boundary` 줄을 세는 법을 실제 대화 기록 하나에 돌려 수가 나온다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
