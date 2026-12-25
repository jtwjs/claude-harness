# Step 4: keep-old-reader

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `words_of` · `read_gh` · `scan_segments`
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5

## 의도

- 채우는 수용 조건: AC-1 · AC-2. 전부터 보던 여섯 명령은 고치기 전의 읽기를 되살려 새 읽기에 더한다(정함: 사용자, 2026-12-25)

## 작업

- 바꿀 파일은 `plugins/claude-harness/hooks/lib/identifier_check.py` 하나다
- 기준 커밋(`git show origin/main:<파일>`)의 `body_files(toks)`를 글자 그대로 되살린다. `is_gh_write`인 조각은 그 결과를 `files`에 더한다(겹치면 한 번)
- 왜 둘인지 코드 옆에 한 줄 적는다
- 따옴표를 풀 수 없으면 막는 규칙은 여섯 명령에 쓰지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `body_files`가 기준 커밋의 것과 글자까지 같다
- 장면 `idc-*` 어긋남 0. `body_files` 결과를 더하는 줄을 지우면 `idc-risky-old-reader-*`가 어긋난다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- `scripts/hook-scenes.py`와 `mask_quotes`는 고치지 않는다. 이름 검사가 못 보는 길을 주석 · 커밋에 풀어 적지 않는다
