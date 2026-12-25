# Step 2: ansi-quote-body-file

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `mask_quotes` · `words_of` · `seg_words` · `read_options` · `read_gh`
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5

## 의도

- 채우는 수용 조건: AC-1. 리뷰 지적 89da1f7-1을 고친다. 작은따옴표가 든 `$'…'` 뒤에 본문 파일 옵션이 오면 본문 파일을 못 골라, 전에 막던 명령이 지나간다(R-5 어김)

## 작업

- 바꿀 파일은 `plugins/claude-harness/hooks/lib/identifier_check.py` 하나다
- 원문 조각이 `shlex`로 안 나뉘면, 가리지 않은 원문을 공백으로 나눈 낱말도 같은 `read_options`로 한 번 더 읽어 거기서 찾은 본문 파일을 `files`에 더한다. 옵션을 읽는 둘째 함수를 만들지 않는다(R-3)
- `mask_quotes`는 고치지 않는다. 다른 훅도 같이 쓴다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 장면 `idc-risky-ansi-quote*` · `idc-api-ansi-quote*`는 종료 2, 깨끗한 짝은 종료 0
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- `scripts/hook-scenes.py`는 고치지 않는다. 이름 검사가 못 보는 길을 주석 · 커밋에 풀어 적지 않는다
