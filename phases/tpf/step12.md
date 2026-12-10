# Step 12: review-fix-quote-keywords

## 읽어야 할 파일

- `plugins/claude-harness/skills/tutorial/scripts/page_api.py`(`QUOTE_KW` · `quote_opens`)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh` 끝의 `page_api_english_word_quote_not_string`

## 의도

- 새 맥락 리뷰 3회차(리뷰한 커밋 a43492e)의 🟡 하나를 고친다. 지휘가 회차 상한 예외로 한 번 허락했다. `QUOTE_KW`의 영어 낱말 때문에 JSX 글 `someone else's` · `do's`를 문자열 시작으로 읽어 컴포넌트를 놓친다(검증 세션 재현).

## 작업

1. `QUOTE_KW`에서 `else` · `do` · `in` · `of` · `new`를 뺀다. 다른 것은 바꾸지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 12 시작 sha>` 통과 — 검증 세션이 판정한다. 앞 11케이스도 그대로 통과해야 한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음
  - 비정상 입력: `page_api_english_word_quote_not_string`
  - 실패 경로: 해당 없음
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 12에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `~/.claude` 아래를 읽지 않는다.
