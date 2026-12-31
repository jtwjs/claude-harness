# Step 1: dotfiles-testing

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「1. `.claude/rules/dotfiles-testing.md`」만. 새 글 전체가 여기 있다

## 의도

- `dotfiles/` 시험을 고치는 세션이 옛 틀의 줄(describe · 화면 부품 · RED 단계)을 따르지 않게 한다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- 파일 전체를 설계서의 새 글로 바꾼다. 글자를 고치지 않는다.

## Acceptance Criteria

- `grep -cE 'describe|배럴|프레젠테이션|RED|INSERT' .claude/rules/dotfiles-testing.md`의 출력이 `0`
- `python3 plugins/claude-harness/scripts/rule_index.py check`에 이 파일의 오류가 없다
- `git ls-files 'dotfiles/tests/test_*.py'`의 여섯 파일이 새 `paths:`에 걸린다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
